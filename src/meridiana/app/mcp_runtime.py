# SPDX-License-Identifier: GPL-3.0-or-later
"""Local stdio runtime with a named wake-up pipe on Windows, and the limits of the MCP process."""
import asyncio
import os
import secrets
import socket
import stat
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import Future
from pathlib import Path


def run(coroutine):
    factory = None
    if os.name == "nt":
        import _winapi
        from asyncio import windows_utils

        class PipeLoop(asyncio.ProactorEventLoop):
            def _make_self_pipe(self):
                address = "\\\\.\\pipe\\desktop-mcp-" + secrets.token_hex(16)
                reader = _winapi.CreateNamedPipe(address,
                    _winapi.PIPE_ACCESS_INBOUND | _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE | _winapi.FILE_FLAG_OVERLAPPED,
                    _winapi.PIPE_WAIT, 1, 0, 65536, _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL)
                try:
                    writer = _winapi.CreateFile(address, _winapi.GENERIC_WRITE, 0, _winapi.NULL,
                        _winapi.OPEN_EXISTING, 0, _winapi.NULL)
                    _winapi.ConnectNamedPipe(reader, overlapped=True).GetOverlappedResult(True)
                except BaseException:
                    _winapi.CloseHandle(reader)
                    raise
                self._ssock = windows_utils.PipeHandle(reader)
                self._csock = windows_utils.PipeHandle(writer)
                self._internal_fds += 1

            def _write_to_self(self):
                writer = self._csock
                if writer is not None:
                    try:
                        _winapi.WriteFile(writer.fileno(), b"\0", False)
                    except (OSError, ValueError):
                        # Shutdown may close the wake-up pipe before a worker returns.
                        return
        factory = PipeLoop
    def execute():
        with asyncio.Runner(loop_factory=factory) as runner:
            return runner.run(coroutine)
    if os.name != "nt":
        return execute()
    # CPython installs a socket-only signal wakeup fd on the main thread.
    # A worker loop needs no signal socket; stdio EOF and cancellation close it.
    result = Future()
    def target():
        try:
            result.set_result(execute())
        except BaseException as error:  # noqa: BLE001 - propagate to the owner thread
            result.set_exception(error)
    thread = threading.Thread(target=target, name="mcp-stdio")
    thread.start()
    thread.join()
    return result.result()


def deny_network():
    """Block IP sockets and DNS from Python in this dedicated process."""
    def audit(event, args):
        if event == "socket.__new__" and args[1] in (socket.AF_INET, socket.AF_INET6):
            raise PermissionError("Network disabled in local MCP server")
        if event in ("socket.connect", "socket.bind"):
            sock = args[0]
            if sock.family in (socket.AF_INET, socket.AF_INET6):
                raise PermissionError("Network disabled in local MCP server")
        if event == "socket.getaddrinfo":
            raise PermissionError("Network disabled in local MCP server")
    sys.addaudithook(audit)


DENIED = ("os.symlink", "os.truncate", "os.system", "os.startfile", "os.exec", "os.spawn",
          "os.fork", "os.forkpty", "winreg.SetValue", "winreg.DeleteValue", "winreg.CreateKey", "winreg.DeleteKey")
INSIDE = ("os.mkdir", "os.remove", "os.rmdir", "os.chmod")


def _normal(path):
    return os.path.normcase(os.path.abspath(os.fsdecode(path)))


def _descriptor_path():
    """A function giving the path of an open file's descriptor, or "" when it cannot tell. Made before the audit
    hook, so that the hook imports nothing: GetFinalPathNameByHandleW on Windows, /proc/self/fd on Linux."""
    if os.name != "nt":
        def path_of(descriptor):
            try:
                return os.readlink(f"/proc/self/fd/{descriptor}")
            except OSError:
                return ""
        return path_of
    import ctypes
    import msvcrt
    from ctypes import wintypes

    final = ctypes.WinDLL("kernel32", use_last_error=True).GetFinalPathNameByHandleW
    final.argtypes = (wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD)
    final.restype = wintypes.DWORD

    def path_of(descriptor):
        try:
            handle = msvcrt.get_osfhandle(descriptor)
        except OSError:
            return ""
        buffer = ctypes.create_unicode_buffer(32768)
        length = final(handle, buffer, len(buffer), 0)
        if not 0 < length < len(buffer):
            return ""
        path = buffer.value
        if path.startswith("\\\\?\\UNC\\"):
            return "\\\\" + path[8:]
        return path.removeprefix("\\\\?\\")
    return path_of


def harden(writes=(), children=()):
    """Writes only to the granted files and inside the granted folders; children only for the
    declared modules, run as python -m <module> with this Python. Nothing else, for this process.

    writes: files (exact) and folders (anything inside, but not the folder itself).
    children: module names, e.g. the review window, heavy reads and the network child."""
    files, folders = set(), []
    for item in writes:
        path = Path(item).absolute()
        if path.is_dir():
            folders.append(os.path.normcase(os.path.realpath(path)))
        else:
            files.add(os.path.normcase(str(path)))
    files.add(_normal(os.devnull))     # a child's stdin or stderr
    # asyncio names its Windows pipes with tempfile, which probes the temporary folder by writing once.
    tempfile.gettempdir()
    modules = frozenset(children)
    python = _normal(sys.executable)
    path_of = _descriptor_path()

    prefixes = [subprocess.list2cmdline([sys.executable, "-m", module]) for module in modules]

    def inside(path, dir_fd=None):
        if type(path) is int or not isinstance(path, (str, bytes, os.PathLike)):
            return False
        path = os.fsdecode(path)
        if dir_fd is not None and not os.path.isabs(path):
            # shutil.rmtree on POSIX removes by name relative to an open folder
            try:
                path = os.path.join(os.readlink(f"/proc/self/fd/{dir_fd}"), path)
            except (OSError, TypeError):
                return False
        parent = os.path.normcase(os.path.realpath(os.path.dirname(os.path.abspath(path))))
        return any(parent == folder or parent.startswith(folder + os.sep) for folder in folders)

    def child(executable, arguments):
        if executable is not None and _normal(executable) != python:
            return False
        if isinstance(arguments, (str, bytes)):
            # On Windows the event carries the command line already joined.
            line = os.fsdecode(arguments)
            return any(line == prefix or line.startswith(prefix + " ") for prefix in prefixes)
        arguments = [os.fsdecode(argument) for argument in arguments or ()]
        return (len(arguments) >= 3 and _normal(arguments[0]) == python and arguments[1] == "-m"
                and arguments[2] in modules)

    def allowed(path):
        if type(path) is int:
            try:
                info = os.fstat(path)
            except OSError:
                return False
            if not stat.S_ISREG(info.st_mode):
                return True     # the pipes of a declared child, the console
            for name in files:
                try:
                    known = os.stat(name)
                except OSError:
                    continue
                if (info.st_dev, info.st_ino) == (known.st_dev, known.st_ino):
                    return True
            # a file the process opened inside a granted folder, written through its descriptor: the temporary file
            # of an atomic save (mkstemp, then fdopen, then os.replace), as the apps save
            where = path_of(path)
            return bool(where) and not os.path.islink(where) and inside(where)
        if not isinstance(path, (str, bytes, os.PathLike)):
            return False
        if os.path.islink(os.fsdecode(path)):
            return False
        # NamedTemporaryFile opens the granted folder itself with an opener (Python 3.12): the event names the folder,
        # the opener's own os.open names the file and is checked; a folder opened for writing fails by itself
        folder = os.path.normcase(os.path.realpath(os.fsdecode(path)))
        return _normal(path) in files or inside(path) or (folder in folders and os.path.isdir(folder))

    def audit(event, args):
        if event == "open":
            path, mode, flags = args
            writes_ = (isinstance(mode, str) and any(letter in mode for letter in "wax+")) or (
                isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if writes_ and not allowed(path):
                raise PermissionError("Write outside the MCP grants")
        elif event in INSIDE:
            if not inside(args[0], args[-1]):
                raise PermissionError("Write outside the MCP grants")
        elif event in ("os.rename", "os.link"):
            if not (inside(args[0], args[2]) and inside(args[1], args[3])):
                raise PermissionError("Write outside the MCP grants")
        elif event in ("subprocess.Popen", "os.posix_spawn", "os.posix_spawnp"):
            # Since Python 3.13 subprocess starts children with posix_spawn on Linux: the same rule.
            if not child(args[0], args[1]):
                raise PermissionError("Child process outside the MCP grants")
        elif event in DENIED or event.startswith(("os.exec", "os.spawn")):
            raise PermissionError("Not allowed in the MCP process")
    sys.dont_write_bytecode = True
    sys.addaudithook(audit)

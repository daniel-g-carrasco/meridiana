"""Bounded JSON over a same-user local socket or a Windows named pipe."""
import hashlib
import json
import os
import re
import socket
import tempfile
import time
from pathlib import Path

from meridiana import APP_ID
from meridiana.app.mcp_contracts import REQUEST_LIMIT, RESPONSE_LIMIT, AccessError

TOKEN = re.compile(r"[0-9a-f]{32}")
TIMEOUT = 3


def channel(profile, allowlist, token, *, flatpak=False):
    if not TOKEN.fullmatch(token):
        raise AccessError("invalid_session_token")
    paths = (os.path.normcase(str(Path(value).resolve())) for value in (profile, allowlist))
    suffix = hashlib.sha256("\0".join((*paths, token)).encode()).hexdigest()[:32]
    name = f"meridiana-mcp-{suffix}"
    if flatpak or os.environ.get("FLATPAK_ID") == APP_ID:
        runtime = Path(os.environ.get("XDG_RUNTIME_DIR", ""))
        if not runtime.is_absolute():
            raise AccessError("live_session_unavailable")
        # Flatpak shares only this per-app runtime directory with the host.
        return str(runtime / "app" / APP_ID / f"mcp-{suffix}")
    return name if os.name == "nt" else str(Path(tempfile.gettempdir()) / name)


def frame(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")


def _read_line(read):
    result = bytearray()
    while len(result) < RESPONSE_LIMIT:
        data = read(RESPONSE_LIMIT - len(result))
        if not data:
            break
        result.extend(data)
        if result.endswith(b"\n"):
            return json.loads(result)
    raise AccessError("invalid_session_reply")


def _windows(name, raw):
    import _winapi as pipe

    # Limit the server's ability to impersonate the client, even if it owns the name.
    security_identification = 0x00110000
    handle = pipe.CreateFile("\\\\.\\pipe\\" + name, pipe.GENERIC_READ | pipe.GENERIC_WRITE, 0, pipe.NULL,
                             pipe.OPEN_EXISTING, pipe.FILE_FLAG_OVERLAPPED | security_identification, pipe.NULL)
    deadline = time.monotonic() + TIMEOUT

    def finish(operation, error):
        if error not in (0, pipe.ERROR_IO_PENDING):
            raise OSError(error, "local pipe operation")
        if error == pipe.ERROR_IO_PENDING:
            left = max(0, int(1000 * (deadline - time.monotonic())))
            if pipe.WaitForSingleObject(operation.event, left) != pipe.WAIT_OBJECT_0:
                operation.cancel()
                operation.GetOverlappedResult(True)
                raise TimeoutError("local pipe operation")
        count, error = operation.GetOverlappedResult(True)
        if error:
            raise OSError(error, "local pipe operation")
        return count

    def read(limit):
        operation, error = pipe.ReadFile(handle, limit, overlapped=True)
        count = finish(operation, error)
        return operation.getbuffer()[:count]

    try:
        if finish(*pipe.WriteFile(handle, raw, overlapped=True)) != len(raw):
            raise OSError("incomplete pipe request")
        return _read_line(read)
    finally:
        pipe.CloseHandle(handle)


def exchange(name, value):
    raw = frame(value)
    if len(raw) > REQUEST_LIMIT:
        raise AccessError("invalid_arguments")
    try:
        if os.name == "nt":
            answer = _windows(name, raw)
        else:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as local:
                local.settimeout(TIMEOUT)
                local.connect(name)
                local.sendall(raw)
                deadline = time.monotonic() + TIMEOUT

                def read(limit):
                    local.settimeout(max(0, deadline - time.monotonic()))
                    return local.recv(limit)

                answer = _read_line(read)
        if not isinstance(answer, dict):
            raise ValueError("local session reply")
    except (OSError, ValueError, RecursionError) as error:
        raise AccessError("live_session_unavailable") from error
    if "error" in answer:
        raise AccessError(answer["error"]["code"])
    return answer

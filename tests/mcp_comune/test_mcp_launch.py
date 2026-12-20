# SPDX-License-Identifier: GPL-3.0-or-later
"""The standard --mcp entry, the client lines and the launcher the clients start."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import _mcp_client
import _setup

launch = _setup.shared("app.mcp_launch")
launcher = _setup.shared("app.mcp_launcher")
CODE = "0123456789abcdef" * 3
PYTHONW = Path(sys.executable).with_name("pythonw.exe")


class Lines(unittest.TestCase):
    def test_each_client_gets_its_own_line_and_nothing_is_written(self):
        lines = launch.client_lines("notes-app", [r"C:\Program Files\Python\python.exe", r"C:\Data\mcp\avvia_mcp.py"])
        if os.name == "nt":
            self.assertEqual(lines["claude-code"], 'claude mcp add notes-app -- "C:\\Program Files\\Python\\python.exe" '
                                                   'C:\\Data\\mcp\\avvia_mcp.py')
        self.assertTrue(lines["codex"].startswith("codex mcp add notes-app -- "))
        self.assertEqual(json.loads(lines["json"])["mcpServers"]["notes-app"]["args"], [r"C:\Data\mcp\avvia_mcp.py"])

    def test_a_flatpak_is_started_by_the_hosts_flatpak_with_the_code_in_its_environment(self):
        with mock.patch.object(launch, "in_flatpak", return_value=True):
            command, folder, env = launch.app_command(package="json", app_id="org.example.notes",
                                                      flatpak_command="notes")
            self.assertEqual((command, folder, env), (["flatpak", "run", "--command=notes", "org.example.notes"], "", {}))
            self.assertEqual(launch.client_command(Path("/tmp/x/.var/app/a/launcher.py")),
                             ["python3", str(Path("/tmp/x/.var/app/a/launcher.py"))])
        with tempfile.TemporaryDirectory() as folder:
            launch.install_launcher(Path(folder), name="Notes", command=["flatpak", "run", "--command=notes", "id"],
                                    code_variable="NOTES_MCP_CODE")
            with mock.patch.object(launcher, "find_code", return_value=CODE), \
                    mock.patch.object(launcher.subprocess, "run") as started:
                launcher.main(folder=Path(folder))
        # flatpak run hands its own environment to the app (Lucciola, 13/12/2026): the code is never on a command
        # line, not even flatpak's (review M2)
        self.assertEqual(started.call_args.args[0], ["flatpak", "run", "--command=notes", "id", "--mcp", "--window",
                                                      "clipboard"])
        self.assertEqual(started.call_args.kwargs["env"]["NOTES_MCP_CODE"], CODE)

    @unittest.skipUnless(_mcp_client.SDK, "needs the official MCP SDK")
    def test_the_app_adds_its_arguments_and_its_own_host(self):
        seen = {}

        def extend(parser):
            parser.add_argument("--library")

        def host(args, grants, _confirm):
            seen.update(library=args.library, levels=grants.levels)
            raise SystemExit(0)

        with mock.patch.object(launch, "sdk_problem", return_value=None), mock.patch.object(
                _setup.shared("app.mcp_runtime"), "deny_network"), self.assertRaises(SystemExit):
            launch.main(["--mcp", "--library", "lists", "--grant", "edit"], app_id="a", name="Notes",
                        code_variable="", extend=extend, host=host)
        self.assertEqual(seen["library"], "lists")
        self.assertEqual(seen["levels"], {launch.Level.READ, launch.Level.EDIT})

    @unittest.skipUnless(_mcp_client.SDK, "needs the official MCP SDK")
    def test_the_children_the_catalogue_names_may_start_and_no_other(self):
        import _mcp_document

        runtime = _setup.shared("app.mcp_runtime")
        with mock.patch.object(launch, "sdk_problem", return_value=None), mock.patch.object(
                runtime, "deny_network"), mock.patch.object(runtime, "harden") as harden, mock.patch.object(
                runtime, "run", side_effect=lambda coroutine: coroutine.close()):
            launch.main(["--mcp"], app_id="a", name="Notes", code_variable="", review_module="notes.review",
                        document=lambda _args: (_mcp_document.Notes(), _mcp_document.make_catalogue(), "Notes"))
        self.assertEqual(harden.call_args.kwargs["children"], ["notes.review", "_mcp_job"])

    @unittest.skipUnless(_mcp_client.SDK, "needs the official MCP SDK")
    def test_a_code_no_window_holds_is_told_in_words(self):
        runtime = _setup.shared("app.mcp_runtime")
        for code in ("0" * 48, "not a code"):
            with self.subTest(code=code), mock.patch.object(launch, "sdk_problem", return_value=None), \
                    mock.patch.object(runtime, "deny_network"), mock.patch.object(runtime, "harden"), \
                    mock.patch("sys.stderr.write") as complained:
                self.assertEqual(launch.main(["--mcp", "--window", code], app_id="org.example.nobody", name="Notes",
                                             code_variable=""), 2)
            self.assertIn("no window of Notes holds this session code", complained.call_args.args[0])
            self.assertIn("Help > Connect an assistant", complained.call_args.args[0])

    def test_the_frozen_app_reads_the_clipboard_itself(self):
        with mock.patch.object(sys, "frozen", True, create=True):
            self.assertEqual(launch.client_command(Path("x")), [sys.executable, "--mcp", "--window", "clipboard"])
        self.assertEqual(launch.client_command(Path("a.py")), [sys.executable, "a.py"])


class Launcher(unittest.TestCase):
    def test_install_copies_the_launcher_and_rewrites_only_what_changed(self):
        with tempfile.TemporaryDirectory() as folder:
            path = launch.install_launcher(Path(folder) / "mcp", name="Notes", command=["python", "-m", "notes"],
                                           code_variable="NOTES_MCP_CODE")
            self.assertEqual(path.read_bytes(), Path(launcher.__file__).read_bytes().replace(b"\r\n", b"\n"))
            first = path.with_name("launch.json").stat().st_mtime_ns
            time.sleep(0.05)
            launch.install_launcher(Path(folder) / "mcp", name="Notes", command=["python", "-m", "notes"],
                                    code_variable="NOTES_MCP_CODE")
            self.assertEqual(path.with_name("launch.json").stat().st_mtime_ns, first)
            self.assertEqual(launcher.read_launch(path.parent)["command"], ["python", "-m", "notes"])

    def test_the_code_from_the_variable_then_the_text(self):
        with (mock.patch.dict(os.environ, {"NOTES_MCP_CODE": "--window " + CODE}),
              mock.patch.object(launcher, "clipboard_text") as clipboard):
            self.assertEqual(launcher.find_code("NOTES_MCP_CODE"), CODE)
            clipboard.assert_not_called()
        self.assertEqual(launcher.find_code("", text="--mcp --window " + CODE.upper().lower()), CODE)
        self.assertEqual(launcher.find_code("", text="nothing here " + "0" * 47), "")

    def test_the_launcher_starts_the_app_as_launch_json_says(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            record = folder / "argv.json"
            script = folder / "app.py"
            script.write_text(f"import json, os, sys\nassert os.environ['NOTES_MCP_CODE'] == {CODE!r}\n"
                              f"open({str(record)!r}, 'w').write(json.dumps(sys.argv[1:]))\n", encoding="utf-8")
            path = launch.install_launcher(folder / "mcp", name="Notes", command=[sys.executable, str(script)],
                                           code_variable="NOTES_MCP_CODE")
            environment = {**os.environ, "NOTES_MCP_CODE": CODE}
            done = subprocess.run([sys.executable, str(path)], env=environment, capture_output=True, timeout=30)
            self.assertEqual(done.returncode, 0, done.stderr)
            # the code reaches the app in its environment, never on its command line
            self.assertEqual(json.loads(record.read_text()), ["--mcp", "--window", "clipboard"])
            (folder / "mcp" / "launch.json").unlink()
            missing = subprocess.run([sys.executable, str(path)], env=environment, capture_output=True, timeout=30)
            self.assertEqual(missing.returncode, 2)
            self.assertIn(b"start the app once", missing.stderr)


    @unittest.skipUnless(os.name == "nt" and PYTHONW.is_file(), "pythonw is Windows only")
    def test_under_pythonw_the_launcher_hands_the_clients_pipes_to_the_app(self):
        """The shortcut starts the app with pythonw, so the client starts the launcher with it (client_command)."""
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            script = folder / "echo.py"
            script.write_text("import sys\nsys.stdout.write('echo ' + sys.stdin.readline())\nsys.stdout.flush()\n",
                              encoding="utf-8")
            path = launch.install_launcher(folder / "mcp", name="Notes", command=[str(PYTHONW), str(script)],
                                           code_variable="NOTES_MCP_CODE")
            done = subprocess.run([str(PYTHONW), str(path)], input=b"hello\n", capture_output=True, timeout=30,
                                  env={**os.environ, "NOTES_MCP_CODE": CODE})
        self.assertEqual((done.returncode, done.stdout.strip()), (0, b"echo hello"), done.stderr)


class Entry(unittest.TestCase):
    def test_config_lines_and_the_sdk_check(self):
        with mock.patch("sys.stdout.write") as written:
            self.assertEqual(launch.main(["--mcp-config", "codex"], app_id="a", name="Notes App", code_variable="",
                                         client=lambda: ["python", "launcher.py"]), 0)
        self.assertEqual(written.call_args.args[0].strip(), "codex mcp add notes-app -- python launcher.py")
        with mock.patch.object(launch, "version", side_effect=launch.PackageNotFoundError), \
                mock.patch("sys.stderr.write") as complained:
            self.assertEqual(launch.main(["--mcp"], app_id="a", name="Notes", code_variable=""), 2)
        self.assertIn("pip install mcp==2.3.0", complained.call_args.args[0])

    @unittest.skipUnless(_mcp_client.SDK, "needs the official MCP SDK")
    def test_the_document_mode_with_the_clients_form_and_a_new_file(self):
        async def scenario(folder):
            import mcp_types as types

            async def elicitation(_context, _params):
                return types.ElicitResult(action="accept", content={"decision": "yes"})

            async with _mcp_client.connect("launch", folder, elicitation=elicitation) as client:
                names = {tool.name for tool in (await client.list_tools()).tools}
                _, opened = await _mcp_client.call(client, "open_document")
                context = opened["context"]
                _, proposal = await _mcp_client.call(client, "title_set", {**context, "title": "Renamed"})
                refused, applied = await _mcp_client.call(
                    client, "apply_change", {**context, "proposal_id": proposal["data"]["proposal_id"]})
                saved = await _mcp_client.call(client, "export_text", {**applied["context"], "name": "notes.txt"})
                return names, refused, applied, saved

        with tempfile.TemporaryDirectory() as folder:
            names, refused, applied, saved = _mcp_client.run(scenario(folder))
            self.assertEqual([path.name for path in Path(folder).iterdir()], ["notes.txt"])
        self.assertTrue({"propose_group", "apply_change", "export_text"} <= names)
        self.assertNotIn("fetch", names)                     # the network was not granted
        self.assertFalse(refused)
        self.assertEqual(applied["data"]["title"], "Renamed")
        self.assertEqual(saved[1]["data"], {"name": "notes.txt", "saved": True})


class FlatpakModule(unittest.TestCase):
    """The MCP SDK of the Flatpak (python3-mcp.json: comune/flatpak in the model, build-aux/flatpak in an app) is the
    one the app checks (mcp_launch.SDK) and pins in its mcp extra (pyproject.toml): one version everywhere."""

    def wheels(self):
        for path in (_setup.ROOT / "build-aux" / "flatpak" / "python3-mcp.json",
                     _setup.ROOT / "flatpak" / "python3-mcp.json"):
            if path.is_file():
                module = json.loads(path.read_text(encoding="utf-8"))
                break
        else:
            self.skipTest("no Flatpak module of the MCP SDK here")
        wheels = {}
        for source in module["sources"]:
            name = source["url"].rsplit("/", 1)[-1]
            self.assertTrue(name.endswith(".whl") and source["url"].startswith("https://files.pythonhosted.org/"), name)
            self.assertRegex(source["sha256"], r"^[0-9a-f]{64}$")
            distribution, version = name.split("-")[:2]
            wheels[distribution.lower().replace("_", "-")] = version
        return module, wheels

    def test_the_flatpak_installs_the_sdk_the_app_checks_and_its_extra_pins(self):
        module, wheels = self.wheels()
        self.assertEqual(wheels["mcp"], launch.SDK)
        self.assertIn(f"mcp=={launch.SDK}", " ".join(module["build-commands"]))
        pyproject = _setup.ROOT / "pyproject.toml"
        if not pyproject.is_file():
            return                                   # the common folder: no app, no extra
        import tomllib

        extra = tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]["optional-dependencies"]["mcp"]
        for requirement in extra:
            if "win32" in requirement:
                continue                             # pywin32: Windows only, never in a Flatpak
            name, _, version = requirement.partition(";")[0].strip().partition("==")
            self.assertEqual(wheels.get(name.lower()), version, f"the mcp extra pins {requirement}")


if __name__ == "__main__":
    unittest.main()

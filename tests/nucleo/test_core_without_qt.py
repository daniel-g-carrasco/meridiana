"""The core runs without Qt (NQ, for a future interface that is not Qt): the energy system, the model and the
session, imported in a fresh interpreter, never load PySide6; nor does any other module of the package outside the
interface's side (gui/ and __main__.py). tests/nucleo/test_strati.py reads the imports; this one imports for real, so
it sees a Qt brought by a library too."""

import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

import _setup

SRC = str(_setup.ROOT / "src")
INTERFACE = ("meridiana.gui", "meridiana.__main__")


def run(code: str) -> str:
    out = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {SRC!r})\n" + code],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()


class NoQt(unittest.TestCase):
    def test_the_system_the_model_and_the_session_do_not_load_pyside6(self):
        out = run("import meridiana.core.energy.system, meridiana.core.model.model, meridiana.app.session\n"
                  "print(sorted(m for m in sys.modules if m.split('.')[0] in ('PySide6', 'shiboken6')))")
        self.assertEqual(out, "[]")

    def test_no_module_outside_the_interface_loads_pyside6(self):
        self.assertEqual(_setup.modules_loading_qt(INTERFACE), "[]")

    @unittest.skipIf(find_spec("mcp"), "the MCP extra is installed: its modules are imported like the others")
    def test_only_the_mcp_server_is_left_out_and_only_for_its_optional_extra(self):
        # the walk must still fail on any other module that cannot be imported, and on any other missing package
        with tempfile.TemporaryDirectory() as folder:
            app = Path(folder) / "meridiana" / "app"
            app.mkdir(parents=True)
            for package in (app.parent, app):
                (package / "__init__.py").write_text("", encoding="utf-8")
            (app / "mcp_stdio.py").write_text("import mcp_types\n", encoding="utf-8")
            self.assertEqual(_setup.modules_loading_qt(INTERFACE, Path(folder)), "[]")
            (app / "other.py").write_text("import mcp_types\n", encoding="utf-8")
            with self.assertRaisesRegex(AssertionError, "mcp_types"):
                _setup.modules_loading_qt(INTERFACE, Path(folder))
            (app / "other.py").write_text("", encoding="utf-8")
            (app / "mcp_stdio.py").write_text("import a_package_nobody_has\n", encoding="utf-8")
            with self.assertRaisesRegex(AssertionError, "a_package_nobody_has"):
                _setup.modules_loading_qt(INTERFACE, Path(folder))


if __name__ == "__main__":
    unittest.main()

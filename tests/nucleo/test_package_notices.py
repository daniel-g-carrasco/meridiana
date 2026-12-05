"""Stage the notices from the desktop recipes without building or installing an app."""
import ast
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import _setup

ROOT = _setup.ROOT
TOOL = ROOT / "tools/package_notices.py"
NAMES = ("LICENSE", "ATTRIBUTIONS.md")


def check(directory, *options):
    return subprocess.run([sys.executable, str(TOOL), *options, str(directory)], cwd=ROOT,
                          text=True, capture_output=True, timeout=20, check=False)


class PackageNotices(unittest.TestCase):
    def test_pyinstaller_data_places_both_notices_in_share(self):
        spec = ROOT / "build-aux/windows/meridiana.spec"
        tree = ast.parse(spec.read_text(encoding="utf-8"))
        data = next(node.value for node in tree.body if isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == "datas" for target in node.targets))
        # Read only data entries for the exact share directory, without running PyInstaller.
        entries = [pair for pair in data.elts if isinstance(pair, ast.Tuple)
                   and isinstance(pair.elts[1], ast.Constant) and pair.elts[1].value == "share"]
        with tempfile.TemporaryDirectory() as temp:
            share = Path(temp) / "_internal/share"
            share.mkdir(parents=True)
            for pair in entries:
                source = Path(eval(compile(ast.Expression(pair.elts[0]), str(spec), "eval"), {"ROOT": ROOT}))
                shutil.copyfile(source, share / source.name)
            result = check(share)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_flatpak_command_stages_both_notices(self):
        manifest = ROOT / "build-aux/flatpak/io.github.daniel_g_carrasco.meridiana.yaml"
        commands = [shlex.split(line.strip()[2:]) for line in manifest.read_text(encoding="utf-8").splitlines()
                    if line.strip().startswith("- python3 tools/package_notices.py ")]
        self.assertEqual(len(commands), 1, "the active recipe must stage the project notices")
        command, = commands
        self.assertEqual(command[-1], "/app/share/meridiana")
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / command[-1].lstrip("/")
            result = subprocess.run([sys.executable, *command[1:-1], str(target)], cwd=ROOT,
                                    text=True, capture_output=True, timeout=20, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in NAMES:
                self.assertEqual((target / name).read_bytes(), (ROOT / name).read_bytes())

    def test_missing_or_stale_notice_fails_the_package_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = check(root, "--stage")
            self.assertEqual(result.returncode, 0, result.stderr)
            notice = root / "ATTRIBUTIONS.md"
            notice.rename(root / "moved.md")
            result = check(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("missing notice:", result.stderr)
            self.assertIn(notice.name, result.stderr)
            notice.write_text("Stale notice", encoding="utf-8")
            result = check(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("notice differs from the source:", result.stderr)

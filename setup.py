"""Stage the wheel's resources from their canonical checkout locations."""
import shutil
import subprocess
import sys
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

ROOT = Path(__file__).resolve().parent


class BuildPy(build_py):
    def run(self):
        super().run()
        if self.editable_mode:
            return
        resources = Path(self.build_lib) / "meridiana" / "resources"
        shutil.copytree(ROOT / "docs/manuale", resources / "manuale", dirs_exist_ok=True)
        for folder in ("fonts", "icons", "istat", "meridio", "models", "natural_earth", "typst"):
            shutil.copytree(ROOT / "data" / folder, resources / folder, dirs_exist_ok=True)
        subprocess.run([sys.executable, str(ROOT / "tools/compile_po.py"), "--python",
                        "--dest", str(resources / "locale")], check=True)


setup(cmdclass={"build_py": BuildPy})

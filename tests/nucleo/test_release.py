#!/usr/bin/env python3
"""What a release needs to be right, checked before the tag: the version
in the code, the changelog and the metainfo agree; the texts shown to the
user and the documents have no em dash; the identity constants agree with
the files named after them."""

import re
import unittest

import _setup

import meridiana

ROOT = _setup.ROOT
EM_DASH = chr(0x2014)       # (never written here as itself: the rule applies to this file too)


class LauncherTest(unittest.TestCase):
    def test_spawn_does_not_start_the_application_again(self):
        import subprocess
        import sys

        script = """import runpy, sys
from unittest.mock import patch
with patch('meridiana.__main__.main', return_value=7) as main:
    runpy.run_path(sys.argv[1], run_name='__mp_main__')
    main.assert_not_called()
"""
        subprocess.run([sys.executable, "-c", script, str(_setup.ROOT / 'bin/meridiana')], check=True)


class VersionTest(unittest.TestCase):
    def test_the_changelog_and_the_metainfo_know_this_version(self):
        version = meridiana.__version__
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## [{version}] - ", changelog, "CHANGELOG.md has no entry for this version")
        metainfo = (ROOT / "data" / f"{meridiana.APP_ID}.metainfo.xml").read_text(encoding="utf-8")
        self.assertIn(f'<release version="{version}" date="', metainfo, "the metainfo has no release for this version")
        # the newest release first, in both
        self.assertEqual(re.search(r"^## \[(\d[^\]]*)\]", changelog, re.M).group(1), version)
        self.assertEqual(re.search(r'<release version="([^"]+)"', metainfo).group(1), version)


class IdentityTest(unittest.TestCase):
    def test_the_files_are_named_after_the_app_id(self):
        for name in (f"{meridiana.APP_ID}.desktop", f"{meridiana.APP_ID}.metainfo.xml"):
            self.assertTrue((ROOT / "data" / name).is_file(), name)
        self.assertTrue((ROOT / "data" / "icons" / "hicolor" / "scalable" / "apps" / f"{meridiana.APP_ID}.svg").is_file())
        self.assertTrue((ROOT / "build-aux" / "flatpak" / f"{meridiana.APP_ID}.yaml").is_file())
        self.assertTrue((ROOT / "build-aux" / "windows" / f"{meridiana.SLUG}.spec").is_file())
        self.assertTrue((ROOT / "build-aux" / "windows" / f"{meridiana.SLUG}.iss").is_file())
        self.assertTrue((ROOT / "bin" / meridiana.SLUG).is_file())
        desktop = (ROOT / "data" / f"{meridiana.APP_ID}.desktop").read_text(encoding="utf-8")
        self.assertIn(f"Exec={meridiana.SLUG}", desktop)
        self.assertIn(f"Icon={meridiana.APP_ID}\n", desktop)
        iss = (ROOT / "build-aux" / "windows" / f"{meridiana.SLUG}.iss").read_text(encoding="utf-8")
        self.assertIn(f"{meridiana.EXE_NAME}.exe", iss)
        self.assertIn(f"OutputBaseFilename={meridiana.SLUG}-setup-v", iss)

    def test_the_identity_is_derived_not_repeated(self):
        self.assertEqual(meridiana.TEXTDOMAIN, meridiana.SLUG)
        self.assertEqual(meridiana.ENV_PREFIX, meridiana.SLUG.upper().replace("-", "_"))
        self.assertTrue(meridiana.APP_ID.endswith("." + meridiana.SLUG))
        self.assertNotIn(" ", meridiana.EXE_NAME)


class IconsTest(unittest.TestCase):
    def test_the_svg_files_are_recognised_on_linux_too(self):
        # GdkPixbuf on Linux tells an SVG by "<svg" within its first 256 bytes,
        # not by the name; on Windows the name is enough, so a comment before
        # the root breaks make_icons.py and make_ico.py on Linux only
        svgs = [path for folder in ("data", "build-aux", "site") for path in (ROOT / folder).rglob("*.svg")]
        self.assertTrue(svgs)
        for path in svgs:
            self.assertIn(b"<svg", path.read_bytes()[:256], f"{path.name}: the comments go inside <svg>")


class WorkflowTest(unittest.TestCase):
    def test_no_plain_value_of_the_workflow_holds_a_colon_and_a_space(self):
        # YAML reads «name: Python packages (PySide6 without WebEngine: 132 MB...)» as a second key: GitHub refused
        # the whole file and every run of 23-25/10/2026 failed in 0 s, with no job started (task 18f)
        plain = re.compile(r"^\s*(?:- )?(?:name|description):\s+(?!['\"|>])(.*)$")
        for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                m = plain.match(line)
                if m:
                    value = m.group(1).split(" #")[0]
                    with self.subTest(f"{path.name}:{n}"):
                        self.assertNotIn(": ", value)
                        self.assertFalse(value.rstrip().endswith(":"))


class TextsTest(unittest.TestCase):
    def test_no_em_dash_anywhere_the_user_reads(self):
        # a rule of the house: a colon, a comma or a full stop instead
        offenders = []
        for folder, pattern in (("src", "*.py"), ("po", "*.po"), ("data", "*.xml"), ("data", "*.desktop"),
                                ("docs", "*.md"), (".claude", "*.md"), (".", "*.md")):
            # every folder with all its subfolders (the studies are in docs/studio); the root only its own files
            found = (ROOT / folder).glob(pattern) if folder == "." else (ROOT / folder).rglob(pattern)
            for path in found:
                if EM_DASH in path.read_text(encoding="utf-8"):
                    offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])


class WindowsIconTest(unittest.TestCase):
    """The .ico reaches the edge as the other programs' icons do in the taskbar, the theme's SVG keeps its margin
    (17/11/2026: the same view as Quotario's make_ico.py)."""

    def drawn(self, png: bytes) -> tuple[int, int]:
        from PySide6.QtGui import QImage
        image = QImage.fromData(png, "PNG")
        xs, ys = [], []
        for y in range(image.height()):
            row = [x for x in range(image.width()) if image.pixelColor(x, y).alpha() > 0]
            if row:
                xs += (row[0], row[-1])
                ys.append(y)
        return (max(xs) - min(xs) + 1, max(ys) - min(ys) + 1) if xs else (0, 0)

    def test_the_windows_icon_reaches_the_edge_and_the_theme_keeps_its_margin(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("make_ico_under_test", ROOT / "tools" / "make_ico.py")
        make_ico = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(make_ico)
        self.assertEqual(self.drawn(make_ico.render_png(make_ico.SVG, 32)), (30, 30), "the theme's margin")
        self.assertEqual(self.drawn(make_ico.render_png(make_ico.SVG, 32, full_view=True)), (32, 32))
        self.assertTrue(make_ico.SMALL_SVG.is_file(), "the drawing for 16-24 px")
        self.assertEqual(self.drawn(make_ico.render_png(make_ico.SMALL_SVG, 24, full_view=True)), (24, 24))


if __name__ == "__main__":
    unittest.main()

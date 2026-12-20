"""R742 (Daniel 22/11/2026: «mi confermi che tutta l'app usa Plex come font?»): every text of the window is in the
family of the theme (Settings > Appearance > Font, Plex or Inter), never in the system's.

Two halves: the sources (a `font.family` of the QML that does not come from the theme, a QFont of the window's
Python with no family or with a family written in it), with the exceptions that have a reason, a list that can only
get shorter; and the window itself, every text shown on the main pages in the family chosen, with Inter chosen so
that a text left in the application's first font (Plex) is seen."""
import os
import re
import tempfile
import unittest
from pathlib import Path

import _setup
from _fixtures import capannone

ROOT = Path(__file__).resolve().parents[3] / "src" / "meridiana"
GUI = ROOT / "gui"
# what the QML may give a font.family: the theme's two families, or a choice between them
QML_FAMILY = re.compile(r"\b(?:font\.family|fontFamily)\s*:\s*([^;}\n]+)")
# root.fontFamily: a property of the file, its own declaration held to the same rule
THEME_FAMILY = re.compile(r"^(?:root[.]fontFamily|Theme\.(?:fontFamily|barFontFamily|monoFontFamily)|themeTokens\.fontFamily"
                          r"|\w+ \? Theme\.\w*[fF]ontFamily : Theme\.\w*[fF]ontFamily)$")
# a QFont made from nothing (the system's family) or from a family written in the file
PY_FONT = re.compile(r"QFont\(\s*\)|QFont\(\s*['\"]|setFamil(?:y|ies)\(\s*['\"\[]")
# file: reason. Only shorter (a line paid that is still here is red too)
EXCEPTIONS: dict[str, str] = {}
TEXTS = ("QQuickText", "QQuickTextEdit", "QQuickTextInput")

os.environ.setdefault("QSG_RENDER_LOOP", "basic")


def setUpModule():
    _setup.keep_global_state()


class TheSources(unittest.TestCase):
    def test_qml_takes_the_family_from_the_theme(self):
        found = []
        for f in sorted(GUI.joinpath("qml").rglob("*.qml")):
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                for value in QML_FAMILY.findall(line):
                    value = value.split("//")[0].strip()
                    if value == "root.styleTokens.fontFamily" and f.parent == GUI / "qml/Scene3D":
                        hosts = GUI / "qml/Meridiana/View3D"
                        if f.name == "SceneCube.qml":
                            host, component = "ViewCube.qml", "SceneCube"
                        elif f.name == "SectionPanel.qml":
                            controls = (f.parent / "SectionControls.qml").read_text(encoding="utf-8")
                            self.assertRegex(controls, r"SectionPanel\s*\{[^{}]*\bstyleTokens:\s*root\.styleTokens\b")
                            host, component = "Viewport.qml", "SectionControls"
                        else:
                            self.fail(f"Unverified theme provider in {f.name}")
                        self.assertRegex((hosts / host).read_text(encoding="utf-8"),
                                         component + r"\s*\{[^{}]*\bstyleTokens:\s*Theme\b")
                    elif value == "root.tokens.fontFamily" and f == GUI / "qml/Scene3D/MeasureControls.qml":
                        self.assertRegex(f.read_text(encoding="utf-8"), r"readonly property var tokens:\s*controls\.styleTokens\b")
                        host = (GUI / "qml/Meridiana/View3D/Viewport.qml").read_text(encoding="utf-8")
                        self.assertRegex(host, r"MeasureControls\s*\{[^{}]*\bcontrols:\s*sectionControls\b")
                        self.assertRegex(host, r"SectionControls\s*\{[^{}]*\bid:\s*sectionControls\b[^{}]*\bstyleTokens:\s*Theme\b")
                    elif not THEME_FAMILY.match(value):
                        found.append(f"{f.relative_to(GUI).as_posix()}:{n}: {value}")
        found = [x for x in found if x.split(":")[0] not in EXCEPTIONS]
        self.assertEqual(found, [], "a font.family not taken from the theme")

    def test_python_never_makes_a_font_without_the_theme_family(self):
        found = {}
        for f in sorted(GUI.rglob("*.py")):
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if PY_FONT.search(line):
                    found.setdefault(f.relative_to(GUI).as_posix(), []).append(n)
        unexplained = {k: v for k, v in found.items() if k not in EXCEPTIONS}
        self.assertEqual(unexplained, {}, "a QFont with no family or a family written in the file")
        self.assertEqual(sorted(set(EXCEPTIONS) - set(found)), [], "an exception paid: take it off the list")


class TheWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        from meridiana.gui.application import QuickWindow, create_app
        from meridiana.gui.style.theme import _font_families
        create_app()
        cls.family = _font_families("inter")[0]
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(capannone(), Path(cls.folder.name), theme={"theme": "light", "font": "inter"})
        cls.win = cls.host.window
        cls.win.show()
        cls.win.resize(1600, 900)
        from quick.gestures import pump
        pump(200)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def texts(self):
        pending, out = [self.win.contentItem()], []
        while pending:
            node = pending.pop()
            pending.extend(node.childItems())
            if not node.isVisible():      # effective (a parent hidden); an opacity 0 may be a layer's source
                continue
            font = node.property("font")
            if font is not None and any(node.inherits(k) for k in TEXTS) and str(node.property("text") or "").strip():
                out.append((font.family(), node.metaObject().className(), str(node.property("text"))[:40]))
        return out

    def test_every_text_of_the_main_pages_is_in_the_family_chosen(self):
        from quick.gestures import pump
        seen = 0
        for phase in ("model", "plant", "production", "report"):
            with self.subTest(phase):
                self.win.showPhase(phase)
                pump(300)
                texts = self.texts()
                seen += len(texts)
                wrong = [t for t in texts if t[0] != self.family]
                self.assertEqual(wrong, [], f"{phase}: texts not in {self.family}")
        self.assertGreater(seen, 40, "the walk found the texts")
        self.assertEqual(self.app.font().family(), self.family, "the application's font follows the theme")


if __name__ == "__main__":
    unittest.main()

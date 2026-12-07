"""The phases' bar at 1366 px in every language (05/12/2026): German and Spanish asked 1340 px for their words beside the
icons, more than the 1330 the window gives the bar, and the bar went to icons alone with the groups' names cut under
them («Produkte», «Almacenamiento»). Their long words of the bar are said shorter with the context «bar»
(phases.py, plant_summary.py, docs/lingue/<code>.md): every language now keeps its words beside the icons at 1366 px,
also when the window comes to that width from a narrower one (the band of arrangement.py)."""
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QLocale

import _setup
from quick.aiuti.differential import connected_fixture
from meridiana import i18n
from meridiana.app.interface import arrangement
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.backend.shell import BAR_SIDES
from quick.gestures import pump

WIDTH = 1366                        # the narrowest laptop the bar is designed for


class BarInEveryLanguage(unittest.TestCase):
    def setUp(self):
        _setup.qt_or_skip()
        self.addCleanup(create_app, i18n.language() or "it")
        self.addCleanup(QLocale.setDefault, QLocale())

    def needs(self, code):
        create_app(code)
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        host = QuickWindow(connected_fixture(), Path(folder.name), real_views=True, theme={"theme": "light"})
        try:
            host.window.resize(WIDTH, 768)
            host.window.show()
            pump(300)
            items, pending = [], [host.window.contentItem()]
            while pending:
                items.append(pending.pop())
                pending.extend(items[-1].childItems())
            header = next(o for o in items if o.metaObject().indexOfProperty("layoutNeeds") >= 0)
            needs = header.property("layoutNeeds").toVariant()
            return {phase: round(width) for phase, width in needs["beside"].items()}
        finally:
            host.close()

    def test_the_words_stay_beside_the_icons_at_1366_px(self):
        room = WIDTH - BAR_SIDES - arrangement.BAND
        for code in i18n.LANGUAGES:
            with self.subTest(code):
                needs = self.needs(code)
                self.assertEqual(set(needs), {"model", "plant", "production", "consumption", "economics", "report"})
                self.assertLessEqual(max(needs.values()), room, needs)


if __name__ == "__main__":
    unittest.main()

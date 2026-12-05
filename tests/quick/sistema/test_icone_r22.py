"""Meridio's selector, which once asked for a missing «chevron-down» (the catalogue of 07/11/2026,
meridiana-prove/icone-meridiana.html), uses the chevron drawn for every menu, control:chevron-down. The other two icons
found missing then, «table» and «message-circle», are in gui/style/icons.NAMES with every other (test_icone.py)."""
import unittest
from pathlib import Path

import _setup  # noqa: F401

ROOT = Path(__file__).resolve().parents[3]


class MissingIcons(unittest.TestCase):
    def test_meridio_s_selector_uses_the_menu_s_chevron(self):
        # r22-unita: r22-f2 took Assistant/Selector.qml away; Meridio's choices are M.ComboBox, whose chevron is the
        # one drawn for every field (field:open; since R592 the full arrow, M.Arrow). No QML asks any more for the
        # missing «chevron-down» by name.
        qml = ROOT / "src/meridiana/gui/qml/Meridiana"
        self.assertFalse((qml / "Assistant/Selector.qml").exists())
        for page in ("ManualPage.qml", "SetupPage.qml"):
            self.assertIn("M.ComboBox", (qml / "Assistant" / page).read_text(encoding="utf-8"))
        self.assertIn('indicator: Arrow', (qml / "Controls/ComboBox.qml").read_text(encoding="utf-8"))
        for path in qml.rglob("*.qml"):
            self.assertNotIn('iconName: "chevron-down"', path.read_text(encoding="utf-8"), path.name)

if __name__ == "__main__":
    unittest.main()

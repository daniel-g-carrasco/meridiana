"""Native Quick input and R377 rendered-frame regression tests."""
import unittest
from pathlib import Path

import _setup
from _fixtures import capannone
from PySide6.QtCore import QObject, QPoint, Qt
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from meridiana.gui.backend.properties import PropertiesBackend, install_properties
from meridiana.app.session import ProjectSession
from quick.gestures import wait_for_layout


class PropertiesQmlTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()

    def setUp(self):
        self.session = ProjectSession(capannone())
        self.session.select('building', self.session.project.buildings[0].id)
        self.backend = PropertiesBackend(self.session)
        self.engine = QQmlApplicationEngine()
        self.theme = install_properties(self.engine, self.backend)
        self.warnings = []
        self.engine.warnings.connect(lambda errors: self.warnings.extend(e.toString() for e in errors))
        self.engine.loadData(b'''import QtQuick
import QtQuick.Window
import Meridiana.Properties
Window { visible: true; width: 380; height: 900
    PropertiesPage { objectName: "page"; anchors.fill: parent; backend: propertiesBackend }
}''')
        self.assertTrue(self.engine.rootObjects(), self.warnings)
        self.window = self.engine.rootObjects()[0]
        self.page = self.window.findChild(QObject, 'page')
        self.assertTrue(_setup.wait_until(self.app, lambda: self.window.isExposed()
                                         and self.page.property('shownForm') == self.backend.currentForm))

    def tearDown(self):
        from shiboken6 import delete
        if hasattr(self, 'window'):
            self.window.close()
            delete(self.window)
        delete(self.engine)
        self.backend.close()

    def editor(self, key):
        def find(item):
            if item.objectName() == 'editor:' + key:
                return item
            for child in item.childItems():
                found = find(child)
                if found is not None:
                    return found
            return None
        return find(self.window.contentItem())

    def click(self, item):
        wait_for_layout(self.window)
        point = item.mapToScene(item.boundingRect().center()).toPoint()
        QTest.mouseClick(self.window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)

    def type_into(self, item, text):
        self.click(item)
        QTest.keyClick(self.window, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
        for character in text:
            QTest.keyClick(self.window, character)

    def test_typing_confirms_once_and_esc_cancels(self):
        field = self.editor('height')
        self.assertIsNotNone(field)
        original = self.session.project.buildings[0].height
        self.type_into(field, '12')
        self.assertEqual(self.session.project.buildings[0].height, original)
        QTest.keyClick(self.window, Qt.Key.Key_Return)
        self.assertEqual(self.session.project.buildings[0].height, 12)
        self.assertEqual(self.session.undo.count(), 1)
        self.type_into(field, '17')
        QTest.keyClick(self.window, Qt.Key.Key_Escape)
        QTest.mouseClick(self.window, Qt.MouseButton.LeftButton, pos=QPoint(5, 5))
        self.assertEqual(self.session.project.buildings[0].height, 12)
        self.assertFalse(self.warnings, self.warnings)

    def test_regional_conductor_uses_the_same_decimal_for_typing_and_paste(self):
        from meridiana import i18n
        from meridiana.core.rules import registry
        from meridiana.gui.backend.text_editing import TextEditing
        self.addCleanup(i18n.setup, i18n.language())
        i18n.setup("it")
        self.session.select("site", "")
        for key, value in (("regulatory_profile", "be"), ("rules.be_rgie", "home"), ("rules.be_frame", "protected")):
            self.assertTrue(self.backend.commit(key, value), key)
        field = "rules.be_protected"
        data = self.backend.field(field).data
        service = TextEditing()
        policy = registry.get("be")
        for text in ("1.5", "1,5", "1.5 mm²", "1,5 mm²"):
            pasted = service.numeric(text, data["unit"], "", data["minimum"], data["maximum"], data["decimals"])
            self.assertTrue(pasted["ok"])
            for raw in (text, pasted["text"]):
                self.assertTrue(self.backend.commit(field, raw), self.backend.error)
                project = self.session.project
                self.assertEqual(project.rules["be_protected"], 1.5)
                self.assertIn("fail", [i.level for i in policy.rule_items(policy.facts(project))])
        for bad in ("1.500", "1.2.3", "1.500,5"):
            self.assertFalse(self.backend.commit(field, bad))
            self.assertEqual(self.session.project.rules["be_protected"], 1.5)
        self.assertFalse(self.warnings, self.warnings)

    def test_three_decimal_paste_survives_english_confirmation(self):
        from PySide6.QtCore import QLocale
        from meridiana import i18n
        self.addCleanup(i18n.setup, i18n.language())
        self.addCleanup(QLocale.setDefault, QLocale())
        QLocale.setDefault(QLocale("en_GB"))
        i18n.setup("en")
        self.session.select("site", "")
        for key, value in (("regulatory_profile", "be"), ("rules.be_rgie", "home"), ("rules.be_grid", "public")):
            self.assertTrue(self.backend.commit(key, value), key)
        field = "rules.be_trip"
        self.assertTrue(_setup.wait_until(self.app, lambda: self.editor(field) is not None))
        wait_for_layout(self.window)
        editor = self.editor(field)
        editor.forceActiveFocus()
        QTest.keyClick(self.window, Qt.Key_A, Qt.ControlModifier)
        self.app.clipboard().setText("4,999")
        QTest.keyClick(self.window, Qt.Key_V, Qt.ControlModifier)
        self.assertTrue(editor.property("dirty"), editor.property("text"))
        self.assertNotIn("be_trip", self.session.project.rules)
        QTest.keyClick(self.window, Qt.Key_Return)
        self.assertEqual(self.session.project.rules.get("be_trip"), 4.999, self.backend.error)
        self.assertFalse(self.backend.commit(field, "4.999"))
        self.assertFalse(self.warnings, self.warnings)

    def test_regional_measurement_preserves_a_fraction_of_a_millimetre(self):
        from meridiana.core.rules import registry
        from meridiana.gui.backend.text_editing import TextEditing
        self.session.select("site", "")
        for key, value in (("regulatory_profile", "de"), ("rules.de_law", "by"),
                           ("rules.de_site", "roof"), ("rules.de_wall", "exposed")):
            self.assertTrue(self.backend.commit(key, value), key)
        field = "rules.de_clearance"
        self.assertIsNotNone(self.backend.field(field))
        service = TextEditing()
        places = self.backend.field(field).data["decimals"]
        pasted = service.numeric("499,6 mm", "m", "length", -1, 100, places)
        self.assertTrue(pasted["ok"])
        for text, expected in (("499,6 mm", "fail"), (pasted["text"], "fail"), ("500 mm", "ok")):
            self.assertTrue(self.backend.commit(field, text), self.backend.error)
            policy = registry.get("de")
            items = policy.rule_items(policy.facts(self.session.project))
            self.assertEqual([x.level for x in items if x.level in ("fail", "ok")], [expected])
        self.assertFalse(self.backend.commit(field, "499,9999 mm"))
        self.assertTrue(self.backend.commit("rules.de_law", "other"))
        self.assertIsNone(self.backend.field(field))
        self.assertFalse(self.warnings, self.warnings)

    def test_choose_regulatory_profile_on_site(self):
        from meridiana.core.rules.registry import names
        self.session.select('site', '')
        self.assertTrue(_setup.wait_until(self.app, lambda: self.page.property('shownForm') == self.backend.currentForm
                                         and (editor := self.editor('regulatory_profile')) is not None and editor.isVisible()))
        control = self.editor('regulatory_profile')
        self.click(control)
        self.assertTrue(_setup.wait_until(self.app, lambda: control.property('listShown')))
        def option(item):
            if item.isVisible() and item.property('text') == names()['pl'] and item.property('checkable') is True:
                return item
            for child in item.childItems():
                found = option(child)
                if found is not None:
                    return found
            return None
        self.assertTrue(_setup.wait_until(self.app, lambda: option(self.window.contentItem()) is not None))
        self.click(option(self.window.contentItem()))
        self.assertTrue(_setup.wait_until(self.app, lambda: self.session.project.regulatory_profile == 'pl'))
        self.assertFalse(self.session.project.profile_automatic)
        self.assertIsNotNone(self.backend.field('rules.pl_regime'))
        self.assertFalse(self.warnings, self.warnings)

    def test_selection_drops_draft_and_same_shape_keeps_editor(self):
        import copy
        other = copy.deepcopy(self.session.project.buildings[0])
        other.id, other.height = 'other', 20
        self.session.project.buildings.append(other)
        field = self.editor('height')
        self.type_into(field, '11')
        self.session.select('building', 'other')
        QTest.qWait(10)
        self.assertIs(self.editor('height'), field)
        QTest.keyClick(self.window, Qt.Key.Key_Return)
        self.assertEqual(other.height, 20)
        self.assertEqual(self.session.undo.count(), 0)

    def test_r377_every_rendered_frame_contains_form_content(self):
        from quick.aiuti.realwindow import FrameRecorder, wait_frames
        with FrameRecorder(self.window) as recorder:
            for kind, oid in [('subfield', self.session.project.subfields[0].id), ('site', ''),
                              ('building', self.session.project.buildings[0].id)]:
                self.session.select(kind, oid)
                wait_frames(recorder, len(recorder.frames) + 12)
        recorder.assert_valid()
        frames = [frame.image for frame in recorder.frames]
        self.assertGreater(len(frames), 15)
        out = Path('build/quick-foto/proprieta')
        out.mkdir(parents=True, exist_ok=True)
        for n, frame in enumerate(frames):
            frame.save(str(out / f'properties-r377-frame-{n:03}.png'))
        # Every real frame must contain text/control ink, not merely a coloured card.
        for n, image in enumerate(frames):
            dpr = image.devicePixelRatio()
            dark = 0
            for y in range(int(24*dpr), min(image.height(), int(350*dpr)), max(1, int(dpr))):
                for x in range(int(20*dpr), min(image.width(), int(330*dpr)), max(1, int(dpr))):
                    if image.pixelColor(x, y).lightness() < 150:
                        dark += 1
            self.assertGreater(dark, 160, f'empty form frame {n}')
        frames[-1].save(str(out / 'properties-r377-last.png'))


if __name__ == '__main__':
    unittest.main()

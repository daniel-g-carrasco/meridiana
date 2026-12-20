"""R754, R755 (Daniel 22/11/2026, a screenshot of the Plant panel narrow): the inverter's card with its optimizers keeps
everything inside its border at every width of the panel, says its figures as name and value, and the tabs at the
panel's head stand the card's margin from its top."""
import os
import tempfile
import unittest
from pathlib import Path

import _fixtures
import _setup
from PySide6.QtCore import QMetaObject, QRectF, Q_ARG
from meridiana import i18n
from meridiana.app import jobs
from meridiana.gui.application import QuickWindow, create_app
from quick import confini
from quick.gestures import item, pump, wait_for

setUpModule = _setup.keep_global_state

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')      # as test_plant_side: the threaded loop dies offscreen


class InverterCard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        project = _fixtures.solaredge_shed()
        results, keys, _laid = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True, theme={'theme': 'dark'})
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        _setup.show_fixture(cls.win, (1500, 950))
        cls.plant = cls.host.parts.controllers['plant']
        cls.host.shell.trigger('phase_plant')
        wait_for(lambda: not cls.plant.busy and cls.plant.units, 60)
        cls.host.parts.controllers['plantActions'].openSection('inverter')
        # as in the screenshot: Project and Plant as two tabs of the right column, Plant in front
        cls.space = item(cls.win, 'workspace')
        # Apply the pending resize before docking by hand: arrange() can otherwise move Project back left.
        wait_for(lambda: cls.win.property('phase') == 'plant' and not cls.win.property('fileOpen'))
        QMetaObject.invokeMethod(cls.win, 'arrange')
        item(cls.win, 'leftPanel').setProperty('zone', 'right')
        QMetaObject.invokeMethod(cls.space, 'arrangementChanged')
        QMetaObject.invokeMethod(cls.space, 'selectPanel', Q_ARG('QVariant', 'properties'))
        cls.plant.selectUnit(1)
        wait_for(lambda: item(cls.win, 'propertiesGroupTabs').isVisible()
                 and (card := item(cls.win, 'inverter-card-1', required=False)) is not None
                 and card.property('expanded'))

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def at_width(self, width):
        self.space.setProperty('rightExtent', width)
        pump(400)

    def test_r753_nothing_stands_past_the_border_of_a_card_at_three_widths(self):
        card = item(self.win, 'inverter-card-1')
        self.assertTrue(card.property('expanded'))
        self.assertTrue(item(self.win, 'optimizer-sheet-1').isVisible())
        for width in (round(self.win.property('panelMinimum')), 300, 480):
            self.at_width(width)
            with self.subTest(width=width):
                found = [str(f) for f in confini.audit(self.win) if 'plant' in f.where or 'inverter' in f.where]
                self.assertEqual(found, [])
                box = card.mapRectToScene(QRectF(0, 0, card.width(), card.height()))
                for name in ('optimizer-commands-1', 'optimizer-per-1', 'inverter-facts-1'):
                    part = item(self.win, name)
                    r = part.mapRectToScene(QRectF(0, 0, part.width(), part.height()))
                    self.assertLessEqual(r.right(), box.right(), name)
                    self.assertGreaterEqual(r.left(), box.left(), name)

    def test_r753_the_figures_are_names_and_values_and_the_list_says_its_choice_whole(self):
        unit = self.plant.units[0]
        labels = [f['label'] for f in unit['facts']]
        self.assertIn(i18n._('Optimizers'), labels)
        self.assertIn('SolarEdge S1000', [f['value'] for f in unit['facts']])
        # no sentence of the assistant among the figures (Daniel's rule): what Meridiana proposed is in the tooltip
        self.assertFalse(any('Meridiana' in f['value'] for f in unit['facts']))
        self.assertFalse(item(self.win, 'optimizers-back-1').isVisible())        # proposed: nothing to go back to
        per = item(self.win, 'optimizer-per-1')
        self.assertEqual(per.property('displayText'), '2 moduli')
        self.at_width(300)
        self.assertFalse(item(self.win, 'inverter-title-1').property('truncated'))

    def test_r754_a_band_at_the_head_stands_the_bar_inset_from_its_top(self):
        # R754, then Daniel 19/12/2026 (margini_R02, «ci sta!»: the title bars 44 high, every thing in them 8 from the sides and 8 from the next): the group's tabs are a thing of the
        # card's title bar, headInset from its top and its side, the body headInset under them
        for name, band in (('rightPanel', 'propertiesGroupTabs'),):       # the Checks have no band since R793
            card, part = item(self.win, name), item(self.win, band)
            inset = card.property('headInset')
            self.assertTrue(part.isVisible(), band)
            at = part.mapRectToItem(card, QRectF(0, 0, part.width(), part.height()))
            self.assertEqual(at.y(), inset, band)
            self.assertGreaterEqual(card.property('contentItem').y() - at.bottom(), inset - 1, band)
        tabs = item(self.win, 'propertiesGroupTabs').mapRectToItem(item(self.win, 'rightPanel'), QRectF())
        self.assertEqual(tabs.x(), item(self.win, 'rightPanel').property('headInset'))


if __name__ == '__main__':
    unittest.main()

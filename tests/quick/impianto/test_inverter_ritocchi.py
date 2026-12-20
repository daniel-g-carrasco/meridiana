"""Daniel, two screen recordings of 10/12/2026 on the Plant panel's inverters:
1. «quando cambio inverter ... la finestra si comprime verso l'alto e si decomprime in modo strano»: the cards of the
   inputs of the inverter in hand were keyed by (inverter, input), so another inverter in hand took every card away
   and made them again, a few at a time (R732's pieces), the Strings shrinking and growing under the pointer. Keyed by
   the input alone they stay, and only their words change;
2. «quando seleziono "aggiungi un modello" sparisce il tasto e non succede nulla»: the list showed nothing to take
   until a word was typed;
4. «quando cambia il rapporto DC/AC non succede nulla»: the ratio wanted is the target of the sizing; inverters off
   it are offered «Resize the inverters»."""
import copy
import math
import os
import tempfile
import unittest
from pathlib import Path

import _setup
from _fixtures import capannone, inverter_record
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from meridiana import i18n
from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.core.energy import plant as core, sizing, system
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.backend.plant import PlantBackend
from quick.gestures import click, item, key, point, pump, wait_for, wait_for_layout

setUpModule = _setup.keep_global_state

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')      # as test_plant_side: the threaded loop dies offscreen


class InputCardsStay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.project = capannone()
        cls.results, cls.keys, _ = jobs.layout_of(cls.project)

    def test_another_inverter_in_hand_changes_the_input_cards_in_place(self):
        session = ProjectSession(copy.deepcopy(self.project))
        session.results, session.layout_keys = self.results, self.keys
        backend = PlantBackend(session)
        self.addCleanup(backend.close)
        self.assertTrue(_setup.wait_until(self.app, lambda: not backend.busy, 60))
        backend.addInverter(inverter_record())
        backend.addInverter(inverter_record())
        self.assertTrue(_setup.wait_until(self.app, lambda: len(backend.units) == 2 and not backend.busy, 60))
        cards = backend.inputCards
        backend.selectUnit(1)
        self.assertTrue(_setup.wait_until(self.app, lambda: cards.count and all(r['unit'] == 1 for r in cards.rows()), 10))
        before = cards.count
        moved = []
        cards.rowsRemoved.connect(lambda *_a: moved.append('removed'))
        cards.rowsInserted.connect(lambda *_a: moved.append('inserted'))
        backend.selectUnit(2)
        self.assertTrue(_setup.wait_until(self.app, lambda: all(r['unit'] == 2 for r in cards.rows()), 10))
        self.assertEqual(cards.count, before)
        self.assertEqual(moved, [], 'the cards of the inputs were taken away and made again')


def shown(window, prefix):
    """The visible items whose name starts with `prefix`, in the order of the tree."""
    out, stack = [], [window.contentItem()]
    while stack:
        node = stack.pop(0)
        if node.objectName().startswith(prefix) and node.isVisible():
            out.append(node)
        stack[:0] = node.childItems()
    return out


class InverterGestures(unittest.TestCase):
    """The gestures of the two recordings, in the Plant panel of the window: two inverters alike, two inputs each."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        project = capannone()
        project.energy['inverters'] = [dict(record=inverter_record(), count=2, name='')]
        results, keys, _laid = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True, theme={'theme': 'light'})
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        _setup.show_fixture(cls.win, (1500, 950))
        cls.session = cls.host.bridge.session
        cls.plant = cls.host.parts.controllers['plant']
        cls.actions = cls.host.parts.controllers['plantActions']
        cls.host.shell.trigger('phase_plant')
        wait_for(lambda: not cls.plant.busy and len(cls.plant.units) == 2, 60)
        cls.actions.openSection('inverter')
        cls.plant.selectUnit(1)
        wait_for(lambda: (card := item(cls.win, 'inverter-card-1', required=False)) is not None and card.property('expanded'))
        wait_for(lambda: len(shown(cls.win, 'plant-input-1-')) == 2)
        # The input cards and the inverter list are prepared independently. Hit the second header after its layout.
        wait_for(lambda: (row := item(cls.win, 'inverter-header-2', required=False)) is not None
                 and row.isVisible() and row.isEnabled() and row.width() > 0)
        wait_for_layout(cls.win)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def test_1_another_inverter_keeps_the_cards_of_the_inputs_and_the_height_of_the_strings(self):
        before = shown(self.win, 'plant-input-1-')
        strings = item(self.win, 'plant-strings')
        heights = []
        self.plant.inputCards.rowsRemoved.connect(lambda *_a: heights.append('removed'))
        header = item(self.win, 'inverter-header-2')
        click(self.app, self.win, point(header))
        for _turn in range(40):                 # what the recording saw frame by frame: the height of the Strings
            pump(16)
            heights.append(round(strings.height()))
        wait_for(lambda: self.plant.working == 2 and len(shown(self.win, 'plant-input-2-')) == 2)
        after = shown(self.win, 'plant-input-2-')
        self.assertEqual([id(a) for a in after], [id(b) for b in before], 'the cards were made again')
        self.assertNotIn('removed', heights)
        self.assertEqual(len(set(h for h in heights if h != 'removed')), 1, heights)

    def type_ratio_up(self, steps):
        field = item(self.win, 'plant-ratio')
        click(self.app, self.win, point(field))
        for _ in range(steps):
            key(self.app, self.win, Qt.Key.Key_Up)
        pump(100)
        return field

    def test_4_a_ratio_wanted_off_the_inverters_offers_to_resize_them(self):
        resize = item(self.win, 'plant-resize')
        actual, _loss = core.dcac(self.plant.state)
        wanted = system.wanted_ratio(self.session.project.energy)
        self.assertEqual(resize.isVisible(), sizing.off_target(actual, wanted))
        self.addCleanup(self.session.edit, 'back', lambda p: p.energy.update(dc_ac_ratio=wanted))
        # the ratio wanted well above the plant's: two steps of the field past the band's top
        steps = min(math.ceil((actual + sizing.BAND_BELOW + .1 - wanted) / .05), round((2 - wanted) / .05))
        self.type_ratio_up(max(1, steps))
        self.assertGreater(system.wanted_ratio(self.session.project.energy), wanted)
        wait_for(lambda: resize.isVisible(), 30)
        self.assertTrue(self.plant.data['offTarget'])
        # sized by hand, the project has no maker: the button opens the sizing's window
        self.assertEqual(self.plant.settings['maker'], '')
        click(self.app, self.win, point(resize))
        wait_for(lambda: self.actions.dialog == 'sizing', 10)
        self.actions.dismiss()
        # the ratio wanted back at the plant's: the button goes
        self.session.edit('back', lambda p: p.energy.update(dc_ac_ratio=round(actual, 2)))
        wait_for(lambda: not resize.isVisible(), 30)


if __name__ == '__main__':
    unittest.main()

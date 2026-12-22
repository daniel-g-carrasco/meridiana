"""R732 (22/11/2026): at the end of «Choose automatically» on 2000 modules the window stopped 0,8 s in the Plant
panel's QML, whether the panel was seen or not: the inverters' and the inputs' cards were made again from a new JS
array at each change (1144 items destroyed, 783 made), the string menu, closed, made again an item for every input,
and each reader of `plant.data` converted the plant's lists with it. Here: the rows model keeps the delegates of the
rows that stay and tells only what changed, and the plant's words come without its lists."""
import copy
import unittest

import _setup  # noqa: F401  isolate the user's profile before loading Qt
from _fixtures import capannone, inverter_record
from PySide6.QtCore import Q_RETURN_ARG, QMetaObject, QUrl
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtWidgets import QApplication

from meridiana.app import jobs
from meridiana.app.session import ProjectSession
from meridiana.gui.backend.plant import LISTS, PlantBackend
from meridiana.gui.backend.plant_presenter import input_cards
from meridiana.gui.backend.rows import RowsModel

VIEW = b'''import QtQuick
Item {
    property var rows
    property int made: 0
    Repeater { id: list; model: rows
        Item { required property var modelData; property string text: modelData.text
            Component.onCompleted: made++ } }
    function read() { var out = []; for (var i = 0; i < list.count; i++) out.push(list.itemAt(i).text); return out }
}'''


def row(key, text):
    return {'key': key, 'text': text}


class Rows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.engine = QQmlEngine()

    def setUp(self):
        self.model = RowsModel(lambda r: r['key'])
        self.component = component = QQmlComponent(self.engine)
        component.setData(VIEW, QUrl('file:rows.qml'))
        self.view = component.createWithInitialProperties({'rows': self.model})
        self.assertIsNotNone(self.view, component.errors())
        QQmlEngine.setObjectOwnership(self.view, QQmlEngine.ObjectOwnership.CppOwnership)
        self.addCleanup(self.view.deleteLater)

    def shown(self):
        return QMetaObject.invokeMethod(self.view, 'read', Q_RETURN_ARG('QVariant')).toVariant()

    def test_a_row_changed_is_told_alone_and_no_delegate_is_made_again(self):
        self.model.show([row(1, 'a'), row(2, 'b'), row(3, 'c')])
        self.assertEqual(self.view.property('made'), 3)
        told = []
        self.model.dataChanged.connect(lambda first, last, _roles: told.append((first.row(), last.row())))
        self.model.show([row(1, 'a'), row(2, 'B'), row(3, 'c')])
        self.assertEqual(told, [(1, 1)])
        self.assertEqual(self.shown(), ['a', 'B', 'c'])
        self.assertEqual(self.view.property('made'), 3)
        self.model.show([row(1, 'a'), row(2, 'B'), row(3, 'c')])         # the same rows again: nothing
        self.assertEqual(told, [(1, 1)])

    def test_rows_that_come_go_or_move_make_only_their_own_delegates(self):
        self.model.show([row(k, str(k)) for k in range(8)])
        self.model.show([row(k, str(k)) for k in (0, 1, 3, 4, 5, 7)])     # 8 inverters become 6
        self.assertEqual(self.shown(), ['0', '1', '3', '4', '5', '7'])
        self.assertEqual(self.view.property('made'), 8)
        self.model.show([row(k, str(k)) for k in (7, 0, 1, 3, 9, 4, 5)])  # one moved, one new
        self.assertEqual(self.shown(), ['7', '0', '1', '3', '9', '4', '5'])
        self.assertEqual(self.view.property('made'), 9)
        self.assertEqual(self.model.count, 7)
        self.model.show([row(1, 'x'), row(1, 'y')])                       # a key twice: the rows as they come
        self.assertEqual(self.model.count, 2)

    def test_a_new_target_replaces_an_update_already_partly_drawn(self):
        pending = {}

        def piece(name, apply):
            pending[name] = apply

        old = [row(i, 'old') for i in range(20)]
        new = [row(i, 'new') for i in range(15, 5, -1)]
        self.model.show_in_pieces(old, piece, 'test.rows', budget=0)
        self.assertEqual(self.model.count, 0)
        pending.pop('test.rows')()
        self.assertEqual(self.model.count, 1)
        old_turn = pending['test.rows']
        self.model.show_in_pieces(new, piece, 'test.rows', budget=0)
        old_turn()
        self.assertEqual(self.model.count, 1)
        while pending:
            pending.pop('test.rows')()
        self.assertEqual(self.model.rows(), new)
        self.assertEqual(self.shown(), ['new'] * len(new))


class PlantWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.project = capannone()
        cls.results, cls.keys, _ = jobs.layout_of(cls.project)

    def test_annual_conditions_keep_the_source_of_the_plant_in_hand(self):
        from quick.grafici.fixtures import build_results

        session = ProjectSession(copy.deepcopy(self.project))
        session.results, session.layout_keys = self.results, self.keys
        backend = PlantBackend(session)
        self.addCleanup(backend.close)
        self.assertTrue(_setup.wait_until(self.app, lambda: backend.state is not None and not backend.busy, 60))
        self.assertNotIn("weather_source", backend.data)

        sim = build_results().sim
        self.assertTrue(session.energy_done(session.energy_asked(), {"sim": sim}))
        source = sim.weather_source.label
        self.assertTrue(_setup.wait_until(self.app, lambda: backend.data.get("weather_source") == source, 60))
        self.assertTrue(session.energy_done(session.energy_asked(), {}))
        self.assertEqual(backend.data["weather_source"], source)
        self.assertTrue(_setup.wait_until(self.app, lambda: "weather_source" not in backend.data, 60))

    def test_the_words_of_the_plant_come_without_its_lists_and_the_cards_have_their_strings(self):
        session = ProjectSession(copy.deepcopy(self.project))
        session.results, session.layout_keys = self.results, self.keys
        backend = PlantBackend(session)
        self.addCleanup(backend.close)
        self.assertTrue(_setup.wait_until(self.app, lambda: not backend.busy, 60))
        backend.addInverter(inverter_record())
        modules = [f's1/{m.key}' for m in self.results['s1'].modules][:20]
        self.assertTrue(_setup.wait_until(self.app, lambda: bool(backend.units) and not backend.busy, 60))
        backend.commitString(1, 1, modules, -1)
        self.assertTrue(_setup.wait_until(self.app, lambda: bool(backend.strings) and not backend.busy, 60))
        self.assertFalse(set(LISTS) & set(backend.data))
        self.assertIn('total', backend.data)
        self.assertEqual(backend.stringCount, len(backend.strings))
        self.assertTrue(_setup.wait_until(self.app, lambda: backend.cards.count == sum(1 for u in backend.units if u['card']), 5))
        cards = input_cards(backend._data, backend.working)
        self.assertEqual(backend.inputCards.rows(), cards)
        by = {s['index']: s for s in backend.strings}
        for card in cards:
            self.assertEqual([c['label'] for c in card['chips']], [by[k]['label'] for k in card['strings']])


if __name__ == '__main__':
    unittest.main()

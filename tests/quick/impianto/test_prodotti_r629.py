"""R629 (Daniel 15/11/2026, the mix «E+D»): the products of the project at the top of the Plant panel, three rows alike
that search (Module, Inverter, Battery), each the one field M.ProductField; the catalogue searched off the window's
thread; a click on a product of the catalogue puts it in place of the one with the check, one step of Undo."""
import os
import tempfile
import time
import unittest
from pathlib import Path

from PySide6.QtCore import Qt

import _setup
from meridiana import i18n
from meridiana.core.layout import manual
from meridiana.core.model import model
from meridiana.gui.application import QuickWindow, create_app
from quick.gestures import click, key, point, pump, wait_for

setUpModule = _setup.keep_global_state

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')


def project():
    p = model.Project(name='Prova prodotti')
    p.site = model.Site(lat=45.52, lon=9.04, address='Rho (MI)')
    p.buildings.append(model.Building(id='b1', name='Capannone', footprint=[[0, 0], [40, 0], [40, 20], [0, 20]],
                                      height=8.0, fire=model.Fire(subject=True)))
    for sid, name, ring in (('s1', 'Uno', [[2, 2], [30, 2], [30, 8], [2, 8]]),
                            ('s2', 'Due', [[2, 12], [20, 12], [20, 18], [2, 18]])):
        sf = p.new_subfield(sid, name, ring, 'b1', None)
        p.add_subfield(sf)
        manual.make_flush(p, sf)
    return p


def shown(root, name):
    """The visible items called `name` under `root`, in the order of the tree."""
    out, stack = [], [root]
    while stack:
        node = stack.pop(0)
        if node.objectName() == name and node.isVisible():
            out.append(node)
        stack[:0] = node.childItems()
    return out


def one(root, name):
    found = shown(root, name)
    return found[0] if found else None


class Gestures:
    """Clicks counted: what the person does with the mouse (the typing apart)."""

    def __init__(self, test):
        self.test, self.clicks = test, 0

    def click(self, target):
        click(self.test.app, self.test.win, point(target))
        self.clicks += 1
        pump(60)

    def type(self, text):
        for c in text:
            code = Qt.Key.Key_Space if c == ' ' else Qt.Key(ord(c.upper()))
            key(self.test.app, self.test.win, code, c)
        pump(60)


class Products(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project(), Path(cls.folder.name), real_views=True,
                               theme={'theme': 'light', 'accent': 'indigo', 'backgrounds': 'grey'})
        cls.win = cls.host.window
        cls.win.resize(1600, 960)
        cls.win.show()
        cls.session = cls.host.bridge.session
        cls.products = cls.host.parts.controllers['products']
        cls.actions = cls.host.parts.controllers['plantActions']
        cls.host.shell.trigger('phase_plant')
        pump(500)
        cls.side = cls.win.contentItem()
        wait_for(lambda: one(cls.side, 'productSearch:modules') is not None, 20)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        self.addCleanup(self.close_lists)

    def close_lists(self):
        key(self.app, self.win, Qt.Key.Key_Escape)
        key(self.app, self.win, Qt.Key.Key_Escape)
        key(self.app, self.win, Qt.Key.Key_Escape)
        pump(100)

    def field(self, kind):
        return one(self.side, 'productSearch:' + kind)

    def result(self, hand, kind, words):
        """Click the field, type the words, wait for the catalogue's answer: the first result's item."""
        hand.click(self.field(kind))
        hand.type(words)
        wait_for(lambda: one(self.side, 'productItem:result') is not None, 30)
        return one(self.side, 'productItem:result')

    def test_the_sun_map_and_catalogue_stay_reachable_in_the_small_toolbar(self):
        hand = Gestures(self)
        previous_size = self.win.size()
        previous_minimum = self.win.minimumWidth()
        self.host.shell.trigger("toolbar_small")
        self.addCleanup(self.host.shell.trigger, "toolbar_small")
        self.addCleanup(self.win.resize, previous_size)
        self.addCleanup(self.win.setMinimumWidth, previous_minimum)
        self.win.setMinimumWidth(300)
        self.win.resize(300, 780)
        wait_for(lambda: one(self.side, "phaseMoreButton") is not None, 10)
        self.actions.openSection("storage")
        toolbar = one(self.side, "phaseToolbar")
        sun = one(toolbar, "tool_sun_map")
        more = one(toolbar, "phaseMoreButton")
        self.assertIsNotNone(sun)
        self.assertLessEqual(sun.mapToItem(toolbar, sun.width(), 0).x(), more.mapToItem(toolbar, 0, 0).x())
        self.assertLessEqual(more.mapToItem(toolbar, more.width(), 0).x(), toolbar.width())

        hand.click(one(sun, "tool_sun_mapArrow"))
        self.assertTrue(sun.property("menuShown"))
        hand.click(one(sun, "tool_sun_mapArrow"))
        wait_for(lambda: not sun.property("menuShown"), 10)

        hand.click(more)
        wait_for(lambda: one(self.side, "phaseMore_inverter_catalog") is not None, 10)
        hand.click(one(self.side, "phaseMore_inverter_catalog"))
        wait_for(lambda: self.actions.dialog == "catalog", 10)
        self.assertEqual(self.actions.catalog.kind, "batteries")
        self.actions.dismiss()
        self.win.resize(1600, 960)
        wait_for(lambda: one(self.side, "tool_inverter_catalog") is not None, 10)
        self.assertIsNotNone(one(self.side, "tool_sun_map"))

    def test_a_new_product_opens_before_the_catalogue_has_ever_been_shown(self):
        from PySide6.QtQml import QQmlEngine, QQmlExpression
        hand = Gestures(self)
        hand.click(self.field('modules'))
        hand.click(one(self.side, 'productNew'))
        wait_for(lambda: one(self.side, 'catalogDropZone') is not None, 10)
        drop = one(self.side, 'catalogDropZone')
        modal = QQmlExpression(QQmlEngine.contextForObject(drop), drop, 'root.modal')
        self.assertEqual(modal.evaluate(), (False, False))
        self.assertFalse(modal.hasError())
        self.assertTrue(self.host.parts.controllers['catalog'].saveAndUse)
        hand.click(one(self.side, 'dialogReject'))
        self.assertFalse(self.host.parts.controllers['catalog'].editing)

    def test_new_battery_from_storage_returns_to_its_pending_configuration(self):
        self.actions.open('storage')
        self.actions.openCatalog('batteries')
        self.actions.newCatalogProduct()
        self.addCleanup(self.actions.dismiss)
        self.addCleanup(self.actions.catalog.cancelEdit)
        before = dict(self.session.project.economics)
        record = {'id': 'test-storage-return', 'model': 'Test battery'}
        self.actions.use_saved(record)
        self.assertEqual(self.actions.dialog, 'storage')
        self.assertEqual(self.actions.battery, record)
        self.assertEqual(self.session.project.economics, before)

    def test_explicit_same_module_survives_project_changes_save_and_undo(self):
        p = self.session.project
        panels = self.host.parts.controllers['plantPanels']
        old = p.default_module()
        panels.set_modules(['s2'], old, {})
        previous = p.to_json()
        index = self.session.undo.index
        self.products.useModule('generic-550', {})
        self.assertEqual(self.session.undo.index, index + 1)
        reopened = model.Project.from_json(self.session.project.to_json())
        first, second = reopened.subfields
        self.assertEqual((first.module, second.module), ('generic-550', old))
        self.assertTrue(first.follows_module(reopened))
        self.assertTrue(second.module_override)
        self.session.undo.undo()
        self.assertEqual(self.session.project.to_json(), previous)
        self.session.undo.undo()

    def test_an_old_override_stays_pinned_when_the_project_temporarily_matches_it(self):
        p = project()
        p.subfields[1].module = 'generic-550'
        p.add_variant('Second')
        saved = p.to_json()
        saved['version'] = 34
        restored = model.Project.from_json(saved)
        for mid in ('generic-550', 'generic-450'):
            manual.project_module(restored, mid, restored.modules[mid])
        for variant in restored.variants:
            restored.switch_variant(variant['id'])
            first, second = restored.subfields
            self.assertTrue(first.follows_module(restored))
            self.assertEqual(second.module, 'generic-550')
            self.assertTrue(second.module_override)

    def test_replacement_and_quantity_across_split_entries_preserve_strings(self):
        from meridiana.data import catalog
        from meridiana.gui.backend.products import model_key
        a, b, c = [dict(catalog.search('inverters', text, limit=1)[0])
                   for text in ('huawei sun2000 10ktl', 'sma stp', 'fronius symo')]
        def setup(p):
            p.energy.update(inverters=[dict(record=a, count=2), dict(record=b, count=1),
                                       dict(record=a, count=1, name='Roof')],
                            strings=dict(runs=[dict(inverter=n, mppt=1, modules=[]) for n in range(1, 5)]))
        self.session.edit('Inverters', setup)
        self.products.checkInverter(model_key(a))
        self.products.useInverter(c)
        p = self.session.project
        self.assertEqual([e['record']['model'] for e in p.energy['inverters']], [c['model'], b['model'], c['model']])
        self.assertEqual([r['inverter'] for r in p.energy['strings']['runs']], [1, 2, 3, 4])
        self.products.setInverterCount(model_key(c), 1)
        self.assertEqual([e['count'] for e in p.energy['inverters']], [1, 1])
        self.assertEqual([r['inverter'] for r in p.energy['strings']['runs']], [1, 0, 2, 0])
        self.session.undo.undo()
        self.session.undo.undo()
        self.session.undo.undo()

    def test_the_three_rows_are_alike(self):
        fields = [self.field(k) for k in ('modules', 'inverters', 'batteries')]
        self.assertTrue(all(f is not None for f in fields))
        lefts = {round(f.mapToScene(f.boundingRect().topLeft()).x(), 2) for f in fields}
        widths = {round(f.width(), 2) for f in fields}
        heights = {round(f.height(), 2) for f in fields}
        self.assertEqual((len(lefts), len(widths), len(heights)), (1, 1, 1), (lefts, widths, heights))

    def test_the_search_never_holds_the_window(self):
        started = time.perf_counter()
        self.products.search('modules', 'longi 495')
        self.assertLess(time.perf_counter() - started, 0.05)

    def test_the_module_of_the_project_in_two_clicks(self):
        hand = Gestures(self)
        before = self.session.undo.index
        first = self.result(hand, 'modules', 'longi 495')
        hand.click(first)
        wait_for(lambda: self.session.project.default_module() != 'generic-450', 10)
        self.assertEqual(hand.clicks, 2)
        mid = self.session.project.default_module()
        self.assertIn('LONGi', self.session.project.modules[mid]['manufacturer'])
        self.assertEqual(self.session.undo.index, before + 1)
        self.assertIsNone(one(self.side, 'productList:modules'))
        self.session.undo.undo()
        self.assertEqual(self.session.project.default_module(), 'generic-450')

    def test_the_first_inverter_in_two_clicks(self):
        hand = Gestures(self)
        self.assertEqual(self.products.rows['inverters'], '')
        first = self.result(hand, 'inverters', 'huawei sun2000 10ktl')
        hand.click(first)
        wait_for(lambda: self.products.rows['inverters'] != '', 10)
        self.assertEqual(hand.clicks, 2)
        self.assertIn('Huawei', self.products.rows['inverters'])
        self.assertEqual(len(self.session.project.energy['inverters']), 1)
        self.session.undo.undo()
        wait_for(lambda: self.products.rows['inverters'] == '', 10)

    def test_add_a_model_lists_the_models_of_the_maker_at_once(self):
        """Daniel 10/12/2026: «quando seleziono "aggiungi un modello" sparisce il tasto e non succede nulla. Inoltre
        vorrei che avesse un minimo di margini armonizzati»."""
        hand = Gestures(self)
        first = self.result(hand, 'inverters', 'huawei sun2000 10ktl')
        hand.click(first)
        wait_for(lambda: self.products.rows['inverters'] != '', 10)
        self.addCleanup(lambda: [self.session.undo.undo() for _ in range(2)])
        hand.click(self.field('inverters'))
        add = one(self.side, 'productAddModel')
        self.assertIsNotNone(add)
        row = add.parentItem()
        # the button half a space S off the row's top and bottom, the foot's line under it
        self.assertGreaterEqual(add.y(), 4)
        self.assertGreaterEqual(row.height() - add.y() - add.height(), 4)
        hand.click(add)
        wait_for(lambda: one(self.side, 'productItem:result') is not None, 30)
        maker = self.session.project.energy['inverters'][0]['record']['manufacturer']
        self.assertEqual(self.field('inverters').property('text').strip(), maker)
        hand.click(one(self.side, 'productItem:result'))
        wait_for(lambda: sum(e['count'] for e in self.session.project.energy['inverters']) == 2, 10)
        self.assertEqual(hand.clicks, 5)
        self.assertTrue(all(e['record']['manufacturer'] == maker for e in self.session.project.energy['inverters']))

    def test_the_battery_in_two_clicks(self):
        hand = Gestures(self)
        first = self.result(hand, 'batteries', 'luna2000 10')
        hand.click(first)
        wait_for(lambda: bool(self.session.project.economics.get('battery')), 10)
        self.assertEqual(hand.clicks, 2)
        self.assertEqual(self.session.project.economics['battery_units'], 1)
        self.products.setBatteryUnits(2)
        self.assertTrue(self.products.rows['batteries'].startswith('2 × '))
        self.session.undo.undo()
        self.session.undo.undo()
        self.assertFalse(self.session.project.economics.get('battery'))


if __name__ == '__main__':
    unittest.main()

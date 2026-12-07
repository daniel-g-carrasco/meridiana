"""What a zoom of the plan leaves alone (05/12/2026: zoom and pan sped up on large plants).

- The strings' pills: a pill that keeps its side at another zoom is the same row of the backend's model, and a name
  that gives way below the strings' scale keeps its row hidden: coming back tells no pill (each told pill made its
  whole delegate again, 0,3 s at 10 000 modules after every zoom).
- The inverters' pills, below the strings' scale, are rows of the same model: a zoom there makes none of them again
  (they were a Repeater on a JS array, made again whole at every settled zoom: 50-250 ms of the window).
- The dashed outlines of the groups and of the fire guides are a few joined paths (backend.outlineDashes), not a
  Shape each with the curve renderer (199 at 10 000 modules, half the time of every redraw of the plan's image).
- What is under the pointer: a zoom about the pointer and a pan with it keep the same point of the plan under it,
  and search nothing (every frame of theirs searched all the modules again)."""
import unittest
from pathlib import Path

import _setup
from _fixtures import generated, inverter_record
from PySide6.QtCore import QObject, QPoint, Qt, QUrl
from PySide6.QtQml import QQmlApplicationEngine, QQmlEngine, QQmlExpression
from PySide6.QtTest import QTest

from meridiana.app import jobs
from meridiana.gui.backend.plan import PlanController
from meridiana.gui.backend.plan_scene import JOINED_DASHES
from meridiana.gui.application import create_app

setUpModule = _setup.keep_global_state


class PlanZoomLeavesAlone(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        project = generated(4, 1, 0)
        for building in project.buildings:      # the fire rules: guides along the roofs' edges, groups of modules
            building.fire.subject = True
        project.energy['inverters'] = [{'record': inverter_record(), 'count': 4}]
        results, keys, _ = jobs.layout_of(project)
        runs = []
        for sfid, result in results.items():
            modules = [f'{sfid}/{module.key}' for module in result.modules]
            runs.extend({'inverter': 1, 'mppt': 1, 'modules': modules[i:i+18]} for i in range(0, len(modules), 18))
        project.energy['strings'] = {'runs': runs}
        self.controller = PlanController(project, manage_layout=False)
        self.controller.session.layout_done(self.controller.session.generation, results, keys)
        self.controller.setPhase('plant')
        self.engine = QQmlApplicationEngine()
        self.errors = []
        self.engine.warnings.connect(lambda rows: self.errors.extend(r.toString() for r in rows))
        self.controller.install(self.engine)
        self.engine.rootContext().setContextProperty('planBackend', self.controller)
        self.engine.load(QUrl.fromLocalFile(str(Path(_setup.ROOT) /
                                             'src/meridiana/gui/qml/Meridiana/Plan/PlanWindow.qml')))
        self.assertTrue(self.engine.rootObjects(), self.errors)
        self.window = self.engine.rootObjects()[0]
        self.window.resize(1000, 740)
        self.window.show()
        self.plan = self.window.findChild(QObject, 'plan')
        self.assertTrue(_setup.wait_until(self.app, lambda: not self.plan.property('startingUp'), 60))

    def tearDown(self):
        self.window.close()
        self.controller.close()
        self.engine.deleteLater()
        self.app.processEvents()

    def settle_at(self, pixels):
        """The plan at `pixels` a module, settled, and the pills' model done."""
        self.plan.setProperty('zoom', pixels/self.controller.moduleSize)
        pills = self.controller.stringPills
        self.assertTrue(_setup.wait_until(self.app, lambda: self.plan.property('zoom') == self.plan.property('settledZoom')
                                          and not pills.pending, 30))
        _setup.turn_events(self.app, 200)
        self.assertTrue(_setup.wait_until(self.app, lambda: not pills.pending, 30))
        return pills.rows()

    def told(self, act):
        """How many rows of the pills' model `act` tells as changed."""
        rows = []
        self.controller.stringPills.dataChanged.connect(lambda a, b, _roles: rows.extend(range(a.row(), b.row()+1)))
        act()
        return len(rows)

    def test_a_zoom_tells_only_the_pills_that_changed(self):
        near = self.controller.levels['string']*1.5
        first = self.settle_at(near)
        names = [row for row in first if row['item']['kind'] == 'name']
        self.assertGreaterEqual(len(names), 5, 'the names of the strings must show')
        told = self.told(lambda: self.settle_at(near*1.15))
        # until 05/12/2026 every pill's place was a point of the screen: a zoom told them all
        self.assertLess(told, len(first)/3, f'{told} pills of {len(first)} told by a zoom at the same level')

    def test_names_that_give_way_and_come_back_tell_nothing(self):
        near = self.controller.levels['string']*1.5
        first = self.settle_at(near)
        self.settle_at(self.controller.levels['string']*.6)        # the names give way to one pill an inverter
        told = self.told(lambda: self.settle_at(near))
        self.assertEqual(told, 0, 'the names came back as they were: their rows are the same')
        names = [row for row in first if row['item']['kind'] == 'name']       # the inverters' rows come after them
        self.assertEqual(self.controller.stringPills.rows()[:len(names)], names)
        shown = [o for o in _setup_items(self.plan) if o.objectName().startswith('stringLabel-name-') and o.isVisible()]
        self.assertGreaterEqual(len(shown), 5, 'the names show again')

    def inverter_pills(self):
        return [o for o in _setup_items(self.plan) if o.objectName().startswith('stringLabel-inverter-') and o.isVisible()]

    def test_the_inverters_pills_stay_through_a_zoom(self):
        mid = self.controller.levels['string']*.6
        rows = self.settle_at(mid)
        self.assertTrue([row for row in rows if row['item']['kind'] == 'inverter'],
                        "the inverters' pills are rows of the pills' model")
        pills = self.inverter_pills()
        self.assertTrue(pills, 'an inverter shows its pill below the scale of the strings')
        for pill in pills:
            pill.setProperty('keptThroughZoom', True)       # an item made again would not carry it
        told = self.told(lambda: self.settle_at(mid*1.15))
        self.assertEqual(told, 0, 'the same pills at another zoom of the same level: nothing to tell')
        again = self.inverter_pills()
        self.assertEqual(len(again), len(pills))
        self.assertTrue(all(pill.property('keptThroughZoom') for pill in again), "the inverters' pills were made again")
        # from far an inverter's pill says its name alone: another row, the text of a pill is never changed where
        # it stands (Qt then draws it with another antialiasing than a pill just made)
        texts = {row['index']: row['item']['text'] for row in rows if row['item']['kind'] == 'inverter'}
        far = self.settle_at(self.controller.levels['field']*.6)
        self.assertTrue(self.inverter_pills(), 'from far the inverters keep a pill')
        self.assertEqual({index: far[index]['item']['text'] for index in texts}, texts)
        self.settle_at(self.controller.levels['string']*1.5)
        self.assertFalse(self.inverter_pills(), 'no pill of an inverter beside the names of its strings')

    def test_inverter_pills_follow_physical_pixels(self):
        self.settle_at(self.controller.levels['string'] * .6)
        self.assertTrue(self.inverter_pills())
        ratio = self.window.devicePixelRatio()
        for offset in (.31, .49, .73):
            self.plan.setProperty('panX', self.plan.property('panX') + offset)
            self.plan.setProperty('panY', self.plan.property('panY') + offset)
            _setup.turn_events(self.app, 65)
            for pill in self.inverter_pills():
                point = pill.mapToScene(QPoint(0, 0))
                for coordinate in (point.x(), point.y()):
                    physical = coordinate * ratio
                    self.assertAlmostEqual(physical, round(physical), delta=.001)

    def evaluate(self, code):
        expression = QQmlExpression(QQmlEngine.contextForObject(self.plan), self.plan, code)
        value = expression.evaluate()
        self.assertFalse(expression.hasError(), expression.error().toString())
        value = value[0] if isinstance(value, tuple) else value
        return value.toVariant() if hasattr(value, 'toVariant') else value

    def over_a_module(self):
        """The pointer on the middle of a module near the view's centre: the overlay, what it has under the pointer
        and where the pointer is, in the window."""
        self.settle_at(self.controller.levels['string']*3)
        overlay = self.window.findChild(QObject, 'selectionOverlay')
        at = self.evaluate('(function(){ const modules=backend.modules; var best=null, d=1e18;'
                           ' for (var i=0;i<modules.length;++i) {'
                           ' var m=modules[i].points, p=screen((m[0].x+m[2].x)/2, -(m[0].y+m[2].y)/2),'
                           ' q=Math.hypot(p.x-width/2, p.y-height/2); if (q<d) { d=q; best=p } }'
                           ' return [best.x, best.y] })()')
        spot = self.plan.mapToScene(QPoint(round(at[0]), round(at[1]))).toPoint()
        QTest.mouseMove(self.window, spot+QPoint(2, 2))     # the pointer comes there: a move, wherever it was
        QTest.mouseMove(self.window, spot)
        self.assertTrue(_setup.wait_until(self.app, lambda: self.hovered(overlay) is not None, 10),
                        'the module under the pointer is found')
        _setup.turn_events(self.app, 100)
        return overlay, self.hovered(overlay), spot

    @staticmethod
    def hovered(overlay):
        """The key of the module the overlay has under the pointer, None when there is none."""
        found = overlay.property('hovered')
        found = found.toVariant() if hasattr(found, 'toVariant') else found
        return (found['record']['oid'], found['record']['key']) if found else None

    def test_a_zoom_about_the_pointer_searches_nothing(self):
        overlay, key, spot = self.over_a_module()
        searches = overlay.property('searchCount')
        local = self.plan.mapFromScene(spot)
        for factor in (1.2, 1.2, 1/1.2, 1/1.2, 1/1.2):
            self.evaluate(f'zoomAt({factor}, {local.x()}, {local.y()})')
            _setup.turn_events(self.app, 60)
        self.assertEqual(overlay.property('searchCount'), searches, 'the same point of the plan under the pointer')
        self.assertEqual(self.hovered(overlay), key)
        QTest.mouseMove(self.window, spot+QPoint(self.window.width()//3, 0))        # elsewhere: searched again
        self.assertTrue(_setup.wait_until(self.app, lambda: overlay.property('searchCount') > searches, 10))

    def test_a_pan_with_the_pointer_searches_nothing(self):
        overlay, key, spot = self.over_a_module()
        searches, pan = overlay.property('searchCount'), (self.plan.property('panX'), self.plan.property('panY'))
        QTest.mousePress(self.window, Qt.MouseButton.MiddleButton, Qt.KeyboardModifier.NoModifier, spot)
        for step in range(1, 9):
            QTest.mouseMove(self.window, spot+QPoint(12*step, 5*step))
            _setup.turn_events(self.app, 30)
        self.assertTrue(self.plan.property('panning'))
        self.assertNotEqual((self.plan.property('panX'), self.plan.property('panY')), pan, 'the plan moved')
        self.assertEqual(overlay.property('searchCount'), searches, 'what is under the pointer goes with it')
        QTest.mouseRelease(self.window, Qt.MouseButton.MiddleButton, Qt.KeyboardModifier.NoModifier, spot+QPoint(96, 40))
        _setup.turn_events(self.app, 100)
        self.assertFalse(self.plan.property('panning'))
        self.assertEqual(self.hovered(overlay), key, 'the same module under the pointer once let go')

    def test_the_groups_dashes_are_joined_paths(self):
        objects = self.controller._scene['objects']
        joined = [o for o in objects if o.get('dashed') and o['kind'] in JOINED_DASHES]
        own = [o for o in objects if o.get('dashed') and o['kind'] not in JOINED_DASHES]
        self.assertTrue(joined, 'the fixture must have groups of modules')
        paths = self.controller.outlineDashes
        self.assertTrue(paths and all(p['dashed'] for p in paths))
        self.assertLess(len(paths), len(joined))
        self.assertEqual(sum(p['path'].count('M') for p in paths), len(joined), 'each outline once')
        self.assertTrue(_setup.wait_until(self.app, lambda: len(_named(self.plan, 'dashedOutline')) == len(own), 10),
                        f"{len(_named(self.plan, 'dashedOutline'))} Shapes of dashes for {len(own)} outlines of their own")
        batch = self.window.findChild(QObject, 'outlineDashes')
        self.assertEqual(batch.property('strokeScale'), 0, 'the outlines keep their cosmetic pen')


def _setup_items(item):
    out = []
    for child in item.childItems():
        out.append(child)
        out.extend(_setup_items(child))
    return out


def _named(item, name):
    return [o for o in _setup_items(item) if o.objectName() == name]


if __name__ == '__main__':
    unittest.main()

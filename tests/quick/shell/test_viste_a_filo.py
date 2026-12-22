"""Daniel 14/12/2026 (study «vista-spazio», decisions of 14/12 in the register): the plan and the 3D from edge to edge of
the centre card, parted by a hair of the theme's line with a wider grip that alone shows the divider's pointer; the tools
over each view stay at the top left in a row, go to a column down the left side only when the column shows more of them,
and put the rest in «…»; North (and in the 3D the cube over it) keeps the top right corner.

Before (f3e86ea5): the views stood 6 px inside the card with their own rounded corners and a 6 px gap of the card's
ground between them; the tools of a narrow 3D went under the cube and scrolled sideways; the plan's North went down under
a long bar."""
import os
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QTest

import _setup
from _fixtures import capannone
from meridiana.app import jobs
from quick.gestures import click, drag, item, mouse, point, pump, wait_for

if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')

setUpModule = _setup.keep_global_state


def scene_rect(node):
    p = node.mapToScene(QPointF(0, 0))
    return p.x(), p.y(), node.width(), node.height()


def inside(inner, outer, slack=.5):
    return (inner[0] >= outer[0] - slack and inner[1] >= outer[1] - slack
            and inner[0] + inner[2] <= outer[0] + outer[2] + slack and inner[1] + inner[3] <= outer[1] + outer[3] + slack)


def apart(a, b):
    return a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1]


class FlushViews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()
        from meridiana.gui.application import QuickWindow, create_app
        create_app()
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        project = capannone()
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True,
                               theme={'theme': 'light', 'reducedMotion': True})
        session = cls.host.bridge.session
        results, keys, _ = jobs.layout_of(session.project)
        cls.host.bridge.accept_layout(session.generation, results, keys)
        cls.win = cls.host.window
        # 1440 x 840: whole on the second screen of Daniel's PC (the Dell, 1536 x 864) in a run on a real screen
        _setup.show_fixture(cls.win, (1440, 840))
        cls.win.setProperty('viewMode', 'both')
        wait_for(lambda: cls.win.property('viewsArrangement') == 'side' and item(cls.win, 'viewport3d').width() > 0)
        pump(400)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        # the names that were there before too (f3e86ea5): the checks of the geometry fail there for what they measure
        self.centre = item(self.win, 'centralPanel')
        self.plan = item(self.win, 'plan')
        self.scene = item(self.win, 'view3dHost')
        self.split = item(self.win, 'viewsSplit', required=False)
        if self.split is not None:
            self.split.setProperty('shares', [])
            pump(150)

    def tearDown(self):
        self.assertFalse(self.host.warnings, self.host.warnings)

    def share(self, plan_width):
        """The plan as wide as asked, the 3D the rest (the divider moved as a user leaves it)."""
        room = self.split.property('room')
        self.split.setProperty('shares', [plan_width, room - plan_width])
        wait_for(lambda: abs(self.plan.width() - plan_width) < 1 and abs(item(self.win, 'viewport3d').width()
                                                                          - (room - plan_width)) < 1)
        pump(200)

    def colour(self, name):
        from PySide6.QtCore import QUrl
        from PySide6.QtQml import QQmlComponent
        component = QQmlComponent(self.host.engine)
        component.setData(b'import QtQuick\nimport Meridiana.Theme\nQtObject { property color c: Theme.colors.'
                          + name.encode() + b' }', QUrl('file:///colour.qml'))
        return QColor(component.create().property('c'))

    def test_views_meet_the_card_edges_and_part_at_a_hair(self):
        hair = 1
        card = scene_rect(self.centre)
        plan, scene = scene_rect(self.plan), scene_rect(self.scene)
        self.assertEqual((plan[0], plan[1], plan[3]), (card[0], card[1], card[3]))
        self.assertEqual((scene[1], scene[3]), (card[1], card[3]))
        self.assertEqual(scene[0], plan[0] + plan[2] + hair, 'only the hair between the plan and the 3D')
        self.assertEqual(scene[0] + scene[2], card[0] + card[2])
        self.assertEqual(scene_rect(self.split), card, 'the views fill the centre card, no margin')
        line = item(self.win, 'splitDividerLine')
        self.assertEqual(line.width(), hair)
        self.assertEqual(scene_rect(line)[0], plan[0] + plan[2])
        self.win.setProperty('viewMode', 'plan')
        wait_for(lambda: abs(self.plan.width() - card[2]) < .5)
        self.assertEqual(scene_rect(self.plan), card, 'the plan alone fills the card too')
        self.win.setProperty('viewMode', 'both')
        wait_for(lambda: self.scene.isVisible() and self.scene.width() > 0)
        pump(200)

    def test_card_corners_show_the_window_ground_and_the_views_reach_the_edges(self):
        image = self.win.grabWindow()
        dpr = image.devicePixelRatio()
        x, y, w, h = scene_rect(self.centre)
        ground = self.colour('window')
        plan_ground = image.pixelColor(int((x + w * .25) * dpr), int((y + h * .5) * dpr))
        self.assertNotEqual(plan_ground.name(), self.colour('panel').name(), 'the plan, not the card, under the probe')

        def at(px, py):
            return image.pixelColor(int((px + .5) * dpr), int((py + .5) * dpr))

        def near(a, b, slack=6):
            return all(abs(p - q) <= slack for p, q in ((a.red(), b.red()), (a.green(), b.green()), (a.blue(), b.blue())))

        for cx, cy in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
            with self.subTest(corner=(cx, cy)):
                self.assertTrue(near(at(cx, cy), ground), f'{at(cx, cy).name()} at the corner, not {ground.name()}')
        # 2 px inside the left edge, half way down: the plan, not the card's ground (before: 6 px of margin)
        self.assertFalse(near(at(x + 2, y + h * .5), self.colour('panel'), 2), at(x + 2, y + h * .5).name())
        # in the middle of the top edge of the 3D, 2 px down: the sky, not the card
        sx, _sy, sw, _sh = scene_rect(self.scene)
        self.assertFalse(near(at(sx + sw * .5, y + 2), self.colour('panel'), 2))

    def test_the_grip_alone_moves_the_divider_and_shows_its_pointer(self):
        self.share(600)
        line = item(self.win, 'splitDividerLine')
        lx = scene_rect(line)[0] + .5
        cy = scene_rect(self.centre)[1] + scene_rect(self.centre)[3] * .55
        grip = item(self.win, 'splitDivider0')
        self.assertEqual(grip.width(), 9)

        def hover(px):
            mouse(self.app, self.win, QEvent.Type.MouseMove, QPointF(px, cy), Qt.MouseButton.NoButton, Qt.MouseButton.NoButton)
            pump(40)
            return self.win.cursor().shape()

        self.assertEqual(hover(lx + 3.5), Qt.CursorShape.SplitHCursor)
        self.assertEqual(hover(lx - 3.5), Qt.CursorShape.SplitHCursor)
        self.assertNotEqual(hover(lx + 7), Qt.CursorShape.SplitHCursor, 'the 3D keeps its own pointer past the grip')
        self.assertNotEqual(hover(lx - 7), Qt.CursorShape.SplitHCursor, 'the plan keeps its own pointer past the grip')
        before = self.plan.width()
        drag(self.app, self.win, QPointF(lx + 2, cy), QPointF(lx - 98, cy), steps=10)
        wait_for(lambda: abs(self.plan.width() - (before - 100)) < 1.5)
        self.assertAlmostEqual(self.plan.width(), before - 100, delta=1.5)
        # a double click on the grip comes back to the first shares (the 3D 45 %)
        lx = scene_rect(item(self.win, 'splitDividerLine'))[0] + .5
        hover(lx)
        QTest.mouseDClick(self.win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPointF(lx, cy).toPoint())
        room = self.split.property('room')
        wait_for(lambda: abs(self.plan.width() - round(room * .55)) < 1.5)
        self.assertAlmostEqual(self.plan.width(), round(room * .55), delta=1.5)

    def tools(self, bar):
        pending, holder = [bar], None
        while pending and holder is None:
            node = pending.pop()
            holder = node if node.objectName() == 'viewToolsHolder' else None
            pending.extend(node.childItems())
        return [t for t in holder.childItems() if t.property('toolRank') is not None and t.isVisible()]

    def check_bar(self, bar, corner, label):
        """The bar starts at 8, 8; it stays clear of the corner's signs and inside its view; the tools it shows are in
        its frame, the others outside it (cut: nothing reaches them)."""
        view = bar.parentItem()
        self.assertEqual((bar.x(), bar.y()), (8, 8), label)
        box = scene_rect(bar)
        for sign in corner:
            if sign.isVisible():
                self.assertTrue(apart(box, scene_rect(sign)), f'{label}: bar over {sign.objectName()}')
        if bar.property('vertical'):
            self.assertLessEqual(bar.height(), bar.property('roomHeight') + .5, label)
        else:
            self.assertLessEqual(bar.width(), bar.property('roomWidth') + .5, label)
        self.assertLessEqual(box[0] + box[2], scene_rect(view)[0] + view.width(), label)
        shown = hidden = 0
        for tool in self.tools(bar):
            if inside(scene_rect(tool), box):
                shown += 1
            else:
                hidden += not tool.property('toolMenuOnly')
                self.assertTrue(apart(scene_rect(tool), box), f'{label}: {tool.objectName()} half in the bar')
        self.assertEqual(item(self.win, bar.property('moreName')).isVisible(),
                         hidden > 0 or any(t.property('toolMenuOnly') for t in self.tools(bar)), label)
        return shown, hidden

    def test_plan_tools_row_column_and_more(self):
        bar, compass = item(self.win, 'planViewBar'), item(self.win, 'compass')
        seen = {}
        wide = int(self.split.property('room')) - 130       # the other view at its least and a little more
        for width in (wide, 420, 300, 200, 140):
            self.share(width)
            label = f'plan {width}'
            self.assertEqual((compass.x(), compass.y()), (self.plan.width() - compass.width() - 8, 8), label)
            seen[width] = (bar.property('vertical'),) + self.check_bar(bar, [compass], label)
        self.assertEqual(seen[wide], (False, 10, 0), 'a wide plan: the whole row')
        self.assertFalse(seen[420][0], 'a row that holds them all stays a row')
        self.assertTrue(seen[200][0], 'a tall narrow plan: the column holds more than the row')
        self.assertEqual(seen[200][1:], (10, 0))

    def test_column_keeps_row_thickness_and_the_background_menu(self):
        bar = item(self.win, 'planViewBar')
        self.share(420)
        self.assertFalse(bar.property('vertical'))
        thickness = bar.height()
        self.share(200)
        self.assertTrue(bar.property('vertical'))
        self.assertEqual(bar.width(), thickness)
        button = item(self.win, 'planView-background')
        side = button.width()
        self.assertEqual(side, button.height())
        at = button.mapToScene(button.boundingRect().center())
        click(self.app, self.win, at)
        menu = item(self.win, 'backgroundMenu')
        wait_for(lambda: menu.property('visible'), 3)
        click(self.app, self.win, at)
        wait_for(lambda: not menu.property('visible'), 3)
        self.share(420)
        self.assertFalse(bar.property('vertical'))
        self.assertGreater(item(self.win, 'planView-background').width(), side)

    def test_scene_tools_cube_and_north(self):
        bar, cube, north = item(self.win, 'sceneToolbar'), item(self.win, 'viewCube'), item(self.win, 'sceneNorth')
        room = self.split.property('room')
        seen = {}
        wide = int(room) - 130
        for width in (wide, 400, 300, 250, 150):
            self.share(room - width)
            label = f'3D {width}'
            view = item(self.win, 'viewport3d')
            self.assertEqual(cube.isVisible(), view.width() >= 280 and view.height() >= 260, label)
            right = view.width() - 6
            if cube.isVisible():
                self.assertEqual((cube.x() + cube.width(), cube.y()), (right, 6), label)
                self.assertEqual(north.y(), cube.y() + cube.height() + 6, label)
            else:
                self.assertEqual(north.y(), 6 + 0, label)
            self.assertLessEqual(north.x() + north.width(), right + .5, label)
            seen[width] = (bar.property('vertical'),) + self.check_bar(bar, [cube, north], label)
        self.assertEqual(seen[wide][:3], (False, 8, 0), 'a wide 3D: the whole row')
        self.assertTrue(seen[250][0], 'a tall narrow 3D: the column holds more')
        self.assertEqual(seen[250][2], 0)
        # «…» offers the cube of a small 3D, and shows it
        more = item(self.win, 'sceneViewMore')
        self.assertTrue(more.isVisible())
        click(self.app, self.win, point(more))
        entry = None
        wait_for(lambda: item(self.win, 'sceneViewMore-sceneCube', required=False) is not None)
        entry = item(self.win, 'sceneViewMore-sceneCube')
        self.assertFalse(entry.property('checked'))
        click(self.app, self.win, point(entry))
        wait_for(lambda: cube.isVisible())
        self.assertTrue(cube.isVisible())
        self.share(room - wide)
        self.assertTrue(cube.isVisible())



class ToolsAlone(unittest.TestCase):
    """M.ViewTools on its own: six tools, a pair among them, in a room that holds two of them in a row and one in a
    column: the row wins, the pair stays whole, «…» lists the rest in order with a rule between groups, and runs them."""

    @classmethod
    def setUpClass(cls):
        cls.app = _setup.qt_or_skip()

    def test_row_pair_more_and_menu(self):
        from PySide6.QtCore import QUrl
        from PySide6.QtQml import QQmlComponent, QQmlEngine
        from PySide6.QtQuick import QQuickWindow
        from shiboken6 import delete

        from meridiana.gui.backend.controls import install_controls
        engine = QQmlEngine()
        install_controls(engine, dict(theme='light', reducedMotion=True))
        component = QQmlComponent(engine)
        component.setData(b"""import QtQuick
import Meridiana.Controls as M
Item { id: page; width: 400; height: 300
  property int clicks: 0
  property string last: ""
  M.ViewTools { objectName: "bar"; x: 8; y: 8; roomWidth: 110; roomHeight: 70; moreName: "more"
    M.ToolButton { objectName: "a"; compact: true; iconName: "fit"; tip: "Fit (F)"; property int toolRank: 0; property string toolGroup: "g1"; onClicked: { page.clicks++; page.last = objectName } }
    M.ToolButton { objectName: "b"; compact: true; iconName: "zoom_in"; tip: "In"; property int toolRank: 1; property string toolGroup: "g1"; property string toolPair: "zoom"; onClicked: { page.clicks++; page.last = objectName } }
    M.ToolButton { objectName: "c"; compact: true; iconName: "zoom_out"; tip: "Out"; property int toolRank: 1; property string toolGroup: "g1"; property string toolPair: "zoom"; onClicked: { page.clicks++; page.last = objectName } }
    M.ToolButton { objectName: "d"; compact: true; iconName: "snaps"; tip: "Snaps"; property int toolRank: 3; property string toolGroup: "g2"; onClicked: { page.clicks++; page.last = objectName } }
    M.ToolButton { objectName: "e"; compact: true; iconName: "ortho"; tip: "Ortho"; property int toolRank: 4; property string toolGroup: "g2"; onClicked: { page.clicks++; page.last = objectName } }
    M.ToolButton { objectName: "f"; compact: true; iconName: "house"; tip: "Hidden"; visible: false; property int toolRank: 0; property string toolGroup: "g2" }
  }
}""", QUrl())
        self.assertFalse(component.isError(), "\n".join(e.toString() for e in component.errors()))
        root = component.create()
        root.setParent(engine)
        window = QQuickWindow()
        window.resize(400, 300)
        root.setParentItem(window.contentItem())
        window.show()
        self.addCleanup(lambda: (window.close(), delete(root), delete(window), delete(engine)))
        pump(150)
        bar = item(window, 'bar')
        box = scene_rect(bar)
        shown = {n for n in 'abcdef' if inside(scene_rect(item(window, n)), box) and item(window, n).isVisible()}
        self.assertFalse(bar.property('vertical'))
        self.assertLessEqual(bar.width(), 110)
        self.assertIn('a', shown)
        self.assertEqual({'b', 'c'} & shown in (set(), {'b', 'c'}), True, 'the pair stays whole')
        self.assertNotIn('f', shown)
        more = item(window, 'more')
        self.assertTrue(more.isVisible())
        click(self.app, window, point(more))
        wait_for(lambda: item(window, 'more-e', required=False) is not None)
        names = [n for n in 'abcdef' if item(window, 'more-' + n, required=False) is not None]
        self.assertEqual(names, [n for n in 'abcde' if n not in shown], 'the tools put away, in their order')
        self.assertTrue(item(window, 'more-e').property('text').startswith('Ortho'))
        click(self.app, window, point(item(window, 'more-e')))
        pump(100)
        self.assertEqual((root.property('clicks'), root.property('last')), (1, 'e'))
        # a taller room: the column holds more than the row, so the bar turns
        bar.setProperty('roomHeight', 400)
        pump(100)
        self.assertTrue(bar.property('vertical'))
        self.assertFalse(more.isVisible())

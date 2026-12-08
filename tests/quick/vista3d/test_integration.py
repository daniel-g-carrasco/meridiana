"""The actual workbench mounts one scene and routes its tools/preferences."""
from pathlib import Path
import tempfile
import unittest

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPointF, QRectF, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication

from _setup import fixed_viewport, show_fixture, wait_until

from meridiana.core.model import model
from meridiana.gui.application import QuickWindow, create_app
from ._fidelity_support import data, settle


class IntegratedSceneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        create_app()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        p = model.Project()
        p.buildings = [model.Building('b1','Shed',[[0,0],[40,0],[40,20],[0,20]],height=9.5)]
        self.host = QuickWindow(p, Path(self.tmp.name), real_views=True)
        show_fixture(self.host.window)
        settle(self.app,.1)
        self.view = self.host.window.findChild(QObject,'viewport3d')
        self.view.setProperty('reducedMotion',True)

    def tearDown(self):
        warnings=self.host.warnings[:]
        self.host.close()
        QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
        self.app.processEvents()
        self.tmp.cleanup()
        self.assertFalse(warnings)

    def test_toolbar_commands_reach_scene_and_selector_has_one_owner(self):
        self.assertEqual(len(self.host.window.findChildren(QObject,'viewport3d')),1)
        controls=self.host.parts.controllers['sceneControls']
        before=data(self.view,'cameraState')
        controls.zoom(1)
        self.assertNotEqual(data(self.view,'cameraState'),before)
        self.host.window.setProperty('viewMode','3d')
        self.assertTrue(self.view.property('showViewSelector'))
        self.view.viewRequested.emit('both')
        self.assertEqual(self.host.window.property('viewMode'),'both')
        self.assertFalse(self.view.property('showViewSelector'))

    def test_cube_toolbar_routes_commands_and_tracks_camera_projection(self):
        from PySide6.QtTest import QSignalSpy
        from quick.gestures import click, item, point, pump
        from ._fidelity_support import js
        win = self.host.window
        fixed_viewport(win, 1400, 900)
        win.setProperty('viewMode', '3d')
        pump(500)
        cube = item(win, 'viewCube')
        home = QSignalSpy(cube.homeRequested)
        projection = QSignalSpy(cube.orthographicRequested)
        fit = QSignalSpy(cube.fitRequested)
        set_home = QSignalSpy(cube.setHomeRequested)
        buttons = [item(win, name) for name in ('sceneHome', 'sceneParallel', 'sceneFit', 'sceneSetHome')]
        self.assertEqual([b.property('iconName') for b in buttons], ['house', 'parallel', 'fit', 'pin'])
        self.assertEqual([b.x() for b in buttons], sorted(b.x() for b in buttons))
        self.assertIn('(Home)', buttons[0].property('tip'))
        self.assertIn('(F)', buttons[2].property('tip'))
        scroll = item(win, 'sceneToolbarScroll')
        self.assertLessEqual(scroll.property('contentWidth'), scroll.width())
        for index in (3, 0, 2):
            click(self.app, win, point(buttons[index]))
            pump(30)
        self.assertEqual(home.count(), 1)
        self.assertEqual(fit.count(), 1)
        self.assertEqual(set_home.count(), 1)
        self.assertIsNotNone(data(self.view, 'homeState'))
        for wanted in (True, False, True):
            click(self.app, win, point(buttons[1]))
            pump(30)
            self.assertEqual(data(self.view, 'cameraState.ortho'), wanted)
            self.assertEqual(buttons[1].property('checked'), wanted)
            self.assertEqual(projection.at(projection.count()-1), [wanted])
        # A camera change outside the button must keep the indicator in sync.
        js(self.view, 'cameraState = Object.assign({}, cameraState, {ortho: false})')
        pump(30)
        self.assertFalse(buttons[1].property('checked'))

    def test_cube_toolbar_moves_below_cube_in_a_narrow_view(self):
        from PySide6.QtCore import QPoint
        from PySide6.QtGui import QWheelEvent
        from PySide6.QtTest import QSignalSpy
        from quick.gestures import click, drag, item, point, pump, wait_for

        win = self.host.window
        fixed_viewport(win, 1440, 730)
        win.setProperty('viewMode', 'both')
        wait_for(lambda: win.property('viewsArrangement') == 'side' and self.view.isVisible())
        pump(500)
        pane = item(win, 'view3dHost')
        plan = item(win, 'plan')
        toolbar = item(win, 'sceneToolbar')
        cube = item(win, 'viewCube')
        north = item(win, 'sceneNorth')
        scroll = item(win, 'sceneToolbarScroll')
        threshold = round(toolbar.x() + toolbar.implicitWidth() + self.view.width() - cube.x())

        def resize_pane(width):
            # Move the real SplitView handle. The host owns the viewport's width.
            pane_left = pane.mapToScene(QPointF(0, pane.height() / 2))
            plan_right = plan.mapToScene(QPointF(plan.width(), 0)).x()
            start = QPointF((pane_left.x() + plan_right) / 2, pane_left.y())
            drag(self.app, win, start, start + QPointF(pane.width() - width, 0), steps=8)
            wait_for(lambda: abs(self.view.width() - width) <= 1 and self.view.width() == pane.width())

        for width in (530, threshold + 2, threshold - 2, 250, 140, 250, threshold + 2, 530):
            resize_pane(width)
            self.assertLessEqual(toolbar.x() + toolbar.width(), self.view.width())
            if width >= threshold:
                self.assertLess(toolbar.y(), cube.y() + cube.height())
                self.assertLessEqual(toolbar.x() + toolbar.width(), cube.x())
                self.assertEqual(scroll.property('contentX'), 0)
            else:
                self.assertGreaterEqual(toolbar.y(), cube.y() + cube.height())
                self.assertFalse(toolbar.boundingRect().intersects(north.mapRectToItem(toolbar, north.boundingRect())))
            if width in (250, 140):
                bar = item(win, 'sceneToolbarHorizontalBar')
                end = scroll.property('contentWidth') - scroll.width()
                self.assertGreater(end, 0)
                self.assertTrue(bar.isVisible())
                self.assertLess(bar.property('size'), 1)
                self.assertGreaterEqual(bar.y(), item(win, 'sceneHome').height())
                pos = point(scroll)
                for _ in range(5):
                    QCoreApplication.sendEvent(win, QWheelEvent(pos, pos, QPoint(), QPoint(-120, 0),
                        Qt.NoButton, Qt.NoModifier, Qt.ScrollPhase.NoScrollPhase, False))
                    pump(100)
                wait_for(lambda: not scroll.property('moving'), seconds=2)
                self.assertAlmostEqual(scroll.property('contentX'), end, delta=1)
                before = data(self.view, 'cameraState')
                button = item(win, 'sceneZoomOut')
                clicked = QSignalSpy(button.clicked)
                zoom_out = point(button)
                self.assertTrue(scroll.contains(scroll.mapFromScene(zoom_out)))
                click(self.app, win, zoom_out)
                pump(80)
                self.assertEqual(clicked.count(), 1)
                self.assertNotEqual(data(self.view, 'cameraState'), before)

    def test_move_and_select_stay_synchronised_with_plan(self):
        self.host.plan.setTool('move')
        self.assertTrue(self.view.property('moveMode'))
        self.assertTrue(self.view.property('editVertices'))
        self.host.plan.setTool('select')
        self.assertFalse(self.view.property('moveMode'))
        self.assertFalse(self.view.property('editVertices'))
        self.host.shell.trigger('snaps')
        self.assertFalse(self.view.property('snaps'))
        self.view.setProperty('snaps',True)
        self.assertTrue(self.host.plan.snapsEnabled)

    def test_real_orbit_and_pan_in_the_workbench(self):
        from .pilot_scene import perform
        self.host.window.setProperty('viewMode','3d')
        settle(self.app,.2)
        before=data(self.view,'cameraState')
        perform(self.app,self.host.window,'quick',{'action':'drag3d','orbit':True,'delta':[65,-20]},QPointF())
        settle(self.app,.2)
        orbited=data(self.view,'cameraState')
        self.assertNotEqual(orbited['rotation'],before['rotation'])
        perform(self.app,self.host.window,'quick',{'action':'drag3d','delta':[40,20]},QPointF())
        settle(self.app,.2)
        panned=data(self.view,'cameraState')
        self.assertNotEqual(panned['position'],orbited['position'])
        self.assertEqual(panned['rotation'],orbited['rotation'])

    def test_preferences_apply_without_resetting_camera(self):
        controls=self.host.parts.controllers['sceneControls']
        self.assertIs(controls.settings,self.host.parts.controllers['settings'])
        before=data(self.view,'cameraState')
        for key,value,qml in [('navigation','blender','navigationStyle'),('orbit','arcball','orbitMode'),
                              ('pivot','selection','pivotMode'),('pivot_hint',False,'pivotHint')]:
            controls.settings.setValue(key,value)
            self.assertEqual(self.view.property(qml),value)
        self.assertEqual(data(self.view,'cameraState'),before)

    def test_the_edges_are_reduced_while_the_camera_moves_and_full_at_rest(self):
        # study 41, slice E: the setting reaches the view; "moving" drops the multisampling until the camera rests
        from .pilot_scene import perform
        controls=self.host.parts.controllers['sceneControls']
        from PySide6.QtQml import QQmlEngine, QQmlExpression
        scene_env=self.host.window.findChild(QObject,'sceneEnvironment')
        self.assertIsNotNone(scene_env)

        view=self.view

        class Env:          # the enums of SceneEnvironment have no converter in PySide: read in QML
            @staticmethod
            def property(name):
                value=QQmlExpression(QQmlEngine.contextForObject(view),scene_env,name).evaluate()
                return value[0] if isinstance(value,tuple) else value
        env=Env()
        msaa,none=2,0                                   # SceneEnvironment.MSAA, NoAA
        self.host.window.setProperty('viewMode','3d')
        settle(self.app,.2)
        self.assertEqual((self.view.property('edgeQuality'),env.property('antialiasingMode')),('full',msaa))
        perform(self.app,self.host.window,'quick',{'action':'drag3d','orbit':True,'delta':[65,-20]},QPointF())
        self.assertEqual(env.property('antialiasingMode'),msaa)        # "full": never reduced
        controls.settings.setValue('edges_3d','moving')
        self.assertEqual((self.view.property('edgeQuality'),self.view.property('moving')),('moving',False))
        self.assertEqual(env.property('antialiasingMode'),msaa)
        cam=data(self.view,'cameraState'); cam['fov']=cam['fov']+1      # a camera that moved
        self.view.setProperty('cameraState',cam)
        self.assertEqual((self.view.property('moving'),env.property('antialiasingMode')),(True,none))
        settle(self.app,.5)
        self.assertEqual((self.view.property('moving'),env.property('antialiasingMode')),(False,msaa))
        controls.settings.setValue('edges_3d','low')
        self.assertEqual(env.property('antialiasingMode'),none)
        controls.settings.setValue('edges_3d','full')
        self.assertEqual(env.property('antialiasingMode'),msaa)

    def test_meridio_stays_in_the_workbench_and_clear_of_the_sun_bar_after_resize(self):
        self.host.window.setProperty('viewMode','3d')
        layer=self.host.window.findChild(QObject,'assistantLayer')
        # Meridio can stand over the side panels. After his first placement only the
        # workbench edges and the sun bar displace him when the layout changes.
        where=lambda:(layer.property('avatarX'),layer.property('avatarY'))
        for width,height in ((1366,900),(1920,1080)):
            fixed_viewport(self.host.window, width, height)
            settle(self.app,.1)
            self.assertTrue(wait_until(self.app,lambda:not layer.property('relocating'),4))
            x,y=where()
            size = layer.property('figureSize')
            self.assertGreaterEqual(x, 0)
            self.assertGreaterEqual(y, layer.property('topInset'))
            self.assertLessEqual(x + size, layer.width())
            self.assertLessEqual(y + size, layer.property('bottomEdge'))
            bar = self.host.window.findChild(QObject, 'sunBar')
            self.assertTrue(bar.isVisible())
            self.assertFalse(QRectF(x, y, size, size).intersects(bar.mapRectToItem(layer, bar.boundingRect())))
            before=where()
            for phase in ('plant','model'):
                self.host.window.setProperty('phase',phase)
                settle(self.app,.1)
                self.assertTrue(wait_until(self.app,lambda:not layer.property('relocating'),4))
                self.assertEqual(where(),before,phase)

    def test_escape_cancels_preview_then_tool_then_selection_in_workbench(self):
        session = self.host.bridge.session
        session.select('building','b1')
        self.host.plan.setTool('move')
        self.view.forceActiveFocus()
        self.host.scene.beginTransform()
        self.host.scene.previewTransform(2,0,0)
        for key in range(3):
            for event in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
                QCoreApplication.sendEvent(self.host.window,QKeyEvent(event,Qt.Key.Key_Escape,Qt.KeyboardModifier.NoModifier))
            self.app.processEvents()
            if key == 0:
                self.assertIsNone(self.host.scene._trial)
                self.assertTrue(self.view.property('moveMode'))
            elif key == 1:
                self.assertFalse(self.view.property('moveMode'))
                self.assertEqual(session.selection,('building','b1'))
            else:
                self.assertEqual(session.selection,('site',''))

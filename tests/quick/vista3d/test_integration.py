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
        self.assertFalse(item(win, 'sceneViewMore').isVisible(), 'a wide 3D: every tool in the row, no «…»')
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

    def test_cube_and_north_keep_their_corner_and_tools_give_way_in_a_narrow_view(self):
        # Daniel 14/12/2026 (study «vista-spazio», A with B's column): the tools start at 8, 8 and never pass over the
        # cube or North; a tall narrow view takes them in a column, a small one puts the rest in «…», from where they
        # still work (tests/quick/shell/test_viste_a_filo.py has the rule size by size)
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

        def resize_pane(width):
            # Move the real divider: its grip lies over the hair between the plan and the 3D.
            pane_left = pane.mapToScene(QPointF(0, pane.height() / 2))
            plan_right = plan.mapToScene(QPointF(plan.width(), 0)).x()
            start = QPointF((pane_left.x() + plan_right) / 2, pane_left.y())
            drag(self.app, win, start, start + QPointF(pane.width() - width, 0), steps=8)
            wait_for(lambda: abs(self.view.width() - width) <= 1 and self.view.width() == pane.width())

        def box(node):
            return node.mapRectToItem(self.view, node.boundingRect())

        for width in (530, 330, 250, 140, 250, 530):
            resize_pane(width)
            self.assertEqual((toolbar.x(), toolbar.y()), (8, 8))
            self.assertLessEqual(toolbar.x() + toolbar.width(), self.view.width())
            self.assertEqual(cube.isVisible(), self.view.width() >= 280 and self.view.height() >= 260)
            for sign in (cube, north):
                if sign.isVisible():
                    self.assertFalse(box(toolbar).intersects(box(sign)), (width, sign.objectName()))
            if width == 140:
                before = data(self.view, 'cameraState')
                zoom_out = item(win, 'sceneZoomOut')
                if box(toolbar).contains(box(zoom_out)):
                    click(self.app, win, point(zoom_out))
                else:
                    click(self.app, win, point(item(win, 'sceneViewMore')))
                    wait_for(lambda: item(win, 'sceneViewMore-sceneZoomOut', required=False) is not None)
                    click(self.app, win, point(item(win, 'sceneViewMore-sceneZoomOut')))
                pump(80)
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

    def test_select_edits_roof_corners_without_taking_other_clicks(self):
        from quick.gestures import click, drag, item, key, point
        from ._fidelity_support import pixels

        win, view, session = self.host.window, self.view, self.host.bridge.session
        self.host.shell.trigger('phase_model')
        win.setProperty('viewMode', '3d')
        self.assertTrue(wait_until(self.app, lambda: len(self.host.scene.triangles[0]) and not self.host.scene.drawing))
        settle(self.app, .4)
        dots = item(win, 'vertexDots')
        self.assertFalse(dots.property('visible'))
        from PySide6.QtQuick import QSGRendererInterface
        # The software scene graph has no Qt Quick 3D meshes to pick or photograph.
        rendered = win.rendererInterface().graphicsApi() != QSGRendererInterface.GraphicsApi.Software
        if rendered:
            click(self.app, win, point(view, *data(view, 'projectPoint([20,9.5,-10])')))
        else:
            session.select("building", "b1")
        self.assertEqual(session.selection, ('building', 'b1'))
        self.assertEqual(self.host.plan.tool, 'select')
        self.assertTrue(wait_until(self.app, lambda: dots.property('visible'), 2))
        self.assertFalse(view.property('moveMode'))
        corners = data(view, 'verticesData.map(c => projectPoint(c.point))')
        self.assertEqual(len(corners), 4)
        if rendered:
            grab = view.grabToImage()
            ready = []
            grab.ready.connect(lambda: ready.append(True))
            self.assertTrue(wait_until(self.app, lambda: ready))
            image = pixels(grab.image())
            scale = image.shape[1] / view.width()
            for x, y in corners:
                # The white centre and dark rim must both reach the rendered roof.
                i, j, r = round(x*scale), round(y*scale), round(7*scale)
                patch = image[j-r:j+r, i-r:i+r, :3]
                self.assertTrue((patch.max(axis=2) < 100).any())
                self.assertTrue((patch.min(axis=2) > 225).any())

        click(self.app, win, point(view, *corners[0]))
        field = item(win, 'vertexHeight')
        self.assertTrue(field.isVisible())
        field.findChild(QObject, 'overlayFieldInput').setProperty('text', '12')
        key(self.app, win, Qt.Key_Return)
        self.assertFalse(field.isVisible())

        def height():
            return data(view, 'verticesData[0].point[1]')

        self.assertTrue(wait_until(self.app, lambda: abs(height() - 12) < .001))
        start = point(view, *data(view, 'projectPoint(verticesData[0].point)'))
        drag(self.app, win, start, start + QPointF(0, -30), steps=6)
        self.assertTrue(wait_until(self.app, lambda: height() > 12))
        self.assertTrue(wait_until(self.app, lambda: not self.host.scene.drawing))
        session.select('pitch', 'b1:0')
        self.assertTrue(dots.property('visible'))
        click(self.app, win, point(view, 60, view.height()*.6))
        self.assertTrue(wait_until(self.app, lambda: session.selection == ('site', '')))
        self.assertFalse(dots.property('visible'))
        self.assertEqual(self.host.plan.tool, 'select')

    def test_ring_drag_is_in_the_roof_plane(self):
        import math
        from quick.gestures import item, mouse, point, pump
        win, view = self.host.window, self.view
        self.host.shell.trigger('phase_model')
        win.setProperty('viewMode', 'both')
        session = self.host.bridge.session

        def roof(p):
            p.buildings[0].roof = model.Roof(type="mono", tilt=35, eave_side=0)
            p.subfields.append(model.SubField(id="s1", name="South", building="b1", pitch=0,
                params={"mounting":"coplanar"}, ring=[[15,7],[25,7],[25,13],[15,13]]))

        session.edit("Field", roof)
        session.select("subfield", "s1")
        self.host.plan.setTool("move")
        scene = self.host.scene
        self.assertTrue(wait_until(self.app, lambda: len(scene.triangles[0]) and not scene.drawing))
        pump(400)
        self.assertAlmostEqual(scene.gizmo["normal"][1], math.cos(math.radians(35)))
        x, y, z = scene.gizmo["centre"]
        radius = data(view, "metresAt(gizmoData.centre)") * 90 * .8

        def ring(degrees):
            a, tilt = math.radians(degrees), math.radians(35)
            d = radius * math.sin(a)
            xyz = [x + radius*math.cos(a), y + d*math.sin(tilt), z - d*math.cos(tilt)]
            return point(view, *data(view, f"projectPoint({xyz})"))

        start, end = ring(157.5), ring(210)
        left, none = Qt.LeftButton, Qt.NoButton
        mouse(self.app, win, QEvent.MouseMove, start, none, none)
        self.assertEqual(view.property("gizmoHot"), "rz",
                         (start, data(view, "[gizmoData, moveMode, sceneHeight]"), view.width(), view.height()))
        mouse(self.app, win, QEvent.MouseButtonPress, start, left, left)
        self.assertEqual(view.property("lastHandle"), "rz")
        mouse(self.app, win, QEvent.MouseMove, end, none, left)
        self.assertIn("°", item(win, "moveDelta").property("value"))
        self.app.sendEvent(win, QKeyEvent(QEvent.KeyPress, Qt.Key_Control, Qt.ControlModifier))
        self.assertAlmostEqual(data(view, "gizmoValue[2]"), 52.5, delta=1.5)
        self.app.sendEvent(win, QKeyEvent(QEvent.KeyRelease, Qt.Key_Control, Qt.NoModifier))
        angle = data(view, "gizmoValue[2]")
        self.assertIn(angle, (50,55))
        mouse(self.app, win, QEvent.MouseButtonRelease, end, left, none)
        self.assertEqual(session.project.subfields[0].params["pitch_turn"], angle)

    def test_constraint_follows_the_drag_only(self):
        from quick.gestures import item, mouse, point, pump
        win = self.host.window
        self.host.shell.trigger('phase_model')
        win.setProperty('viewMode', 'both')
        session = self.host.bridge.session
        sf = model.SubField(id="s1", name="South", building="b1", pitch=0,
                            ring=[[1,1],[39,1],[39,19],[1,19]])
        session.edit("Field", lambda p: p.subfields.append(sf))
        session.select("subfield", "s1")
        self.host.plan.setTool("move")
        scene = self.host.scene
        self.assertTrue(wait_until(self.app, lambda: len(scene.triangles[0]) and not scene.drawing))
        pump(400)
        notice = item(win, 'sceneConstraint')
        start = point(item(win, 'planeGrip'))
        end = start + QPointF(60, 10)
        left, none = Qt.LeftButton, Qt.NoButton
        mouse(self.app, win, QEvent.MouseButtonPress, start, left, left)
        for dest, invalid in ((end, True), (start, False), (end, True)):
            mouse(self.app, win, QEvent.MouseMove, dest, none, left)
            self.assertTrue(wait_until(self.app, lambda expected=invalid: notice.isVisible() == expected))
            self.assertEqual(bool(scene.error), invalid)
        mouse(self.app, win, QEvent.MouseButtonRelease, end, left, none)
        self.assertFalse(notice.isVisible())
        self.assertFalse(scene.error)
        self.assertEqual(session.project.subfields[0].ring[0], [1,1])

    def test_ctrl_before_press_releases_a_selected_corner_but_click_still_toggles(self):
        from PySide6.QtGui import QMouseEvent
        from quick.gestures import point, pump
        win, view = self.host.window, self.view
        self.host.shell.trigger("phase_model")
        win.setProperty("viewMode", "3d")
        self.host.bridge.session.select("building", "b1")
        self.host.plan.setTool("move")
        scene = self.host.scene
        self.assertTrue(wait_until(self.app, lambda: len(scene.triangles[0]) and not scene.drawing))
        pump(400)
        scene.beginVertex(0, False)

        def gesture(dy):
            start = point(view, *data(view, "projectPoint(verticesData[0].point)"))
            end = start + QPointF(0, dy)
            left, none = Qt.LeftButton, Qt.NoButton
            for event, pos, button, buttons in ((QEvent.MouseButtonPress, start, left, left),
                                                 (QEvent.MouseMove, end, none, left),
                                                 (QEvent.MouseButtonRelease, end, left, none)):
                self.app.sendEvent(win, QMouseEvent(event, pos, pos, pos, button, buttons, Qt.ControlModifier))
            pump(200)

        gesture(-23)
        delta = view.property("vertexDelta")
        self.assertGreater(delta, 0)
        self.assertNotEqual(delta, round(delta))
        self.assertAlmostEqual(data(view, "verticesData[0].point[1]"), 9.5 + delta, places=3)
        # Committing a height ends the selection. Start with that corner selected again.
        scene.beginVertex(0, False)
        self.assertTrue(data(view, "verticesData[0].selected"))
        gesture(0)
        self.assertFalse(data(view, "verticesData[0].selected"))

    def test_horizontal_handle_in_both_views(self):
        from quick.gestures import item, mouse, point, pump
        win, view = self.host.window, self.view
        self.host.shell.trigger('phase_model')
        win.setProperty('viewMode', 'both')
        session = self.host.bridge.session
        session.select('building', 'b1')
        self.host.plan.setTool('move')
        self.assertTrue(wait_until(self.app, lambda: len(self.host.scene.triangles[0]) and not self.host.scene.drawing))
        pump(400)
        grip = item(win, 'planeGrip')
        self.assertTrue(grip.isVisible())
        # Even with a roof vertex directly behind the badge, the visible XY control wins.
        cx, cy = data(view, "projectPoint(verticesData[0].point)")
        grip.setX(cx - grip.width()/2)
        grip.setY(cy - grip.height()/2)
        start = point(grip)
        left, none = Qt.LeftButton, Qt.NoButton
        mouse(self.app, win, QEvent.MouseMove, start, none, none)
        self.assertEqual(view.property('gizmoHot'), 'xy')
        self.assertTrue(item(win, 'vertexTip').property('text'))
        mouse(self.app, win, QEvent.MouseButtonPress, start, left, left)
        end = start + QPointF(36, 12)
        mouse(self.app, win, QEvent.MouseMove, end, none, left)
        pump(60)
        dx, dy, angle = data(view, 'gizmoValue')
        self.assertNotEqual((dx, dy), (0, 0))
        self.assertEqual(angle, 0)
        self.assertEqual((dx, dy), (round(dx), round(dy)))
        self.app.sendEvent(win, QKeyEvent(QEvent.KeyPress, Qt.Key_Control, Qt.ControlModifier))
        self.assertNotEqual(data(view, 'gizmoValue'), [dx,dy,angle])
        self.assertFalse(view.property('copying'))
        self.app.sendEvent(win, QKeyEvent(QEvent.KeyRelease, Qt.Key_Control, Qt.NoModifier))
        preview = item(win, 'sceneMovePreview')
        self.assertTrue(preview.isVisible())
        pill = item(win, 'moveDelta')
        self.assertTrue(pill.isVisible())
        for axis in ('ΔX', 'ΔY'):
            self.assertIn(axis, pill.property('value'))
        self.assertEqual(data(preview, 'paths[0].length'), 5)
        self.assertEqual(data(preview, 'delta'), [dx, dy, angle])
        self.assertGreater(abs(preview.x()) + abs(preview.y()), 1)
        mouse(self.app, win, QEvent.MouseButtonRelease, end, left, none)
        self.assertFalse(preview.isVisible())
        self.assertFalse(pill.isVisible())
        self.assertEqual(len(session.project.buildings), 1)
        x, y = session.project.building('b1').footprint[0]
        self.assertAlmostEqual(x, dx, places=3)
        self.assertAlmostEqual(y, dy, places=3)
        self.assertTrue(wait_until(self.app, lambda: not self.host.scene.drawing))
        from PySide6.QtGui import QMouseEvent
        start = point(grip)
        end = start + QPointF(-32, 12)
        menu = win.property('menuOpen')
        mouse(self.app, win, QEvent.MouseButtonPress, start, left, left)
        self.app.sendEvent(win, QKeyEvent(QEvent.KeyPress, Qt.Key_Alt, Qt.AltModifier))
        self.assertTrue(view.property('copying'))
        self.app.sendEvent(win, QMouseEvent(QEvent.MouseMove, end, end, end, none, left, Qt.AltModifier))
        self.app.sendEvent(win, QMouseEvent(QEvent.MouseButtonRelease, end, end, end, left, none, Qt.AltModifier))
        self.app.sendEvent(win, QKeyEvent(QEvent.KeyRelease, Qt.Key_Alt, Qt.NoModifier))
        self.assertEqual(win.property('menuOpen'), menu)
        self.assertEqual(len(session.project.buildings), 2)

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

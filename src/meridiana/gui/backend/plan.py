"""Coarse Qt boundary for the pure plan machines and the shared project session."""
from __future__ import annotations

import contextlib
import math
import re
import time
from collections import Counter
from pathlib import Path

from PySide6.QtCore import QObject, QPointF, Property, Signal, Slot
from shapely.geometry import Polygon

from meridiana.app.platform import config
from meridiana.app.interface import layout_commands
from meridiana.app.interface import navigation, theme_colors, view_colours
from meridiana.app.view import gizmo, plan_modules, plan_wiring
from meridiana.gui.style.design import Highlight
from meridiana.core.geometry import geo, roof_vertices, sides
from meridiana.core.model import model, move
from meridiana.i18n import number
from meridiana.app.session import ProjectSession
from meridiana.core.geometry.snapping import Snapper

from .plan_edit import VERTEX_PX, PlanEditor, nearest_vertex
from .plan_locale import _
from .plan_collect import Collector
from .plan_place import Placer
from .plan_paths import batches, drawing_bounds, register_paths
from .plan_scene import JOINED_DASHES, lit_pens, moved, scene_of, side_labels
from .plan_tools import CONFIRM_MODULES, DrawingMachine
from .measure import MeasureBridge
from .plan_measure import PlanMeasure
from .plan_shadow_job import ShadowScheduler
from .rows import RowsModel

EDIT_TOOLS = {'select', 'move', 'rotate', 'string', 'draw_string', 'square', 'erase_string', 'erase_inverter_strings', 'erase_inverter',
              'paste', 'side'}


# the tools that place 3D objects at a point (R375); a click on an object already placed takes it (R554)
PLACE_TOOLS = ('prop', 'prop_group', 'prop_series', 'prop_line')
MEASURE = 'measure'         # the measuring tool: the window's MeasureBridge, through plan_measure (study 46)


def modifiers(bits):
    return {name for bit, name in ((1, 'ctrl'), (2, 'shift'), (4, 'alt')) if bits & bit}


def qml_objects(items):
    result = []
    for item in items:
        row = dict(item)
        row['points'] = [QPointF(float(p[0]), float(p[1])) for p in row['points']]
        for field in ('fill', 'stroke'):
            value = row.get(field, '')
            if isinstance(value, str) and len(value) == 9 and value.startswith('#'):
                row[field] = theme_colors.qt_hex(value)
        result.append(row)
    return result


SCALE_SETTLE_MS = 300        # the strings' layers made again this long after the last zoom step (R541)
MOVING_REST_MS = 2000       # after the plan's view has come to rest, Python's collector may run again (viewMoving)
ELSEWHERE_MODULES = 600     # R732: past so many modules laid, the strings' scene after a command is made off the window
KEPT_TRIM_MS = 15000         # the strings' scenes kept are measured against the memory budget this often (R706)

# the plan's view bar (viewTools): its groups of commands, and the icon of those whose id is not one (gui/style/icons)
VIEW_TOOLS = (('view_plan', 'view_3d', 'view_both'), ('fit', 'zoom_in', 'zoom_out'),
              ('view_align',), ('snaps', 'ortho'), ('background',))
VIEW_ICONS = {'view_plan': 'plan', 'view_3d': '3d', 'view_both': 'both'}
# Daniel 14/12/2026 (study «vista-spazio», A): when the plan is narrow the bar keeps first Fit and Background, then the
# zoom's pair, Align, the snaps and Ortho; the three views go first, together, to «…» (Controls/ViewTools.qml)
VIEW_RANKS = {'fit': 0, 'background': 1, 'zoom_in': 2, 'zoom_out': 2, 'view_align': 3, 'snaps': 4, 'ortho': 5,
              'view_plan': 6, 'view_3d': 6, 'view_both': 6}
VIEW_PAIRS = {'zoom_in': 'zoom', 'zoom_out': 'zoom', 'view_plan': 'views', 'view_3d': 'views', 'view_both': 'views'}

class PlanController(QObject):
    sceneChanged = Signal()             # the project or its layouts drawn again (its bounds; objects and modules have theirs)
    objectsChanged = Signal()           # R598: only when they changed, by value
    modulesChanged = Signal()
    modulesMoved = Signal()             # R547: a layout came back with modules in other places: they fade in there
    stateChanged = Signal()
    phaseChanged = Signal()
    pickingChanged = Signal()
    hintChanged = Signal()
    stringsVisibleChanged = Signal()
    overlayChanged = Signal()
    siteChanged = Signal()              # R707: the site's mark from far (its name and power)
    contextChanged = Signal()           # R598: the right click's menu, read only when it opens (50 ms of each overlay)
    cornersChanged = Signal()           # R356: the corners chosen of what is selected
    wiringChanged = Signal()            # the finished strings' layers (R496): only when they change
    # R706: the strings' names and dots, told apart from their lines: the names are laid out again when one of the
    # two changes, and a new scale changes the lines alone (the layout of 80 names among 2000 dots, 25-50 ms of the
    # window, ran at every signal of the strings and of the overlays, whatever had changed)
    spotsChanged = Signal()
    # R706: likewise the strings' lines, their fills and their marks, each told when it changes. Every value the
    # QML reads again from a signal is a copy of the whole list handed to its JavaScript memory, to be collected
    # later: with one signal for all the strings' layers a new scale, which changes the marks alone, handed over
    # the paths of every module again, and the engine's collector then stopped the window for up to 0.4-0.9 s in
    # the middle of a zoom (10 000 modules; its native stack, sampled while it stalled).
    linesChanged = Signal()
    fillsChanged = Signal()
    marksChanged = Signal()
    draftChanged = Signal()             # the string being drawn by hand: at each module added
    bandChanged = Signal()              # the elastic band to the pointer: at each move
    unwiredChanged = Signal()           # the modules in no string: at each module the draft takes
    tipsChanged = Signal()
    navigationChanged = Signal()
    mapChanged = Signal()
    edgePicked = Signal(str, str, str, int)
    pointsPicked = Signal(str, 'QVariantList')
    alignRequested = Signal(float)
    shadowsChanged = Signal()
    markClicked = Signal(str, str)
    sourcesApplied = Signal(str, 'QVariantList')
    mapPreferencesChanged = Signal('QVariantMap')
    viewCommand = Signal(str)
    relayoutRequested = Signal(str, str)
    layingChanged = Signal()        # a large lay began or ended (app/lay_job.py)
    notice = Signal(str)            # a short sentence for the status bar (R487)
    placingChanged = Signal()       # R454: the «Place» mode of an imported IFC model began, ended, or its question
    placeAsked = Signal(str, str)   # the model falls on buildings already drawn: the window asks what to do
    coordinatesAsked = Signal()     # C while placing: the window of the coordinates
    modelImported = Signal('QVariantList')     # the ids of the bodies just laid

    def __init__(self, session=None, parent=None, *, cache=None, manage_layout=True, measure=None):
        super().__init__(parent)
        self.session = session if isinstance(session, ProjectSession) else ProjectSession(session)
        self.editor = PlanEditor(self.session)
        # Tool and gesture changes still publish these properties. An idle
        # phase change only publishes the properties whose values differ.
        self.stateChanged.connect(self.pickingChanged.emit)
        self.stateChanged.connect(self.hintChanged.emit)
        self.stateChanged.connect(self.stringsVisibleChanged.emit)
        self.overlayChanged.connect(self.cornersChanged)   # another thing selected: its corners, none chosen
        self.drawing = DrawingMachine(self.session.project)
        self._measure = measure if measure is not None else MeasureBridge(self)   # the window's one, or the plan's own
        self._measure.setPolar(self.drawing.orthogonal)     # the ruler's 15° guides follow the plan's Ortho
        self.measuring = PlanMeasure(self, self._measure)
        self.collector = Collector()
        self.placer = Placer()
        self.calls = Counter()
        self._tool, self._error = 'select', ''
        self._objects, self._modules = [], []
        self._module_geometry_paths = self._module_bounds = None
        self._highlights, self._draft, self._labels, self._grips = [], [], [], []
        self._dots = []
        self._dot_paths = []
        self._head_paths = []
        self._inverter_centres = []
        self._dot_places = []
        self._wiring_seen = None            # the wiring scene's objects last split into layers (R496)
        self._wiring_finished = None
        # R598: the large layers of the strings (plan_wiring.JOINED) as the joined paths the plan draws, and their
        # objects made QML rows only when someone reads them (the tests: the plan draws the paths)
        self._wiring_paths = {name: [] for name in plan_wiring.JOINED}
        self._wire_models = {name: RowsModel(self._row_index, self) for name in ('wires', 'wireFills', 'wireMarks')}
        self._module_rows = {}
        self._pill_model = RowsModel(self._pill_key, self)
        self._wiring_rows = {}
        self._draft_wires, self._draft_quads, self._draft_dots, self._draft_labels = [], [], [], []
        self._string_labels, self._band, self._draft_colour = [], [], ''
        self._plain_labels = []
        self._wiring_level, self._module_size = 'near', 1.0
        self._string_states = {}            # run index -> "ok" / "check" / "fail", from the plant
        self._moving = False                # inside the pointer's move slot (R496)
        self._overlay_key = self._state_key = None
        self._module_highlights = []
        self._module_highlight_paths = []
        self._lit = []                      # the modules lit, and how: (keys, width, alpha)
        self._memo = {}                     # the overlay getters' answers, kept until the next _overlays (R465)
        self._optimizer_paths = []          # the optimizers' symbols and cables, as native paths (R424)
        self._module_tips, self._module_tip_default, self._module_tips_revision = {}, '', 0
        self._module_paths = {}             # (sub-field, key) -> its path, once per layout
        self._running = False
        self._held_overlays = None          # inside _overlays_once: None, or whether the overlays were asked
        self._menu = None                   # the entries of the right click's menu last shown
        self._marks = []
        self._shadows = []
        self.shadow_scheduler = ShadowScheduler(self.session, self, center=self._center)
        self.shadow_scheduler.ready.connect(self._shadows_ready)
        self.shadow_scheduler.failed.connect(self._layout_error)
        self._move_snapper = Snapper()
        self._bounds = [-20., -20., 40., 40.]
        self._side, self._side_value = None, ''
        self._mpp = .02
        self._maps = None
        self._map_cfg = None
        self._map_project = None
        self._source_editor = None
        self._nav = []
        self._closed = False
        self._context_side = None
        self._context_host = None
        self._view_bearing = 0.
        self._show_strings = False
        self._map_covering = None
        self._scale_settle = None
        self._view_moving, self._moving_rest = False, None      # viewMoving
        self._paths_told = set()            # the large layers of the strings changed and not yet told (_tell_wiring)
        self._wiring_jobs = None
        from .plan_underlays import Underlays
        self._underlays = Underlays(self)
        self.scheduler = None
        if manage_layout:
            from .plan_jobs import LayoutScheduler
            self.scheduler = LayoutScheduler(self.session, self)
            self.scheduler.changed.connect(self.stateChanged)
            self.scheduler.failed.connect(self._layout_error)
        self.setNavigation('autocad')
        if cache is not None:
            from .plan_tiles import MapController
            site = self.session.project.site
            self._maps = MapController(Path(cache), origin=geo.Origin(site.lat, site.lon))
            self._maps.loader.sync_access = self._sync_map_access
            self._maps.configure(underlays=self.session.project.underlays)
            from .plan_sources import MapSourcesController
            self._source_editor = MapSourcesController(config.Config(), site=(site.lat, site.lon),
                                                       network=lambda: not self._maps.loader.offline, parent=self)
            self._source_editor.applied.connect(self._sources_applied)
        self.session.subscribe(self._changed, at_once=True)     # R547: the modules shown as they are at once
        self.session.wiring_options = self._wiring_options     # R598: the strings' scene made with the layout
        self.refresh()

    def _wiring_options(self):
        """What the layout's job needs to make the plan's scene of the strings as this plan would (plan_wiring)."""
        return None if self._closed else plan_wiring.options_of(self.editor, self._mpp, self._string_states)

    def _layout_error(self, error):
        self._error = error
        self.stateChanged.emit()

    @Slot(QObject, str)
    def setGripCursor(self, item, kind):
        """Set a native cursor once on the GUI thread; Qt handles later pointer moves."""
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QCursor
        if kind == 'rotate':
            from meridiana.gui.style.icons import rotate_cursor
            item.setCursor(rotate_cursor())
        else:
            item.setCursor(QCursor(Qt.SizeAllCursor))

    def _shadows_ready(self, paths):
        self._shadows = paths
        self.shadowsChanged.emit()

    @Property('QVariantList', notify=shadowsChanged)
    def shadows(self):
        return self._shadows

    @Slot('QVariantMap')
    def setShadows(self, options):
        self.shadow_scheduler.request({k: float(v) for k, v in options.items()
                                       if k in ('azimuth', 'elevation', 'height')}
                                      if options.get('enabled', True) else None)

    @Property(bool, notify=stateChanged)
    def busy(self):
        return self.scheduler.busy if self.scheduler else False

    @Property(bool, notify=stateChanged)
    def hotGrip(self):
        return bool(self.editor.gesture and self.editor.gesture.grip)

    @Property('QVariantList', notify=overlayChanged)
    def transformGrips(self):
        if self._tool not in ('move', 'rotate') or not self.editor._movable():
            return []
        kind, oid = self.editor._target()
        if kind == 'module':
            sfid, _, key = oid.partition('/')
            module = next((m for m in self._scene['modules'] if (m['oid'], m['key']) == (sfid, key)), None)
            ring = [[x, -y] for x, y in module['points']] if module else []
            centre = tuple(map(lambda i: sum(p[i] for p in ring)/len(ring), (0, 1))) if ring else None
        else:
            rings = move.moving(self.session.project, kind, oid)
            ring = rings[0] if rings else []
            centre = move.centre(self.session.project, kind, oid)
        if not ring or centre is None:
            return []
        a, b = max(zip(ring, ring[1:] + ring[:1], strict=True), key=lambda s: (s[0][1]+s[1][1], -s[0][0]-s[1][0]))
        g = self.editor.gesture
        free = g is None or (g.mode == 'move' and g.base is None and not g.typing)
        return [dict(grip=name, x=p[0], y=p[1], free=free,
                     hot=bool(g and g.grip and (name == 'rotate') == (g.mode == 'rotate')))
                for name, p in [('move', centre), ('rotate', ((a[0]+b[0])/2, (a[1]+b[1])/2))]]

    @Property('QVariantList', constant=True)
    def compassPoints(self):
        return [_('N'), _('NE'), _('E'), _('SE'), _('S'), _('SW'), _('W'), _('NW')]

    @Property(str, constant=True)
    def compassText(self):
        # R686 (Daniel 16/11/2026): the essentials only, which colour points North, nothing about other programs
        return _('North: the white tip')

    @Property(str, constant=True)
    def compassUp(self):
        return _('North up: the white tip')

    @Property(str, constant=True)
    def compassTurned(self):
        return _('View turned to {heading}: click to put North up (N)')

    @Property('QVariantList', notify=objectsChanged)
    def objects(self):
        return self._objects

    @Property('QVariantList', notify=modulesChanged)
    def modules(self):
        if self._modules is None:
            self._modules = qml_objects(self._scene['modules'])
        return self._modules

    moduleGeometryRows = Property(QObject, lambda self: self._module_rows.get('geometry'), notify=modulesChanged)
    moduleRowFills = Property(QObject, lambda self: self._module_rows.get('rows'), notify=modulesChanged)

    @Property(int, notify=modulesChanged)
    def drawnModuleCount(self):
        return len(self._scene['modules'])

    @Slot(float, float, float, float, result='QVariantList')
    def moduleCandidates(self, left, top, right, bottom):
        """Keep layout order for overlapping modules. The caller applies the exact polygon test."""
        rows = self._scene['modules']
        if self._module_bounds is None:
            self._module_bounds = plan_modules.boxes(rows)
        x0, y0, x1, y1 = self._module_bounds.T
        indices, = ((x0 <= right) & (x1 >= left) & (y0 <= bottom) & (y1 >= top)).nonzero()
        return qml_objects(rows[i] for i in indices)

    @Property('QVariantList', notify=modulesChanged)
    def moduleGeometryPaths(self):
        if self._module_geometry_paths is None:
            self._module_geometry_paths = batches(self._scene['modules'])
        return self._module_geometry_paths

    @Property('QVariantList', notify=sceneChanged)
    def bounds(self):
        return self._bounds

    @Property('QVariantList', notify=overlayChanged)
    def highlights(self):
        return self._highlights

    def _wiring_layer(self, name):
        """A large layer of the strings as QML rows, made when read and kept while the layer is the same."""
        if name not in self._wiring_rows:
            layer = (self._wiring_finished or {}).get(name, [])
            if layer is None:           # the scene the layout's job made has no objects: made here, when read
                layer = self.editor.wiring_scene(self._mpp, wiring_on=True, states=self._string_states,
                                                 full=True)['layers'][name]
            self._wiring_rows[name] = qml_objects(layer)
        return self._wiring_rows[name]

    @Property('QVariantList', notify=wiringChanged)
    def wires(self):
        return self._wiring_layer('wires')

    @Property('QVariantList', notify=wiringChanged)
    def wireFills(self):
        return self._wiring_layer('wireFills')

    @Property('QVariantList', notify=unwiredChanged)
    def unwiredPaths(self):
        """The modules in no string, outlined red, apart from the strings' fills (R496)."""
        return self._wiring_layer('unwired')

    @Property('QVariantList', notify=linesChanged)
    def wirePaths(self):
        """The strings' lines and jumps joined in the paths the plan draws (R598)."""
        return self._wiring_paths['wires']

    @Property('QVariantList', notify=fillsChanged)
    def wireFillPaths(self):
        return self._wiring_paths['wireFills']

    @staticmethod
    def _row_index(row):
        return row['index']

    @staticmethod
    def _pill_key(row):
        """A pill is its place in the list; an inverter's pill is its text too: it is made again when its text
        changes, and kept when it moves or gives way. Qt drew an inverter's text changed where it stood with grey
        antialiasing, where a pill just made has the screen's subpixel one (the real window's pictures compared,
        05/12/2026). The strings' names keep their rows whatever they say, as before: made again one by one the
        first time they show, each took the rows after it a place back and forth (0,3-0,4 s at 10 000 modules)."""
        item = row['item']
        return row['index'], item['text'] if item['kind'] == 'inverter' else ''

    @Slot(str, result=QObject)
    def wireRows(self, name):
        return self._wire_models[name]

    stringPills = Property(QObject, lambda self: self._pill_model, constant=True)

    @Slot('QVariantList')
    def placeStringPills(self, boxes):
        self._draw_rows(self._pill_model, boxes, 'plan.overlays.pills')

    def _draw_rows(self, row_model, rows, name, *, keep_slicing=False):
        if self._closed:
            return
        rows = [dict(row, index=i) for i, row in enumerate(rows)]
        piece = self.session.pieces
        if piece is None or (not keep_slicing and len(self._scene['modules']) < ELSEWHERE_MODULES):
            row_model.show(rows)
        else:
            row_model.show_in_pieces(rows, piece, name)

    @Property('QVariantMap', notify=siteChanged)
    def site(self):
        """The site's mark from far (R707, study 55 section 3.3): shown while something is drawn, with the project's
        name and the power laid."""
        return self._site

    def _site_mark(self):
        from .plant_summary import laid_now
        project = self.session.project
        modules, watts = laid_now(project, self.session.good_results())
        text = project.name.strip()
        if modules:
            power = _('{kwp} kWp').format(kwp=number(watts / 1000, 1))
            text = f'{text} · {power}' if text else power
        mark = dict(shown=bool(self._scene['objects'] or self._scene['modules']), text=text)
        if mark != getattr(self, '_site', None):
            self._site = mark
            self.siteChanged.emit()

    @Property('QVariantMap', constant=True)
    def levels(self):
        """The thresholds of the plan's levels of detail (R707, app/view/plan_levels): the one place they are."""
        from meridiana.app.view import plan_levels
        return dict(plan_levels.AS_QML)

    joinedDashKinds = Property('QVariantList', lambda self: list(JOINED_DASHES), constant=True)

    @Property('QVariantList', notify=objectsChanged)
    def outlineDashes(self):
        """The dashed outlines of the kinds in plan_scene.JOINED_DASHES (groups of modules, fire guides) joined in a
        few native paths, one for each colour in each square of plan_wiring.ZONE: the plan draws them in one layer
        (Plan.qml, `outlineDashes`). They were a Shape each with the curve renderer, 199 of them at 10 000 modules,
        and every redraw of the plan's image went through all of them: about 25 ms of the render thread
        (05/12/2026). Closed outlines end on their first point, as PolygonLayer draws them: the same dashes and caps."""
        if getattr(self, '_outline_dashes', None) is None:
            items = []
            for obj in getattr(self, '_scene', {}).get('objects', []):
                if obj.get('dashed') and obj['kind'] in JOINED_DASHES:
                    points = obj['points']
                    if obj.get('closed', True) and points:
                        points = [*points, points[0]]
                    items.append(dict(points=points, closed=False, fill='transparent', stroke=obj['stroke'],
                                      width=obj.get('width', view_colours.Annotation.STROKE), dashed=True))
            self._outline_dashes = plan_wiring.joined(items, colour=plan_wiring.qt_colour)
        return self._outline_dashes

    @Property('QVariantList', notify=modulesChanged)
    def rowPaths(self):
        """A fill for each row of modules: what the plan draws instead of every module from far (R707)."""
        if getattr(self, '_row_paths', None) is None:
            self._row_paths = batches(plan_modules.row_outlines(self._scene['modules']), stroke='transparent') if hasattr(self, '_scene') else []
        return self._row_paths

    @Property('QVariantList', notify=spotsChanged)
    def inverterCentres(self):
        """For each inverter (0: none), the middle of the modules of its strings: where its pill goes when the
        strings' names give way to one pill for each inverter (R707)."""
        return self._inverter_centres

    @Property('QVariantList', notify=spotsChanged)
    def headPaths(self):
        """The dot of each finished string's first module, as the plan draws it between the scale of the strings
        and that of the modules (R707)."""
        return self._head_paths

    @Property('QVariantList', notify=marksChanged)
    def wireMarkPaths(self):
        """What follows the scale among the strings' lines (plan_wiring, R706): face changes, jumps with a lane."""
        return self._wiring_paths['wireMarks']

    @Property('QVariantList', notify=unwiredChanged)
    def unwiredJoined(self):
        return self._wiring_paths['unwired']

    @Property('QVariantList', notify=draftChanged)
    def draftWires(self):
        return self._draft_wires

    @Property('QVariantList', notify=draftChanged)
    def draftFills(self):
        return self._draft_quads

    @Property('QVariantList', notify=draftChanged)
    def draftDots(self):
        return self._draft_dots

    @Property('QVariantList', notify=draftChanged)
    def draftLabels(self):
        return self._draft_labels

    @Property(str, notify=draftChanged)
    def draftColour(self):
        return self._draft_colour

    @Property('QVariantList', notify=bandChanged)
    def draftBand(self):
        """[x0, y0, x1, y1] scene: from the draft's last module to the pointer; empty without a draft (R496)."""
        return self._band

    @Property('QVariantList', notify=spotsChanged)
    def stringLabels(self):
        """Names and numbers of the finished strings (the draft's numbers are in draftLabels)."""
        return self._string_labels

    @Property(str, notify=wiringChanged)
    def wiringLevel(self):
        """near, mid or far: how much the strings say at the scale of the last overlay (R496)."""
        return self._wiring_level

    @Property(float, notify=wiringChanged)
    def moduleSize(self):
        return self._module_size

    @Property('QVariantList', notify=overlayChanged)
    def moduleHighlights(self):
        """The modules lit, one by one: what the tests read. The plan draws moduleHighlightPaths."""
        if self._module_highlights is None:
            self._module_highlights = qml_objects(self._lit_objects())
        return self._module_highlights

    @Property('QVariantList', notify=overlayChanged)
    def moduleHighlightPaths(self):
        return self._module_highlight_paths

    @Property('QVariantList', notify=wiringChanged)
    def optimizerPaths(self):
        return self._optimizer_paths

    @Property('QVariantList', constant=True)
    def optimizerLegendWords(self):
        from meridiana.i18n import _ as words
        return [words('Power optimizer'), words('String'), words('Cable to the module')]

    @Property(int, notify=tipsChanged)
    def moduleTipsRevision(self):
        return self._module_tips_revision

    @Slot(str, str, result=str)
    def moduleTip(self, sfid, key):
        """What the tooltip says of a module (R425): asked when the module under the pointer changes, not at each step."""
        from .plant_summary import loose_module_words, module_identity
        identity = module_identity(self.session.project, sfid)
        if not identity or not key:
            return ''
        wiring = self._module_tips.get((sfid, key)) or loose_module_words(key, self._module_tip_default)
        return f'{identity}\n{wiring}'

    def set_string_details(self, tips, default, fitted, states=None, partial=None):
        """From the plant, when it is built: the words of each module, the optimizers per inverter, the state of
        each string by hand (its traffic light on the plan, R496) and the inverters whose optimizers are on some modules
        only (R456: inverter -> the modules with one)."""
        self._module_tips, self._module_tip_default = tips, default
        self._module_tips_revision += 1
        self.tipsChanged.emit()
        restated = states is not None and states != self._string_states
        if restated:
            self._string_states = dict(states)
        partial = dict(partial or {})
        if fitted != self.editor.string_optimizers or partial != getattr(self.editor, 'string_partial', {}):
            self.editor.string_optimizers, self.editor.string_partial = fitted, partial
            self._scene_elsewhere()
            self._overlays()
        elif restated and not self._closed and hasattr(self, '_scene'):
            # R598: the states alone change the strings' names, nothing else of the overlays (plan_wiring._restate)
            wiring = self.editor.wiring_scene(self._mpp, wiring_on=True, states=self._string_states, wait=True)
            if self._split_wiring(wiring)[0]:
                self._labels = [p for p in self._labels if 'side' in p] + self._string_labels + self._draft_labels
                self._tell_wiring()

    @Property('QVariantList', notify=overlayChanged)
    def draftObjects(self):
        return self._draft

    @Property('QVariantList', notify=overlayChanged)
    def labels(self):
        return self._labels

    @Property('QVariantList', notify=overlayChanged)
    def plainLabels(self):
        """The labels without the strings' names and numbers, which the plan reads on their own (stringLabels,
        draftLabels): what its measures of the sides and its other labels are read from. R706: they read `labels`,
        and every signal of the overlays handed the QML the strings' eighty or four hundred labels three times."""
        return self._plain_labels

    @Property('QVariantList', notify=overlayChanged)
    def grips(self):
        return self._grips

    @Property('QVariantList', notify=wiringChanged)
    def dots(self):
        """The dots on show: those of the finished strings near the modules, none further (what the tests read)."""
        return self._dots

    @Property('QVariantList', notify=spotsChanged)
    def dotPlaces(self):
        """Where the dots are, as plain numbers (East, North, East, North...): what the names keep off."""
        return self._dot_places

    @Property('QVariantList', notify=spotsChanged)
    def dotPaths(self):
        """The dots as the paths the plan draws (plan_wiring.dot_paths); `dots` stays what the names keep off."""
        return self._dot_paths

    @Property('QVariantList', notify=overlayChanged)
    def marks(self):
        return self._marks

    @Slot('QVariantList')
    def setMarks(self, marks):
        from .plan_marks import marks_scene, marks_summary
        self._marks = marks_scene(marks)
        self._marks_summary = marks_summary(self._marks)
        self.overlayChanged.emit()

    @Property('QVariantMap', notify=overlayChanged)
    def marksSummary(self):
        """The checks' marks summed up on the site's drop from far (R714): the worst one and how many checks."""
        return getattr(self, '_marks_summary', {})

    @Slot(str, str)
    def selectMark(self, kind, oid):
        self.editor.select(kind, oid)
        self._overlays()
        self.markClicked.emit(kind, oid)

    @Slot(str, str, float, float)
    def markClick(self, kind, oid, x, y):
        """A click on a check's mark at (x, y). A mark of a sub-field lies on its modules, and the hover shows the module
        under it (R529): the click takes that module, as anywhere else, and reveals the sub-field's
        checks. A mark on anything else selects what it marks."""
        hit = self.editor.pick((x, y))
        if self._tool == 'select' and kind == 'subfield' and hit[0] == 'module' and hit[1] == oid:
            self.click(x, y, 0)
            self.markClicked.emit(kind, oid)
            return
        self.selectMark(kind, oid)

    @Property('QVariantList', notify=pickingChanged)
    def clickKinds(self):
        """What a click or a hover can light in this phase: the editor's rule, for the overlay's own quick index. A
        pitch comes with Tab, a row with a second click."""
        return sorted(self.editor.selectable() - {'pitch', 'row'})

    @Property('QVariantMap', notify=overlayChanged)
    def anchor(self):
        """The outline the clicks stay on (R427 c), in scene metres: the hover shows what a click would do."""
        return self._memoised('anchor', self._anchor)

    def _anchor(self):
        found = self.editor.anchor()
        if found is None:
            return {'oid': '', 'ring': []}
        return {'oid': found[1], 'ring': [[float(x), -float(y)] for x, y in found[2]]}

    @Slot(float, float, float, result=int)
    def vertexAt(self, x, y, mpp):
        """The corner of what is selected the pointer is on, within R427's reach in logical pixels, or -1."""
        return nearest_vertex([(g['x'], g['y']) for g in self._grips], (x, y), VERTEX_PX*mpp)

    @Property('QVariantMap', notify=overlayChanged)
    def rowHandle(self):
        return self._memoised('rowHandle', lambda: (self.editor.row_handle() or {}) if self._tool == 'select' else {})

    @Property('QVariantList', notify=overlayChanged)
    def selectedRing(self):
        return self._memoised('selectedRing', self._selected_ring_shown)

    def _selected_ring_shown(self):
        if self.session.selected_many():
            return []
        return self._selected_ring() if self._tool == 'select' and not self.editor.selected_module[0] else []

    @Property(str, notify=phaseChanged)
    def phase(self):
        return self.editor.phase

    @Property(int, notify=overlayChanged)
    def chosenString(self):
        return self.editor.chosen_string

    @Property('QVariantMap', constant=True)
    def statusSymbols(self):
        from .plan_marks import symbol_catalogue
        return symbol_catalogue(True)

    @Slot(int)
    def chooseString(self, index):
        self.editor.chosen_string = index if 0 <= index < len(self.editor.runs()) else -1
        self._overlays()

    @Property('QVariantMap', notify=overlayChanged)
    def selectionState(self):
        return dict(kind=self.editor.selection[0], oid=self.editor.selection[1], key=self.editor.selected_module[1],
                    swept=[list(x) for x in self.editor.swept], sweptThings=[list(x) for x in self.editor.swept_things])

    @Slot(str, float, float)
    def resizeRow(self, oid, x, y):
        self._run(lambda: self.editor.resize_row(oid, (x, y)))

    @Property('QVariantMap', notify=stateChanged)
    def preview(self):
        return self.drawing.preview if self._tool not in EDIT_TOOLS else self.editor.preview

    @Property(str, notify=stateChanged)
    def tool(self):
        return self._tool

    @Property(QObject, constant=True)
    def measure(self):
        """The window's measuring tool (gui/backend/measure.py): what the plan draws of it, MeasureLayer.qml."""
        return self._measure

    @Property(str, notify=hintChanged)
    def hint(self):
        if self._side is not None:
            return _('Enter: apply length · Esc: cancel')
        if self.placer.active:
            card = self.placer.card() if not self.placer.error else ''
            return self.placer.hint + (' · ' + card if card else '')
        if self.collector.active:
            return self.collector.hint
        if self._tool == MEASURE:
            return self._measure.hint
        if self._tool == 'select' and self._measure.chosen:
            return self._measure.chosenHint
        return self.editor.hint if self._tool in EDIT_TOOLS else self.drawing.hint

    @Property(bool, notify=stateChanged)
    def collecting(self):
        return self.collector.active or self.placer.active

    @Property(str, notify=overlayChanged)
    def collectBadge(self):
        """R497: the icon beside the pointer while «Align the view to a side» waits and the pointer is on a side it
        takes (the side itself is lit in the overlay); '' otherwise, as the + and - of the selection."""
        c = self.collector
        return 'view_align' if c.mode == 'edge' and c.purpose == 'align' and c.hover else ''

    @Property('QVariantList', notify=overlayChanged)
    def collectSide(self):
        """R617: the side a command waiting for one would take under the pointer, its two corners in scene metres
        (east, north), [] when none: lit by the plan's QML (Controls/LitSide) in the drawing's colour."""
        return getattr(self, '_collect_side', [])

    @Slot(str, 'QVariantList')
    def pickPoints(self, purpose, hints):
        self.collector.points(purpose, hints)
        self.stateChanged.emit()

    @Slot(str, str, str, 'QVariantList')
    def pickEdge(self, purpose, kind, oid, ring):
        self.collector.edges(purpose, [(kind, oid, ring)])
        self.stateChanged.emit()

    @Slot(str)
    def pickAnyEdge(self, purpose):
        """R505: only the sides of buildings, pitches and sub-fields, those of the selected object first."""
        self.collector.edges(purpose, [(o['kind'], o['oid'], [[x, -y] for x, y in o['points']])
                                      for o in self._scene['objects']
                                      if o['kind'] in ('subfield', 'pitch', 'building')], self.editor.selection)
        self.stateChanged.emit()

    @Property(str, notify=stateChanged)
    def error(self):
        return self._error

    @Property(bool, notify=stateChanged)
    def sideEditing(self):
        return self._side is not None

    @Slot(result=bool)
    def sideTyped(self):
        """A measure is being typed while a side is held (R473): the release keeps the drag however short it was."""
        side = self.editor.side
        return bool(side and side.get('typed'))

    @Property(str, notify=stateChanged)
    def sideValue(self):
        return self._side_value

    @Property(int, notify=stateChanged)
    def sideIndex(self):
        return self._side if self._side is not None else -1

    @Property(QObject, notify=mapChanged)
    def maps(self):
        return self._maps

    @Property(QObject, notify=mapChanged)
    def sourceEditor(self):
        return self._source_editor

    @Property(QObject, constant=True)
    def underlays(self):
        return self._underlays

    def _sources_applied(self, choice, sources):
        self.chooseMapOptions({'sources': sources, 'source': choice})
        self.sourcesApplied.emit(choice, sources)

    @Property('QVariantList', notify=navigationChanged)
    def navigation(self):
        return self._nav

    @Property('QVariantMap', notify=navigationChanged)
    def navigationStyle(self):
        return self._navigation_style

    @Property('QVariantMap', constant=True)
    def planColors(self):
        # Constant for QML, yet read at every overlay by the items that use it: built once (R465).
        if not hasattr(self, '_plan_colors'):
            self._plan_colors = {k: theme_colors.qt_hex(v) for k, v in view_colours.PHOTO.items()}
        return self._plan_colors

    @Property(str, constant=True)
    def hatchSource(self):
        # Decode once on the GUI thread; the native Shape samples the texture thereafter.
        from PySide6.QtCore import QByteArray, QBuffer, QIODevice, Qt
        from PySide6.QtGui import QBrush, QColor, QImage, QPainter
        image = QImage(8, 8, QImage.Format_ARGB32_Premultiplied)
        image.fill(Qt.transparent)
        painter = QPainter(image)
        painter.fillRect(image.rect(), QBrush(QColor(view_colours.PHOTO['exclusion']), Qt.BDiagPattern))
        painter.end()
        data = QByteArray()
        buffer = QBuffer(data)
        buffer.open(QIODevice.WriteOnly)
        image.save(buffer, 'PNG')
        return 'data:image/png;base64,'+bytes(data.toBase64()).decode('ascii')

    @Property('QVariantMap', constant=True)
    def texts(self):
        # Read 16-32 times inside one overlayChanged (06/11/2026): forty translations each time, now once.
        if not hasattr(self, '_texts'):
            self._texts = self._make_texts()
        return self._texts

    def _make_texts(self):
        return {'select': _('Select'), 'move': _('Move'), 'rotate': _('Rotate'), 'remove': _('Delete'),
                'undo': _('Undo'), 'fit': _('Fit to the drawing'), 'draw': _('Draw'), 'background': _('Background'),
                'sources': _('Map sources'), 'otherSources': _('Other sources…'), 'otherSourcesTip': _('Every source with its area and its licence, the default choice and your own sources (WMS, WMTS, XYZ): Settings > Maps'), 'importImage': _('Import an image…'), 'importImageTip': _('A PNG, a JPEG or the first page of a PDF, under the drawing: then in scale with two points'), 'rename': _('Rename'), 'name': _('Name:'), 'cancel': _('Cancel'),
                'chooseBackground': _('Choose the background'), 'moreTools': _('More commands'),
                'apply': _('Apply'), 'closeWindow': _('Close'), 'north': _('North up'), 'align': _('Align the view to a side'),
                'northClick': _('Click: North up again (N)'), 'yes': _('Yes'), 'no': _('No'),
                'close': _('Close the outline'), 'back': _('Remove the last point (Backspace)'),
                'cancelDrawing': _('Cancel the drawing (Esc)'), 'duplicate': _('Duplicate'),
                'append': _('Add a row at the back'), 'explode': _('Separate the modules'), 'turn': _('Turn the row'),
                'lay': _('Lay modules'), 'darken': _('Darken the imagery'), 'strings': _('Strings'),
                'vertex': _('Drag the corner; it snaps to the other outlines, Ctrl drags it free.'),
                'corners': _('Click: this corner only · Shift+click: add · Ctrl+click: add or take away · a window: the corners in it. Drag one of them, the arrows or a measure typed move them together.'),
                'cornersField': _('Move {n} corners by (East; North)'),
                'gripMove': _('Move: drag it where it goes, or click it and then click the place. Alt held at the end makes a '
                              'copy; Enter or Space pass to Rotate.') + "\n" + navigation.move_hint(),
                'gripRotate': navigation.rotate_hint()}

    @Property('QVariantList', constant=True)
    def viewTools(self):
        from meridiana.app.interface.shortcuts import commands
        known = {c.id: c for c in commands()}
        own = {'background': _('Background')}      # not a command of the catalogue
        return [dict(command=key, icon=VIEW_ICONS.get(key, key), group=i,
                     rank=VIEW_RANKS[key], pair=VIEW_PAIRS.get(key, ''),
                     tip=(own[key] if key in own else known[key].text.replace('&', '')
                          + (' ('+known[key].keys[0]+')' if known[key].keys else '')))
                for i, group in enumerate(VIEW_TOOLS) for key in group]

    @Property('QVariant', notify=mapChanged)
    def mapChoices(self):
        """The Background menu for the site in hand (R36, ui/window.py _fill_sources): Automatic with the name of the
        best, the photos and the maps that cover the site, None. A choice that does not cover it shows as Automatic."""
        from meridiana.app.maps import tiles
        automatic = dict(key=tiles.AUTO, text=_('Automatic'), tip=_('The best source for the site of the project, chosen by Meridiana'))
        none = dict(key=tiles.NONE, text=_('None'), tip=_('The plan alone, on its light ground'))
        if not self._maps:
            return dict(automatic=automatic, photos=[], maps=[], none=none, checked=tiles.AUTO)
        sources, site = self._maps.state.sources, self.session.project.site
        # Asked at every change of the plan's state, and looking through every outline of the catalogue: once per site.
        key = (site.lon, site.lat, tuple(sources))
        if self._map_covering is None or self._map_covering[0] != key:
            self._map_covering = (key, sources.get(tiles.best(sources, site.lon, site.lat)), tiles.covering(sources, site.lon, site.lat))
        best, found = self._map_covering[1:]
        if best:
            automatic['text'] = _('Automatic: {name}').format(name=tiles.display_name(best))
        row = lambda s: dict(key=s.key, text=tiles.display_name(s), tip='\n'.join(t for t in (s.credit(), tiles.display_licence(s)) if t))
        listed = {tiles.AUTO, tiles.NONE, *(s.key for s in found)}
        return dict(automatic=automatic, none=none, checked=self._maps.choice if self._maps.choice in listed else tiles.AUTO,
                    photos=[row(s) for s in found if s.imagery == 'photo'],
                    maps=[row(s) for s in found if s.imagery != 'photo'])

    preferencesRequested = Signal(str)

    @Slot()
    def refreshMapChoices(self):
        """Made again each time the menu opens: the site may have moved."""
        self.mapChanged.emit()

    @Property('QVariantList', constant=True)
    def veilChoices(self):
        return [dict(value=v, text=_('{n} %').format(n=number(100*v, 0)) if v else _('Not darkened'))
                for v in view_colours.VEILS]

    @Property('QVariantList', constant=True)
    def tools(self):
        return [dict(key=k, name=_(name)) for k, name in [('select', 'Select'), ('building', 'Building'),
                ('pitch', 'Free pitch'), ('ridge', 'Ridge'), ('subfield', 'Layout'), ('exclusion', 'Exclusion'),
                ('row', 'Row'), ('east_west', 'East-west'), ('prop', '3D object'), ('prop_line', 'Linear 3D object'),
                ('canopy', 'Parking canopy'), ('measure', 'Measure'), ('square', 'Square the corners'),
                ('string', 'Draw a string'), ('erase_string', 'Delete a string'),
                ('erase_inverter_strings', 'Delete an inverter and its strings'), ('erase_inverter', 'Delete an inverter')]]

    @Property(str, notify=overlayChanged)
    def measureText(self):
        """Length, area and the rest of what is selected, as the status bar of the Widgets says it."""
        return self._memoised('measureText', self._measure_text)

    def _measure_text(self):
        kind, oid = self.editor.selection
        if not kind or kind == 'site':
            return ''
        from meridiana.app.view import viewaids
        return viewaids.measure_text(viewaids.measure(self.session.project, self.session.good_results(), kind, oid))

    @Property(str, notify=overlayChanged)
    def selectionName(self):
        kind, oid = self.editor.selection
        thing = self.session.project.building(oid) if kind == 'building' else self.session.subfield(oid)
        return thing.name if thing else ''

    @Property('QVariantList', notify=overlayChanged)
    def targetBounds(self):
        return self._memoised('targetBounds', self._target_bounds)

    def _target_bounds(self):
        ring = self._selected_ring()
        if not ring:
            return self._bounds
        xs, ys = zip(*ring, strict=True)
        return [min(xs), -max(ys), max(xs)-min(xs), max(ys)-min(ys)]

    @Slot(float, float)
    def contextAt(self, x, y):
        self._context_coords = (float(x), float(y))     # «Copy the coordinates» (R487), with every tool
        if self._tool != 'select':
            self._overlays()
            self._menu_shown()
            return
        kind, oid, key = self.editor._anchored((x, y)) or self.editor.pick((x, y))
        if kind == 'pitch' and self.editor.selection != ('pitch', oid):
            kind, oid = 'building', oid.partition(':')[0]
        from .plan_menu import building_under, near_side
        with self._overlays_once():     # R598: the selection, the pointer and the menu's place drawn once, not thrice
            self.editor.select(kind or 'site', oid, key)
            self.pointer(x, y, 0, self._mpp)
            self._context_side = near_side(self, (x, y))
            self._context_host = building_under(self, (x, y))
            self._context_point = (float(x), float(y))      # where «Add a module» puts it
            self._overlays()
        self._menu_shown()

    @Property('QVariantList', notify=contextChanged)
    def contextItems(self):
        from .plan_menu import entries
        return self._memoised('contextItems', lambda: entries(self))

    def _menu_shown(self):
        """The menu of a right click made again only when its entries are others (R598: 70-130 ms of QML on Rho)."""
        if self.contextItems != self._menu:
            self._menu = self.contextItems
            self.contextChanged.emit()

    @Slot(float, float)
    def pointerScale(self, mpp, bearing):
        self._mpp = mpp
        self._view_bearing = bearing
        self.editor.view_bearing = bearing
        self.editor.pick_reach = 6*mpp
        self.drawing.metres_per_pixel = mpp

    @Slot(str)
    def contextCommand(self, name):
        kind, oid = self.editor.selection
        if name == 'relayout' and kind == 'subfield' and self.session.subfield(oid).manual:
            self._relayout_target = oid
            self.relayoutRequested.emit(_('Lay again automatically'), layout_commands.relayout_question())
        elif name in ('append', 'explode', 'turn') and kind == 'row':
            self._run(lambda: self.editor.apply_command(dict(type='row_'+name, oid=oid)))
        elif name == 'duplicate':
            made = []
            self.session.edit(_('Duplicate'), lambda p: made.append(p.duplicate(kind, oid)))
            if made:
                self.editor.select(kind, made[0])
                self._overlays()
        else:
            from .plan_menu import execute
            self._run(lambda: execute(self, name))

    # Daniel 21/11/2026: a field drawn too long by mistake, 5635 modules on 1,5 km, froze the window. Past
    # CONFIRM_MODULES the lay asks first; a sub-field drawn as modules is then laid by a job (app/lay_job.py), in the
    # bar with its Cancel, and Esc stops it.

    def _ask_first(self, command):
        """Whether `command` lays more than CONFIRM_MODULES modules: then it is kept and the question asked."""
        if command.get('type') not in ('row', 'polygon'):
            return False
        count = self.drawing.lay_count(command)
        if count <= CONFIRM_MODULES:
            return False
        if command['type'] == 'row':
            (ax, ay), (bx, by) = command['start'], command['end']
            span = math.hypot(bx - ax, by - ay)
        else:
            ring = command['ring']
            span = max(math.hypot(b[0] - a[0], b[1] - a[1]) for a in ring for b in ring)
        length = (_('{n} km').format(n=number(span / 1000, 1)) if span >= 1000 else
                  _('{v} m').format(v=number(span, 0)))
        self._pending_lay = command
        self.relayoutRequested.emit(_('Lay the modules'),
            _('You are about to lay {n} modules over {length}: go on?').format(
                n=number(count, 0, grouping=True), length=length))
        return True

    def _lay_big(self, command):
        """The lay asked for and confirmed: a row at once, a sub-field as a job of the window's center (none in the
        tests' plan: at once too)."""
        center = self._center() if command['type'] == 'polygon' else None
        if center is None:
            self._apply_now(command)
            return
        from meridiana.app import lay_job
        self._lay_cancel()
        self._lay_handle = center.submit(
            lay_job.KIND, lay_job.request(self.session.photo(), command['ring']), slot='lay_modules',
            on_done=lambda result, stale, c=command: self._lay_came(c, result),
            on_failed=lambda kind, message: self._lay_failed(message))
        self.layingChanged.emit()

    def _center(self):
        found = getattr(self, 'center', None)
        return found() if callable(found) else found

    def _lay_came(self, command, result):
        self._lay_handle = None
        self.layingChanged.emit()
        if self._closed:
            return
        spec = dict(command.get('spec') or {}, laid=result)
        self._apply_now(dict(command, ring=result['drawn'], spec=spec))

    def _apply_now(self, command):
        """A command of the drawing applied by the editor whatever the tool in hand now, its error said."""
        def operation():
            self.editor.apply_command(command)
            if self.editor.last_error:
                raise ValueError(self.editor.last_error)
            return []
        self._run(operation)

    def _lay_failed(self, message):
        self._lay_handle = None
        self.layingChanged.emit()
        self.notice.emit(message)

    def _lay_cancel(self):
        """Esc or a new lay: the job in hand stopped, nothing laid."""
        handle = getattr(self, '_lay_handle', None)
        self._lay_handle = None
        if handle is not None and handle.active:
            center = self._center()
            if center is not None:
                center.cancel(handle)
            self.notice.emit(_('The modules were not laid.'))
            self.layingChanged.emit()
            return True
        return False

    @Property(bool, notify=layingChanged)
    def laying(self):
        """A large lay in hand (app/lay_job.py): the plan says so and Esc stops it."""
        handle = getattr(self, '_lay_handle', None)
        return bool(handle is not None and handle.active)

    @Slot(bool)
    def confirmRelayout(self, accepted):
        pending = getattr(self, '_pending_lay', None)
        if pending is not None:
            self._pending_lay = None
            if accepted:
                self._lay_big(pending)
            return
        oid = getattr(self, '_relayout_target', '')
        self._relayout_target = ''
        if accepted and self.session.subfield(oid) is not None:
            from meridiana.core.layout import manual
            self._run(lambda: self.session.edit(_('Lay again automatically'), manual.relayout(self.session.project, oid)))

    @Slot(str)
    def rename(self, name):
        kind, oid = self.editor.selection
        if name.strip() and kind in ('building', 'subfield'):
            def change(project):
                thing = project.building(oid) if kind == 'building' else next(s for s in project.subfields if s.id == oid)
                thing.name = name.strip()
            self.session.edit(_('Rename'), change)

    @Slot(str)
    def setNavigation(self, style):
        chosen = navigation.STYLES.get(style, navigation.STYLES['autocad'])
        buttons, mods = {'left': 1, 'right': 2, 'middle': 4}, {'ctrl': 1, 'shift': 2, 'alt': 4}
        self._nav = [dict(action=action, buttons=sum(buttons[b] for b in bs), mods=sum(mods.get(m, 0) for m in ms))
                     for action in ('pan', 'orbit', 'zoom') for bs, ms in getattr(chosen, action)]
        self._navigation_style = {
            name: [[sorted(bs), sorted(ms)] for bs, ms in getattr(chosen, name)]
            for name in ('pan', 'orbit', 'zoom', 'select')}
        self._navigation_style.update({name: getattr(chosen, name)
                                       for name in ('middle_click', 'middle_double', 'right_click')})
        self.navigationChanged.emit()

    def _changed(self, topics):
        if self._closed:
            return
        if self._maps and topics & {'project:privacy', 'project:site', 'restored', 'file'}:
            self._sync_map_access()
        if 'file' in topics:
            self.measuring.project_replaced()
            self._module_tips = {}
        if any(t.startswith('layout:') for t in topics) or topics & {
                'project:geometry', 'project:subfields', 'project:site', 'project:underlays', 'project:variants', 'restored', 'file'}:
            self.refresh(overlays=not self._answering())
            if self.shadow_scheduler.options is not None and topics & {'project:geometry', 'restored', 'file'}:
                self.shadow_scheduler.request(self.shadow_scheduler.options)
        elif not (self._running and topics == {'selection'}):      # _run draws them once at its end
            if self._maps and 'project:privacy' in topics:
                self.refresh_map_access()
            if 'project:energy' in topics:
                # R732: the strings changed by a command (a proposal, «Choose automatically», an undo): their scene is
                # made off the window as a new scale's (R706); the plan keeps the one it has until it comes
                self._scene_elsewhere()
            self._overlays()
        if topics & {'project:text', 'project:subfields', 'project:energy', 'file'}:
            self._module_tips_revision += 1
            self.tipsChanged.emit()
        if 'project:text' in topics:
            self._site_mark()                                   # a rename: the site's mark says the new name

    def module_outlines(self):
        if not self._module_paths:
            self._module_paths = {(m['oid'], m['key']): plan_wiring.outline(m['points'])
                                  for m in self._scene['modules'] if m['points']}
        return self._module_paths

    def _light_modules(self, chosen, width, alpha):
        """The modules lit as native paths, joined from the path each module has once per layout: a selection of thousands
        costs a join, not a list of thousands of objects there and back through QML (R419)."""
        outlines = self.module_outlines() if chosen else {}
        paths = [outlines[key] for key in chosen if key in outlines]
        self._lit = [key for key in chosen if key in self._module_paths], width, alpha
        self._module_highlights = None
        halo, line = lit_pens(view_colours.kind_colour('module'), width, alpha)
        halo['fill'] = theme_colors.qt_hex(halo['fill'])
        self._module_highlight_paths = [dict(style, path=' '.join(paths[start:start + plan_wiring.PATHS_EACH]))
                                        for style in (halo, line) for start in range(0, len(paths), plan_wiring.PATHS_EACH)]

    def _lit_objects(self):
        keys, width, alpha = self._lit if self._lit else ([], 0, 0)
        by = {(m['oid'], m['key']): m for m in self._scene['modules']} if keys else {}
        pens = lit_pens(view_colours.kind_colour('module'), width, alpha)
        return [{**by[key], 'closed': True, **pen} for key in keys for pen in pens]

    def _answering(self):
        """R547: a change of the modules is being shown first (session._answer_first): the overlays (strings, wiring,
        grips: 100 ms on Rho) are drawn after the frame that shows the modules, with the other views."""
        if self.session.later is None or getattr(self.session, '_waiting', None) is None:
            # R598: told of a layout in a piece of the window's turns, the overlays are a piece of their own
            pieces = getattr(self.session, 'pieces', None)
            if pieces is not None and getattr(self.session, 'spreading', False):
                pieces('plan.overlays', self._overlays)
                return True
            return False
        self.session.later(self._overlays)
        return True

    def refresh(self, overlays=True):
        if self._maps:
            self._sync_map_access()
        self.editor.set_results(self.session.good_results())
        self.drawing.set_project(self.session.project)
        self.drawing.set_results(self.session.good_results())
        self.measuring.refresh()
        was = self._scene if isinstance(getattr(self, '_scene', None), dict) else {}
        results = self.session.good_results()
        offer = self.session.plan_drawing
        drawing = None
        if offer is not None:
            previous, drawing = offer
            if len(previous) != len(results) or any(previous.get(sid) is not r for sid, r in results.items()):
                self.session.plan_drawing = drawing = None
        self._scene = scene_of(self.session.project, results, drawing)
        objects = self._scene['objects'] != was.get('objects')     # R598: a Canc changes the modules, not these
        modules = self._scene['modules'] != was.get('modules')
        if was.get('modules') and modules and moved(was['modules'], self._scene['modules']):
            self.modulesMoved.emit()
        if objects:
            self._objects = qml_objects(self._scene['objects'])
            self._outline_dashes = None
        if modules:
            self._module_paths = drawing.outlines if drawing else {}
            self._modules = None
            self._module_bounds = drawing.bounds if drawing else None
            self._module_geometry_paths = drawing.paths if drawing else None
            self._row_paths = drawing.rows if drawing else None
            if (not self._module_rows and self.session.pieces is not None
                    and len(self._scene['modules']) >= ELSEWHERE_MODULES):
                self._module_rows = {name: RowsModel(self._row_index, self) for name in ('geometry', 'rows')}
            if self._module_rows:
                for name, paths in (('geometry', self.moduleGeometryPaths), ('rows', self.rowPaths)):
                    self._draw_rows(self._module_rows[name], paths, f'plan.modules.{name}', keep_slicing=True)
        self._bounds = drawing_bounds(self._scene)
        self._site_mark()
        self._move_snapper.set_references(self._scene['segments'])
        if self._maps:
            self._maps.configure(underlays=self.session.project.underlays)
            self._keep_area()
        self.sceneChanged.emit()
        if objects:
            self.objectsChanged.emit()
        if modules:
            self.modulesChanged.emit()
        if overlays:
            self._overlays()

    def use_map_config(self, cfg):
        self._map_cfg = cfg
        self.refresh_map_access()

    def refresh_map_access(self):
        if self._maps and not self._closed:
            self._maps.configure()
            self._keep_area()

    def _sync_map_access(self):
        """Read the live project and preferences even in listeners that run before this controller."""
        if self._closed:
            return
        project = self.session.project
        configured = self._map_cfg is not None and self._map_cfg.network_tiles
        from .plan_maps import map_block
        reason = map_block(project, configured)
        site = (project.site.lat, project.site.lon)
        origin = self._maps.state.origin
        moved = site != (origin.lat, origin.lon)
        replaced = project is not self._map_project
        self._map_project = project
        changed = self._maps.set_access(reason, geo.Origin(*site) if moved else origin, replaced=replaced)
        if self._source_editor and changed:
            self._source_editor.reset_transport(site, reason)

    def _keep_area(self):
        """R516: once the project has its site, the orthophoto of the drawing and around it kept for the plan
        without network (MapController.keepArea; the drawing's bounds are in the scene's metres, minus North)."""
        site = self.session.project.site
        if not self._maps or not (site.address or (site.lat, site.lon) != (model.Site.lat, model.Site.lon)):
            return
        x, y, w, h = self._bounds
        self._maps.keepArea((x, -(y + h), x + w, -y))

    def _run(self, operation):
        self._error = ''
        self._running = True
        try:
            commands = operation() or []
            if self._tool not in EDIT_TOOLS:
                for command in commands:
                    if command.get('type') == 'tool':
                        self.setTool(command['tool'])
                    elif self._ask_first(command):
                        continue
                    else:
                        self.editor.apply_command(command)
                        if self.editor.last_error:
                            if command["type"] == "ridge":
                                self.drawing.points = command["points"]
                                self.drawing.ridge_height = command["height"]
                                self.drawing.error = self.editor.last_error
                            raise ValueError(self.editor.last_error)
            machine = self.editor if self._tool in EDIT_TOOLS else self.drawing
            self._error = getattr(machine, 'last_error', getattr(machine, 'error', ''))
            if machine is self.editor:      # a double click closing a string, a gesture that ends: Select again
                self._tool = self.editor.tool
        except (ValueError, KeyError, IndexError, TypeError) as error:
            self._error = str(error)
        finally:
            self._running = False
        self._overlays()
        state = (self._tool, self._error, self.hint, self.preview, self.hotGrip, getattr(self.editor, 'notice', ''),
                 self.editor.swept_things, self.editor.chosen_string)
        if not self._moving or state != self._state_key:
            self._state_key = state
            self.stateChanged.emit()

    @Slot(str)
    def setTool(self, tool):
        self.calls['tool'] += 1
        if self._tool == MEASURE and tool != MEASURE:
            self._measure.leave()           # the measurement in hand is kept from two points, the others stay
        self._side = None
        self._tool = tool
        self._error = ''
        self.editor.set_tool(tool if tool in EDIT_TOOLS else 'select')
        self.drawing.set_tool(tool if tool not in EDIT_TOOLS and tool != MEASURE else 'select')
        if tool in EDIT_TOOLS:
            self._tool = self.editor.tool
        self._overlays()
        self.stateChanged.emit()

    @Slot(str, 'QVariantMap')
    def activateTool(self, tool, options):
        """The shell's split buttons supply prop kinds and canopy dimensions here."""
        self.setTool(tool)
        if tool not in EDIT_TOOLS and tool != MEASURE:
            self.drawing.set_tool(tool, **options)
            self._overlays()
            self.stateChanged.emit()

    @Slot(str, float, float)
    def startGrip(self, grip, x, y):
        self.editor.start_grip(grip, (x, y))
        self._tool = self.editor.tool
        self._overlays()
        self.stateChanged.emit()

    @Slot(str)
    def setPhase(self, phase):
        # A phase alone changes visibility and picking rules, not the plan's geometry.
        # Retire a live gesture as before, but keep an idle selection's native paths.
        selection = self.editor.selection
        before = self.phase, self.clickKinds, self.hint, self.stringsVisible
        dirty = (bool(self._error) or self._tool != 'select' or self._side is not None or self.editor.gesture is not None
                 or bool(self.editor.preview or self.editor.swept or self.editor.swept_things)
                 or self.editor.draft is not None or self.editor.side is not None
                 or self.drawing.tool != 'select' or bool(self.drawing.points))
        self.editor.set_phase(phase)
        if dirty or self.editor.selection != selection:
            self.setTool('select')
        else:
            if before[1] != self.clickKinds:
                self.pickingChanged.emit()
            if before[2] != self.hint:
                self.hintChanged.emit()
            if before[3] != self.stringsVisible:
                self.stringsVisibleChanged.emit()
        if before[0] != self.phase:
            self.phaseChanged.emit()

    @Property(bool, notify=stringsVisibleChanged)
    def stringsVisible(self):
        return self.editor.phase == 'plant' or self._show_strings

    @Property(bool, notify=stateChanged)
    def snapsEnabled(self):
        return self.editor.snaps_on

    @Property(bool, notify=stateChanged)
    def orthoEnabled(self):
        # one setting for drawing and measuring (Daniel, 14/11/2026): the sides square to the first one while
        # drawing, the 15° guides of the ruler while measuring, in the plan and in the 3D view
        return self.drawing.orthogonal

    @Slot(str)
    def viewAction(self, action):
        if action == 'strings':
            self._show_strings = not self._show_strings
            self._overlays()
        elif action == 'snaps':
            self.editor.snaps_on = self.drawing.snaps_on = not self.editor.snaps_on
        elif action == 'ortho':
            self.drawing.orthogonal = not self.drawing.orthogonal
            self._measure.setPolar(self.drawing.orthogonal)
        elif action == 'view_align':
            self.pickAnyEdge('align')
        else:
            self.viewCommand.emit(action)
        self.stateChanged.emit()

    @Slot(bool)
    def setRectangle(self, on):
        self.drawing.set_rectangle(on)
        self.stateChanged.emit()

    @Slot(float, float, int)
    def click(self, x, y, bits=0):
        self.calls['click'] += 1
        if self.placer.active:
            if not self.placer.asking:
                self.placer.move((x, y), modifiers(bits), self._mpp, self.session.project)
                self._lay()
            return
        if self.collector.active:
            result = self.collector.click((x, y), self._mpp)
            if result:
                if result['type'] == 'points':
                    self.pointsPicked.emit(result['purpose'], result['points'])
                else:
                    self.edgePicked.emit(result['purpose'], result['kind'], result['oid'], result['side'])
                    if result['purpose'] == 'align':
                        self.alignRequested.emit(result['angle'])
            self._overlays()
            self.stateChanged.emit()
            return
        if self._tool == 'select':
            self.measuring.let_go()         # a click on a measure's pill is the pill's (MeasureLayer.qml)
        if self._tool == 'select' and not bits:
            # A cosmetic outline remains clickable just outside the polygon.
            # Preserve its selection before the following double click opens a side.
            ring = self.selectedRing
            if (ring and sides.nearest(ring, (x, y), 6*self._mpp) is not None
                    and self.editor.pick((x, y))[0] in ('', 'site')):
                return
        if self._tool == MEASURE:
            self.measuring.click(x, y, bits, self._mpp)
            return
        if self._tool in PLACE_TOOLS and not self.drawing.points:
            # R554 (Daniel 08/11): with the tool «3D object» a click on an object already placed takes it instead of
            # placing another one on it; the tool stays, Esc ends it. A row or a line already started goes on.
            hit = next(self.editor._hits((x, y), frozenset({'prop'})), None)
            if hit is not None:
                self.editor.select('prop', hit[1])
                self._overlays()
                self.stateChanged.emit()
                return
        machine = self.editor if self._tool in EDIT_TOOLS else self.drawing
        p = self._snapped_move((x, y), modifiers(bits)) if self._tool in ('move', 'rotate') else (x, y)
        self._run(lambda: machine.click(p, modifiers(bits)))
        if machine is self.editor and self._tool != self.editor.tool:     # a paste done gives Select back
            self._tool = self.editor.tool
            self._overlays()
            self.stateChanged.emit()

    @Slot(float, float, int)
    def doubleClick(self, x, y, bits=0):
        self.calls['doubleClick'] += 1
        if self._tool == MEASURE:
            self.measuring.double_click(x, y, bits, self._mpp)
            return
        if self._tool == 'select' and self.editor.pick((x, y))[0] == 'module':
            self._run(lambda: self.editor.double_click((x, y), modifiers(bits)))
            return
        ring = self.selectedRing
        side = sides.nearest(ring, (x, y), 14*self._mpp) if ring else None
        if side is not None and self._tool == 'select':
            self.editSide(side)
            return
        if self._tool not in EDIT_TOOLS:
            self._run(lambda: self.drawing.double_click((x, y), modifiers(bits)))
        else:
            self._run(lambda: self.editor.double_click((x, y), modifiers(bits)))

    @Slot(float, float, int, float)
    def pointer(self, x, y, bits, mpp):
        self.calls['pointer'] += 1
        self._mpp = mpp
        self.drawing.metres_per_pixel = mpp
        self.editor.pick_reach = 6*mpp
        if self.placer.active:
            self.placer.snaps_on = self.editor.snaps_on
            if self.placer.move((x, y), modifiers(bits), mpp, self.session.project):
                self._overlays()
                self.stateChanged.emit()
            return
        if self.collector.active:
            def lit(hover):
                return hover and (hover[0], hover[1], hover[3])
            before = lit(self.collector.hover)
            self.collector.move((x, y), mpp)
            if lit(self.collector.hover) != before:
                self._overlays()            # the lit side changed: not at every step of the pointer
            return
        if self._tool == MEASURE:
            self.measuring.pointer(x, y, bits, mpp)
            return
        machine = self.editor if self._tool in EDIT_TOOLS else self.drawing
        p = self._snapped_move((x, y), modifiers(bits)) if self._tool in ('move', 'rotate') else (x, y)
        self._moving = True          # R496: a move that changes nothing the plan draws stays silent
        try:
            self._run(lambda: machine.move(p, modifiers(bits)))
        finally:
            self._moving = False

    def _snapped_move(self, point, mods):
        gesture = self.editor.gesture
        if gesture is not None and gesture.mode == 'rotate':
            return point
        chain = [gesture.base] if gesture is not None and gesture.base is not None else []
        free = not self.editor.snaps_on or 'ctrl' in mods
        hit = self._move_snapper.snap(point, chain, self._mpp, free=free)
        # Exact object snaps and typed lengths take precedence over the metre grid.
        if not chain or gesture.typing or free or hit.kind not in ('free', 'direction'):
            return hit.point
        size = gizmo.step('move', mods, self.editor.snaps_on)
        return tuple(base + gizmo.stepped(x-base, size) for x, base in zip(hit.point, gesture.base, strict=True))

    @Slot(float, float, int)
    def drag(self, x, y, bits):
        self.calls['drag'] += 1
        self._run(lambda: self.editor.drag((x, y), modifiers(bits)))

    @Slot('QVariantMap')
    def configureMaps(self, options):
        if not self._maps:
            return
        if 'offline' in options:
            self._maps.configure(offline=bool(options['offline']))
            self._keep_area()
        if 'sources' in options:
            self._maps.configure(custom_sources=options['sources'])
        if 'source' in options:
            self._maps.setSource(options['source'])
        if 'veil' in options:
            self._maps.setVeil(float(options['veil']))
        if 'sources' in options or 'source' in options:
            self._keep_area()
            if self._source_editor:
                self._source_editor.load_preferences(self._maps.choice, options.get('sources', self._source_editor._custom))
            self.mapChanged.emit()

    @Slot()
    def allowProjectMaps(self):
        """Explicit opt-in from the plan, undoable just like the check in Site properties."""
        if self._maps and self._maps.blocked_by == 'project' and self.session.project.reserved:
            self.session.edit(_('Allow maps for this project'),
                              lambda p: setattr(p, 'network_consent', p.consent_for('tiles', True)))

    @Slot('QVariantMap')
    def chooseMapOptions(self, options):
        self.configureMaps(options)
        self.mapPreferencesChanged.emit(options)

    @Slot(str, str, int)
    def key(self, key, text='', bits=0):
        self.calls['key'] += 1
        mods = modifiers(bits)
        if key in ('F3', 'F8') or key == 'W' and not mods:
            self.viewAction({'F3': 'snaps', 'F8': 'ortho', 'W': 'strings'}[key])
            return
        if key == 'Escape' and self._lay_cancel():
            return
        if self.placer.active:
            self._placing_key(key, mods)
            return
        if self.collector.active:
            self.collector.key(key)
            self._overlays()
            self.stateChanged.emit()
            return
        if self._tool == MEASURE and self.measuring.key(key, text, bits) or self.measuring.chosen_key(key, mods):
            return
        if key == 'A' and not mods:
            self.pickAnyEdge('align')
            return
        if 'ctrl' in mods and key in ('Z', 'Y'):
            undo = self.session.undo
            (undo.redo if key == 'Y' or 'shift' in mods else undo.undo)()
            return
        keys = {'V': 'select', 'B': 'building', 'P': 'pitch', 'C': 'ridge', 'S': 'subfield',
                'X': 'exclusion', 'O': 'prop', 'L': 'row', 'M': 'move', 'D': 'measure', 'Q': 'square'}
        if not mods and self._tool == 'select' and key in keys:
            self.setTool(keys[key])
            return
        if self._tool == MEASURE:
            return              # the plan's keys above (align, undo) stay; the drawing's are not Measure's
        machine = self.editor if self._tool in EDIT_TOOLS else self.drawing
        self._run(lambda: machine.key(key, text, mods))     # it ends with the overlays and the state (R598: once)
        if machine is self.editor:
            self._tool = self.editor.tool
        if getattr(machine, 'tool', self._tool) == 'select' and self._tool != 'select':
            self.setTool('select')

    # R454: the «Place» mode of an imported IFC model (plan_place.Placer, meridiana.app.exchange.ifc_place)

    def placeModel(self, plan, place=None, follow=True, name=''):
        """Begin placing the model `plan` (ifc_import.Plan, not yet in the project): its outlines follow the pointer
        (`follow`) or stand where the import put them until Enter."""
        self.collector.cancel()
        self.setTool('select')
        self.placer.start(plan, place, follow, name)
        # R561: the model's true geometry for the 3D read ahead while it is being placed, not after the click
        context = (getattr(plan, 'reference', None) or {}).get('context') or {}
        if context.get('mesh'):
            from .scene_context import preload
            preload(context['mesh'], context.get('skip') or ())
        self._error = ''
        self._overlays()
        self.stateChanged.emit()
        self.placingChanged.emit()

    def _placing_key(self, key, mods):
        placer = self.placer
        placer.error = ''
        if placer.asking:
            if key == 'Escape':
                placer.asking = []
        elif key == 'Escape':
            placer.cancel()
            self.notice.emit(_('The IFC model was not imported.'))
        elif key == 'Enter':
            self._lay()
            return
        elif key == 'R':
            placer.turn(1, mods)
        elif key == 'M' and not mods:
            placer.follow = not placer.follow
        elif key == 'C' and not mods:
            self.placingChanged.emit()
            self.coordinatesAsked.emit()
            return
        elif key in ('Left', 'Right', 'Up', 'Down'):
            placer.nudge(key, mods)
        else:
            return
        self._overlays()
        self.stateChanged.emit()
        self.placingChanged.emit()

    @Slot(float, int)
    def placeWheel(self, steps, bits=0):
        """The wheel held with Shift while placing: a notch turns the model by a step (15 degrees, 5 with Ctrl)."""
        if not self.placer.active or self.placer.asking or not steps:
            return
        self.placer.turn(1 if steps > 0 else -1, modifiers(bits) - {'shift'})
        self._overlays()
        self.stateChanged.emit()

    def _lay(self):
        """Click or Enter while placing: laid at once, or the question when it falls on buildings already drawn."""
        from meridiana.app.exchange import ifc_import, ifc_place
        placer = self.placer
        out = placer.placed()
        why = ifc_import.problem(out)
        if why:
            placer.error = why
            self.stateChanged.emit()
            return
        under = ifc_place.overlaps(self.session.project, out)
        if under:
            placer.asking = under
            names = ', '.join(f'«{self.session.project.building(i).name}»' for i in under)
            self.placeAsked.emit(_('The model falls on a building'), _(
                "The model falls on {names}. Replace: the building drawn goes, the sub-fields drawn on it go to the "
                "model's roof under them. Keep both: the model is added over it. Beside: the model is laid next to it. "
                "Ctrl+Z takes back the whole import.").format(names=names))
            self.stateChanged.emit()
            self.placingChanged.emit()
            return
        self._commit_placing(())

    @Slot(str)
    def placeAnswer(self, choice):
        """«replace», «keep», «beside» or «back» (go on placing)."""
        from meridiana.app.exchange import ifc_place
        placer = self.placer
        if not placer.active or not placer.asking:
            return
        under, placer.asking = placer.asking, []
        if choice == 'replace':
            self._commit_placing(under)
        elif choice == 'keep':
            self._commit_placing(())
        elif choice == 'beside':
            placer.pl = ifc_place.beside(self.session.project, placer.plan, placer.pl, under)
            placer.follow = False
            self._commit_placing(())
        else:
            self._overlays()
            self.stateChanged.emit()
            self.placingChanged.emit()

    def _commit_placing(self, replace):
        from meridiana.app.exchange import ifc_place
        placer = self.placer
        plan, pl, ids = placer.plan, placer.pl, []
        try:
            # R598, passo 2: the views of a model's bodies told a piece each on the window's turns, the body chosen
            # with them (DialogsBackend._add_model); the plan's own overlays and the window's notice once they have
            self.session.edit(_('Import an IFC model'),
                              lambda p: ids.extend(ifc_place.apply(p, plan, pl, replace=replace)), spread=True)
        except ValueError as error:
            placer.error = str(error)
            self.stateChanged.emit()
            return
        placer.cancel()
        if ids:
            self.editor.select('building', ids[0], spread=True)
        self.stateChanged.emit()
        self.placingChanged.emit()
        self.session.after_told(lambda: self._placed(list(ids)))

    def _placed(self, ids):
        if not self._closed:
            self._overlays()
            self.modelImported.emit(ids)

    @Property('QVariantMap', notify=placingChanged)
    def placing(self):
        """What the window shows while placing: whether, the question, the coordinates now in each system, the file's
        proposal and the words of the window of the coordinates."""
        from meridiana.app.exchange import ifc_place
        placer = self.placer
        if not placer.active:
            return {'active': False}
        project = self.session.project
        values = {k: ifc_place.values(project, placer.pl, placer.plan, k, placer.place) for k in ifc_place.SYSTEMS}
        offer = ifc_place.proposal(project, placer.place)

        def shown(system, v):
            places = 8 if system == 'latlon' else 3
            return {'a': number(v['a'], places), 'b': number(v['b'], places), 'turn': number(v['turn'], 3),
                    'zone': v.get('zone', '')}
        return {
            'active': True, 'follow': placer.follow, 'asking': bool(placer.asking), 'name': placer.name,
            'values': {k: shown(k, v) for k, v in values.items()},
            'proposal': None if offer is None else {'system': offer['system'], 'text': offer['text'],
                                                    **shown(offer['system'], offer)},
            'systems': [{'value': 'utm', 'text': _('UTM, zone {zone} (m)').format(zone=values['utm']['zone'])},
                        {'value': 'latlon', 'text': _('Latitude and longitude (degrees)')},
                        {'value': 'local', 'text': _('Metres East and North of the site')}],
            'labels': {'utm': [_('East'), _('North')], 'latlon': [_('Latitude'), _('Longitude')],
                       'local': [_('East'), _('North')]},
            'texts': {'title': _('Coordinates of the model'),
                      'turn': _("Turn from the file's axes to the north (degrees, anticlockwise)"),
                      'point': _("The point is the origin of the IFC file (its 0, 0), as its georeferencing gives it."),
                      'useFile': _("Use the file's place"), 'place': _('Put it there'), 'cancel': _('Cancel'),
                      'replace': _('Replace'), 'keep': _('Keep both'), 'beside': _('Beside'),
                      'back': _('Go on placing')},
        }

    def _coordinates(self, system, a, b, turn):
        from meridiana.app.exchange import ifc_place
        from meridiana.core.geometry.measure import parse_length
        values = [parse_length(str(v).replace('°', '')) for v in (a, b, turn)]
        if any(v is None for v in values):
            raise ValueError(_('Write a number in each field.'))
        placer = self.placer
        return ifc_place.from_values(self.session.project, placer.plan, placer.pl, system, *values, place=placer.place)

    @Slot(str, str, str, str, result='QVariantMap')
    def checkCoordinates(self, system, a, b, turn):
        """What the window of the coordinates says under its fields: the distance from the site, the warning beyond
        FAR_KM, or what is wrong."""
        from meridiana.app.exchange import ifc_place
        if not self.placer.active:
            return {'ok': False, 'text': '', 'warning': False}
        try:
            pl = self._coordinates(system, a, b, turn)
        except ValueError as error:
            return {'ok': False, 'text': str(error), 'warning': True}
        far = ifc_place.far(self.placer.plan, pl)
        km = ifc_place.distance_km(self.placer.plan, pl)
        return {'ok': True, 'warning': bool(far),
                'text': far or _("The model would stand {km} km from the project's site.").format(
                    km=number(km, 3 if km < 1 else 2))}

    @Slot(str, str, str, str, result=bool)
    def placeCoordinates(self, system, a, b, turn):
        """The model moved to the coordinates: it stands there, the mouse no longer moves it, Enter lays it."""
        if not self.placer.active:
            return False
        try:
            self.placer.pl = self._coordinates(system, a, b, turn)
        except ValueError as error:
            self.placer.error = str(error)
            self.stateChanged.emit()
            return False
        self.placer.follow = False
        self.placer.error = ''
        self._overlays()
        self.stateChanged.emit()
        self.placingChanged.emit()
        return True

    @Slot(str)
    def releaseKey(self, key):
        if key == 'Shift':
            self.drawing.lock_direction = None
        if self._tool == MEASURE:
            self._measure.release(key)

    @Slot('QVariantList', str, int)
    def sweep(self, ring, kind, bits):
        self.calls['sweep'] += 1
        self._run(lambda: self.editor.select_area(ring, kind, modifiers(bits)))

    @Property('QVariantList', notify=overlayChanged)
    def ridgeGrips(self):
        # Keep the outline a ring: a ridge must never become an extra wall or a side label.
        return self._memoised('ridgeGrips', self._ridge_grips)

    def _ridge_grips(self):
        kind, oid = self.editor.selection[:2]
        if (self._tool != 'select' or kind not in ('building', 'pitch') or kind not in self.editor.selectable()
                or self.session.selected_many() or self.editor.selected_module[0]):
            return []
        b = self.session.project.building(roof_vertices.owner_of(kind, oid))
        return [dict(index=i, x=h.x, y=h.y, z=h.z) for i, h in roof_vertices.ridge_handles(b).items()]

    @Slot(int, float, float)
    def moveRidge(self, index, x, y):
        if any(g['index'] == index for g in self.ridgeGrips):
            self._apply_now(dict(type='ridge_vertex', index=index, point=(x, y)))

    @Slot(int, float, float)
    def vertex(self, index, x, y):
        self.calls['vertex'] += 1
        self._run(lambda: self.editor.move_vertex(index, (x, y)))

    # R356 (Daniel 08/11/2026): more corners of a building, a sub-field or an exclusion chosen and moved together, by
    # the rule of the selection (R529): a click starts again, Shift adds, Ctrl adds or takes away, a window takes them

    def _corner_key(self):
        kind, oid = self.editor.selection
        return kind, oid, len(self._grips)

    def _corner_pick(self) -> list:
        key, chosen = getattr(self, '_corners', (None, []))
        return list(chosen) if key == self._corner_key() and self._tool == 'select' else []

    def _set_corners(self, chosen):
        self._corners = (self._corner_key(), sorted({int(i) for i in chosen if 0 <= int(i) < len(self._grips)}))
        self.cornersChanged.emit()

    @Property('QVariantList', notify=cornersChanged)
    def chosenCorners(self):
        return self._corner_pick()

    @Slot(int, int, result=bool)
    def chooseCorner(self, index, bits):
        """A click on corner `index` with the modifiers `bits` (1 Ctrl, 2 Shift): False when it is a plain click on the
        only corner chosen, which then goes to what lies there (R529: the module in the corner of a sub-field)."""
        chosen = self._corner_pick()
        if bits & 1:
            chosen = sorted(set(chosen) ^ {index})
        elif bits & 2:
            chosen = sorted(set(chosen) | {index})
        elif chosen == [index]:
            return False
        else:
            chosen = [index]
        self._set_corners(chosen)
        return True

    @Slot('QVariantList', int)
    def chooseCorners(self, indices, bits):
        """The corners a window took: a plain window starts again, Shift adds, Ctrl takes away."""
        taken = {int(i) for i in indices}
        chosen = set(self._corner_pick())
        self._set_corners(chosen - taken if bits & 1 else chosen | taken if bits & 2 else taken)

    @Slot(float, float)
    def moveCorners(self, dx, dy):
        """Move the corners chosen by (dx, dy) metres, East and North: one undoable change."""
        chosen = self._corner_pick()
        if not chosen or not (dx or dy):
            return
        self.calls['vertex'] += 1
        self._last_corner_step = (dx, dy)
        self._run(lambda: self.editor.apply_command({'type': 'vertices', 'indices': chosen, 'delta': [dx, dy]}))
        self._set_corners(chosen)

    @Slot(str, result=bool)
    def cornersTyped(self, text):
        """The measure written for the corners chosen: «East; North» in metres, or one length along the last move
        (East when there is none). False when it is not a measure."""
        parts = [p for p in re.split(r'[;\s]+', text.strip()) if p]
        values = [move.parse(p) for p in parts]
        if not values or None in values or len(values) > 2:
            self._error = _('Write East; North in metres, or one length along the last move')
            self.stateChanged.emit()
            return False
        if len(values) == 2:
            dx, dy = values
        else:
            ex, ey = getattr(self, '_last_corner_step', (1.0, 0.0))
            norm = math.hypot(ex, ey) or 1.0
            dx, dy = values[0] * ex / norm, values[0] * ey / norm
        self.moveCorners(dx, dy)
        return True

    @Slot(float, float, int, float, result=QPointF)
    def snapVertex(self, x, y, bits, mpp):
        p = self._move_snapper.snap((x, y), [], mpp, free=bool(bits & 1) or not self.editor.snaps_on).point
        return QPointF(*p)

    @Slot(int, float, float, int, float, result=QPointF)
    def snapCorner(self, index, x, y, bits, mpp):
        """Where a corner being dragged goes: to a snap, but not to one that makes its own outline cross itself (a side
        of its own a few pixels away would refuse the drag at the release)."""
        point = self.snapVertex(x, y, bits, mpp)
        ring = [(g['x'], g['y']) for g in self._grips]
        if self.editor.selection[0] != 'prop' and 0 <= index < len(ring):
            ring[index] = (point.x(), point.y())
            if not Polygon(ring).is_valid:
                return QPointF(x, y)
        return point

    # a side dragged parallel to itself (R473; R445 phase B)

    @Slot(float, float, float, result=int)
    def sideAt(self, x, y, mpp):
        """The side of what is selected under the pointer, to drag; -1 where a corner is nearer or there is none."""
        if self._side is not None or self.collector.active:
            return -1
        return self.editor.side_at((x, y), 8 * mpp)

    @Slot(int, float, float)
    def beginSide(self, index, x, y):
        self.calls['beginSide'] = self.calls.get('beginSide', 0) + 1
        # a second press on the same side within the double-click time is the double click of R276: its length
        # and at the same place (R529: two clicks on two modules along the same side are two clicks)
        now = time.monotonic()
        last = getattr(self, '_side_press', None)
        self._side_press = (now, index, x, y)
        if (last is not None and last[1] == index and now - last[0] < 0.4
                and math.hypot(x - last[2], y - last[3]) <= 6 * self._mpp):
            self._side_press = None
            self._run(self.editor.cancel_side)
            self.doubleClick(x, y, 0)
            return
        self._run(lambda: self.editor.start_side(index, (x, y)))
        self._tool = self.editor.tool
        self._overlays()
        self.stateChanged.emit()

    @Slot(float, float, int)
    def dragSide(self, x, y, bits):
        p = (x, y) if bits & 1 or not self.editor.snaps_on else self._move_snapper.snap((x, y), [], self._mpp).point
        self._run(lambda: self.editor.move(p, modifiers(bits)))

    @Slot(float, float, int)
    def endSide(self, x, y, bits):
        p = (x, y) if bits & 1 or not self.editor.snaps_on else self._move_snapper.snap((x, y), [], self._mpp).point
        self._run(lambda: self.editor.end_side(p))
        self._tool = self.editor.tool
        self._overlays()
        self.stateChanged.emit()

    @Slot()
    def cancelSideDrag(self):
        if self.editor.side is None:
            return
        self._run(self.editor.cancel_side)
        self._tool = self.editor.tool
        self._overlays()
        self.stateChanged.emit()

    @Slot(int)
    def editSide(self, side):
        self._side = side
        ring = self._selected_ring()
        self._side_value = number(math.dist(ring[side], ring[(side + 1) % len(ring)])) if ring else ''
        self.stateChanged.emit()

    @Slot(str, result=bool)
    def commitSide(self, text):
        try:
            try:
                value = float(text.replace(',', '.'))
            except ValueError:
                raise ValueError(_('«{text}» is not a length in metres').format(text=text)) from None
            if not math.isfinite(value) or value <= 0:
                raise ValueError(_('Enter a positive length.'))
            self._run(lambda: self.editor.set_side_length(self._side, value))
            if not self._error:
                self._side = None
        except ValueError as error:
            self._error = str(error)
        self.stateChanged.emit()
        return self._side is None

    @Slot()
    def cancelSide(self):
        self._side = None
        self._error = ''
        self.stateChanged.emit()

    @Property(int, constant=True)
    def movingRest(self):
        """How long after the view has come to rest the collectors may run, in ms (viewMoving, the plan's own)."""
        return MOVING_REST_MS

    @Slot(bool)
    def viewMoving(self, moving):
        """The plan's view moves under the hand, or has come to rest (R706): Python's collector waits meanwhile and
        for MOVING_REST_MS after, so that a whole collection (125-165 ms with 10 000 modules) never falls in a
        gesture nor in the pause between two zooms (plan_jobs.still)."""
        from .plan_jobs import still
        if self._closed:
            return
        if self._moving_rest is None:
            from PySide6.QtCore import QTimer
            self._moving_rest = QTimer(self)
            self._moving_rest.setSingleShot(True)
            self._moving_rest.setInterval(MOVING_REST_MS)
            self._moving_rest.timeout.connect(self._moving_rested)
        if moving:
            self._moving_rest.stop()
            if not self._view_moving:
                self._view_moving = True
                still(True)
        elif self._view_moving:
            self._moving_rest.start()

    def _moving_rested(self):
        from .plan_jobs import still
        if self._view_moving:
            self._view_moving = False
            still(False)

    @Slot(float, float, float, float, float, float)
    def viewSettled(self, west, south, east, north, mpp, dpr):
        self.calls['viewSettled'] += 1
        scale_changed = mpp != self._mpp
        self._mpp = mpp
        self.drawing.metres_per_pixel = mpp
        self.editor.pick_reach = 6*mpp
        if self._maps:
            self._maps.updateView(west, south, east, north, mpp, dpr)
        if scale_changed and self.stringsVisible and self.editor.runs():
            # R541: the strings' lines and names are made again once the wheel stops (90-130 ms on Rho), not at
            # every notch a hand turns: the plan scales them meanwhile
            if self._scale_settle is None:
                from PySide6.QtCore import QTimer
                self._scale_settle = QTimer(self)
                self._scale_settle.setSingleShot(True)
                self._scale_settle.setInterval(SCALE_SETTLE_MS)
                self._scale_settle.timeout.connect(self._scale_settled)
            self._scale_settle.start()

    def _scale_settled(self):
        if self._closed or not self.stringsVisible:
            return
        options = self._wiring_options()
        if options is None or self.editor.wiring_kept(self._mpp, self._string_states):
            # the hand is drawing a string (its scene follows it here, as before), or the scene of this scale is
            # kept from the last time the view was here (study 56): nothing to make
            self._overlays()
            return
        # R706: the scene of the new scale is made off the window's thread; the plan keeps the one it has meanwhile
        self._scene_elsewhere(options)

    def _scene_elsewhere(self, options=None):
        """The strings' scene made off the window's thread (WiringScheduler); `_scene_made` draws it. Nothing while the
        hand draws a string (no options: its scene follows it here) or while the strings are not shown."""
        if options is None:
            options = self._wiring_options()
            # (R483: the strings' layers are built whatever the phase, so hidden strings are made off the window too)
            if (options is None or len(getattr(self, '_scene', {}).get('modules', ())) < ELSEWHERE_MODULES
                    or self.editor.wiring_kept(self._mpp, self._string_states)):
                # the hand draws, a small plant (made here at once, a few ms), or the scene
                # in hand is still the one
                return
        if self._wiring_jobs is None:
            from PySide6.QtCore import QTimer
            from .plan_jobs import WiringScheduler
            self._wiring_jobs = WiringScheduler(self.session, self)
            self._wiring_jobs.made.connect(self._scene_made)
            # the scenes kept give back what the budget no longer allows, the plan at rest too
            self._kept_trim = QTimer(self)
            self._kept_trim.setInterval(KEPT_TRIM_MS)
            self._kept_trim.timeout.connect(self.editor.trim_wiring)
            self._kept_trim.start()
        self.editor.scene_coming = True
        self._wiring_jobs.request(options)

    def _scene_made(self):
        self.editor.scene_coming = False
        if self._closed or (not self.stringsVisible and self.session.wiring_offer is None):
            return
        if self.session.pieces is None:
            self._overlays()
        else:
            self.session.pieces('plan.overlays', self._overlays, False)

    def _selected_ring(self):
        # Asked up to five times per overlay (the highlight, the labels, the grips, the bounds, the ring shown): a
        # row's ring is the rotated hull of its modules' corners, found once (R465).
        return self._memoised('_selected_ring', self._find_selected_ring)

    def _find_selected_ring(self):
        kind, oid = self.editor.selection[:2]
        if kind == 'row':
            from shapely.geometry import MultiPoint
            sfid, _, rid = oid.partition('/')
            points = [(x, -y) for m in self._scene['modules'] if m['oid'] == sfid and m['rid'] == rid
                      for x, y in m['points']]
            hull = MultiPoint(points).minimum_rotated_rectangle if points else None
            return list(hull.exterior.coords)[:-1] if hull is not None and hull.geom_type == 'Polygon' else []
        row = next((x for x in self._scene['objects'] if x['kind'] == kind and x['oid'] == oid), None)
        return [[x, -y] for x, y in row['points']] if row else []

    def _grip_ring(self):
        """The corners that can be dragged: of what the phase can take, the path of a linear object, the outline of a
        pitch drawn by hand. What was chosen elsewhere (the tree, a check's mark) has none: it is changed in its phase."""
        kind, oid = self.editor.selection[:2]
        if kind not in self.editor.selectable() or self.session.selected_many():
            return []
        if kind == 'prop':
            thing = self.session.project.prop(oid)
            return (thing.path or []) if thing is not None else []
        if kind == 'pitch':
            found = move._free_pitch(self.session.project, oid)
            return found[1]['ring'] if found else []
        return self._selected_ring() if kind in ('building', 'subfield', 'exclusion') else []

    def _memoised(self, name, make):
        memo = self._memo
        if name not in memo:
            memo[name] = make()
        return memo[name]

    @contextlib.contextmanager
    def _overlays_once(self):
        """The overlays asked inside drawn once at its end (R598: a right click selected, moved and drew them thrice)."""
        outer, self._held_overlays = self._held_overlays is None, bool(self._held_overlays)
        try:
            yield
        finally:
            asked = self._held_overlays
            if outer:
                self._held_overlays = None
                if asked:
                    self._overlays()

    def _overlays(self, defer_wiring=True):
        if self._closed:
            return
        if self._held_overlays is not None:
            self._held_overlays = True
            return
        if not hasattr(self, '_scene'):
            return
        self._memo = {}
        self._highlights, self._draft, self._labels, self._grips = [], [], [], []
        kind, oid = self.editor.selection[:2]
        widths = view_colours.WIDTHS

        def light(target, obj, colour, width, alpha):
            target.extend({**obj, **pen} for pen in lit_pens(colour, width, alpha))

        many = self.session.selected_many()
        for obj in self._scene['objects']:
            if ((obj['kind'], obj['oid']) == (kind, oid) or (obj['kind'], obj['oid']) in self.editor.swept_things
                    or (obj['kind'] == kind and obj['oid'] in many)):
                light(self._highlights, obj, view_colours.kind_colour(obj['kind']), Highlight.SELECT, Highlight.FILL_OBJECT)
        chosen = set(self.editor.swept)
        if kind == 'row':
            ring = self._selected_ring()
            if ring:
                light(self._highlights, dict(points=[[x, -y] for x, y in ring], closed=True),
                      view_colours.kind_colour('module'), Highlight.SELECT_MODULE, Highlight.FILL_MODULE)
        # R483: the strings' layers are built whatever the phase and only hidden by the plan (`stringsVisible`), so
        # coming back to Plant shows them again instead of making their seven hundred items anew.
        defer = (defer_wiring and not self.stringsVisible and self.session.pieces is not None
                 and len(self._scene['modules']) >= ELSEWHERE_MODULES)
        wiring = self.editor.wiring_scene(self._mpp, wiring_on=True, states=self._string_states, wait=True,
                                          defer=self._scene_elsewhere if defer else None)
        chosen.update(tuple(x) for x in wiring.get('highlights', []))
        if self.editor.selected_module[0]:
            chosen.add(tuple(self.editor.selected_module))
        self._light_modules(chosen, Highlight.SELECT_MODULE,
                            Highlight.FILL_SWEPT if self.editor.swept else Highlight.FILL_MODULE)
        ring = self._selected_ring()
        if ring and not self.editor.selected_module[0] and self._tool == 'select' and not many:
            self._labels = [{**p, 'y': -p['y'], 'side': p['index']} for p in side_labels(ring)]
        if self._tool == 'select':
            self._grips = [dict(index=i, x=float(x), y=float(y)) for i, (x, y) in enumerate(self._grip_ring())]
        wiring_changed, draft_changed = self._split_wiring(wiring)
        self._plain_labels = list(self._labels)
        self._labels.extend(self._string_labels)
        self._labels.extend(self._draft_labels)
        band = wiring.get('band', [])
        band_changed = band != self._band
        self._band = band
        self.drawing.selected_subfield = oid if kind == 'subfield' else ''
        preview = self.preview
        rings = []
        if self._tool in EDIT_TOOLS:
            rings.extend((r, True) for r in preview.get('rings', []))
        elif self._tool in ('canopy', 'fixed-rack') and preview.get('ring'):
            rings.append((preview['ring'], True))
        colours = view_colours.PHOTO
        for quad in preview.get('placement', []):
            self._draft.append(dict(kind='ghost', oid='', points=[[x, -y] for x, y in quad],
                                    stroke=colours['sel'], fill='transparent', width=1, dashed=False, closed=True))
        for index, (points, closed) in enumerate(rings):
            width = widths['draw'] if index == 0 else 1.2
            path = dict(kind='draft', oid='', points=[[x, -y] for x, y in points],
                        fill='transparent', closed=closed)
            ink = colours['sweep_remove'] if preview.get('refused') else colours['sel']
            self._draft.extend(({**path, 'stroke': colours['halo'], 'width': width+widths['halo']},
                                {**path, 'stroke': ink, 'width': width, 'dashed': True}))
        def guide(a, b, colour, width, dashed=False):
            self._draft.append(dict(points=[[a[0], -a[1]], [b[0], -b[1]]], stroke=colour,
                                    fill='transparent', width=width, dashed=dashed, closed=False))
        if preview.get('type') == 'side':
            # R445 phase B: the modules that would come (green) and go (red) while a side is dragged
            for corners, colour in ((preview.get('add', []), colours['sweep_crossing']),
                                    (preview.get('remove', []), colours['sweep_remove'])):
                for quad in corners:
                    self._draft.append(dict(kind='ghost', oid='', points=[[x, -y] for x, y in quad],
                                            stroke=colour, fill=colour + '66', width=1.2, dashed=False, closed=True))
        if preview.get('type') == 'transform':
            if preview.get('mode') == 'rotate':
                centre = preview['pivot']
                if preview.get('start') is not None:
                    guide(centre, preview['start'], colours['guide'], 1, True)
                guide(centre, preview['pointer'], colours['draw'], widths['draw'])
            elif preview.get('base') is not None:
                a = preview['base']
                b = [a[0]+preview['dx'], a[1]+preview['dy']]
                guide(a, b, colours['halo'], widths['draw']+widths['halo'])
                guide(a, b, colours['draw'], widths['draw'], True)
        if self.placer.active:
            self._draft.extend(self.placer.ghost(self.session.project, self._mpp, colours, widths))
        # R617: the side a command takes is drawn by the plan's QML as the program's one lit side (Controls/LitSide)
        hover = self.collector.hover
        self._collect_side = ([list(hover[2][hover[3]]), list(hover[2][(hover[3] + 1) % len(hover[2])])]
                              if hover else [])
        key = (self._highlights, self._draft, self._labels, self._grips, self._lit, kind, oid, self._tool,
               self._collect_side)
        if self._moving and key == self._overlay_key and not wiring_changed and not draft_changed:
            # the pointer moved over nothing new: the band alone (R496), the rest of the plan is left in peace
            if band_changed:
                self.bandChanged.emit()
            return
        self._overlay_key = key
        self._highlights, self._draft = qml_objects(self._highlights), qml_objects(self._draft)
        self.overlayChanged.emit()
        if wiring_changed:
            self._tell_wiring()
        if draft_changed:
            self.draftChanged.emit()
        if band_changed:
            self.bandChanged.emit()

    def _tell_wiring(self):
        """The strings' layers changed: the signal of them all, and that of each large layer that did change."""
        told, self._paths_told = self._paths_told, set()
        self.wiringChanged.emit()
        for name, signal in (('wires', self.linesChanged), ('wireFills', self.fillsChanged),
                             ('wireMarks', self.marksChanged)):
            if name in told:
                signal.emit()
                self._draw_rows(self._wire_models[name], self._wiring_paths[name], f'plan.overlays.{name}')

    def _split_wiring(self, wiring):
        """The wiring scene into the plan's layers: the finished strings (lines, fills, dots, names, optimizers), the
        modules in no string (red) and the draft (what the hand is drawing). A layer is converted again only when
        its content changed, so a module added to the draft leaves the finished strings' native paths as they are,
        and a move of the pointer leaves everything (R496). Returns (finished changed, draft changed)."""
        layers = wiring['layers']
        if layers is self._wiring_seen:
            return False, False
        self._wiring_seen = layers
        seen = self._wiring_finished or {}
        # the large layers come joined (plan_wiring.JOINED), with their objects only when the scene was made here
        changed = {name for name, value in layers.items()
                   if (wiring['paths'][name] != self._wiring_paths[name] if name in plan_wiring.JOINED
                       else value is not seen.get(name) and value != seen.get(name))}
        self._wiring_finished = layers
        self._paths_told |= changed & set(plan_wiring.JOINED)
        for name in plan_wiring.JOINED:
            if name in changed:
                self._wiring_paths[name] = wiring['paths'][name]
            if name in changed or layers[name] is not seen.get(name):
                self._wiring_rows.pop(name, None)
        if 'dots' in changed:
            self._dots = layers['dots']
        if 'spots' in changed:
            # R706: the dots of every finished string, drawn once and shown near the modules (wiringLevel): the
            # view that crosses the level where they show makes none of them again
            spots = layers['spots']
            self._dot_paths = plan_wiring.dot_paths(spots, plan_wiring.qt_colour)
            self._dot_places = [float(v) for dot in spots for v in (dot['x'], dot['y'])]
        if 'heads' in changed:
            self._head_paths = plan_wiring.dot_paths(layers['heads'], plan_wiring.qt_colour)
        if 'stringLabels' in changed:
            self._string_labels = layers['stringLabels']
        if changed & {'spots', 'stringLabels'}:
            # R707: where each inverter's pill goes from far: the middle of the modules of its strings
            unit_of = {p['run']: int(p.get('inverter') or 0) for p in layers['stringLabels'] if p.get('kind') == 'name'}
            sums = {}
            for dot in layers['spots']:
                total = sums.setdefault(unit_of.get(dot['run'], 0), [0., 0., 0])
                total[0] += dot['x']
                total[1] += dot['y']
                total[2] += 1
            self._inverter_centres = [dict(inverter=unit, x=x / n, y=y / n) for unit, (x, y, n) in sums.items()]
        if changed & {'spots', 'heads', 'stringLabels'}:
            self.spotsChanged.emit()
        if 'optimizerPaths' in changed:
            self._optimizer_paths = layers['optimizerPaths']
        if 'level' in changed:
            self._wiring_level, self._module_size = layers['level']
        if 'draftWires' in changed:
            self._draft_wires = qml_objects(layers['draftWires'])
        if 'draftFills' in changed:
            self._draft_quads = qml_objects(layers['draftFills'])
        self._draft_dots, self._draft_labels, self._draft_colour = layers['draftDots'], layers['draftLabels'], layers['draftColour']
        draft_changed = bool(changed & {'draftWires', 'draftFills', 'draftDots', 'draftLabels', 'draftColour'})
        unwired_changed = 'unwired' in changed
        if unwired_changed:
            self.unwiredChanged.emit()
        return bool(changed - {'draftWires', 'draftFills', 'draftDots', 'draftLabels', 'draftColour', 'unwired'}), draft_changed

    def install(self, engine):
        from .controls import install_controls
        install_controls(engine)
        register_paths()
        engine.addImportPath(str(Path(__file__).parents[1] / 'qml'))
        if self._maps:
            self._maps.install(engine)
        if self.scheduler and not self.session.results and any(s.filled for s in self.session.project.subfields):
            self.scheduler.request()

    def close(self):
        self._closed = True
        for rows in (*self._wire_models.values(), *self._module_rows.values(), self._pill_model):
            rows.cancel_pending()
        self.shadow_scheduler.close()
        if self._source_editor:
            self._source_editor.close()
        if self._changed in self.session.listeners:
            self.session.listeners.remove(self._changed)
        if self.session.wiring_options == self._wiring_options:
            self.session.wiring_options = None
        if self._moving_rest is not None:
            self._moving_rest.stop()
        self._moving_rested()               # the collector is let go with the plan
        if self._wiring_jobs:
            self._wiring_jobs.close()
        if self.scheduler:
            self.scheduler.close()
        if self._maps:
            self._maps.close()

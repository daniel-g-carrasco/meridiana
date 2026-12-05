"""Quick dialog drafts, original core services and cancellable workers."""

from __future__ import annotations

import copy
import html
import json
import datetime
import math
import re
import threading
import time
from dataclasses import asdict
from pathlib import Path

from PySide6.QtGui import QKeySequence
from PySide6.QtCore import (
    QKeyCombination,
    Qt,
    QObject,
    Property,
    QRunnable,
    QThreadPool,
    QTimer,
    QUrl,
    Signal,
    Slot,
)
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from meridiana.core.energy.nearshade import modules_corners
from meridiana.core.model import canopies, fixed_tables, model
from meridiana.data import catalog
from meridiana.core.model.imported import file_stem
from meridiana.app.platform import config
from meridiana.app.project import project_index
from meridiana.app.exchange import ifc_import, import_preview_job
from meridiana.app.maps import places
from meridiana.app.interface import shortcuts
from meridiana.app import updates
from meridiana.core.geometry import geo, templates
from meridiana.core.geometry.coordinates import CoordinateError, CoordinateReading
from meridiana.i18n import N_, _, language, ngettext, number

# R731: the jobs of the import windows in the status bar's one bar (their own Cancel stops them, M.Dialog stopsJobs)
DIALOG_SLOT = "dialog"
IMPORT_SLOT = "import_preview"
UPDATE_DOWNLOAD = N_("Downloading the update")
from meridiana.app.maps import geocoding


class _Signals(QObject):
    done = Signal(int, object, str)


class _Job(QRunnable):
    def __init__(self, generation, function):
        super().__init__()
        self.generation, self.function = generation, function
        self.signals = _Signals()

    def run(self):
        try:
            value = self.function()
        except Exception as error:  # Every worker failure is displayed.
            self.signals.done.emit(self.generation, None, str(error))
        else:
            self.signals.done.emit(self.generation, value, "")


def field(key, label, kind="text", **options):
    return dict(key=key, label=label, kind=kind, **options)


def choice(key, label, values, **details):
    return field(
        key, label, "choice", options=[{"value": k, "label": v} for k, v in values], **details
    )


def numeric(key, label, low, high, unit="", decimals=2, **options):
    return field(
        key, label, "number", minimum=low, maximum=high, unit=unit, decimals=decimals, **options
    )


class DialogsBackend(QObject):
    changed = Signal()
    fieldsChanged = Signal()
    created = Signal(dict)
    projectReady = Signal(object)
    placementRequested = Signal(str, object)
    modelPlaced = Signal()
    shortcutsChanged = Signal(dict)
    registryChanged = Signal()
    closed = Signal()
    commandRequested = Signal(str)
    installerReady = Signal(str)
    fieldHighlighted = Signal(str)

    @Slot(str)
    def highlightField(self, key):
        self.fieldHighlighted.emit(key)

    def __init__(self, session, cfg=None, paths=None, parent=None, center=None):
        super().__init__(parent)
        from .dialogs_preview import register
        register()
        self.preferred_canopy = ""      # R564: the canopy whose menu asked for «Modules on a canopy…»
        self.preferred_rack = ""
        self.session, self.cfg, self.paths = session, cfg or config.Config(), paths
        # R598: the IFC reading is a job of the window's jobs' center (work.py); a dialog made without one (the tests,
        # the File page alone) has a center of its own, made at the first reading
        self.center, self._own_work = center, None
        self._ifc_unpack = None
        self.registry = None
        self._kind, self._status, self._busy = "", "", False
        self._state, self._fields = {}, []
        self.candidate = None
        self.local_places, self.online_places = [], []
        self.net = QNetworkAccessManager(self)
        self.net.setTransferTimeout(15000)
        self.throttle = geocoding.Throttle()
        self._generation, self._jobs, self._callbacks = 0, {}, {}
        self._rows = {}                 # R731: token -> the job's row in the one bar
        self._import_work = None
        self._signal_tokens = {}
        self._closed = False
        self._latest_job = None
        self._reply, self._ifc_reader, self._map = None, None, None
        self._ifc_found, self._ifc_plan, self._pv_project, self._pv_result = (
            None,
            None,
            None,
            None,
        )
        self._pending_import = None
        self._cancel_download = threading.Event()
        self.bindings = {}
        self._release, self._installer = None, None
        self._coordinate_error = ""
        self._place_timer = QTimer(self, singleShot=True, interval=180)
        self._place_timer.timeout.connect(self._suggest_places)
        self._place_cancel = threading.Event()
        self._recent_locations = None
        self.open("new")

    @Property(str, notify=changed)
    def kind(self):
        return self._kind

    @Property(str, notify=changed)
    def status(self):
        return self._status

    @Property(bool, notify=changed)
    def busy(self):
        return self._busy

    @Property("QVariantMap", notify=changed)
    def state(self):
        return json.loads(json.dumps(self._state))

    @Property("QVariantList", notify=fieldsChanged)
    def fields(self):
        return self._fields

    @Property("QVariantMap", constant=True)
    def labels(self):
        return {
            k: _(v)
            for k, v in {
                "cancel": "Cancel",
                "accept": "OK",
                "place": "Place it on the plan",
                "addModel": "Add the model",
                "close": "Close",
                "ifcLead": "An IFC model (.ifc, .ifczip), or a Revit file (.rvt) to see which version it is and what to do with it.",
                "whereTitle": "Where it goes",
                "chooseIfc": "Choose the exported IFC…",
                "bimFilter": "BIM (*.ifc *.IFC *.ifczip *.ifcZIP *.rvt *.RVT)",
                "importProject": "Create the project",
                "search": "Search",
                "create": "Create and draw",
                "client": "New client",
                "job": "New job",
                "saveClient": "Save client",
                "saveJob": "Save job",
                "import": "Import registry…",
                "export": "Export registry…",
                "apply": "Apply import",
                "folder": "Link folder…",
                "chooseFile": "Choose the file…",
                "read": "Read the variants",
                "use": "Use",
                "none": "No key",
                "default": "Default",
                "allDefaults": "All defaults",
                "keys": "Keys",
                "newKeys": "New keys",
                "keyboardNote": "Single letters work everywhere except while writing in a field. On a laptop the F keys may need Fn (or Fn+Esc to lock it).",
                "command": "Command",
                "defaults": "Default",
                "download": "Download and install",
                "release": "Open the release page",
                "later": "Later",
                "optional": "Optional project data",
                "optionalHelp": "Fill in the data you have. Zero or blank means not stated for voltage and power.",
                "latitude": "Latitude",
                "longitude": "Longitude",
                "newLead": "Start from the place. Type an address, a municipality, coordinates or a map link; then check the point on the map.",
                "queryHint": "Address, municipality, coordinates or link",
                "coordinatesHelp": "Latitude, longitude: 45.5226, 9.0300. Paste coordinates or a full map link above, or paste both coordinates into Latitude.",
                "privacy": "Suggestions come from ISTAT, the registry and recent projects. Search sends the address to OpenStreetMap Nominatim.",
                "reservedExport": "The registry contains reserved jobs. The JSON file is not encrypted and includes their names, contacts, project paths and folder paths. Write it only where these data may be stored.",
                "confirmExport": "Export reserved jobs",
                "zoomIn": "Zoom in",
                "zoomOut": "Zoom out",
                "shortcutsSearch": "Search a command or a key",
                "clientName": "Client name",
                "jobName": "Job name",
                "jobCode": "Job code",
                "reserved": "Reserved job",
                "clientLabel": "Client",
                "parkingSpaces": "Parking spaces",
                "structure": "Structure",
                "chooseModule": "Choose module…",
            }.items()
        }

    def set_registry(self, registry):
        self.registry = registry
        if self._kind:
            self.refreshRegistry("")

    @Slot(str)
    def open(self, kind):
        kind = {
            "import_ifc": "ifc",
            "import_pvsyst": "pvsyst",
            "new_project": "new",
        }.get(kind, kind)
        self.cancel(emit=False)
        self.blockSignals(True)
        self._kind, self._status = kind, ""
        self._product = None
        self._rack_id = ""
        self._state = {
            "valid": False,
            "title": "",
            "ring": [],
            "faces": [],
            "structure": [],
            "optional": False,
            "localPlaces": [],
            "onlinePlaces": [],
            "clients": [],
            "jobs": [],
            "folders": [],
            "summary": [],
            "variants": [],
            "selectedVariants": [],
            "progress": 0.0,
            "sides": [],
            "canExport": False,
            "canApplyImport": False,
            "fileName": "",
            "fileShort": "",
            "selectedJob": "",
            "shortcuts": [],
            "hasInstaller": False,
            "releaseUrl": "",
            "releaseNotes": "",
            "note": "",
        }
        self._fields = []
        self.candidate = None
        self._coordinate_error = ""
        if kind in ("new", "site"):
            self._recent_locations = None
            self.local_places, self.online_places = [], []
            self._coordinate_error = ""
            self._state.update(
                title=_("New project") if kind == "new" else _("Find the site"),
                query="",
                latitude="",
                longitude="",
                address="",
                name="",
                reserved=False,
                maps_consent=False,
                client_id="",
                job_id="",
                networkLocked=False,
                tilesAllowed=False,
            )
            self._fields = [
                field("name", _("Project name"), help=_("Identifies the project in the window and the report.")),
                choice("client_id", _("Client"), [], help=_("Links the project to a client in the registry.")),
                choice("job_id", _("Job"), [], help=_("Links the project file and its revisions to a job.")),
                field("reserved", _("Reserved project"), "bool", group="privacy", helpId="privacy.reserved"),
                field(
                    "maps_consent", _("Allow online map tiles for this project"), "bool",
                    group="privacy", helpId="privacy.tiles",
                ),
                field("distributor", _("Distributor"), help=_("Names the grid operator for the connection.")),
                field("pod", "POD", help=_("Identifies the electricity supply point.")),
                numeric("voltage_v", _("Supply voltage"), 0, 1e6, "V", 0, special=_("not stated"),
                        help=_("Used to determine the technical rule for the grid connection.")),
                choice(
                    "phases",
                    _("Phases"),
                    [
                        ("", _("not stated")),
                        ("1", _("Single phase")),
                        ("3", _("Three phase")),
                    ],
                    help=_("Indicates the number of supply phases."),
                ),
                choice(
                    "level",
                    _("Connection level"),
                    [(v, v or _("not stated")) for v in ("", "BT", "MT", "AT")],
                    help=_("Records the grid voltage level."),
                ),
                choice(
                    "connection",
                    _("Connection"),
                    [
                        ("", _("not stated")),
                        ("existing", _("Existing connection")),
                        ("new", _("New connection")),
                        ("modification", _("Modification of the connection")),
                    ],
                    help=_("Records whether the connection exists or needs a new request or modification."),
                ),
                numeric(
                    "available_kw", _("Available or contracted power"), 0, 1e9, "kW", 1,
                    special=_("not stated"), help=_("Power available at the existing connection.")
                ),
                numeric(
                    "requested_kw",
                    _("Power requested for the new plant"),
                    0,
                    1e9,
                    "kW",
                    1,
                    special=_("not stated"), help=_("Power requested from the distributor for the new plant."),
                ),
                field("practice_code", _("Connection practice code"), help=_("Reference assigned by the distributor to the connection request.")),
            ]
            self._state.update(asdict(model.Network()))
            if kind == "site":
                site = self.session.project.site
                self._state.update(
                    query=site.address,
                    reserved=self.session.project.reserved,
                    maps_consent=bool(
                        self.session.project.network_consent.get("tiles")
                    ),
                )
                self._take(CoordinateReading(site.lat, site.lon, "place"), site.address)
            elif self._map is not None:
                self._map.reset()
            self.refreshRegistry("")
        elif kind == "canopy":
            self._state.update(asdict(canopies.Spec()), title=_("Parking canopy"))
            self._state.update(modules=False, stack=1, module_columns=3, portrait=False, gap=0.02)
            self._fields = [
                numeric("stalls", _("Spaces per row"), 1, 100, decimals=0),
                choice(
                    "rows",
                    _("Rows"),
                    [(1, _("One row, one slope")), (2, _("Two rows, back to back"))],
                ),
                numeric("bay_width", _("Width of a space"), 0.5, 20, "m"),
                numeric("depth", _("Depth of a space"), 1, 50, "m"),
                numeric("clearance", _("Clear height"), 0.1, 100, "m"),
                numeric("tilt", _("Slope"), 0, 60, "°", 1),
                choice(
                    "pillars",
                    _("Columns"),
                    [
                        ("cantilever", _("Cantilever, one line")),
                        ("two_rows", _("Two lines")),
                    ],
                ),
                numeric("columns", _("Columns per line"), 0, 200, decimals=0),
                numeric("turn", _("Turn"), -180, 180, "°", 1),
            ]
            self._init_module(self.session.project.default_module())
            self._fields += self._module_fields()
            self._geometry()
        elif kind == "fixed-rack":
            self._rack_id, self.preferred_rack = self.preferred_rack, ""
            sf = self.session.subfield(self._rack_id) if self._rack_id else None
            spec = fixed_tables.Spec.from_field(sf) if sf else fixed_tables.Spec()
            self._state.update(asdict(spec), title=_("Fixed ground racks"), editing=bool(sf))
            self._init_module(sf.module if sf else self.session.project.default_module())
            self._fields = [
                numeric("repeats", _("Number of racks"), 1, 10000, decimals=0),
                numeric("pitch", _("Row pitch"), 0.01, 1000, "m", enabledWhen="multipleRacks"),
                numeric("clearance", _("Low edge above ground"), 0.15, 100, "m"),
                numeric("tilt", _("Slope"), 0, fixed_tables.MAX_TILT, "°", 1),
                numeric("azimuth", _("Azimuth"), -180, 180, "°", 1),
                numeric("gap", _("Gap between modules"), 0, 0.5, "m"),
                numeric("stack_gap", _("Gap along the slope"), 0, 0.5, "m"),
                *self._module_fields("columns"),
            ]
            self._geometry()
        elif kind == "canopy-layout":
            found = canopies.canopies(self.session.project)
            # R564: opened from a canopy's menu, that canopy; from the Draw menu, the first
            wanted, self.preferred_canopy = self.preferred_canopy, ""
            chosen = next((b.id for b in found if b.id == wanted), found[0].id if found else "")
            self._state.update(
                title=_("Modules on a canopy"),
                bid=chosen,
                portrait=True,
                gap=0.02,
                overhang=0.0,
                edge=0.1,
                valid=bool(found),
            )
            self._fields = [
                choice("bid", _("Canopy"), [(b.id, b.name) for b in found]),
                choice(
                    "portrait",
                    _("Modules"),
                    [(True, _("Along the slope")), (False, _("Across the slope"))],
                ),
                numeric("gap", _("Gap between modules"), 0, 0.5, "m"),
                numeric("overhang", _("Beyond the structure"), 0, 2, "m"),
                numeric("edge", _("Free edge"), 0, 2, "m"),
            ]
            if not found:
                self._status = _(
                    "There is no canopy yet: place one in Modelling with «Parking canopy…»."
                )
        elif kind == "template":
            self._state.update(title=_("Building from a template"), shape="L", turn=0.0)
            self._state["note"] = _("The sides can be changed afterwards one by one, in the Sides group of the building.")
            self._template_fields("L")
        elif kind == "shortcuts":
            self._state.update(title=_("Keyboard shortcuts"), valid=True)
            self.bindings = shortcuts.bindings(self.cfg.shortcuts)
            self.filterShortcuts("")
        elif kind == "registry":
            self._state.update(title=_("Clients and jobs"))
            self.refreshRegistry("")
        elif kind in ("ifc", "pvsyst"):
            self._state["title"] = (
                _("Import an IFC model")
                if kind == "ifc"
                else _("Import a PVsyst project")
            )
        elif kind == "about":
            from meridiana import __version__
            self._state.update(title=_("About Meridiana"), note=_(
                "<b>Meridiana</b> {version}<br>Photovoltaic design: map, building model, sun path, module layout and "
                "Italian standards.<br><br>GPL-3.0-or-later. Qt for Python (LGPL), Qt Quick 3D (GPL), shapely (BSD), "
                "numpy (BSD). Backgrounds: the map sources of Settings > Maps, each named on the plan with its "
                "attribution (among them the national orthophoto of the Geoportale Nazionale, MASE, and © OpenStreetMap "
                "contributors); the outlines of their areas from Natural Earth (public domain).").format(version=__version__))
        elif kind == "report_bug":
            self._state.update(title=_("Report a problem"))
        elif kind == "update":
            from meridiana import __version__
            self._state["title"] = _("Update")
            self._state['currentVersion'] = _("You are using version {version}.").format(version=__version__)
        else:
            self._status = _("Unknown command")
        self.blockSignals(False)
        self.fieldsChanged.emit()
        self.changed.emit()
    def _suggest_places(self):
        query = self._state["query"]
        cancelled = self._place_cancel = threading.Event()
        database = self.registry.path if self.registry and self.registry.connection is not None else None
        recent = self._recent_locations
        paths = list(self.cfg.recent)
        def find():
            if cancelled.is_set():
                return [], []
            recent_places = places.recent(paths, cancelled=cancelled.is_set) if recent is None else recent
            if cancelled.is_set():
                return recent_places, []
            registered = places.from_index(project_index.stored(database)) if database else []
            local = places.municipalities()
            return recent_places, places.search(query, (*registered, *recent_places, *local), cancelled=cancelled.is_set)

        def show(result):
            if cancelled.is_set():
                return
            self._recent_locations, self.local_places = result
            self._state["localPlaces"] = [
                dict(label=p.display, lat=p.lat, lon=p.lon) for p in self.local_places
            ]

        self._start(find, show)

    def _abort_geocoding(self):
        reply, self._reply = self._reply, None
        if reply is not None:
            reply.abort()

    @Slot(str)
    def editQuery(self, text):
        if self._kind not in ("new", "site"):
            return
        self._place_timer.stop()
        self._place_cancel.set()
        self._abort_geocoding()
        changed = bool(self.candidate or self._status or self.local_places or self.online_places)
        self._state.update(query=text, localPlaces=[], onlinePlaces=[])
        self.local_places, self.online_places = [], []
        self._status = self._coordinate_error = ""
        if self._coordinate_shaped(text):
            try:
                self._take(geo.read_coordinates(text), text)
            except CoordinateError as error:
                self._status = self._coordinate_error = str(error)
            else:
                self.changed.emit()
                return
            changed = True
            if re.fullmatch(r'\s*\d{5}\s*', text):
                self._place_timer.start()
        elif len(text.strip()) >= 2:
            self._place_timer.start()
        if self.candidate or self._state['latitude'] != '' or self._state['longitude'] != '':
            changed = True
            self.candidate = None
            self._state.update(valid=False, latitude="", longitude="", address="")
            self._privacy()
            if self._map is not None:
                self._map.reset()
        if changed:
            self.changed.emit()


    @staticmethod
    def _coordinate_shaped(text):
        return bool(
            re.search(
                r"°|º|https?://|^\s*(?:EPSG:|UTM\b|Gauss|GB\s|\d{1,2}[NSC-HJ-NP-X]\s)",
                text,
                re.IGNORECASE,
            )
            or re.fullmatch(r"[\s\d.,;+\-]+", text)
        )

    @Slot()
    def cancel(self, emit=True):
        self._generation += 1
        handle, self._import_work = self._import_work, None
        if handle is not None:
            handle.cancel()
        for row in self._rows.values():
            row.end()
        self._rows.clear()
        self._cancel_download.set()
        self._place_timer.stop()
        self._place_cancel.set()
        self._abort_geocoding()
        if self._ifc_reader is not None:
            # R598: the row goes at once, the reader is ended behind it by the jobs' center (never waited for here)
            self._ifc_reader.cancel()
            self._ifc_reader = None
        self._ifc_unpack = None
        if self._map is not None:
            self._map.pause()
        self._busy = False
        self._pending_import = None
        self._ifc_found = self._ifc_plan = self._pv_project = self._pv_result = None
        self._kind = ""
        if emit:
            self.changed.emit()
            self.closed.emit()

    @Slot(str, "QVariant")
    def setValue(self, key, value):
        if hasattr(value, "toVariant"):
            value = value.toVariant()
        if key == "query" and self._kind in ("new", "site"):
            self.editQuery(str(value))
            return
        descriptor = next((f for f in self._fields if f["key"] == key), None)
        if descriptor and descriptor["kind"] == "number":
            try:
                value = float(value)
                if (
                    not math.isfinite(value)
                    or not descriptor["minimum"] <= value <= descriptor["maximum"]
                ):
                    raise ValueError(
                        _("Between {low} and {high}").format(
                            low=number(descriptor["minimum"]),
                            high=number(descriptor["maximum"]),
                        )
                    )
            except (ValueError, TypeError) as error:
                self._status = str(error)
                self.changed.emit()
                return
        self._state[key] = value
        self._status = ""
        if key in ("latitude", "longitude"):
            try:
                try:
                    p = geo.read_coordinates(str(value)) if key == "latitude" else None
                except CoordinateError:
                    p = None
                if p is None:
                    p = geo.read_coordinates(
                        f"{self._state['latitude']};{self._state['longitude']}"
                    )
                self._take(p, f"{p.lat:.8f}, {p.lon:.8f}")
            except CoordinateError as error:
                self.candidate = None
                self._state["valid"] = False
                self._status = str(error) if self._state["latitude"] != "" and self._state["longitude"] != "" else ""
                self._privacy()
                if self._map is not None:
                    self._map.reset()
        elif key == "client_id":
            self._state["job_id"] = ""
            self.refreshRegistry("")
        elif key in ("job_id", "reserved", "maps_consent"):
            self._privacy()
        elif self._kind == "template" and key == "shape":
            self._template_fields(value)
        elif self._kind in ("template", "canopy", "fixed-rack"):
            self._geometry()
        elif self._kind == "ifc" and key in ("how", "north", "solids", "solidKinds", "zone", "zoneBox", "storeys",
                                             "shade", "terrain"):
            if key == "zoneBox":
                self._state["zone"] = "box" if value else "all"
            self._plan_ifc()
        self._privacy()
        self.changed.emit()

    def _privacy(self):
        if self._kind not in ("new", "site"):
            return
        job = (
            self.registry.job(self._state.get("job_id", ""))
            if self.registry and self._state.get("job_id")
            else None
        )
        locked = bool(job and job["reserved"]) or (
            self._kind == "site" and self.session.project.reserved
        )
        if locked:
            self._state["reserved"] = True
        self._state["networkLocked"] = locked
        self._state["tilesAllowed"] = bool(
            self.candidate
            and self.cfg.network_tiles
            and (not self._state["reserved"] or self._state["maps_consent"])
        )
        if self._state["reserved"]:
            self._abort_geocoding()
            self.online_places = []
            self._state["onlinePlaces"] = []
        if self._map is not None:
            self._map.set_allowed(self._state["tilesAllowed"])

    def _take(self, point, address):
        self.candidate = point
        self._coordinate_error = ""
        self._state.update(
            latitude=point.lat, longitude=point.lon, address=address.strip(), valid=True
        )
        self._privacy()
        if self._map is not None:
            self._map.set_point(point.lat, point.lon)

    @Slot(float, float)
    def pickLocation(self, lat, lon):
        if (
            math.isfinite(lat)
            and math.isfinite(lon)
            and -90 <= lat <= 90
            and -180 <= lon <= 180
        ):
            self._take(CoordinateReading(lat, lon, "map"), self._state.get("query", ""))
            self.changed.emit()

    @Slot(int, bool)
    def choosePlace(self, index, online=False):
        rows = self.online_places if online else self.local_places
        if 0 <= index < len(rows):
            p = rows[index]
            self._place_timer.stop()
            self._place_cancel.set()
            self._abort_geocoding()
            self._take(
                CoordinateReading(p.lat, p.lon, "place"),
                p.name if online else p.display,
            )
            self.changed.emit()

    @Slot()
    def search(self):
        if self.candidate and self.candidate.format != "place":
            return
        text = self._state.get("query", "").strip()
        if not text:
            self._status = _("Write a place first.")
        elif self._coordinate_error and self._coordinate_shaped(text):
            self._status = self._coordinate_error
        elif self._state.get("reserved"):
            self._status = _(
                "A reserved project never sends names or addresses. Use local suggestions, coordinates or a click on the offline map."
            )
        elif not self.cfg.network_geocoding:
            self._status = _(
                "The online search is off in Settings > Privacy. Local suggestions and coordinates still work."
            )
        elif not self.throttle.allow():
            self._status = _("One search a second, please (OpenStreetMap's rule).")
        else:
            from meridiana import __version__

            self._abort_geocoding()
            request = QNetworkRequest(QUrl(geocoding.search_url(text)))
            request.setRawHeader(
                b"User-Agent",
                f"Meridiana/{__version__} (+https://github.com/daniel-g-carrasco/meridiana)".encode(),
            )
            generation = self._generation
            reply = self.net.get(request)
            self._reply = reply

            def finished():
                reply.deleteLater()
                if self._reply is not reply:
                    return
                self._reply = None
                if generation == self._generation and not self._state.get("reserved"):
                    ok = reply.error() == QNetworkReply.NetworkError.NoError
                    self.show_answer(bytes(reply.readAll()) if ok else None, reply.errorString())

            reply.finished.connect(finished)
            self._status = _("Searching with OpenStreetMap Nominatim…")
        self.changed.emit()

    def show_answer(self, data, message=""):
        self.online_places = []
        if data is None:
            self._status = _("The search did not answer: {error}").format(error=message)
        else:
            try:
                self.online_places = geocoding.places(data)
            except ValueError:
                self._status = _("The search answered something unreadable.")
            else:
                self._status = (
                    _("Nothing found. Try fewer words or type coordinates.")
                    if not self.online_places
                    else ""
                )
        self._state["onlinePlaces"] = [
            dict(label=p.name, lat=p.lat, lon=p.lon) for p in self.online_places
        ]
        self.changed.emit()

    def _template_fields(self, shape):
        if shape not in templates.KINDS:
            return
        self._state.update(templates.defaults(shape))
        self._fields = [choice("shape", _("Shape"), templates.kind_names().items())]
        self._fields += [
            numeric(
                k,
                templates.measure_names()[k],
                -1000 if k == "offset" else 0.1,
                1000,
                "m",
            )
            for k in templates.defaults(shape)
        ]
        self._fields += [
            numeric("turn", _("Turn (counter-clockwise)"), -180, 180, "°", 1)
        ]
        self.fieldsChanged.emit()
        self._geometry()

    def canopy_spec(self):
        values = {k: self._state[k] for k in asdict(canopies.Spec())}
        for k in ("stalls", "rows", "columns"):
            values[k] = int(values[k])
        spec = canopies.Spec(**values)
        spec.validate()
        return spec

    def _module_fields(self, columns="module_columns"):
        return [
            numeric("stack", _("Module rows along the slope"), 1, 10000, decimals=0),
            numeric(columns, _("Modules per row"), 1, 10000, decimals=0),
            choice("portrait", _("Module orientation"), [(False, _("Landscape")), (True, _("Portrait"))]),
            field("modules", _("Insert modules"), "bool"),
        ] + ([numeric("gap", _("Gap between modules"), 0, 0.5, "m")] if columns == "module_columns" else [])

    def _init_module(self, mid):
        record = self._product or self.session.project.modules.get(mid) or model.GENERIC_MODULES["generic-450"]
        self._state.update(module=mid, moduleLabel=" ".join(str(record.get(k) or "") for k in
                                                          ("manufacturer", "model")).strip() or mid,
                           moduleSize=f"{number(record['length'], 3)} × {number(record['width'], 3)} m")

    def select_module(self, record):
        if self._kind not in ("canopy", "fixed-rack"):
            return
        self._product = catalog.for_project(record)
        self._init_module(str(record["id"]))
        self._status = ""
        self._geometry()
        self.changed.emit()

    def _module_project(self):
        mid = self._state["module"]
        record = self._product or self.session.project.modules.get(mid) or model.GENERIC_MODULES["generic-450"]
        return model.Project(modules={mid: record}), mid

    def fixed_spec(self):
        values = {k: self._state[k] for k in asdict(fixed_tables.Spec())}
        for key in ("columns", "stack", "repeats"):
            if int(values[key]) != values[key]:
                raise ValueError(_("Enter whole numbers greater than zero for the module grid."))
            values[key] = int(values[key])
        return fixed_tables.Spec(**values)

    def _canopy_grid(self):
        for key in ("stack", "module_columns"):
            if int(self._state[key]) != self._state[key]:
                raise ValueError(_("Enter whole numbers greater than zero for the module grid."))
        return (int(self._state["stack"]), int(self._state["module_columns"]), self._state["portrait"],
                self._state["gap"])

    def _module_preview(self, project):
        corners = [modules_corners(project.fill(sf).modules).tolist() for sf in project.subfields if sf.filled]
        self._state["moduleFaces"] = [face for group in corners for face in group]
        if self._state["moduleFaces"]:
            self._state["summary"].append(_("{n} modules").format(n=len(self._state["moduleFaces"])))

    def _geometry(self):
        try:
            if self._kind == "canopy":
                spec = self.canopy_spec()
                b = canopies.building(spec, (0, 0))
                self._state["ring"] = b.footprint
                self._state["faces"] = [p.corners_3d() for p in b.pitches()]
                self._state["structure"] = canopies.structure(b)
                self._state["proposedColumns"] = _("{n}, proposed").format(n=canopies.proposed_columns(spec.stalls))
                self._state["summary"] = [
                    _("{n} spaces · {width} × {depth} m · {columns} columns").format(
                        n=spec.stalls * spec.rows,
                        width=number(spec.stalls * spec.bay_width),
                        depth=number(spec.rows * spec.depth),
                        columns=sum(
                            s["kind"] == "column" for s in self._state["structure"]
                        ),
                    )
                ]
                project, mid = self._module_project()
                if self._state["modules"]:
                    project.buildings.append(b)
                    canopies.lay_grid(project, b.id, mid, *self._canopy_grid())
                self._module_preview(project)
            elif self._kind == "fixed-rack":
                self._state["multipleRacks"] = self._state["repeats"] > 1
                project, mid = self._module_project()
                spec = self.fixed_spec()
                sf, (width, rack_depth, depth, high) = fixed_tables.draft(project, spec, (0, 0), mid)
                project.subfields.append(sf)
                self._state.update(ring=sf.ring, structure=fixed_tables.structure(project, sf), faces=[],
                                   rackHigh=high, rackSlant=math.hypot(rack_depth, high - spec.clearance),
                                   summary=[
                                       _("Table: {width} × {depth} m in plan").format(width=number(width),
                                                                                     depth=number(rack_depth)),
                                       _("Overall: {width} × {depth} m · low {low} m · high {high} m").format(
                                           width=number(width), depth=number(depth), low=number(spec.clearance),
                                           high=number(high)),
                                   ])
                self._module_preview(project)
            else:
                shape = self._state["shape"]
                self._state["ring"] = templates.footprint(
                    shape, {k: self._state[k] for k in templates.defaults(shape)}
                )
                ring = templates.placed(
                    self._state["ring"], (0, 0), self._state["turn"]
                )
                self._state["faces"] = [[[x, y, 6.0] for x, y in ring]]
                for i, (x, y) in enumerate(ring):
                    nx, ny = ring[(i + 1) % len(ring)]
                    self._state["faces"].append(
                        [[x, y, 0.0], [nx, ny, 0.0], [nx, ny, 6.0], [x, y, 6.0]]
                    )
                self._state["structure"] = []
            ring = self._state["ring"]
            self._state["sides"] = [
                dict(
                    key=str(i + 1),
                    label=f"{i + 1}: {number(math.dist(p, ring[(i + 1) % len(ring)]))} m",
                )
                for i, p in enumerate(ring)
            ]
            if self._kind == "canopy":
                self._state["sides"] += [
                    dict(
                        key="clearance",
                        label=f"{_('Clear height')}: {number(spec.clearance)} m",
                    ),
                    dict(key="tilt", label=f"{_('Slope')}: {number(spec.tilt)}°"),
                ]
            self._state["valid"] = True
        except (ValueError, TypeError) as error:
            self._state["valid"] = False
            self._status = str(error)
            if self._kind == "fixed-rack":
                if self._state["ring"]:
                    self._status += " " + _("The drawing shows the last valid rack.")
            else:
                self._state.update(moduleFaces=[], summary=[])

    @Slot(str, str, result=bool)
    def editMeasure(self, side, text):
        from meridiana.app.interface import quantity
        from .preview3d import side_measure

        try:
            value = quantity.parse(
                text,
                "angle" if side == "tilt" else "length",
                "°" if side == "tilt" else "m",
            )
            if self._kind == "template":
                shape = self._state["shape"]
                key, value = side_measure(
                    shape,
                    int(side),
                    value,
                    {k: self._state[k] for k in templates.defaults(shape)},
                )
            elif self._kind == "canopy":
                key, share = {
                    "1": ("bay_width", self._state["stalls"]),
                    "3": ("bay_width", self._state["stalls"]),
                    "2": ("depth", self._state["rows"]),
                    "4": ("depth", self._state["rows"]),
                    "clearance": ("clearance", 1),
                    "tilt": ("tilt", 1),
                }[side]
                value /= share
            elif self._kind == "fixed-rack" and self._state["valid"] and side in ("clearance", "high"):
                key = "clearance" if side == "clearance" else "tilt"
                if side == "high":
                    low, slant = self._state["clearance"], self._state["rackSlant"]
                    high = low + slant * math.sin(math.radians(fixed_tables.MAX_TILT))
                    if not low <= value <= high:
                        raise ValueError(_("The high edge must be between {low} and {high} m.").format(
                            low=number(low), high=number(math.floor(high * 100) / 100)))
                    value = min(fixed_tables.MAX_TILT, math.degrees(math.asin((value - low) / slant)))
            else:
                return False
            spec = next(f for f in self._fields if f["key"] == key)
            if not spec["minimum"] <= value <= spec["maximum"]:
                raise ValueError(
                    _("Between {low} and {high}").format(
                        low=number(spec["minimum"]), high=number(spec["maximum"])
                    )
                )
            self.setValue(key, value)
            return True
        except (ValueError, KeyError) as error:
            self._status = str(error)
            self.changed.emit()
            return False

    @Slot(result=bool)
    def accept(self):
        if self._busy or not self._state.get("valid"):
            return False
        try:
            if self._kind == "new":
                if self.candidate is None:
                    return False
                job = (
                    self.registry.job(self._state["job_id"])
                    if self.registry and self._state["job_id"]
                    else None
                )
                consent = (
                    {"tiles": datetime.date.today().isoformat()}
                    if self._state["reserved"] and self._state["maps_consent"]
                    else {}
                )
                values = {k: self._state[k] for k in asdict(model.Network())}
                data = dict(
                    name=self._state["name"].strip(),
                    site=model.Site(
                        self.candidate.lat, self.candidate.lon, self._state["address"]
                    ),
                    reserved=self._state["reserved"],
                    network=model.Network(**values),
                    network_consent=consent,
                    client_id=job["client_id"] if job else self._state["client_id"],
                    job_id=self._state["job_id"],
                )
                self.created.emit(data)
            elif self._kind == "site":
                if self.candidate is None:
                    return False
                if self.session.project.buildings or self.session.project.subfields:
                    self._status = _(
                        "The site can be moved only before anything is drawn: the drawing is measured from it. Start a new project for another site."
                    )
                    self.changed.emit()
                    return False
                site = copy.copy(self.session.project.site)
                site.lat, site.lon, site.address = (
                    self.candidate.lat,
                    self.candidate.lon,
                    self._state["address"],
                )
                self.session.edit(
                    _("Find the site"), lambda p: setattr(p, "site", site)
                )
            elif self._kind == "canopy":
                spec = self.canopy_spec()
                data = spec
                if self._state["modules"]:
                    data = dict(spec=spec, mid=self._state["module"], record=self._product, grid=self._canopy_grid(),
                                ring=self._state["ring"], modules=self._state["moduleFaces"])
                self.placementRequested.emit("canopy", data)
            elif self._kind == "fixed-rack":
                spec, mid = self.fixed_spec(), self._state["module"]
                if self._rack_id:
                    sid = self._rack_id
                    sf = self.session.subfield(sid)
                    if sf is None or not sf.rows:
                        return False
                    row = sf.hand_rows()[0]
                    self.session.edit(_("Edit fixed ground racks"),
                                      lambda p: fixed_tables.put(p, spec, (row.x, row.y), mid, self._product, sid))
                else:
                    self.placementRequested.emit("fixed-rack", dict(spec=spec, mid=mid, record=self._product,
                                                                    ring=self._state["ring"],
                                                                    modules=self._state["moduleFaces"]))
            elif self._kind == "template":
                self.placementRequested.emit(
                    "template",
                    {"ring": self._state["ring"], "turn": self._state["turn"]},
                )
            elif self._kind == "canopy-layout":
                values = {
                    k: self._state[k]
                    for k in ("bid", "portrait", "gap", "overhang", "edge")
                }
                self.session.edit(
                    _("Modules on a canopy"), lambda p: canopies.lay(p, **values)
                )
            elif self._kind == "ifc":
                if self._ifc_plan is None or ifc_import.problem(self._ifc_plan):
                    return False
                how = self._state["how"]
                if how not in ("site", "origin", "file") or self.session.project.buildings:
                    # R454: placed on the plan by the mouse or by coordinates, the buildings already drawn in view
                    place = ifc_import.place_of(self._ifc_found or {})
                    if self._state["north"] in ("map", "context") and (
                            self._state["north"] == "context" or place.north_map is not None):
                        place.north = self._state["north"]
                    self.placementRequested.emit("ifc", {
                        "plan": self._ifc_plan, "place": place, "follow": how == "hand",
                        "name": Path(self._state["fileName"]).stem})
                elif self.center is not None:
                    self.center.timed("dialog.add_model", self._add_model)
                else:
                    self._add_model()
            elif self._kind == "pvsyst":
                if self._pv_result is None:
                    return False
                self.projectReady.emit(self._pv_result[0])
            elif self._kind == "shortcuts":
                candidate = copy.deepcopy(self.cfg)
                candidate.shortcuts = shortcuts.differences(self.bindings)
                if self.paths is not None:
                    config.save(candidate, Path(self.paths.config_file))
                config.adopt(self.cfg, candidate)       # with what the save kept of another holder (R613)
                self.shortcutsChanged.emit(self.cfg.shortcuts)
            else:
                return False
        except (ValueError, OSError, TypeError) as error:
            self._status = str(error)
            self.changed.emit()
            return False
        self.closed.emit()
        return True

    def _add_model(self):
        """«Add the model» where the dialog places it: its bodies added as one step, the first selected. R598, passo 2:
        the views of a model's bodies cost hundreds of milliseconds each, so they hear the import and the selection a
        piece each on the window's turns (the dialog closes now), and the plan takes the model in hand (its phase, Move,
        framed) once it shows it."""
        added = []
        self.session.edit(_("Import an IFC model"), lambda p: added.extend(ifc_import.apply(p, self._ifc_plan)),
                          spread=True)
        if added:
            self.session.select("building", added[0], spread=True)
            self.session.after_told(self._model_placed)

    def _model_placed(self):
        if not self._closed:
            self.modelPlaced.emit()

    def _start(self, function, callback, title=""):
        """`function` in a thread of the pool, `callback` with its value on the window's thread; `title` (a msgid): the
        job shows in the status bar's one bar with Cancel while it runs (R731)."""
        self._busy = True
        job = _Job(self._generation, function)
        token = id(job)
        if title:
            self._rows[token] = self._jobs_center().adopt(title, cancel=self.cancel, slot=DIALOG_SLOT)
        self._latest_job = token
        self._jobs[token] = job
        self._callbacks[token] = callback
        self._signal_tokens[id(job.signals)] = token
        job.signals.done.connect(self._job_result)
        QThreadPool.globalInstance().start(job)
        self.changed.emit()

    @Slot(int, object, str)
    def _job_result(self, generation, value, error):
        token = self._signal_tokens.pop(id(self.sender()), None)
        if token is not None:
            self._job_done(token, generation, value, error)

    def close(self):
        """Stop delivery before the host destroys QML; no user cancel signal."""
        if self._closed:
            return
        self._closed = True
        self.cancel(emit=False)
        for job in self._jobs.values():
            job.signals.done.disconnect(self._job_result)
        self._callbacks.clear()
        self._signal_tokens.clear()
        if self._own_work is not None:
            self._own_work.close()
            self._own_work = None

    def _job_done(self, token, generation, value, error):
        self._jobs.pop(token, None)
        row = self._rows.pop(token, None)
        if row is not None:
            row.end()
        callback = self._callbacks.pop(token, None)
        if generation != self._generation or token != self._latest_job:
            return
        self._busy = False
        if error:
            self._status = error
        elif callback:
            callback(value)
        self.changed.emit()

    @Slot(str)
    def readFile(self, path):
        local = QUrl(path).toLocalFile() if path.startswith("file:") else path
        if not local or self._busy:
            return
        self._state["fileName"] = local
        # R607: the window names the file by its short name (its subtitle), the whole path only in its tooltip
        self._state["fileShort"] = file_stem(local)
        self._state["valid"] = False
        if self._kind == "ifc" and local.lower().endswith((".rvt", ".rfa", ".rte")):
            self._read_rvt(local)
            return
        if self._kind == "ifc":
            self._state.update(rvtInfo=None, ifcRead=False)
            self._status = ""
        if self._kind == "pvsyst":
            self._pv_project = self._pv_result = None
            self._state.update(variants=[], selectedVariants=[], summary=[])
            self._start_import(import_preview_job.PVSYST_READ, (local, language()), self._pvsyst_head)
        elif self._kind == "ifc":
            self._read_ifc(local)

    def _jobs_center(self):
        if self.center is None:
            from .work import WorkBackend
            self._own_work = WorkBackend(self.session, parent=self)
            self.center = self._own_work.center
        if not getattr(self, "_follows_center", False):
            self._follows_center = True
            self.center.subscribe(self._import_rows)
        return self.center

    def _start_import(self, kind, request, callback):
        self._busy, self._status = True, ""

        def done(value, _stale):
            self._import_work = None
            self._busy = False
            callback(value)
            self.changed.emit()

        def failed(_kind, text):
            self._import_work = None
            self._busy, self._status = False, text
            self.changed.emit()

        handle = self._jobs_center().submit(kind, request, slot=IMPORT_SLOT, on_done=done, on_failed=failed)
        self._import_work = handle if handle.active else None
        self.changed.emit()

    def _import_rows(self):
        """A job cancelled from the status bar: leave the dialog ready for a new choice."""
        if self._import_work is not None and self._import_work.state == "cancelled":
            self._import_work = None
            self._busy = False
            self.changed.emit()
        handle = self._ifc_reader
        if self._closed or handle is None or handle.active or handle.state != "cancelled":
            return
        self._ifc_reader = None
        self._generation += 1
        self._busy = False
        self.changed.emit()

    def _read_ifc(self, local, request=None):
        """R598: the reading as a job of the jobs' center (app/exchange/ifc_job.py), shown in the dialog by the common
        row (IfcImportPage.qml, work.slots.ifc_read) and in the status bar; its answer comes in pieces already pickled
        and is put back together one piece per turn of the window (_ifc_piece). `request` stands in for the reader in
        the tests (ifc_job.request)."""
        from meridiana.app.exchange import ifc_job
        if self._ifc_reader is not None:
            self._ifc_reader.cancel()
            self._ifc_reader = None
        self._generation += 1           # what an earlier reading still sends is not this one's
        generation = self._generation
        # R594: the model's geometry in the session's cache, never in the user's folders behind its back (a
        # dialog of the tests without one keeps none)
        cache = str(Path(self.paths.cache) / "ifc") if self.paths is not None else None
        self._ifc_cache, self._ifc_unpack = cache, None
        self._busy = True
        started = time.monotonic()
        kept = ifc_job.kept(local) if request is None else None
        if kept is not None:
            # R548: the same file read before in this session, unchanged: its reading at once, without a reader
            self._ifc_unpack = (generation, ifc_job.Unpack(*kept), started, True)
            self._jobs_center().piece("ifc_read.unpack", self._ifc_piece, generation)
            self.changed.emit()
            return
        blobs = {}

        def partial(key, blob):
            if generation == self._generation:
                blobs[key] = blob           # kept as it came: unpickled one piece per turn (_ifc_piece)

        def done(layout, _stale):
            # on_change "finish": the reading is of the file; the plan is made on the project of the moment
            if generation != self._generation:
                return
            self._ifc_reader = None
            unpack = ifc_job.Unpack(layout, blobs)
            if unpack.missing():
                self._ifc_failed(generation, _("{file} could not be read: {why}").format(
                    file=Path(local).name, why=_("the answer came incomplete")))
                return
            ifc_job.keep(local, layout, blobs)
            self._ifc_unpack = (generation, unpack, started, False)
            self._ifc_piece(generation)

        def failed(_kind, text):
            if generation == self._generation:
                self._ifc_reader = None
                self._ifc_failed(generation, text)
        self._ifc_reader = self._jobs_center().submit(
            ifc_job.KIND, request or ifc_job.request(local, cache=cache),
            on_partial=partial, on_done=done, on_failed=failed)
        self.changed.emit()

    def _ifc_piece(self, generation):
        """One piece of the answer unpickled (a turn of the window, timed by the jobs' center as ifc_read.unpack); the
        next one asked for the next turn; with the last, the reading given to the dialog (ifc_read.found)."""
        held = self._ifc_unpack
        if held is None or held[0] != generation or generation != self._generation:
            return
        _generation, unpack, started, from_memory = held
        if not unpack.step():
            self.center.piece("ifc_read.unpack", self._ifc_piece, generation)
            return
        self._ifc_unpack = None
        found = unpack.result
        if from_memory:
            found["read_seconds"] = round(time.monotonic() - started, 2)
            found["from_memory"] = True
        # what the dialog makes of it (its choices, its preview, the plan asked): the receiver's own work, on a turn
        # of its own, timed under its own name
        self.center.piece("dialog.ifc_found", self._ifc_done, generation, found)

    def _read_rvt(self, local):
        """A Revit file: its version and preview, and what to do; its geometry cannot be read (study 32)."""
        import base64

        from meridiana.app.exchange import rvt_read
        self._state.update(ifcRead=False, rvtInfo=None)
        self._status = ""
        try:
            info = rvt_read.read(local)
        except rvt_read.RvtError as error:
            self._status = _("This is not a Revit file Meridiana can read: {why}").format(why=error)
            self.changed.emit()
            return
        years = rvt_read.installed_revit()
        usable = rvt_read.can_open(info["format"], years)
        version = info["format"] or _("unknown")
        lines = [_("Meridiana cannot read the geometry of a Revit file: its format is Autodesk's and is not published. "
                   "It needs an IFC exported from Revit.")]
        if usable:
            lines.append(_("On this PC, Revit {year} can open it (it upgrades a copy): File > Export > IFC, IFC 2x3 or 4, "
                           "with the option to export only the elements visible in a 3D view without furniture; then "
                           "choose that IFC here.").format(year=usable))
        elif years:
            lines.append(_("Revit {have} on this PC cannot open it: Revit never opens what a later version saved. Ask for "
                           "an IFC from whoever has Revit {need} or later.").format(
                               have=", ".join(str(y) for y in years), need=version))
        else:
            lines.append(_("Ask for an IFC from whoever has Revit {need} or later: most architects export one in a few "
                           "minutes.").format(need=version))
        if info["central"]:
            lines.append(_("It is a file of a shared model: work on a detached copy, never on the central model."))
        self._state["rvtInfo"] = dict(
            headline=_("Revit {version} file, {mb} MB").format(version=version, mb=number(info["size"] / 1e6, 0)),
            lines=lines, preview=("data:image/png;base64," + base64.b64encode(info["preview"]).decode("ascii"))
            if info["preview"] else "")
        self.changed.emit()

    def _ifc_failed(self, generation, error):
        if generation == self._generation:
            self._busy = False
            self._status = error
            self.changed.emit()

    def _ifc_done(self, generation, found):
        if generation != self._generation:
            return
        self._busy = False
        self._ifc_found = found
        context = found.get('context') if isinstance(found, dict) else None
        if isinstance(context, dict) and context.get('mesh'):
            from .scene_context import preload
            preload(str(context['mesh']))       # R548: ready in memory when the import is accepted
        place = ifc_import.place_of(found)
        project = self.session.project
        self._state['ifcFile'] = Path(self._state['fileName']).name
        seconds = found.get('read_seconds') or (found.get('times') or {}).get('total') or 0
        self._state['fileDescription'] = _("{schema}, from {app}; read in {s} s.").format(
            schema=found.get('schema', '?'), app=found.get('application') or _('an unknown program'),
            s=number(float(seconds), 1))
        self._state.update(
            how=ifc_import.default_how(place, project),
            north="map" if place.disagree() else "",
            ifcRead=True, rvtInfo=None,
        )
        site = project.site
        here = (number(site.lat, 4), number(site.lon, 4))
        offered = ifc_import.offers(place, project)
        source = (_("its map conversion ({crs})").format(crs=place.crs or "?") if place.trust == "map"
                  else _("its site «{name}»").format(name=place.site_name))
        km = ifc_import.distance_km(place, site) or 0.0
        choices = [("hand", _("With the mouse on the plan: the model follows the pointer and takes the corners of the "
                              "buildings drawn, a click lays it (C: by coordinates)")),
                   ("origin", _("At the middle of the plan: the project stays at {lat}, {lon}").format(lat=here[0], lon=here[1]))]
        if "file" in offered:
            choices.append(("file", _("Where the file says, by {source}: {km} km from the project's site").format(
                source=source, km=number(km, 2 if km < 10 else 0))))
        if "site" in offered:
            choices.append(("site", _("Move the project's site to the file's place ({lat}, {lon}): {km} km away, sun and "
                                      "climate change").format(lat=number(place.lat, 4), lon=number(place.lon, 4),
                                                               km=number(km, 2 if km < 10 else 0))))
        notes = [_("On the plan R or Shift+wheel turns it, C gives its coordinates, Esc gives the import up; afterwards "
                   "M and R move and turn it, Ctrl+Z takes the whole import back.")]
        if place.trust == "default":
            notes.insert(0, _("The file's site ({name}, {lat}, {lon}) is {km} km from the project and looks like a template's: "
                              "not proposed.").format(name=f"«{place.site_name}»" if place.site_name else _("no name"),
                                                      lat=number(place.lat, 4), lon=number(place.lon, 4),
                                                      km=number(km, 0)))
        elif place.trust == "none":
            notes.insert(0, _("The file does not say where it is."))
        self._state["ifcPlaceNote"] = " ".join(notes)
        self._fields = [choice("how", _("Where the buildings go"), choices)]
        if found.get("solids"):
            # R400: how much of the model comes in: the solids by group, by element or none; which; where
            self._state.update(solids=ifc_import.default_solids(found), solidKinds="all", zone="all", zoneBox=None)
            self._fields += [
                choice("solids", _("The model's solids, as outlines with their heights"), [
                    ("groups", _("One body for each group of the model (an assembly, a skid): the lightest")),
                    ("elements", _("One body for each element: finer, many bodies")),
                    ("none", _("None: only the roofs and what stands on them"))]),
                choice("solidKinds", _("Which"), [
                    ("all", _("Everything")), ("building", _("The building: walls, slabs, roofs, structure")),
                    ("plant", _("The installations and the machines: what is not the building"))]),
                choice("zone", _("Where"), [
                    ("all", _("The whole model")),
                    ("box", _("Only inside the rectangle drawn on the preview (drag on it)"))])]
        names = ifc_import.storeys_of(found)
        self._state["storeys"] = list(names)
        if len(names) > 1:
            # r22-ifc: the storeys to take, all of them at first (the roofs, the solids, the 3D, the shadows)
            self._fields.append(field("storeys", _("Storeys"), "checks", options=[
                {"value": n, "label": n or _("On no storey")} for n in names]))
        self._state["shade"] = "off"
        if (found.get("context") or {}).get("mesh"):
            # r22-ifc: the model's true shapes as the calculation's shadows (ifc_shade), off unless chosen
            self._fields.append(choice("shade", _("The shapes of the model cast shadows on the modules"), [
                ("off", _("No: the bodies cast them, as outlines with their heights")),
                ("20", _("Yes, what stands above the modules within 20 m of them")),
                ("50", _("Yes, what stands above the modules within 50 m of them")),
                ("all", _("Yes, the whole model: the slowest calculation"))]))
        self._state["terrain"] = "off"
        ground = sum(1 for s in found.get("solids") or [] if s.get("terrain"))
        if ground and (found.get("context") or {}).get("mesh"):
            # R575 D4: the model's terrain, recognised, is left out unless asked: never a body, an obstacle, a shadow
            self._fields.append(choice("terrain", ngettext("The model's terrain ({n} element)", "The model's terrain ({n} elements)",
                                                       ground).format(n=ground), [
                ("off", _("Left out: the 3D, the preview and the view frame the building")),
                ("on", _("Drawn in the 3D, as it is in the model"))]))
        if place.disagree():
            self._fields.append(
                choice(
                    "north",
                    _("Where north is"),
                    [
                        ("map", _("By the map conversion: {deg}° from the model's Y axis").format(deg=number(place.north_map, 1))),
                        ("context", _("By the TrueNorth: {deg}°").format(deg=number(place.north_context, 1))),
                    ],
                )
            )
        self.fieldsChanged.emit()
        self._plan_ifc()

    def _zone_ring(self):
        x0, y0, x1, y1 = (float(v) for v in self._state["zoneBox"])
        return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]

    def _plan_ifc(self):
        if self._ifc_found is None:
            return
        held, photo = self._ifc_found, self.session.photo()     # R598: made a project in the job, not here
        how, north = self._state["how"], self._state["north"] or None
        filename = self._state["fileName"]
        # R400: the solids chosen, the kinds and the zone drawn on the preview
        box = self._state.get("zoneBox") if self._state.get("zone") == "box" else None
        options = dict(solids=self._state.get("solids") or None, kinds=self._state.get("solidKinds") or "all",
                       zone=tuple(float(v) for v in box) if box and len(box) == 4 else None,
                       shade=self._state.get("shade") or "off", terrain=self._state.get("terrain") == "on")
        names = ifc_import.storeys_of(self._ifc_found)
        chosen = [n for n in names if n in set(self._state.get("storeys") or [])]
        if len(names) > 1 and len(chosen) < len(names):
            options["storeys"] = chosen
        self._state["valid"] = False
        self._start_import(import_preview_job.IFC_PLAN, (held, photo, how, north, filename, options), self._planned_ifc)

    def _planned_ifc(self, plan):
        self._ifc_plan = plan
        self._state["ifcLists"] = [
            dict(title=title, items=list(items))
            for title, items in [
                (_("To check"), plan.approximated),
                (_("Left out"), plan.left_out),
            ]
            if items
        ]
        found = self._ifc_found or {}
        counts = found.get("counts") or {}
        kinds: dict = {}
        for b in plan.buildings:
            kinds[b.roof.type] = kinds.get(b.roof.type, 0) + 1
        names = {"flat": _("flat"), "mono": _("mono-pitch"), "gable": _("gable"), "hip": _("hip"), "free": _("free pitches")}
        top = max((b.ridge() for b in plan.buildings), default=0.0)
        facts = [dict(label=_("Bodies"), value=_("{n}: {list}, up to {m} m").format(
            n=len(plan.buildings), list=", ".join(f"{names.get(k, k)} {v}" for k, v in kinds.items()), m=number(top, 1)))]
        pitches = sum(len(b.pitches()) for b in plan.buildings)
        facts.append(dict(label=_("Roof planes"), value=str(pitches)))
        by_kind: dict = {}
        for e, _host in plan.exclusions:
            by_kind[e.kind] = by_kind.get(e.kind, 0) + 1
        facts.append(dict(label=_("On the roofs"), value=(", ".join(
            f"{model.exclusion_names(profile_id=self.session.project.regulatory_profile).get(k, k)} {v}" for k, v in by_kind.items()) or _("nothing"))))
        if counts.get("under_roof"):
            facts.append(dict(label=_("Set aside"), value=_("{n} elements under the roofs (beams, walls): they cast no "
                                                            "shadow").format(n=counts["under_roof"])))
        if found.get("address"):
            facts.append(dict(label=_("Address"), value=" ".join(str(found["address"]).split())))
        listing = found.get("listing") or {}
        missing = listing.get("missing_geometry_references")
        empty_geometry = bool(listing) and not (listing.get("elements") or found.get("buildings")
                                                or found.get("supports"))
        if listing:
            classes = sorted((listing.get("classes") or {}).items(), key=lambda kv: -kv[1]["elements"])
            facts.append(dict(label=_("In the file"), value=_(
                "{mb} MB, {entities} entities; {n} elements with a shape in {g} groups, {t} triangles").format(
                    mb=number(listing.get("size_mb") or 0, 0), entities=number(listing.get("entities") or 0, 0),
                    n=number(listing.get("elements") or 0, 0), g=number(listing.get("groups") or 0, 0),
                    t=number(listing.get("triangles") or 0, 0))
                + ("; " + ", ".join(f"{k[3:] if k.startswith('Ifc') else k} {number(v['elements'], 0)}"
                                    for k, v in classes[:4]) if classes else "")))
            if listing.get("instances"):
                facts.append(dict(label=_("Repeated"), value=_("{m} shapes used {n} times").format(
                    m=number(listing.get("maps") or 0, 0), n=number(listing["instances"], 0))))
            left = sum((listing.get("left_out") or {}).values())
            if left:
                facts.append(dict(label=_("Not read"), value=_("{n} items of a kind the fast reading does not make "
                                                               "({kinds})").format(
                    n=number(left, 0), kinds=", ".join(sorted(listing["left_out"])[:4]))))
        if missing and not empty_geometry:
            facts.append(dict(label=_("IFC geometry"),
                              value=_("Some IFC geometry was omitted because references are missing.")))
        self._state["ifcFacts"] = facts
        self._state['ifcDrawing'] = (
            [dict(kind='roof', ring=p.ring) for b in plan.buildings for p in b.pitches()]
            + [dict(kind='building', ring=b.footprint) for b in plan.buildings]
            + [dict(kind='exclusion', ring=e.ring) for e, _h in plan.exclusions]
            + [dict(kind='support', ring=sf.ring) for sf, _h in plan.supports]
            + [dict(kind='left', ring=r) for r in plan.zone_rings]
            + ([dict(kind='zone', ring=self._zone_ring())] if self._state.get("zone") == "box"
               and self._state.get("zoneBox") else []))
        self._state["faces"] = [
            [[x, y, 0.0] for x, y in b.footprint] for b in plan.buildings
        ]
        self._status = ifc_import.problem(plan)
        if not (self._status or plan.buildings or plan.supports):
            self._status = (_("No IFC geometry can be displayed because geometric references are missing.")
                            if missing and empty_geometry else _("Nothing to add."))
        self._state["valid"] = not self._status

    def _pvsyst_head(self, project):
        self._pv_project = project
        self._state["variants"] = [
            {
                "label": f"{v.path.suffix[1:]} · {v.comment or '?'}",
                "index": i,
                "detail": ", ".join(
                    x for x in (v.system_kind, v.version, v.computed) if x
                ),
            }
            for i, v in enumerate(project.variants)
        ]
        self._state["selectedVariants"] = (
            list(range(len(project.variants))) if len(project.variants) <= 4 else [0]
        )
        if not project.variants:
            self._status = _("No variants found next to the project file.")

    @Slot(int, bool)
    def selectVariant(self, index, selected):
        if self._busy:
            return
        self._pv_result = None
        self._state['valid'] = False
        self._state['summary'] = []
        values = set(self._state["selectedVariants"])
        if selected:
            values.add(index)
        else:
            values.discard(index)
        self._state["selectedVariants"] = sorted(values)
        self.changed.emit()

    @Slot()
    def readVariants(self):
        if self._pv_project is None or self._busy:
            return
        chosen = list(self._state["selectedVariants"])
        if not chosen:
            self._status = _("Choose a variant.")
            self.changed.emit()
            return
        self._pv_result = None
        self._state.update(valid=False, summary=[])
        self._start_import(import_preview_job.PVSYST_MAP, (self._pv_project, chosen, language()), self._mapped_pvsyst)

    def _mapped_pvsyst(self, result):
        self._pv_result = result
        report = result[1]
        self._state["summary"] = [
            f"{title}: " + str(item)
            for title, items in [
                (_("Read"), report.read),
                (_("Approximated"), report.approximated),
                (_("Not imported"), report.not_imported),
                (_("Missing"), report.missing),
            ]
            for item in items
        ]
        self._state["valid"] = True

    @Slot(str)
    def filterShortcuts(self, text):
        defaults = shortcuts.bindings({})
        rows = [
            dict(
                id=c.id,
                label=shortcuts.plain(c.text),
                keys=", ".join(self.bindings.get(c.id, [])),
                defaults=", ".join(defaults[c.id]),
            )
            for c in shortcuts.commands()
        ]
        self._state["shortcuts"] = [
            r
            for r in rows
            if text.lower() in " ".join(str(v) for v in r.values()).lower()
        ]
        self.changed.emit()

    @Slot(int, int, result=str)
    def captureKey(self, key, modifiers):
        return QKeySequence(
            QKeyCombination(Qt.KeyboardModifier(modifiers), Qt.Key(key))
        ).toString(QKeySequence.SequenceFormat.PortableText)

    @Slot(str, str, result=str)
    def shortcutVerdict(self, cid, keys):
        why = shortcuts.problem(keys)
        if why:
            return why
        names = {c.id: shortcuts.plain(c.text) for c in shortcuts.commands()}
        others = shortcuts.clashes(self.bindings, cid, keys)
        return (
            _("{keys} is used by {what}: there it would stop working.").format(
                keys=keys, what=", ".join(names[o] for o in others)
            )
            if others
            else ""
        )

    @Slot(str, str, result=bool)
    def assignShortcut(self, cid, keys):
        if cid not in self.bindings:
            return False
        if keys and shortcuts.problem(keys):
            self._status = shortcuts.problem(keys)
            self.changed.emit()
            return False
        normalized = shortcuts.normalize(keys) if keys else ""
        if normalized:
            for other in shortcuts.clashes(self.bindings, cid, normalized):
                self.bindings[other] = [
                    k for k in self.bindings[other] if k != normalized
                ]
        self.bindings[cid] = [normalized] if normalized else []
        self.filterShortcuts("")
        return True

    @Slot(str)
    def resetShortcut(self, cid):
        defaults = shortcuts.bindings({})
        if cid:
            self.bindings[cid] = list(defaults[cid])
        else:
            self.bindings = defaults
        self.filterShortcuts("")

    @Slot(str)
    def refreshRegistry(self, text=""):
        if self.registry is None:
            return
        self._state["clients"] = self.registry.list_clients(text)
        self._state["jobs"] = self.registry.list_jobs(
            text,
            client_id=self._state.get("client_id", "") if self._kind == "new" else "",
        )
        self._state["canExport"] = True
        for f in self._fields:
            if f["key"] == "client_id":
                f["options"] = [{"value": "", "label": _("No client")}] + [
                    {"value": r["id"], "label": r["name"]}
                    for r in self._state["clients"]
                ]
            if f["key"] == "job_id":
                f["options"] = [{"value": "", "label": _("No job")}] + [
                    {"value": r["id"], "label": r["code"] + " " + r["name"]}
                    for r in self._state["jobs"]
                ]
        self.fieldsChanged.emit()
        self.changed.emit()

    def _registry_action(self, function):
        if self.registry is None:
            self._status = _("No registry is open.")
            self.changed.emit()
            return False
        try:
            function()
        except (ValueError, OSError) as error:
            self._status = str(error)
            self.changed.emit()
            return False
        self._status = ""
        self.refreshRegistry("")
        self.registryChanged.emit()
        return True

    @Slot(str, result=bool)
    def saveClient(self, name):
        return self._registry_action(lambda: self.registry.create_client(name))

    @Slot(str, str, str, bool, result=bool)
    def saveJob(self, code, name, client, reserved):
        return self._registry_action(
            lambda: self.registry.create_job(
                code, name, client, status="in_progress", reserved=reserved
            )
        )

    @Slot(str)
    def selectJob(self, jid):
        if self.registry is None:
            return
        self._state["selectedJob"] = jid
        self._state["jobDetail"] = self.registry.job(jid) or {}
        self._state["folders"] = self.registry.list_folders(jid)
        self._state["projects"] = self.registry.list_projects(jid)
        self.changed.emit()

    @Slot(str, result=bool)
    def linkFolder(self, path):
        path = QUrl(path).toLocalFile() if path.startswith("file:") else path
        ok = self._registry_action(
            lambda: self.registry.link_folder(
                self._state.get("selectedJob", ""), Path(path)
            )
        )
        if ok:
            self.selectJob(self._state["selectedJob"])
        return ok

    @Slot(str, bool, result=bool)
    def manifestConsent(self, fid, allowed):
        ok = self._registry_action(
            lambda: self.registry.set_manifest_consent(fid, allowed)
        )
        if ok:
            self.selectJob(self._state["selectedJob"])
        return ok

    @Slot(str)
    def importRegistry(self, path):
        from meridiana.data.registry import read_exchange

        path = QUrl(path).toLocalFile() if path.startswith("file:") else path
        self._pending_import = None
        self._state["canApplyImport"] = False

        def read():
            data = read_exchange(Path(path))
            preview = self.registry.preview_import(data)
            self._pending_import = data
            self._state["canApplyImport"] = not preview["conflicts"]
            self._state["summary"] = [
                _(
                    "Import preview: {new} new, {updated} updated, {unchanged} unchanged."
                ).format(**preview),
                *preview["conflicts"],
            ]

        self._registry_action(read)

    @Slot(result=bool)
    def applyImport(self):
        if self._pending_import is None or not self._state["canApplyImport"]:
            return False
        if not self._registry_action(
            lambda: self.registry.import_data(self._pending_import)
        ):
            return False
        self._pending_import = None
        self._state["canApplyImport"] = False
        self.changed.emit()
        return True

    @Slot(result=bool)
    def hasReservedJobs(self):
        return bool(
            self.registry
            and any(
                j["reserved"] for j in self.registry.list_jobs(include_archived=True)
            )
        )

    @Slot(str, bool, result=bool)
    def exportRegistry(self, path, consent=False):
        if self.hasReservedJobs() and not consent:
            self._status = self.labels["reservedExport"]
            self.changed.emit()
            return False
        path = QUrl(path).toLocalFile() if path.startswith("file:") else path
        return self._registry_action(lambda: self.registry.export(Path(path)))

    @Slot()
    def checkUpdate(self):
        def checked(release):
            if release is None or not updates.is_newer(release.version):
                self._status = _("You are using the latest version.")
                self._state.update(hasInstaller=False, releaseUrl='', releaseNotes='')
                return
            self._release = release
            self._installer = (
                updates.installer_of(release) if updates.installed_build() else None
            )
            self._state.update(
                releaseUrl=release.url,
                releaseLink=_("The release and its signed files: <a href=\"{url}\">{url}</a>").format(url=html.escape(release.url, quote=True)),
                releaseNotes=release.notes[:4000],
                hasInstaller=self._installer is not None,
                title=_("Version {version} is available").format(
                    version=release.version
                ),
            )

        def latest():
            try:
                return updates.latest_release()
            except updates.NoRelease:
                return None
            except updates.UpdateError as error:      # r28: said as what it is, not as a bare socket error
                raise updates.UpdateError(_("The check for updates failed: {error}").format(error=error)) from None
        self._start(latest, checked)

    @Slot()
    def downloadUpdate(self):
        if self._installer is None:
            return
        if self.paths is None:
            self._status = _("Choose a download folder first.")
            self.changed.emit()
            return
        self._cancel_download = threading.Event()
        asset = self._installer
        destination = Path(self.paths.cache) / "updates" / asset.name
        cancelled = self._cancel_download

        def download():
            destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                updates.download(asset, destination, cancelled=cancelled)
            except updates.UpdateError as error:      # r28: nothing was installed; said with the reason
                raise updates.UpdateError(_("The update was not installed: {error}").format(error=error)) from None
            return str(destination)

        def downloaded(path):
            if not cancelled.is_set():
                self.installerReady.emit(path)

        self._start(download, downloaded, UPDATE_DOWNLOAD)

    @Property(QObject, constant=True)
    def mapBackend(self):
        if self._map is None:
            from .dialogs_map import DialogMap

            self._map = DialogMap(self)
            self._privacy()
            if self.candidate:
                self._map.set_point(self.candidate.lat, self.candidate.lon)
        return self._map

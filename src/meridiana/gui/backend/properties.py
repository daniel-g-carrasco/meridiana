"""Autonomous properties adapter: stable fields, transactional edits and guarded drafts."""
from __future__ import annotations

import copy
import math
from dataclasses import replace

from PySide6.QtCore import QTimer, QObject, Property, QLocale, Signal, Slot, Qt
from PySide6.QtGui import QGuiApplication

from meridiana.core.layout import manual
from meridiana.core.geometry import props, roofs, sides
from meridiana.app.interface import layout_commands, quantity
from meridiana.core.rules import registry as profiles
from meridiana.app.interface.fields import field_label
from meridiana.i18n import _, current, number
from meridiana.app.interface import laying_panel as laying
from meridiana.gui.backend.property_field import PropertyField
from meridiana.gui.backend.properties_schema import build_schema, common_schema, support_now, support_reference

from . import activity


MAX_WARM_FIELDS = 200           # warmForms makes no form ahead with more fields than this


class PropertiesBackend(QObject):
    sectionsChanged = Signal()
    formAdded = Signal(str)         # a form of a new shape built: its key, for QML to make its items once
    formChanged = Signal()          # which form is the current one
    epochChanged = Signal()
    changed = Signal()
    confirmationChanged = Signal()
    actionRequested = Signal(str, str, str)
    errorOccurred = Signal(str)
    notice = Signal(str)            # a short sentence for the status bar (R487): what a change took out (D3)

    def __init__(self, session, parent=None, defaults=False):
        super().__init__(parent)
        self.session = session
        # R523: the Plant's panel shows the defaults of the next sub-fields when no sub-field is selected
        self._defaults = defaults
        self._sections, self._previous = [], []
        self._fields, self._shape = {}, ()
        # One form kept alive for each shape ever shown (the key and kinds of its fields), its QML items with it:
        # choosing a building again changes the values of fields already built, nothing is made from scratch
        # (06/11/2026, the Quick's slowness: 0.4-1.2 s to rebuild the form at every edit and selection).
        self._forms, self._current = {}, ''
        self._epoch, self._error = 0, ''
        self._subject, self._kind, self._oid = None, 'site', ''
        self._many = []
        self._pending, self._confirmation = None, {}
        self._closed = False
        # whether QML is still being made in slices (the engine's incubation: properties_part.install gives it); a form
        # made ahead waits for it (warmForms)
        self.making = lambda: False
        self._warm_timer = QTimer(self, singleShot=True)
        self._warm_timer.timeout.connect(self.warm_when_idle)
        session.subscribe(self._on_change)
        session.undo.listeners.append(self._undo_changed)
        self.refresh()

    def close(self):
        if not self._closed:
            self._closed = True
            self._warm_timer.stop()
            if self._on_change in self.session.listeners:
                self.session.listeners.remove(self._on_change)
            if self._undo_changed in self.session.undo.listeners:
                self.session.undo.listeners.remove(self._undo_changed)

    def _undo_changed(self):
        self.changed.emit()

    @Property('QVariantList', notify=sectionsChanged)
    def sections(self):
        return self._sections

    @Property('QVariantList', notify=sectionsChanged)
    def previousSections(self):
        return self._previous

    @Property(str, notify=formChanged)
    def currentForm(self):
        return self._current

    @Property('QStringList', notify=formAdded)
    def formKeys(self):
        return [key for key, _sections, _fields in self._forms.values()]

    @Slot(str, result='QVariantList')
    def formSections(self, key):
        """The sections of the form `key`, their fields the same objects for as long as the backend lives."""
        for found, sections, _fields in self._forms.values():
            if found == key:
                return sections
        return []

    @Property(int, notify=epochChanged)
    def epoch(self):
        return self._epoch

    @Property(str, notify=changed)
    def kind(self):
        return self._kind

    @Property('QVariantList', notify=changed)
    def moduleTargets(self):
        return list(self._many or [self._oid]) if self._kind == 'subfield' else []

    @Property(str, notify=changed)
    def objectId(self):
        return self._oid

    @Property(str, notify=changed)
    def error(self):
        return self._error

    @Property(bool, notify=changed)
    def canUndo(self):
        return self.session.undo.can_undo()

    @Property(bool, notify=changed)
    def canRedo(self):
        return self.session.undo.can_redo()

    @Property('QVariantMap', notify=confirmationChanged)
    def confirmation(self):
        return self._confirmation

    @Property('QVariantMap', constant=True)
    def labels(self):
        return dict(undo=_('Undo'), redo=_('Redo'), cancel=_('Cancel'), help=_('Help'),
                    adapt=_('Adapt the rows'), again=_('Lay again automatically'),
                    accept=_('Yes'), search=_('Number or words of the activity'))

    def field(self, key):
        return self._fields.get(key)

    def _target(self):
        p, kind, oid = self.session.project, self._kind, self._oid
        if kind == 'building':
            return p.building(oid)
        if kind == 'subfield':
            return self.session.subfield(oid)
        if kind == 'exclusion':
            return next((e for e in p.exclusions if e.id == oid), None)
        if kind == 'prop':
            return p.prop(oid)
        return p                                # the site, and the defaults of the next sub-fields (R523)

    def _thing(self, oid):
        keep, self._oid = self._oid, oid
        try:
            return self._target()
        finally:
            self._oid = keep

    def _on_change(self, topics):
        if 'restored' in topics or 'file' in topics:
            self._epoch += 1
            self.epochChanged.emit()
        if getattr(self, '_warm', False) and any(t.startswith('layout:') for t in topics):
            QTimer.singleShot(600, self.warm_when_idle)
        if any(t.startswith('project:') or t.startswith('layout:') for t in topics) or topics & {'selection', 'restored', 'file'}:
            self.refresh()

    @Slot()
    def refresh(self):
        kind, oid = self.session.selection
        if kind == 'row':
            kind, oid = 'subfield', oid.partition('/')[0]
        if kind not in ('building', 'subfield', 'exclusion', 'prop'):
            kind, oid = 'site', ''
        if self._defaults and kind != 'subfield':
            kind, oid = 'defaults', ''
        self._kind, self._oid = kind, oid
        obj = self._target()
        if obj is None:
            self._kind, self._oid, obj = ('defaults' if self._defaults else 'site'), '', self.session.project
        self._many = self.session.selected_many() if self._kind not in ('site', 'defaults') else []
        subject = self._kind, self._oid, tuple(self._many), self.session.project.variant
        if subject != self._subject:
            self._subject = subject
            self._epoch += 1
            self._error = ''
            self.epochChanged.emit()
        schema = (common_schema(self.session, self._kind, [self._thing(oid) for oid in self._many]) if self._many else
                  build_schema(self.session, self._kind, obj))
        # Labels/options may change without changing the control's shape.
        shape = self._shape_of(schema)
        if shape == self._shape:
            for section in schema:
                for data in section['fields']:
                    self._fields[data['id']].update(data)
        else:
            # The preceding form stays alive, as every form of a shape already seen: QML crossfades to the next one
            # without passing through an empty Loader (R377) and without building anything twice.
            self._previous = self._sections
            new = shape not in self._forms
            form = self._form_for(shape, schema, announce=False)
            self._current, self._sections, self._fields = form
            self._shape = shape
            if new:
                # told once it is the current one: the page makes the form asked for at once, only those made ahead
                # (warmForms) a slice at a time
                self.formAdded.emit(form[0])
            self.formChanged.emit()
            self.sectionsChanged.emit()
        self.changed.emit()

    def _form_for(self, shape, schema, announce=True):
        """The form of this shape, made now (its QML items with it, through formAdded: told by the caller when not
        `announce`) or found with its values brought up to date."""
        form = self._forms.get(shape)
        if form is None:
            fields, sections = {}, []
            for section in schema:
                own = [PropertyField(data, self) for data in section['fields']]
                fields.update((f.data['id'], f) for f in own)
                sections.append({**section, 'fields': own})
            added = f'form{len(self._forms)}'
            form = self._forms[shape] = (added, sections, fields)
            if announce:
                self.formAdded.emit(added)
        else:
            for section in schema:
                for data in section['fields']:
                    form[2][data['id']].update(data)
        return form

    @staticmethod
    def _shape_of(schema):
        return tuple((section['key'], tuple((f['id'], f['kind']) for f in section['fields'])) for section in schema)

    def warm_when_idle(self):
        if self._closed:
            return
        delay = activity.wait_left_ms()
        if delay:
            if not self._warm_timer.isActive():
                self._warm_timer.start(delay)
        else:
            self.warmForms()

    @Slot()
    def warmForms(self):
        """The forms a selection will show first (a building, a sub-field: the project's first ones) built while the
        window is idle after the opening (R465): the first selection of each kind no longer pays 0,3-0,5 s for the
        form's items. One form per call, the next scheduled after it, so the window stays free in between."""
        if self._closed:
            return
        if self.making() or QGuiApplication.mouseButtons() != Qt.MouseButton.NoButton:
            # Give requested QML and pointer gestures priority over forms made ahead (R598, r32-lentezze).
            QTimer.singleShot(400, self.warm_when_idle)
            return
        self._warm = True
        p = self.session.project
        # A sub-field's form depends on its layout: built once the layout is there (and again when it comes).
        laid = [sf for sf in p.subfields if not isinstance(self.session.results.get(sf.id), (type(None), Exception))]
        things = [('building', b.id) for b in p.buildings] + [('subfield', sf.id) for sf in laid]
        # every object: the shapes repeat, each distinct one is built once. One object's schema per turn (R598: all of
        # them in one call held the window 50-200 ms after every layout on Rho); the form's items are made a slice at a
        # time by the page (PropertiesPage.qml)
        self._warm_left = things
        self._warm_next()

    def _warm_next(self):
        if self._closed or not getattr(self, '_warm_left', None):
            return
        kind, oid = self._warm_left.pop(0)
        thing = self._thing_of(kind, oid)
        if thing is not None:
            schema = build_schema(self.session, kind, thing)
            # too big to make ahead without holding the window: made if chosen
            if sum(len(section['fields']) for section in schema) <= MAX_WARM_FIELDS:
                shape = self._shape_of(schema)
                if shape not in self._forms:
                    self._form_for(shape, schema)
                    self._warm_left = []
                    QTimer.singleShot(400, self.warm_when_idle)
                    return
        if self._warm_left:
            QTimer.singleShot(0, self._warm_next)

    def _thing_of(self, kind, oid):
        p = self.session.project
        return p.building(oid) if kind == 'building' else self.session.subfield(oid)

    def _edit_counting(self, label, change):
        laying.edit_counting(self.session, self.notice.emit, label, change)

    def _refuse(self, why):
        self._error = _('Not changed: {why}').format(why=why)
        self.changed.emit()
        self.errorOccurred.emit(self._error)
        return False

    def _read(self, data, value):
        if data['kind'] == 'number':
            if isinstance(value, bool):
                raise ValueError(_('Enter a number'))
            if isinstance(value, str):
                if data['special'] and value.strip() == data['special']:
                    return data['minimum']
                unit = data['unit']
                if unit in ('m', '°'):
                    value = quantity.parse(value, 'length' if unit == 'm' else 'angle', unit)
                elif data['id'].startswith('rules.'):
                    value = quantity.scalar(value, unit)
                else:
                    text = value.strip()
                    if unit and text.endswith(unit):
                        text = text[:-len(unit)].strip()
                    # The numeric fields use the window's locale.
                    locale = QLocale(current().locale)
                    group = locale.groupSeparator()
                    # QDoubleSpinBox accepts a grouping separator even when CLDR
                    # would omit it for four digits (Italian 1.000). QuantityField
                    # deliberately follows its stricter core parser instead.
                    if group in text:
                        if text.startswith(group) or text.endswith(group) or group * 2 in text:
                            raise ValueError(_('Enter a number'))
                        text = text.replace(group, '')
                    value, valid = locale.toDouble(text)
                    if not valid:
                        raise ValueError(_('Enter a number'))
            value = float(value)
            if not math.isfinite(value):
                raise ValueError(_('Enter a number'))
            rounded = round(value, data['decimals'])
            # Never round a declared limit onto the passing side of the threshold.
            if data['id'].startswith('rules.') and not math.isclose(value, rounded, rel_tol=0, abs_tol=1e-12):
                raise ValueError(_('Enter a number'))
            value = rounded
            if not data['minimum'] <= value <= data['maximum']:
                raise ValueError(_('{value} is out of the range, from {lo} to {hi}').format(
                    value=number(value), lo=number(data['minimum']), hi=number(data['maximum'])))
            return int(value) if not data['decimals'] else value
        if data['kind'] == 'choice':
            if not any(type(value) is type(o['value']) and value == o['value'] and o['enabled'] for o in data['options']):
                raise ValueError(_('Choose an item from the list'))
            return value
        if data['kind'] == 'check':
            if not isinstance(value, bool):
                raise ValueError(_('Choose an item from the list'))
            return value
        return str(value).strip()

    @Slot(str, 'QVariantMap', result=bool)
    def commitProduct(self, key, record):
        return self.set_modules(self.moduleTargets, key, record)

    def set_modules(self, targets, key, record):
        from copy import copy
        from meridiana.data import catalog
        from .products import module_key

        p = self.session.project
        mid = p.default_module() if key == 'project' else key or module_key(record)
        module = p.modules.get(mid) or (catalog.for_project(record) if record else None)
        if not targets or not module or not set(targets) <= {sf.id for sf in p.subfields}:
            return False
        preview = copy(p)
        preview.modules = {**p.modules, mid: module}
        operation = (tuple(targets), mid, module, key != 'project')
        if any(manual.needs_asking(preview, sid, mid) for sid in targets):
            self._ask('module', operation, _('A module of other sizes'),
                      _('The new module differs by more than 2 cm from the one the rows by hand were drawn with. '
                        'Adapt the rows (the same places and modules, the gaps kept), or lay the sub-field again automatically?'))
        else:
            self._apply_modules(operation, True)
        return True

    def _apply_modules(self, operation, adapt):
        targets, mid, module, override = operation

        def apply(p):
            p.modules.setdefault(mid, module)
            gone = 0
            for sf in p.subfields:
                if sf.id in targets:
                    if sf.module != mid:
                        gone += manual.change_module(p, sf.id, mid, adapt)(p) or 0
                    sf.module_override = override
            return gone

        self._edit_counting(_('Choose a module'), apply)

    @Slot(str, 'QVariant', result=bool)
    @Slot(str, 'QVariant', int, result=bool)
    def commit(self, key, value, epoch=-1):
        field = self.field(key)
        if epoch >= 0 and epoch != self._epoch:
            return False
        if key == 'module' and field and field.data['kind'] == 'product':
            return self.commitProduct(value, {})
        if field is None or not field.data['enabled'] or field.data['kind'] not in ('text', 'number', 'choice', 'check'):
            return False
        try:
            value = self._read(field.data, value)
            if self._kind == 'defaults':
                self._commit_default(key, value)
            elif self._many:
                self._commit_many(key, value)
            else:
                changes = self._changes(key, value)
                if changes is not None:
                    self._apply(changes)
        except (ValueError, KeyError, TypeError) as error:
            return self._refuse(str(error))
        self._error = ''
        self.changed.emit()
        return True

    def _changes(self, key, value):
        p, target = self.session.project, self._target()
        if key == 'name':
            return {'name': value or target.name}
        if self._kind == 'site':
            if key == 'regulatory_profile':
                self.session.edit(_('Regulatory profile'), lambda project: project.choose_profile(value))
                return None
            if key.startswith('network.'):
                return {'network': replace(p.network, **{key.split('.')[1]: value})}
            if key.startswith('rules.'):
                rules = {**(p.rules or {}), key.split('.')[1]: value}
                profiles.for_project(p).validate_inputs({'rules': rules})
                return {'rules': rules}
            if key.startswith('consent.'):
                return {'network_consent': p.consent_for(key.split('.', 1)[1], bool(value))}
        if key.startswith('side.'):
            path = 'footprint' if self._kind == 'building' else 'ring'
            return {path: sides.stretch(getattr(target, path), int(key.split('.')[1]), value)}
        if self._kind == 'building':
            if key == 'roof.type':
                return target.retyped(value)
            if key == 'on':                     # R352: on a building, the base goes to its roof under this outline
                host = p.building(value) if value else None
                if host is None:
                    return {'on': '', 'base': 0.0}
                from meridiana.core.model.model import roof_z
                base = round(max(roof_z(host, target.footprint)), 3)
                if base >= target.wall_top() - 0.1:
                    raise ValueError(_('the roof of {name} stands above this body ({h} m)').format(name=host.name, h=number(base)))
                return {'on': host.id, 'base': base}
            if key == 'base':
                if value >= target.wall_top() - 0.1:
                    raise ValueError(_('the base must stand under the roof ({h} m)').format(h=number(target.wall_top())))
                return {'base': round(value, 3)}
            if key.startswith('saddles.'):
                return {'roof.saddles': {**roofs.saddle_spec(target.roof.saddles), key.split('.')[1]: float(value)}}
            if key == 'roof.covering':
                return {'roof.covering': value, 'roof.tilt': roofs.proposed_tilt(value),
                        **({'roof.ridge_height': None} if target.roof.ridge_height is not None else {})}
            if key in ('roof.tilt', 'roof.percent'):
                return target.slope_written(math.degrees(math.atan(value / 100)) if key.endswith('percent') else value)
            if key == 'height':
                return target.eave_written(value)
            if key == 'roof.keep_ridge':
                return {'roof.keep_eave': not value}
            if key == 'roof.ridge_height':
                if value <= target.height + .01:
                    raise ValueError(_('the ridge must stand above the eave ({h} m)').format(h=number(target.height)))
                return {key: round(value, 3)}
            if key == 'roof.eave_side':
                return {key: value - 1}
            if key.startswith('edge.'):
                return {'roof.edges': target.with_side(int(key.split('.')[1]), value)}
            if key.startswith('free.'):
                prefix, index, part = key.split('.')
                pitches = copy.deepcopy(target.roof.free_pitches)
                pitch = pitches[int(index)]
                if part == 'eave_side':
                    value -= 1
                elif part == 'percent':
                    part, value = 'tilt', math.degrees(math.atan(value / 100))
                elif part == 'ridge':
                    part, value = 'tilt', roofs.free_tilt(pitch['ring'], pitch['eave_side'], pitch['eave'], value)
                    pitch[part] = value         # the ridge written: the slope goes to it from the eave, whatever is kept
                    part = None
                elif part == 'eave_shown':
                    part = 'eave'
                if part in ('eave', 'tilt') and not target.roof.keep_eave:
                    kept = roofs.free_keeping_ridge(pitch['ring'], pitch['eave_side'], pitch['eave'], pitch['tilt'],
                                                    **{'new_eave' if part == 'eave' else 'new_tilt': value})
                    pitch['eave'], pitch['tilt'] = kept
                elif part is not None:
                    pitch[part] = value
                pitch.pop('z', None)
                return {'roof.free_pitches': pitches}
            if key == 'fire.activity':
                return {'fire.' + k: v for k, v in profiles.for_project(self.session.project).activity_call("chosen", value, target.fire.category).items()
                        if getattr(target.fire, k) != v}
            if key == 'fire.subject' and not value:
                return {'fire.' + k: v for k, v in profiles.for_project(self.session.project).activity_call("chosen", 0).items() if getattr(target.fire, k) != v}
            if key == 'fire.category':
                return {k: v for k, v in {key: value, **({'fire.subject': True} if value else {})}.items()
                        if getattr(target.fire, k.split('.')[1]) != v}
        if self._kind == 'subfield':
            if key == 'automatic':
                return {'params.azimuth': None if value else self.field('params.azimuth').data['value']}
            if key.startswith('support.'):
                support = support_now(p, target)
                x, y = support_reference(p, target)
                values = {'x0': x, 'y0': y, 'z0': support.surface().z(x, y), key.split('.')[1]: value}
                return {'support': replace(support, **values)}
            if key.startswith('window.'):
                window = p.fill_params(target).window
                return {'params.window': {k: value if k == key.split('.')[1] else getattr(window, k)
                                          for k in ('day', 'month', 'start', 'end')}}
            if key == 'params.alignment' and target.removed and not target.manual:
                return {key: value, 'removed': manual.removed_on_alignment(
                    p, target, value, self.session.results.get(target.id))}
            if key in ('params.gap', 'params.flush_row_gap') and target.manual and target.rows:
                # Daniel 27/11/2026, point 8: on modules laid by hand the distance moves them (manual.respace), those
                # picked in the plan or all; refused with the reason when there is no room, nothing changed
                keys = [k for s, k in getattr(self.session, 'picked_modules', []) if s == target.id]
                chosen = self.session.selected_module
                if not keys and chosen and chosen[0] == target.id:
                    keys = [chosen[1]]
                spacing = {'gap': value} if key == 'params.gap' else {'row_gap': value}
                self.session.edit(_('Change {what}').format(what=field_label(key, 'subfield')),
                                  manual.respace(p, target.id, keys=keys, result=self.session.results.get(target.id),
                                                 **spacing))
                return None
            if key == 'params.mounting' and value != p.fill_params(target).mounting:
                question = laying.mounting_question(p, target, value, self.session.results.get(target.id))
                if question:
                    self._ask('convert', value, _('Another mounting'), question)
                    return None
            if laying.retunes(target, key):
                self._edit_counting(_('Change {what}').format(what=field_label(key, 'subfield')),
                                    laying.retune(p, target, key, value, self.session.results.get(target.id)))
                return None
            if key == 'module' and target.manual and value != target.module:
                if manual.needs_asking(p, self._oid, value):
                    self._ask('module', value, _('A module of other sizes'),
                              _('The new module differs by more than 2 cm from the one the rows by hand were drawn with. '
                                'Adapt the rows (the same places and modules, the gaps kept), or lay the sub-field again automatically?'))
                else:
                    self._edit_counting(_('Change {what}').format(what=field_label('module', 'subfield')),
                                        manual.change_module(p, self._oid, value))
                return None
        if self._kind == 'prop':
            if key == 'kind':
                return {'kind': value, 'asset': None, **({'height': None, 'width': None, 'length': None}
                                                        if props.family(value) != props.family(target.kind) else {})}
            if key == 'asset':
                from .models3d import ASSET_FOR_KIND
                return {'asset': None if value == ASSET_FOR_KIND.get(target.kind) else value}
            if key == 'rotation':
                return {key: value % 360.}
        return {key: value}

    def _replace_defaults(self, label, values):
        def apply(p):
            mid = values.get('module', 'generic-450')
            if mid != p.default_module():
                manual.project_module(p, mid, p.modules[mid])
            p.layout_defaults = values
        self.session.edit(label, apply)

    def _commit_default(self, key, value):
        """A field of the defaults of the next sub-fields changed (R523): one undo step on the project's
        layout_defaults, only what differs from the program's kept; no sub-field moves."""
        from meridiana.core.layout import layout
        from meridiana.gui.backend.properties_schema import defaults_values
        p = self.session.project
        defaults = copy.deepcopy(p.layout_defaults)
        params = dict(defaults.get('params') or {})
        base = layout.Params()
        if key == 'module':
            defaults['module'] = value
        elif key == 'fire_bands':
            defaults['fire_bands'] = value
        elif key in laying.SLOPES:
            laying.slope_default(defaults, key, value)
        elif key == 'automatic':
            if value:
                params.pop('azimuth', None)
            else:
                params['azimuth'] = 0.
        elif key.startswith('window.'):
            _raw, shown = defaults_values(p)
            window = {k: getattr(shown.window, k) for k in ('day', 'month', 'start', 'end')}
            window[key.split('.')[1]] = value
            params['window'] = window
        elif key.startswith('params.'):
            name = key.split('.')[1]
            default = (layout.NEW_ALIGNMENT if name == 'alignment' else '' if name == 'mounting'
                       else getattr(base, name))
            if value == default:
                params.pop(name, None)
            else:
                params[name] = value
        else:
            raise KeyError(key)
        if params.get('window') == p.sun_window:
            params.pop('window')                # the project's window: nothing of their own
        defaults['params'] = params
        if not params:
            defaults.pop('params')
        if defaults.get('module') == 'generic-450':
            defaults.pop('module')
        if defaults.get('fire_bands') is not True:
            defaults.pop('fire_bands', None)

        def apply(project):
            project.layout_defaults = defaults
        numeric = isinstance(value, (int, float)) and not isinstance(value, bool)
        what = (_('fire-brigade bands') if key == 'fire_bands' else laying.slope_label(key) or field_label(
            'params.window' if key.startswith('window.') else 'params.azimuth' if key == 'automatic' else key))
        self.session.edit(_('Change the defaults: {what}').format(what=what), apply,
                          ('field', 'defaults', '', key) if numeric else None)

    def _commit_many(self, key, value):
        """One change for all that is selected together (R439), computed for each and applied in one undo step: one
        that cannot take it refuses it for all."""
        p, keep, plans = self.session.project, self._oid, []
        if key == 'model.name':             # R604, format 33: the imported model's own name, as the tree renames it
            from meridiana.core.model import imported
            from meridiana.gui.backend.properties_schema import whole_model
            whole = whole_model(p, self._kind, [self._thing(oid) for oid in self._many])
            if whole is None:
                raise ValueError(_('the bodies selected are not one imported model'))
            if value and value != whole.name:
                self.session.edit(_('Rename the imported model'), imported.renamed(whole.key, value))
            return
        try:
            for oid in self._many:
                self._oid = oid
                target = self._target()
                if key == 'module' and target.manual and value != target.module:
                    if manual.needs_asking(p, oid, value):
                        raise ValueError(_('{name} has rows by hand of another size: change its module on its own').format(
                            name=target.name))
                    plans.append(manual.change_module(p, oid, value))
                elif key == 'params.mounting' and target.manual and target.rows and value != target.params.get('mounting'):
                    raise ValueError(_('{name} is laid by hand: change its mounting on its own, to see what it '
                                       'becomes').format(name=target.name))
                elif laying.retunes(target, key):
                    plans.append(laying.retune(p, target, key, value, self.session.results.get(oid)))
                else:
                    plans.append((target, dict(sorted(self._changes(key, value).items()))))
        finally:
            self._oid = keep

        def apply(p):
            gone = 0
            for plan in plans:
                if callable(plan):
                    out = plan(p)
                    gone += out if isinstance(out, int) else 0
                else:
                    self._write(p, *plan)
            return gone
        paths = sorted({path for plan in plans if not callable(plan) for path in plan[1]}) or [key]
        numeric = isinstance(value, (int, float)) and not isinstance(value, bool)
        label = _('Change {what}').format(what=', '.join(field_label(k, self._kind) for k in paths))
        if any(callable(plan) for plan in plans):
            self._edit_counting(label, apply)
        else:
            self.session.edit(label, apply, ('field', self._kind, tuple(self._many), key) if numeric else None)

    def _write(self, p, target, changes):
        for path, value in changes.items():
            head, _sep, tail = path.partition('.')
            if not tail:
                setattr(target, head, value)
                if target is p and head == 'network':
                    p.sync_network()
            elif head == 'params':
                if tail == 'azimuth' and value is None:
                    target.params.pop('azimuth', None)
                else:
                    target.params[tail] = value
            else:
                setattr(getattr(target, head), tail, value)

    def _apply(self, changes):
        # The Widgets' Signal(..., dict) crosses QVariantMap, whose keys arrive
        # sorted. Keep the same field order in undo labels as that real handler.
        changes = dict(sorted(changes.items()))
        if changes.get('in_group') is False:        # taken out of its model: this body moves alone from now on
            changes = {'group': ''}
        kind, oid = ('project' if self._kind == 'site' else self._kind), self._oid
        target = self._target()

        def apply(p):
            self._write(p, target, changes)
        merge = None
        if len(changes) == 1:
            path, value = next(iter(changes.items()))
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                merge = ('field', kind, oid, path)
        self.session.edit(_('Change {what}').format(what=', '.join(field_label(k, kind) for k in changes)), apply, merge)

    def _ask(self, action, value, title, text):
        self._pending = (action, value, self._kind, self._oid, self.session.state_key())
        self._confirmation = dict(action=action, title=title, text=text)
        self.confirmationChanged.emit()

    @Slot(str, result=bool)
    def confirm(self, choice):
        pending, self._pending = self._pending, None
        self._confirmation = {}
        self.confirmationChanged.emit()
        if pending is None or choice == 'cancel':
            return False
        action, value, kind, oid, state = pending
        if (kind, oid) != (self._kind, self._oid) or state != self.session.state_key():
            return self._refuse(_('The project changed; review the operation again.'))
        if action == 'module' and isinstance(value, tuple) and choice in ('adapt', 'again'):
            self._apply_modules(value, choice == 'adapt')
        elif action == 'module' and choice in ('adapt', 'again'):
            self._edit_counting(_('Change {what}').format(what=field_label('module', 'subfield')),
                                manual.change_module(self.session.project, oid, value, choice == 'adapt'))
        elif action == 'convert' and choice == 'accept':
            change, _before, _after = manual.conversion(self.session.project, oid, value, self.session.results.get(oid))
            self.session.edit(_('Change {what}').format(what=field_label('params.mounting', 'subfield')), change)
        elif action == 'relayout' and choice == 'accept':
            self.session.edit(_('Lay again automatically'), manual.relayout(self.session.project, oid))
        else:
            return False
        return True

    @Slot(str)
    def trigger(self, action):
        field = self.field(action)
        if field is None or field.data['kind'] != 'action' or not field.data['enabled']:
            return
        if action == 'default_height':
            self._apply({'height': None})
        elif action == 'default_measures':
            self._apply({'height': None, 'width': None, 'length': None})
        elif action.startswith('free.') and action.endswith('.swap'):
            i = int(action.split('.')[1])
            f = self._target().roof.free_pitches[i]
            self._apply(self._changes(f'free.{i}.eave_side', roofs.opposite_side(f['ring'], f['eave_side']) + 1))
        elif action == 'flatten':              # R455: the inclined flat roof level again
            self._apply({'roof.plane': None})
        elif action == 'bodies_as_one':         # R440: the bodies of the imported model are this building
            target = self._target()
            ids = [x.id for x in self.session.project.buildings if x.group == target.group and x.id != target.id]

            def apply(p):
                for x in p.buildings:
                    if x.id in ids:
                        x.part_of = target.id
            self.session.edit(_('The bodies of the model are one building'), apply)
        elif action == 'sun_all':
            window = self.session.project.fill_params(self._target()).window
            values = {k: getattr(window, k) for k in ('day', 'month', 'start', 'end')}

            def apply(p):
                p.sun_window = values
                for sf in p.subfields:
                    sf.params.pop('window', None)
            self.session.edit(_('Use the sun window for all sub-fields'), apply)
        elif action in ('fill', 'empty'):
            # R564: one change and one name for each, as the bar's and the menus' (layout_commands)
            self.session.edit(layout_commands.text(action), manual.fill(self.session.project, self._oid, action == 'fill'))
        elif action == 'defaults_reset':
            self._replace_defaults(_("Defaults back to the program's"), {})
        elif action == 'defaults_take':
            values = self.session.project.defaults_of(self._target())
            self._replace_defaults(_('Use as defaults'), values)
        elif action == 'defaults_apply':
            try:
                self.session.edit(_('Apply the defaults'), manual.apply_defaults(self.session.project, self._oid))
            except ValueError as error:
                self._refuse(str(error))
        elif action == 'relayout':
            self._ask(action, None, _('Lay again automatically'), layout_commands.relayout_question())
        else:
            self.actionRequested.emit(action, self._kind, self._oid)

    @Slot(int)
    def highlightSide(self, side):
        self.actionRequested.emit('light_side:' + (str(side) if side >= 0 else ''), self._kind, self._oid)

    @Slot()
    def undo(self):
        self.session.undo.undo()

    @Slot()
    def redo(self):
        self.session.undo.redo()


def install_properties(engine, backend, theme=None):
    from meridiana.gui.backend.controls import install_controls
    tokens = install_controls(engine, theme)
    engine.rootContext().setContextProperty('propertiesBackend', backend)
    engine._properties_backend = backend
    return tokens

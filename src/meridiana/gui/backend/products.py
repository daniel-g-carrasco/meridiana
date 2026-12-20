"""The products of the project (R629, Daniel 15/11/2026, the mix «E+D»): the rows «Module», «Inverter», «Battery» at the
top of the Plant panel and the module of a sub-field, each a field that searches (Controls/ProductField.qml). What the
project has, said with the words of the window's bar; the catalogue searched off the window's thread; every change
through session.edit(), one step of Undo each."""
from __future__ import annotations

import copy

from PySide6.QtCore import QObject, Property, QRunnable, QThreadPool, Signal, Slot

from meridiana.core.energy import plant as core, system
from meridiana.core.layout import manual
from meridiana.core.model import imported
from meridiana.data import catalog
from meridiana.i18n import _, number

# the catalogue's products a search shows under «From the catalogue» (the rest: the catalogue's window)
RESULTS = 8
# the kinds the rows search, and the catalogue's kind of each
KINDS = ('modules', 'inverters', 'batteries')


def module_key(record: dict) -> str:
    """The key a module of the catalogue takes in the project's modules (the one PlantActions.chosen gave it)."""
    return str(record.get('id') or f"pan:{record.get('manufacturer', '')} {record.get('model', '')}")


def model_key(record: dict) -> str:
    """One model of inverter or battery, whatever entries of the plant hold it."""
    return f"{record.get('manufacturer', '')}\t{record.get('model', '')}"


def name_of(record: dict) -> str:
    return f"{record.get('manufacturer', '')} {record.get('model', '')}".strip()


def module_line(record: dict) -> str:
    """A module in a line: its power, its efficiency, its size (what it has of them)."""
    watts = record.get('pmax') or (record.get('power_kw') or 0) * 1000
    parts = [f'{number(watts, 0)} W'] if watts else []
    if record.get('efficiency_pct'):
        parts.append(f"η {number(record['efficiency_pct'], 2)} %")
    if record.get('length') and record.get('width'):
        parts.append(f"{number(record['length'] * 1000, 0, grouping=True)} × {number(record['width'] * 1000, 0, grouping=True)} mm")
    return ' · '.join(parts)


def inverter_line(record: dict) -> str:
    """An inverter in a line: its AC power, its phases, its MPPT, the voltage of its MPPT."""
    parts = []
    if record.get('ac_power_nominal_w'):
        parts.append(_('{kw} kW').format(kw=number(record['ac_power_nominal_w'] / 1000, 1)))
    phases = {1: _('single-phase'), 3: _('three-phase')}.get(record.get('phases'))
    if phases:
        parts.append(phases)
    if record.get('mppt_count'):
        parts.append(f"{number(record['mppt_count'], 0)} MPPT")
    low, high = record.get('mppt_voltage_min_v'), record.get('mppt_voltage_max_v')
    if low and high:
        parts.append(f'{number(low, 0)}–{number(high, 0)} V')
    return ' · '.join(parts)


def battery_line(record: dict) -> str:
    """A battery in a line: its usable energy, its voltage, its chemistry."""
    parts = []
    if record.get('usable_energy_kwh'):
        parts.append(_('{kwh} kWh usable').format(kwh=number(record['usable_energy_kwh'], 1)))
    voltage = {'HV': _('high voltage'), 'LV': _('low voltage')}.get(record.get('voltage_class'))
    if voltage:
        parts.append(voltage)
    if record.get('chemistry'):
        parts.append(str(record['chemistry']))
    return ' · '.join(parts)


LINES = dict(modules=module_line, inverters=inverter_line, batteries=battery_line)


class _Signals(QObject):
    done = Signal(str, int, str, object)


class _Search(QRunnable):
    """The catalogue searched for the words of a row, in the pool: the first RESULTS products, how many match, how many
    the catalogue has of the kind."""

    def __init__(self, kind, text, generation):
        super().__init__()
        self.kind, self.text, self.generation = kind, text, generation
        self.signals = _Signals()

    def run(self):
        try:
            found = catalog.search(self.kind, self.text, limit=None)
            every = len(catalog.load(self.kind))
            rows = [dict(key='', name=name_of(r), line=LINES[self.kind](r), record=r) for r in found[:RESULTS]]
            self.signals.done.emit(self.kind, self.generation, self.text, (rows, len(found), every, ''))
        except Exception as error:  # the worker's boundary: said in the list, the window goes on
            self.signals.done.emit(self.kind, self.generation, self.text, ([], 0, 0, f'{type(error).__name__}: {error}'))


class ProductsBackend(QObject):
    recentChanged = Signal()
    recentSaved = Signal()
    assistantAsked = Signal()
    changed = Signal()
    # the products of a search: the kind, the words asked, the rows, how many match, how many in the catalogue
    found = Signal(str, str, 'QVariantList', int, int)
    catalogAsked = Signal(str, 'QVariantList')     # the catalogue's window, on a kind, for a target ('' the project)
    newAsked = Signal(str, 'QVariantList', bool)         # «New product…» of a kind, for a target
    storageAsked = Signal('QVariantMap')    # the storage's window with this battery: its connection to change

    def __init__(self, session, plant, parent=None):
        super().__init__(parent)
        self.session, self.plant = session, plant
        self.pool = QThreadPool.globalInstance()
        self._generation = {k: 0 for k in KINDS}
        self._jobs = set()
        self._closed = False
        self._recent = {}
        session.subscribe(self._on_change)
        plant.selectionChanged.connect(self.changed)

    def set_recent(self, recent):
        if isinstance(recent, dict):
            self._recent = {k: [r for r in rows if isinstance(r, dict) and r.get('model')][:5]
                            for k, rows in recent.items() if k in KINDS and isinstance(rows, list)}
            self.recentChanged.emit()

    @Property('QVariantMap', notify=recentChanged)
    def recent(self):
        return {k: [dict(name=name_of(r), line=LINES[k](r), record=r) for r in rows]
                for k, rows in self._recent.items()}

    @Slot(str, 'QVariantMap')
    def remember(self, kind, record):
        if kind not in KINDS or not record.get('model'):
            return
        older = [r for r in self._recent.get(kind, []) if model_key(r) != model_key(record)]
        self._recent[kind] = [copy.deepcopy(record), *older[:4]]
        self.recentChanged.emit()
        self.recentSaved.emit()

    def close(self):
        self._closed = True
        if self._on_change in self.session.listeners:
            self.session.listeners.remove(self._on_change)

    def _on_change(self, topics):
        if not self._closed and topics & {'project:energy', 'project:subfields', 'project:defaults', 'file',
                                          'project:variants', 'project:geometry', 'project:text', 'restored'}:
            self.changed.emit()

    # what the rows say

    @Slot()
    def askAssistant(self):
        self.assistantAsked.emit()

    @Slot(str, result=str)
    def tr(self, text):
        return _(text)

    @Property('QVariantMap', constant=True)
    def texts(self):
        return dict(recent=_('Recently used'), inProject=_('In the project'), fromCatalog=_('From the catalogue'), count=_('{n} of {all}'),
                    insteadOf=_('In place of {name}'), oneMore=_('One more model'), addModel=_('Add a model'),
                    catalogue=_('Catalogue'), newProduct=_('New product…'), asProject=_('As the project'),
                    searching=_('Searching…'), none=_('No product has these words.'), search=_('Search: maker, model, power'),
                    units=_('How many'))

    @Property('QVariantMap', notify=changed)
    def rows(self):
        """The words of the three rows, those of the window's bar: empty when the project has none (the row says
        «None (search)»)."""
        e = self.session.project.economics
        battery = e.get('battery') or {}
        units = int(e.get('battery_units') or 1)
        return dict(modules=name_of(self.session.project.modules.get(self.session.project.default_module(), {})),
                    inverters=self._inverter_words(),
                    batteries=(f'{units} × {name_of(battery)}' if units > 1 else name_of(battery)) if battery else '',
                    noInverter=_('None (search)'), noBattery=_('No battery (search)'))

    def _models(self):
        """The models of inverter of the plant, in the order of their units: {key, record, count, first unit}."""
        energy = self.session.project.energy
        entries = system.inverter_entries(energy)
        out = {}
        for n, (e, _k) in enumerate(core.unit_keys(energy), start=1):
            record = entries[e]['record']
            model = out.setdefault(model_key(record), dict(key=model_key(record), record=record, count=0, first=n))
            model['count'] += 1
        return list(out.values())

    def _inverter_words(self):
        models = self._models()
        units = sum(m['count'] for m in models)
        if not models:
            return ''
        if len(models) == 1:
            name = name_of(models[0]['record'])
            return f'{units} × {name}' if units > 1 else name
        return _('{n} inverters, {m} models').format(n=units, m=len(models))

    @Property('QVariantList', notify=changed)
    def modules(self):
        """The modules in the project: the project's and those of the sub-fields, each with who uses it."""
        p = self.session.project
        project = p.default_module()
        names = imported.namer(p)
        users = {}
        for sf in p.subfields:
            users.setdefault(sf.module, []).append(names.subfield(sf))
        keys = [project] + [k for k in users if k != project and k in p.modules]
        out = []
        for key in keys:
            record = p.modules.get(key) or {}
            watts = record.get('pmax') or (record.get('power_kw') or 0) * 1000
            line = ' · '.join(x for x in (f'{number(watts, 0)} W' if watts else '', ', '.join(users.get(key, []))) if x)
            out.append(dict(key=key, name=name_of(record), line=line, checked=key == project))
        return out

    @Property('QVariantList', notify=changed)
    def inverters(self):
        """The models of inverter of the plant, how many units each; the check on the model of the inverter shown."""
        models = self._models()
        energy = self.session.project.energy
        entries = system.inverter_entries(energy)
        keys = core.unit_keys(energy)
        working = self.plant.working
        shown = model_key(entries[keys[working - 1][0]]['record']) if 0 < working <= len(keys) else ''
        shown = shown or (models[0]['key'] if models else '')
        # `maker`: «Add a model» starts its search from the maker of the model checked (Daniel 10/12/2026)
        return [dict(key=m['key'], name=name_of(m['record']), line=inverter_line(m['record']), count=m['count'],
                     checked=m['key'] == shown, maker=m['record'].get('manufacturer', '')) for m in models]

    @Property('QVariantList', notify=changed)
    def batteries(self):
        e = self.session.project.economics
        battery = e.get('battery') or {}
        if not battery:
            return []
        return [dict(key=model_key(battery), name=name_of(battery), line=battery_line(battery),
                     count=int(e.get('battery_units') or 1), checked=True)]

    # the search

    @Slot(str, str)
    def search(self, kind, text):
        """The catalogue searched for `text`, in the pool; the answer comes with `found` (an older one is dropped)."""
        if kind not in KINDS:
            return
        self._generation[kind] += 1
        if not text.split():
            self.found.emit(kind, text, [], 0, 0)
            return
        job = _Search(kind, text, self._generation[kind])
        job.signals.done.connect(self._found)
        self._jobs.add(job)
        self.pool.start(job)

    @Slot(str, int, str, object)
    def _found(self, kind, generation, text, result):
        self._jobs = {j for j in self._jobs if j.generation != generation or j.kind != kind}
        if self._closed or generation != self._generation[kind]:
            return
        rows, matching, every, error = result
        if error:
            self.plant.tell(error)
        self.found.emit(kind, text, rows, matching, every)

    # what a row does

    @Slot(str, 'QVariantList')
    def askCatalogue(self, kind, target):
        self.catalogAsked.emit(kind, target)

    @Slot(str, 'QVariantList', bool)
    def askNew(self, kind, target, adding=False):
        self.newAsked.emit(kind, target, adding)

    @Slot(str, 'QVariantMap')
    def useModule(self, key, record):
        """The module of the project: one of the project (`key`) or of the catalogue (`record`)."""
        mid = key or module_key(record)
        p = self.session.project
        if (mid not in p.modules and not record) or mid == p.default_module():
            return

        module = p.modules.get(mid) or catalog.for_project(record)
        self.session.edit(_('Choose the module of the project'), lambda p: manual.project_module(p, mid, module))

    @Slot(str)
    def checkInverter(self, key):
        for model in self._models():
            if model['key'] == key:
                self.plant.selectUnit(model['first'])
                return

    @Slot(str, int)
    def setInverterCount(self, key, count):
        if count < 1:
            return

        def resize(entries):
            indices = [i for i, e in enumerate(entries) if model_key(e['record']) == key]
            if not indices:
                return
            delta = count - sum(entries[i]['count'] for i in indices)
            if delta > 0:
                entries[indices[-1]]['count'] += delta
            else:
                for i in reversed(indices):
                    removed = min(-delta, entries[i]['count'])
                    entries[i]['count'] -= removed
                    delta += removed
                    if entries[i]['count'] == 0:
                        entries.pop(i)
                    if not delta:
                        break

        self.plant._entries(_('Change how many inverters'), resize)

    @Slot('QVariantMap')
    def useInverter(self, record):
        """A click on an inverter of the catalogue: in place of the model with the check, its units and their strings
        kept (checked again); the first one when the plant has none."""
        shown = next((m['key'] for m in self.inverters if m['checked']), '')

        self.replace_inverter(record, shown)

    def replace_inverter(self, record, shown):
        rec = copy.deepcopy(record)

        def change(entries):
            same = [e for e in entries if model_key(e['record']) == shown]
            if not same:
                entries.append(dict(record=rec, count=1, name=''))
            for e in same:
                e['record'] = copy.deepcopy(rec)
        self.plant._entries(_('Choose the inverter') if not shown else
                            _('{new} in place of {old}').format(new=name_of(rec), old=shown.replace('\t', ' ')), change)

    @Slot('QVariantMap')
    def useBattery(self, record):
        """The battery of the project, the systems in parallel kept (the first time: one). Its connection is the
        storage's («Configure»): with none stated yet the balance reads the battery's own figures, as it did before the
        connections; with one stated that does not take this battery, the storage's window opens with it, to change the
        connection there (the calculation never meets a pairing it refuses)."""
        e = self.session.project.economics
        patch = dict(battery=copy.deepcopy(record), battery_units=int(e.get('battery_units') or 1))
        if e.get('storage_coupling') and not self.plant.checkStorage({**copy.deepcopy(e), **patch})['valid']:
            self.storageAsked.emit(copy.deepcopy(record))
            return
        self.session.edit(_('Choose the battery'), lambda p: p.economics.update(copy.deepcopy(patch)))

    @Slot(int)
    def setBatteryUnits(self, units):
        if units >= 1 and (self.session.project.economics.get('battery') or {}):
            self.session.edit(_('Change how many battery systems'),
                              lambda p: p.economics.update(battery_units=int(units)))

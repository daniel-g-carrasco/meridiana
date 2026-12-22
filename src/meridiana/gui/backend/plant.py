"""Plant page controller. Project changes belong to ProjectSession, physics to energy."""
from __future__ import annotations

import copy
import json
import time
from pathlib import Path

from PySide6.QtCore import QObject, Property, Signal, Slot, QThreadPool, QTimer, QUrl

from meridiana.app import plant_job, plant_search_job
from meridiana.data import catalog
from meridiana.core.energy import plant as core, sizing as sizing_core, system
from meridiana.core.energy.storage import check_storage, operating_battery
from meridiana.core.model import settings as schema
from meridiana.i18n import _, number
from meridiana.app.session import ProjectSession, set_path
from .plant_jobs import PlantJob
from .work import finish
from .plant_presenter import draft_words, input_cards, optimizer_words, present
from .rows import RowsModel

# R731: the slot of the plant's job after a change of the optimizers (gui/backend/work.SHOWN_SLOTS)
OPTIMIZERS_SLOT = 'plant_optimizers'

class _Search:
    """A search the designer asked for (R731): in the layout's process through the jobs' center («sizing», «proposal»,
    app/plant_search_job.py), or on the window's side with its row adopted in the same bar («sizing_free», R522). What
    `_done` reads of it: the kind, what it was asked on (the state key and the layouts' keys), its options."""

    def __init__(self, kind, key, layout_keys, options):
        self.kind, self.key, self.layout_keys, self.options = kind, key, dict(layout_keys), options
        self.handle = None              # the center's: the process job, or the adopted row of a search on this side
        self.thread = None              # the PlantJob of a search on this side
        self.started = time.monotonic()

    @property
    def cancelled(self):
        return self.thread.cancelled if self.thread is not None else _Flag(
            self.handle is not None and self.handle.state == 'cancelled')

    @property
    def enough(self):
        return self.thread.enough

    def interrupt(self):
        if self.thread is not None:
            self.thread.interrupt()
        if self.handle is not None and self.handle.active:
            self.handle.cancel()

    def end(self, state):
        """An adopted search's row goes, saying how it ended (work.finish): "done" only for a proposal given."""
        if self.handle is not None and self.handle.adopted:
            finish(self.handle, state)


class _Flag:
    def __init__(self, on):
        self.on = on

    def is_set(self):
        return self.on


LISTS = ('units', 'strings', 'inputs')     # the plant's lists, each its own property
PAGE_URL = QUrl.fromLocalFile(str(Path(__file__).parents[1] / 'qml/Meridiana/Plant/PlantPage.qml'))


class PlantBackend(QObject):
    # One signal for each family of properties, so that QML recomputes only what moved (06/11/2026, the Quick's
    # slowness: `changed` served fifteen properties and fired four or five times for one edit, each time making
    # every binding read the lists again). `changed` still fires once, after the others, for whoever hangs on it.
    changed = Signal()
    dataChanged = Signal()          # data, units, strings, inputs: the strings laid, once per build
    stateChanged = Signal()         # busy, searching, calculateDirty, layoutDirty, canUndo, canRedo
    projectChanged = Signal()       # settings, storage, subfields: what the project says
    makersChanged = Signal()        # makers and their favourites
    sizingChanged = Signal()        # sizingChoice
    _FAMILIES = ('dataChanged', 'stateChanged', 'projectChanged', 'makersChanged', 'sizingChanged')
    messageChanged = Signal()
    selectionChanged = Signal()
    appearanceChanged = Signal()
    wiringChanged = Signal(object)
    drawRequested = Signal(int, int, int)
    showStringRequested = Signal(int)
    checkRequested = Signal(int, int, str)
    calculateRequested = Signal()
    catalogRequested = Signal(str, int)
    favouritesChanged = Signal('QStringList')
    searchProgressChanged = Signal()

    def __init__(self, session=None, parent=None, center=None):     # center: the window's jobs' (or a callable)
        super().__init__(parent)
        self.session = session or ProjectSession()
        self.pool = QThreadPool.globalInstance()
        self.state = None
        self._data = dict(units=[], strings=[], inputs=[], total=_('The inverters are being checked…'), totalTip='',
                          summary=_('The strings are being laid…'), conditionsText='', left=0, notes=[], corrections=[])
        self._message = ''
        self._makers = []
        self._favourites = []
        self._selected, self._working = -1, 0
        self._chosen_input, self._unit_chosen = [], False      # what the summary shows of what was clicked (R419)
        self._colours, self._draft_input, self._draft_card = {}, [], {}
        self._jobs, self._search = set(), None
        # R732: the cards of the inverters and of the inputs of the one in hand, changed in place (rows.RowsModel)
        self._cards = RowsModel(lambda unit: unit['number'], self)
        # the inputs' cards keyed by the input alone (Daniel 10/12/2026: another inverter in hand took every card away
        # and made them again, a few a turn, and the Strings shrank and grew): they stay, only their words change
        self._input_cards = RowsModel(lambda row: row['mppt'], self)
        self.selectionChanged.connect(lambda: self.notify('cards'))
        self._closed = False
        # the plant after a change: a job in the layout's process (R598, app/plant_job.py), taken in pieces as before
        self._own = None
        self.builds = plant_job.Builds(self.session, center if center is not None else self._own_center, (
            ('plant.present', self._present), ('plant.wiring', lambda state, _mark: self.wiringChanged.emit(state)),
            ('plant.adopt', self._adopt)), changed=lambda: self.notify('stateChanged'))
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._rebuild)
        self._clock = QTimer(self)              # R522: the seconds of the search for the modules in no string
        self._clock.setInterval(250)
        self._clock.timeout.connect(self.searchProgressChanged)
        self._clock.timeout.connect(self._tick_search)
        self._pending = set()
        self._notifier = QTimer(self)
        self._notifier.setSingleShot(True)
        self._notifier.timeout.connect(self._flush)
        self.session.subscribe(self._on_change)
        self._schedule()

    def notify(self, *families):
        """The signals of `families` (all of them when none is named) emitted once, at the next turn of the event
        loop, however many times they are asked for in this one; `changed` after them."""
        self._pending.update(families or self._FAMILIES)
        if not self._notifier.isActive():
            self._notifier.start(0)

    def _own_center(self):          # a page on its own: a center of its own
        from .work import WorkBackend
        self._own = WorkBackend(self.session, parent=self)
        return self._own.center

    @Slot()
    def _flush(self):
        pending, self._pending = self._pending, set()
        if self._closed or not pending:
            return
        timed = self.builds.center.timed        # each signal timed, so that the guard sees what its QML costs
        if pending & {'cards', 'dataChanged'}:  # R732: the cards follow the data and the inverter in hand, once a turn
            timed('plant.cards', self._follow_cards)
        pending.discard('cards')
        if not pending:
            return
        for name in (*(n for n in self._FAMILIES if n in pending), 'changed'):
            timed(f'plant.signals.{name}', getattr(self, name).emit)

    @Property('QVariantMap', notify=dataChanged)
    def data(self):
        """The plant's words and figures without its lists (`units`, `strings`, `inputs` have their own properties):
        R732, each reader in QML converted the whole map, the lists with it (420 kB on 2000 modules), at each change."""
        return {key: value for key, value in self._data.items() if key not in LISTS}

    @Property('QVariantMap', notify=sizingChanged)
    def sizingChoice(self):
        """Why the last automatic sizing chose what it chose, and what else was valid (R420)."""
        result = getattr(self, '_sizing_result', None)
        if result is None:
            return {}

        def row(item, n):
            line = sizing_core.free_line(item) if item.mode else ''
            return dict(index=n, names=sizing_core.alternative_row(item)['names'], ratio=number(item.ratio, 2), units=item.units,
                        line=line, left=item.left,
                        ac=number(item.ac_w / 1000.0, 1), dc=number(item.dc_max_w / 1000.0, 1) if item.dc_max_w else '–',
                        why=item.why, oversized=item.standing == sizing_core.UNDER_ONE,
                        byUnit=' · '.join(number(r, 2) for r in item.unit_ratios))
        return dict(why=result.why, chosen=row(result, -1), alternatives=[row(a, n) for n, a in enumerate(result.alternatives)])

    @Slot(int)
    def useSizingAlternative(self, index):
        """Another of the valid combinations of the last sizing, in place of the one taken; the search is not run again."""
        result = getattr(self, '_sizing_result', None)
        if result is None or not 0 <= index < len(result.alternatives):
            return
        other = result.alternatives[index]

        def put(p):
            if other.mode:
                self._put_free(p, other, self._sizing_maker)
                return
            p.energy.update(inverter_maker=self._sizing_maker, inverters=other.entries)
            p.energy['strings'] = core.touched(p.energy.get('strings'), other.runs)
            p.energy.pop('inverter', None)
            p.energy.pop('inverter_count', None)
        self.session.edit(_('Size the inverters by themselves'), put)
        others = [a for n, a in enumerate(result.alternatives) if n != index] + [result]
        result.alternatives = []
        other.alternatives = others[:sizing_core.MAX_ALTERNATIVES]
        self._sizing_result = other
        self.tell(other.why)
        self.notify('sizingChanged')

    @Slot()
    def dismissSizing(self):
        self._sizing_result = None
        self.notify('sizingChanged')

    @Property(int, notify=dataChanged)
    def freeModules(self):
        """R522: the modules laid in no string when some are in strings already (0 otherwise): what «Only the modules in
        no string» works on."""
        state = self.state
        return len(state.left) if state is not None and state.strings and state.left else 0

    stringCount = Property(int, lambda self: len(self._data['strings']), notify=dataChanged)

    @Property('QVariantList', notify=dataChanged)
    def units(self):
        return self._data['units']

    @Property('QVariantList', notify=dataChanged)
    def strings(self):
        return self._data['strings']

    @Property('QVariantList', notify=dataChanged)
    def inputs(self):
        return self._data['inputs']

    cards = Property(QObject, lambda self: self._cards, constant=True)
    inputCards = Property(QObject, lambda self: self._input_cards, constant=True)

    def _follow_cards(self):
        cards = [unit for unit in self._data['units'] if unit['card']]
        inputs = input_cards(self._data, self._working)
        piece = self.session.pieces
        if piece is None:
            self._cards.show(cards)
            self._input_cards.show(inputs)
        else:
            self._cards.show_in_pieces(cards, piece, 'plant.cards.inverters')
            self._input_cards.show_in_pieces(inputs, piece, 'plant.cards.inputs')

    stringColours = Property('QVariantMap', lambda self: self._colours, notify=appearanceChanged)
    draftInput = Property('QVariantList', lambda self: self._draft_input, notify=appearanceChanged)
    draftCard = Property('QVariantMap', lambda self: self._draft_card, notify=appearanceChanged)
    chosenInput = Property('QVariantList', lambda self: self._chosen_input, notify=selectionChanged)
    unitChosen = Property(bool, lambda self: self._unit_chosen, notify=selectionChanged)

    def show_appearance(self, colours, draft, card=None):
        card = card or {}
        if colours != self._colours or draft != self._draft_input or card != self._draft_card:
            self._colours, self._draft_input, self._draft_card = colours, draft, card
            self.appearanceChanged.emit()

    @Property('QVariantList', notify=makersChanged)
    def makers(self):
        preferred = self.preferred_makers()
        return sorted([dict(m, favourite=m['label'] in self._favourites, preferred=m['label'] in preferred)
                       for m in self._makers],
                      key=lambda m: (not m['favourite'], not m['sizable'], m['label'].casefold()))

    def preferred_makers(self) -> set:
        """R522 (Daniel 07/11/2026 «solo marche preferite»): the makers the proposal for the modules in no string
        searches among, the preferred ones of catalog/data/preferred_makers.json and the profile's favourites."""
        path = catalog.DATA / 'preferred_makers.json'
        try:
            listed = json.loads(path.read_text(encoding='utf-8')).get('kinds', {}).get('inverters', [])
        except (OSError, ValueError):
            listed = []
        wanted = {str(n).casefold() for n in [*listed, *self._favourites]}
        return {m['label'] for m in self._makers if m['label'].casefold() in wanted}

    @Property(float, notify=searchProgressChanged)
    def searchSeconds(self):
        """Seconds since the search for the modules in no string began, -1 when none runs (R522)."""
        job = self._search
        return time.monotonic() - job.started if job is not None and job.kind == 'sizing_free' else -1.0

    @Property(float, constant=True)
    def searchLimit(self):
        return float(sizing_core.FREE_SECONDS)

    @Slot('QStringList')
    def setFavourites(self, values):
        self._favourites = list(dict.fromkeys(values))
        self.notify('makersChanged')

    @Slot(str)
    def toggleFavourite(self, maker):
        if maker in self._favourites:
            self._favourites.remove(maker)
        else:
            self._favourites.append(maker)
        self.favouritesChanged.emit(self._favourites)
        self.notify('makersChanged')

    @Property('QVariantList', notify=projectChanged)
    def subfields(self):
        from meridiana.core.model import imported
        names = imported.namer(self.session.project)
        return [dict(id=sf.id, name=names.subfield(sf), inverter=sf.params.get('inverter', 0),
                     mppt=sf.params.get('mppt', 0)) for sf in self.session.project.subfields]

    @Slot('QVariantMap', result='QVariantList')
    def recordDetails(self, record):
        from .catalog import labels, display_field
        from .catalog_i18n import field_label
        names = labels()
        return [dict(label=field_label(k, names), value=display_field(record, k))
                for k in record if k != 'id']

    @Slot()
    def loadMakers(self):
        if not self._makers and not any(job.kind == 'makers' for job in self._jobs):
            self.pool.start(self._job('makers'))

    @Property('QVariantList', constant=True)
    def strategies(self):
        return [dict(key=k, label=v) for k, v in core.strategy_names().items()]

    @Property('QVariantMap', constant=True)
    def statusColors(self):
        from meridiana.app.interface.theme_colors import STATUS
        return dict(ok=STATUS['good'], check=STATUS['warning'], fail=STATUS['critical'],
                    warn=STATUS['warning'], info=STATUS['good'])

    @Property('QVariantMap', notify=projectChanged)
    def settings(self):
        e = self.session.project.energy
        s = e.get('strings') or {}
        return dict(strategy=s.get('strategy', schema.Strings.strategy), n_series=s.get('n_series') or 0,
                    dc_ac=system.wanted_ratio(e), maker=e.get('inverter_maker', ''),
                    t_min=e.get('t_min', schema.DESIGN_COLD),
                    across=bool(s.get(core.ACROSS)))

    @Property('QVariantMap', notify=projectChanged)
    def storage(self):
        return copy.deepcopy(self.session.project.economics)

    @Property(bool, notify=stateChanged)
    def busy(self):
        return self._timer.isActive() or self.builds.busy() or self._search is not None

    @Property(int, notify=stateChanged)
    def optimizing(self):
        """R731 (form B): the entry of energy["inverters"] whose optimizers are being changed until its plant is in
        hand (its row under the card's optimizers and in the status bar, the buttons not again), -1 otherwise."""
        cause = self.builds.command()
        return cause[1] if cause and cause[0] == OPTIMIZERS_SLOT else -1

    @Property(bool, notify=stateChanged)
    def searching(self):
        return self._search is not None

    @Property(str, notify=stateChanged)
    def searchKind(self):
        """R731: what the search in hand is («sizing», «sizing_free», «proposal»), "" with none: the command that
        started it shows it in progress and cannot start it twice."""
        return self._search.kind if self._search is not None else ''

    @Property(bool, notify=stateChanged)
    def calculateDirty(self):
        return self.session.energy_outdated()

    @Property(bool, notify=stateChanged)
    def layoutDirty(self):
        return any(sf.filled and self.session.layout_state(sf) == 'stale'
                   for sf in self.session.project.subfields)

    @Property(bool, notify=stateChanged)
    def canUndo(self):
        return self.session.undo.can_undo()

    @Property(bool, notify=stateChanged)
    def canRedo(self):
        return self.session.undo.can_redo()

    @Property(str, notify=messageChanged)
    def message(self):
        return self._message

    @Property(int, notify=selectionChanged)
    def selected(self):
        return self._selected

    @Property(int, notify=selectionChanged)
    def working(self):
        return self._working

    @Property('QVariantMap', notify=selectionChanged)
    def chosen(self):
        return self.strings[self._selected] if 0 <= self._selected < len(self.strings) else {}

    @Slot(str, result=str)
    def tr(self, text):
        return _(text)

    @Slot(float, int, result=str)
    def formatNumber(self, value, places):
        return number(value, places)

    def draft_card(self, target, modules, colour):
        return draft_words(self.state, target, modules, colour)

    def tell(self, message):
        self._message = str(message)
        self.messageChanged.emit()

    def close(self):
        if self._closed:
            return
        self._closed = True
        self._cards.cancel_pending()
        self._input_cards.cancel_pending()
        self._timer.stop()
        self._notifier.stop()
        if self._on_change in self.session.listeners:
            self.session.listeners.remove(self._on_change)
        for job in self._jobs:
            job.interrupt()
        if self._search is not None:
            self._search.interrupt()
        self.builds.close()
        if self._own is not None:
            self._own.close()

    def _on_change(self, topics):
        if self._closed:
            return
        relevant = {'project:energy', 'project:subfields', 'project:geometry', 'project:site',
                    'project:variants', 'file', 'energy'}
        if topics & relevant or any(t.startswith('layout:') for t in topics):
            # A change that waits for its layout (a module taken out, a sub-field moved) is built when the layout comes
            # (its topics start the timer again at once): built now, on the layouts of before, it was thrown away and
            # its cards drawn for nothing in the middle of the gesture (study 41). Not come within the wait, it goes.
            self._schedule(0 if self.session.layouts_answer() else self.LAYOUT_WAIT_MS)
        elif 'project:text' in topics and self.builds.busy():
            self._schedule()
        # A selection changes nothing of the plant (R419: thousands of modules selected with a window must not
        # rebuild the cards); the lists of the strings move only when a build is done (`_done`).
        if topics != {'selection'}:
            self.notify('projectChanged', 'stateChanged')

    LAYOUT_WAIT_MS = 600

    def _schedule(self, wait=0):
        if self._closed:
            return
        self._cards.cancel_pending()
        self._input_cards.cancel_pending()
        if not (wait and self._timer.isActive() and self._timer.remainingTime() <= wait):
            self._timer.start(wait)
        self.notify('stateChanged')

    def _year(self):
        return plant_job.year_of(self.session.energy)[:2]

    def settled(self):
        return all(self.session.layout_state(sf) not in ('stale', 'missing', 'error')
                   for sf in self.session.project.subfields if sf.filled)

    def _job(self, kind, **options):
        job = PlantJob(kind, self.session.photo(), self.session.good_results(),
                       self.session.state_key(), self.session.layout_keys, **options)
        self._jobs.add(job)
        job.signals.done.connect(self._done)
        return job

    @Slot()
    def _rebuild(self):
        self.builds.ask()
        self.notify('stateChanged')

    def _present(self, state, mark):
        self.state = state
        self._data = present(state, self.session.project)
        if state.year:
            _photo, _layouts, energy, _key = mark
            source = getattr(energy.get("sim"), "weather_source", None)
            if source and source.label:
                self._data["weather_source"] = source.label
        if self._selected >= len(state.strings):
            self._selected = -1
        if not any(u.number == self._working for u in state.units):
            self._working = state.units[0].number if state.units else 0
        self.selectionChanged.emit()

    def _adopt(self, state, mark):
        """Meridiana's strings written down, as `_done` did, unless the project moved on before this turn."""
        if state.auto and state.search_complete and self.settled():
            if not self.builds.current(mark):
                self._schedule()
            elif state.search_reason:
                self.tell(state.search_reason)
            elif state.strings:
                def adopt(p):
                    if state.entries is not None:
                        p.energy['inverters'] = state.entries
                    p.energy['strings'] = core.touched(p.energy.get('strings'), core.runs_of(state))
                self.session.amend(adopt)
        self.notify('dataChanged', 'stateChanged', 'sizingChanged')

    @Slot(object, object)
    def _done(self, job, result):
        self._jobs.discard(job)
        if self._closed:
            return
        if job.kind == 'makers':
            if isinstance(result, Exception):
                self.tell(str(result))
            else:
                self._makers = [dict(m, reason=m['reason'] or (_('No datasheet data for sizing.') if not m['sizable'] else ''))
                                for m in result]
            self.notify('makersChanged')
            return
        if job is not self._search:
            return
        self._search = None
        self._clock.stop()
        self.searchProgressChanged.emit()
        current = job.key == self.session.state_key() and job.layout_keys == self.session.layout_keys
        given = not isinstance(result, Exception) and (job.kind not in ('sizing_free', 'sizing')
                                                       or (result.ok and result.search_complete))
        if given and job.kind == 'proposal':
            given = result.search_complete and not result.search_reason
        job.end('cancelled' if job.cancelled.is_set() or not current or not self.settled()
                else 'done' if given else 'failed')
        if job.cancelled.is_set() or not current:
            self.tell(_('The project changed during string search. No old proposal was applied.'))
            self.notify('stateChanged')
            return
        if isinstance(result, Exception):
            self.tell(_('The strings could not be laid: {error}').format(error=result))
        elif not self.settled():
            self.tell(_('Wait for the current module layout before proposing strings.'))
        elif job.kind == 'sizing_free':
            if not result.ok or not result.search_complete:
                self.tell(result.reason)
            else:
                strings = (self.session.project.energy.get('strings') or {}).get('runs') or []
                self._free_base = (copy.deepcopy(self.session.project.energy.get('inverters')), copy.deepcopy(strings))
                self.session.edit(_('Propose inverters and strings for the modules in no string'),
                                  lambda p: self._put_free(p, result, job.options['maker']))
                self._sizing_result, self._sizing_maker = result, job.options['maker']
                self.tell(result.why + ('\n' + '\n'.join(result.notes) if result.notes else ''))
        elif job.kind == 'sizing':
            if not result.ok or not result.search_complete:
                self.tell(result.reason)
            else:
                def put(p):
                    p.energy.update(inverter_maker=job.options['maker'], inverters=result.entries)
                    p.energy['strings'] = core.touched(p.energy.get('strings'), result.runs)
                    p.energy.pop('inverter', None)
                    p.energy.pop('inverter_count', None)
                self.session.edit(_('Size the inverters by themselves'), put, spread=True)
                self._sizing_result, self._sizing_maker = result, job.options['maker']
                self.tell(result.why + ('\n' + '\n'.join(result.notes) if result.notes else ''))
        else:
            self._apply_proposal(job, result)
        self.notify('stateChanged', 'sizingChanged')

    def _put_free(self, p, result, maker):
        """R522: the designer's inverters and strings as they were when the proposal was applied (`_free_base`), the
        inverters added after them and the strings added after his: nothing of his is written again."""
        entries, runs = getattr(self, '_free_base', (None, None))
        if entries is None and runs is None:
            entries, runs = p.energy.get('inverters'), (p.energy.get('strings') or {}).get('runs') or []
        entries, runs = copy.deepcopy(entries), copy.deepcopy(runs or [])
        if result.added:
            if not entries:
                entries = system.inverter_entries(p.energy)
                p.energy.pop('inverter', None)
                p.energy.pop('inverter_count', None)
            p.energy['inverters'] = list(entries) + copy.deepcopy(result.added)
            if not p.energy.get('inverter_maker'):
                p.energy['inverter_maker'] = maker
        elif entries is not None:
            p.energy['inverters'] = entries
        s = {k: v for k, v in (p.energy.get('strings') or {}).items() if k != 'auto'}
        s['runs'] = runs + copy.deepcopy(result.new_runs)
        p.energy['strings'] = s

    def _apply_proposal(self, job, result):
        if not result.search_complete:
            self.tell(_('No complete string proposal was applied: {why}').format(why=result.search_reason))
            return
        if result.search_reason:
            self.tell(result.search_reason)
            return
        runs = core.runs_of(result)
        keep = job.options.get('keep')
        if not runs:
            self.tell(_('No laid modules are available for string assignment.'))
            return
        if keep is not None and len(runs) <= len(keep):
            self.tell(_('No new strings were needed; the existing strings have been kept.'))
            return
        strategy = job.options.get('strategy', '')
        title = _('Complete the strings') if keep is not None else _('Propose the strings: {strategy}').format(
            strategy=core.strategy_names().get(strategy, strategy).lower())
        self._put_runs(title, runs, {'strategy': strategy} if strategy else {}, result.entries)
        notes = core.conditions_of(result.strings)
        for k in core.unused(result):
            notes.append(core.unit_label(result.unit(k)) + ": " + _(
                "No string on any input: the inverter has nothing to convert. Give at least one string to an input."))
        self.tell(_('Plant > Strings: {n} strings assigned; {m} modules remain unconnected. '
                    'Choose the working inverter and review its inputs. Undo restores the previous wiring.').format(
                        n=len(runs), m=len(result.left)) + '\n' + '\n'.join(notes))

    def runs(self):
        result = copy.deepcopy((self.session.project.energy.get('strings') or {}).get('runs') or [])
        return core.materialize_optimizer_groups(result, self.state) if self.state is not None else result

    def _put_runs(self, text, runs, extra=None, entries=None):
        def put(p):
            if entries is not None:
                p.energy['inverters'] = copy.deepcopy(entries)
            s = dict(p.energy.get('strings') or {})
            s.update(extra or {})
            p.energy['strings'] = core.touched(s, runs)
        return self.session.edit(text, put)

    def _entries(self, text, change):
        def put(p):
            before = core.unit_keys(p.energy)
            entries = system.inverter_entries(p.energy)
            for i, entry in enumerate(entries):
                entry['_was'] = i
            change(entries)
            moved = {e.pop('_was'): j for j, e in enumerate(entries) if '_was' in e}
            p.energy.pop('inverter', None)
            p.energy.pop('inverter_count', None)
            if entries:
                p.energy['inverters'] = entries
            else:
                p.energy.pop('inverters', None)
            s = p.energy.get('strings') or {}
            if s.get('runs'):
                p.energy['strings'] = {**s, 'runs': core.renumber(s['runs'], before, core.unit_keys(p.energy), moved)}
        return self.session.edit(text, put)

    @Slot('QVariantMap')
    def addInverter(self, record):
        rec = copy.deepcopy(record)
        def add(entries):
            same = next((e for e in entries if e['record'] == rec), None)
            if same is not None:
                same['count'] += 1
            else:
                entries.append(dict(record=rec, count=1, name=''))
        self._entries(_('Add an inverter from the catalogue'), add)

    def _put_units(self, text, entries, mapping=None, runs=None):
        def put(p):
            p.energy.pop('inverter', None)
            p.energy.pop('inverter_count', None)
            p.energy['inverters'] = entries
            s = dict(p.energy.get('strings') or {})
            if runs is not None:
                p.energy['strings'] = core.touched(s, runs)
            elif mapping and s.get('runs'):
                p.energy['strings'] = {**s, 'runs': core.renumber_runs(s['runs'], mapping)}
        self.session.edit(text, put)

    @Slot(int, str)
    def renameUnit(self, unit, name):
        entries = core.rename_unit(self.session.project.energy, unit, name)
        if entries is not None:
            self._put_units(_('Rename inverter {n}').format(n=unit), entries)

    @Slot(int, int)
    def moveUnit(self, unit, position):
        entries, mapping = core.move_unit(self.session.project.energy, unit, position)
        if entries is not None:
            self._put_units(_('Move inverter {a} to place {b}').format(a=unit, b=position + 1), entries, mapping)
            self._working = mapping.get(self._working, self._working)

    @Slot(int, bool)
    def removeUnit(self, unit, strings=False):
        entries, runs = core.remove_unit(self.session.project.energy, self.runs(), unit, strings)
        if entries is not None:
            text = _('Delete inverter {n} and its strings') if strings else _('Take inverter {n} out')
            self._put_units(text.format(n=unit), entries, runs=runs)

    @Slot(int)
    def emptyUnit(self, unit):
        self._put_runs(_('Empty the strings of inverter {n}').format(n=unit),
                       [r for r in self.runs() if r.get('inverter') != unit])

    @Slot(int, int)
    def setCount(self, entry, count):
        if 0 <= entry < len(system.inverter_entries(self.session.project.energy)) and count > 0:
            self._entries(_('Change how many inverters'), lambda e: e[entry].update(count=int(count)))

    @Slot(int, 'QVariantMap', int)
    def setOptimizer(self, entry, record, per):
        if self.optimizing >= 0 or not 0 <= entry < len(system.inverter_entries(self.session.project.energy)):
            return
        def put(entries):
            if record:
                entries[entry].update(optimizer=copy.deepcopy(record), per_optimizer=2 if per == 2 else 1)
            else:
                entries[entry].pop('optimizer', None)
                entries[entry].pop('per_optimizer', None)
        if self._entries(_('Choose the power optimizers') if record else
                         _('Back to the optimizers Meridiana proposes'), put):
            self._optimizers_change(entry)

    @Slot(int, int)
    def setOptimizerPer(self, entry, per):
        if (self.optimizing < 0 and 0 <= entry < len(system.inverter_entries(self.session.project.energy))
                and per in (1, 2)):
            if self._entries(_('Change the modules on each optimizer'),
                             lambda entries: entries[entry].update(per_optimizer=per)):
                self._optimizers_change(entry)

    def _optimizers_change(self, entry):
        """R731, action 14: a change of the optimizers is in progress until the plant made again is in hand, in the
        common mechanism (the plant's job with its own slot, app/plant_job.Builds.expect); then one sentence."""
        def outcome(state):
            unit = next((u for u in state.units if u.entry == entry), None)
            if unit is None or not unit.optimized:
                return _('Optimizers changed')
            return _('Inverter {n}. {what}').format(n=unit.number, what=optimizer_words(state, unit))
        self.builds.expect(OPTIMIZERS_SLOT, entry, outcome)

    def _connection(self, unit, mppt):
        u = self.state.unit(unit) if self.state else None
        if u is None or not 1 <= mppt <= u.inputs:
            self.tell(_('Without an input'))
            return False
        return True

    @Slot(int, int, 'QVariantList', int, result=bool)
    def commitString(self, unit, mppt, keys, index=-1):
        if not self._connection(unit, mppt):
            return False
        runs = self.runs()
        if index < 0:
            if not keys:
                return False
            runs, chosen = core.new_run(runs, unit, mppt, list(keys))
            text = _('New string on input {k} of inverter {n}').format(k=mppt, n=unit)
        elif index < len(runs):
            if not keys:
                self.deleteString(index)
                return True
            if list(keys) == runs[index]['modules']:
                self.selectString(index)
                return True
            text = _('Draw string {name} again').format(name=core.run_label(runs, index))
            runs, _taken = core.set_run(runs, index, list(keys))
            chosen = index
        else:
            return False
        kept = [i for i, r in enumerate(runs) if r.get('modules')]
        self._selected = kept.index(chosen) if chosen in kept else -1
        self._put_runs(text, runs)
        return True

    @Slot(int, int, int, result=bool)
    def moveString(self, index, unit, mppt):
        runs = self.runs()
        if not 0 <= index < len(runs) or not self._connection(unit, mppt):
            return False
        name = core.run_label(runs, index)
        moved = dict(runs.pop(index), inverter=unit, mppt=mppt)
        runs.append(moved)
        self._selected = len(runs) - 1
        self._put_runs(_('Move string {name} to input {k} of inverter {n}').format(name=name, k=mppt, n=unit), runs)
        return True

    @Slot(int)
    def deleteString(self, index):
        runs = self.runs()
        if 0 <= index < len(runs):
            name = core.run_label(runs, index)
            self._selected = -1
            self._put_runs(_('Delete string {name}').format(name=name), core.delete_run(runs, index))

    @Slot(int)
    def reverseString(self, index):
        runs = self.runs()
        if 0 <= index < len(runs):
            self._put_runs(_('Reverse the string'), core.reversed_run(runs, index))

    @Slot()
    def clearStrings(self):
        self._selected = -1
        self._put_runs(_('Delete all the strings'), [])

    @Slot(int, 'QVariantList', result=bool)
    def setOptimizerGroups(self, index, sizes):
        runs = self.runs()
        if self.optimizing >= 0 or not 0 <= index < len(runs):
            return False
        unit = self.state.unit(runs[index].get('inverter', 0)) if self.state else None
        # SolarEdge's optimizers, or those of an inverter with MPPT (Huawei MERC, Tigo TS4-A-2F: R456)
        per = unit.choice.per if unit is not None and unit.choice is not None else (
            unit.mlpe.per if unit is not None and unit.mlpe is not None else 0)
        if not per:
            return False
        if any(type(n) is not int or not 1 <= n <= per for n in sizes) or sum(sizes) != len(runs[index]['modules']):
            self.tell(_('The groups must contain all modules.'))
            return False
        runs[index]['optimizer_group_sizes'] = list(sizes)
        if self._put_runs(_('Change modules on each optimizer'), runs):
            self._optimizers_change(unit.entry)
        return True

    @Slot(str, int, int)
    def assignSubfield(self, sfid, inverter, mppt):
        def put(p):
            sf = next((s for s in p.subfields if s.id == sfid), None)
            if sf is not None:
                for key, value in (('inverter', inverter), ('mppt', mppt if inverter else 0)):
                    if value:
                        sf.params[key] = int(value)
                    else:
                        sf.params.pop(key, None)
        self.session.edit(_("Send a sub-field's strings to an inverter"), put)

    @Slot(str, 'QVariant')
    def setEnergy(self, path, value):
        self.session.edit(_('Change energy settings'), lambda p: set_path(p.energy, path, value))

    @Slot(int)
    def selectString(self, index):
        self._selected = index if 0 <= index < len(self.strings) else -1
        if self._selected >= 0:
            self._working = self.strings[self._selected]['inverter']
            self._chosen_input, self._unit_chosen = [], False
        self.selectionChanged.emit()
        self.showStringRequested.emit(self._selected)

    @Slot(int)
    def selectUnit(self, unit):
        """The Strings show this inverter; a string chosen on another one is no longer chosen (ui/plant_page._unit_activated)."""
        if unit != self._working and self._selected >= 0:
            self._selected = -1
            self.showStringRequested.emit(-1)
        self._working = unit
        self._chosen_input, self._unit_chosen = [], True
        self.selectionChanged.emit()

    @Slot(int, int, str)
    def revealCheck(self, unit, mppt, level):
        if mppt == 0:
            orphan = next((row for row in input_cards(self._data, unit) if row['mppt'] == 0), None)
            if orphan is None:
                return
            unit = self._data['strings'][orphan['strings'][0]]['inverter']
        self.checkRequested.emit(unit, mppt, level)

    @Slot(int, int)
    def selectInput(self, unit, mppt):
        """An input clicked: it is the one the summary tells about (R419). A string chosen is no longer."""
        if self._selected >= 0:
            self._selected = -1
            self.showStringRequested.emit(-1)
        self._chosen_input, self._unit_chosen = [unit, mppt], False
        self.selectionChanged.emit()

    def clear_choice(self):
        """Something else was selected: no input and no inverter stand for the selection any more."""
        if self._chosen_input or self._unit_chosen:
            self._chosen_input, self._unit_chosen = [], False
            self.selectionChanged.emit()

    @Slot(int, int, int)
    def draw(self, unit, mppt, index=-1):
        if self._connection(unit, mppt):
            self.drawRequested.emit(unit, mppt, index)

    @Slot('QVariantMap')
    def propose(self, options):
        if self._search is not None:
            return
        if not self.settled() or not self.session.good_results():
            self.tell(_('Lay the modules first: the strings are proposed on the modules laid.'))
            return
        strategy = options.get('strategy') or self.settings['strategy']
        if strategy not in core.strategy_names():
            self.tell(_('Choose a string strategy.'))
            return
        runs = self.runs()
        keep = None if options.get('replace', True) else runs
        only = set(options['only']) if options.get('only') else None
        if only is not None:
            if keep is not None:
                only -= {m for r in runs for m in r['modules']}
            else:
                keep = [r for r in runs if not only.intersection(r['modules'])]
            if not only:
                self.tell(_('The modules selected are all in a string already: nothing to complete.'))
                return
        elif options.get('unit') and keep is None:
            keep = [r for r in runs if r.get('inverter') != int(options['unit'])]
        hot, _power = self._year()
        self._submit('proposal', plant_search_job.STRINGS, strategy=strategy, keep=keep, only=only,
                     t_cell_max_year=hot)
        self.notify('stateChanged')

    @Slot('QVariantMap')
    def proposeConfigured(self, options):
        for path, value in (('strings.strategy', options.get('strategy')),
                            ('strings.n_series', options.get('n_series')),
                            ('dc_ac_ratio', options.get('dc_ac', schema.EnergySettings.dc_ac_ratio))):
            self.setEnergy(path, value)
        if 'across' in options and bool(options['across']) != self.settings['across']:
            # R433: without optimizers a string goes on over another face only when the designer says so (written
            # only when true: an optional field)
            def put(p, on=bool(options['across'])):
                s = dict(p.energy.get('strings') or {})
                if on:
                    s[core.ACROSS] = True
                else:
                    s.pop(core.ACROSS, None)
                p.energy['strings'] = s
            self.session.edit(_('Change energy settings'), put)
        self.propose(options)

    @Slot(str)
    def sizeInverters(self, maker):
        if self._search is not None or not self.settled():
            self.tell(_('Wait for the current module layout before sizing the inverters.'))
            return
        self.startSizing(maker, None)

    @Slot(str, bool)
    def sizeInvertersFor(self, maker, only_free):
        """The sizing of the window's «Choose automatically»: on the whole plant, or (R522) on the modules in no string
        only, the designer's strings and inverters kept."""
        if not only_free:
            self.sizeInverters(maker)
            return
        if self._makers and maker not in self.preferred_makers():
            self.tell(_('The proposal for the modules in no string searches among the preferred manufacturers '
                        'only: {maker} is not one of them.').format(maker=maker))
            return
        self.startSizingFree(maker, None)

    def startSizingFree(self, maker, candidates):
        if self._search is not None or not self.settled():
            self.tell(_('Wait for the current module layout before sizing the inverters.'))
            return
        if not self.freeModules and not (self.state is not None and self.state.left):
            self.tell(_('Every module laid is in a string already: there are no modules in no string.'))
            return
        options = dict(maker=maker, candidates=copy.deepcopy(candidates), ratio=self.settings['dc_ac'],
                       keep=self.runs(), t_cell_max_year=self._year()[0])
        search = _Search('sizing_free', self.session.state_key(), self.session.layout_keys, options)
        search.thread = self._job('sizing_free', **options)
        search.thread.signals.done.disconnect(self._done)
        search.thread.signals.done.connect(lambda thread, result, s=search: (self._jobs.discard(thread), self._done(s, result)))
        # R731: the search on this side shows in the one bar too, with its Cancel
        search.handle = self.builds.center.adopt(plant_search_job.FREE_TITLE, cancel=self.cancelSearch,
                                                 slot=plant_search_job.SIZING.name)
        self._search = search
        self._clock.start()
        self.pool.start(search.thread)
        self.tell(_('Searching inverter and string combinations…'))
        self.notify('stateChanged')

    def startSizing(self, maker, candidates):
        if self._search is not None or not self.settled() or candidates == []:
            self.tell(_('There is no inverter in the catalogue to size.'))
            return
        self._submit('sizing', plant_search_job.SIZING, maker=maker, candidates=copy.deepcopy(candidates),
                     ratio=self.settings['dc_ac'], t_cell_max_year=self._year()[0])
        self.notify('stateChanged')

    def _submit(self, what, kind, **options):
        """R731: a search of the designer as a job of the center, in the layout's process: the row of the one bar at
        once, with Cancel; `_done` when it ends, as the window's own job did."""
        search = _Search(what, self.session.state_key(), self.session.layout_keys, options)
        center = self.builds.center
        if not getattr(self, '_follows_rows', False):
            center.subscribe(self._search_rows)
            self._follows_rows = True
        self._search = search
        search.handle = center.submit(kind, plant_search_job.request_of(self.session, what, options),
                                      on_done=lambda result, _stale, s=search: self._done(s, result),
                                      on_failed=lambda _kind, text, s=search: self._search_failed(s, text))

    def _tick_search(self):
        """R731: the seconds of the search for the modules in no string on its row of the bar, out of its time limit."""
        search = self._search
        if search is not None and search.kind == 'sizing_free' and search.handle is not None:
            limit = float(sizing_core.FREE_SECONDS)
            search.handle.progress(min(limit, time.monotonic() - search.started), limit)

    def _search_failed(self, search, text):
        """The sentence is in the status bar already (Center.tell); the page says it too, and nothing is applied."""
        if search is self._search:
            self._search = None
            self.tell(text)
            self.notify('stateChanged', 'sizingChanged')

    def _search_rows(self):
        """The center's rows changed: a search cancelled from the bar ends here as the page's Cancel does."""
        search = self._search
        if search is not None and search.handle is not None and search.handle.state == 'cancelled':
            self.cancelSearch()

    @Slot()
    def stopSearch(self):
        """R522 «Stop»: the search for the modules in no string ends now and gives the best proposal found."""
        if self._search is not None and self._search.kind == 'sizing_free':
            self._search.enough.set()
            self.tell(_('Search stopped: the best proposal found until then is being given…'))

    @Slot()
    def cancelSearch(self):
        if self._search is not None:
            search, self._search = self._search, None
            search.interrupt()
            search.end('cancelled')
            self._clock.stop()
            self.searchProgressChanged.emit()
            self.tell(_('String search cancelled; the existing strings have been kept.'))
            self.notify('stateChanged')

    @Slot('QVariantMap', result='QVariantMap')
    def checkStorage(self, patch):
        result = check_storage(patch.get('battery') or {}, patch.get('storage_inverter') or {},
                               patch.get('storage_coupling', 'ac'), patch.get('battery_units', 1))
        messages = [*result.messages, *result.sources]
        valid = bool(patch.get('battery'))
        try:
            operating_battery(patch)
        except ValueError as error:
            messages.append(str(error))
            valid = False
        states = dict(compatible=_('Model pairing documented'), incompatible=_('Incompatible configuration'),
                      unknown=_('Compatibility unknown'))
        return dict(valid=valid, status=result.status, text='\n'.join([states[result.status], *messages]))

    @Slot('QVariantMap', result=bool)
    def applyStorage(self, patch):
        result = self.checkStorage(patch)
        self.tell(result['text'])
        if not result['valid']:
            return False
        allowed = {'battery', 'battery_units', 'storage_coupling', 'storage_inverter', 'storage_efficiency_pct'}
        self.session.edit(_('Configure storage'), lambda p: p.economics.update(
            copy.deepcopy({k: v for k, v in patch.items() if k in allowed})))
        return True

    @Slot()
    def removeStorage(self):
        self.session.edit(_('Configure storage'), lambda p: p.economics.update(
            battery={}, storage_coupling='', storage_inverter={}))

    @Slot()
    def undo(self):
        self.session.undo.undo()
        self.notify('stateChanged')

    @Slot()
    def redo(self):
        self.session.undo.redo()
        self.notify('stateChanged')


def create_page(engine, session=None):
    from .controls import install_controls
    install_controls(engine)
    backend = PlantBackend(session, engine)
    engine.rootContext().setContextProperty('plantBackend', backend)
    engine._plant_backend = backend
    from .catalog import create_page as create_catalog
    if not hasattr(engine, '_catalog_backend'):
        engine._catalog_backend = create_catalog(engine, backend.session)
    engine.destroyed.connect(backend.close)
    return backend

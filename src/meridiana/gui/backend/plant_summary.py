"""The summary of the Plant in the area at the right of its bar (R419, Daniel 05/11/2026: «un gruppo [...] che contenga in
tempo reale quanti moduli ho messo in totale e a quale potenza di picco corrisponde, + dati inverter messi, quale potenza,
quale collegata, quale scollegati, ottimizzatori [...] e ovviamente in stessa area si vedono i dati di quelli selezionati»).

Nothing is computed here that the session or the plant's job has not already: the modules laid are counted from the
layouts in hand, so they follow a layout at once; what is connected comes from the plant, which its job has built off the
main thread. All of it is a count over lists, under a millisecond for a plant and for a selection of thousands of modules
a few milliseconds (tests/quick/impianto/test_plant_summary.py), and the selection is read at most once a turn."""
from collections import Counter
import math

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

from meridiana.core.energy import optimizers, plant as core
from meridiana.core.model import imported, model
from meridiana.i18n import _, ngettext, number, pgettext, unit_label



def row(label, value, tone='text', strong=False, mark=''):
    return dict(label=label, value=value, tone=tone, strong=strong, mark=mark)


def amount(modules, watts):
    return f"{number(modules, 0)} · {_('{kwp} kWp').format(kwp=number(watts / 1000, 1))}"


def column_tip(title, rows):
    lines = [title] if title else []
    lines += [f"{r['label']}: {r['value']}" if r['label'] else r['value'] for r in rows]
    return '\n'.join(lines)


def column(key, rows, title=''):
    return dict(key=key, title=title, rows=rows, tip=column_tip(title, rows))


def figure(key, value, unit, caption, rows, alarm='', title=''):
    """R794 (Daniel 10/12/2026, the plan of the touches, point 5, variant A): a column as a figure to read at once
    (M.InfoGroup draws it large with its unit), what it is under it, and a line more only for what is wrong; its rows
    say all of it in the tooltip."""
    return dict(column(key, rows, title), figure=value, unit=unit, caption=caption, alarm=alarm)


def unit_of(pattern, **blank):
    """The unit as a translated pattern writes it, without its number («{kwp} kWp» -> «kWp»), so that the figure and
    its unit say what the rows say."""
    return pattern.format(**blank).strip()


def not_connected(modules, watts):
    return f"{pgettext('bar', 'Not connected')} {amount(modules, watts)}"


def watts_by_subfield(project):
    """Each sub-field's module power, by id."""
    return {sf.id: project.module_of(sf).power_kw * 1000 for sf in project.subfields}


def laid_now(project, results):
    """The modules laid and their power, from the layouts in hand (as energy/plant.groups_of counts them)."""
    powers = watts_by_subfield(project)
    modules = watts = 0
    for sf in project.subfields:
        result = results.get(sf.id)
        if not sf.filled or result is None or isinstance(result, Exception) or not result.modules:
            continue
        # A module taken out counts at once, before the layout's job brings the new layout.
        removed = set(sf.removed)       # once: made again for every module it was the square of their number (R706)
        count = len(result.modules) - (sum(1 for m in result.modules if m.key in removed) if removed else 0)
        modules += count
        watts += count * powers[sf.id]
    return modules, watts


class Connected:
    """What a built plant connects: the count and power of its strings, the modules in them, once for each plant."""

    def __init__(self, state, project):
        self.powers = watts_by_subfield(project)
        self.keys = set()
        self.modules, self.watts = 0, 0.0
        self.by_string = []
        for s in (state.strings if state is not None else []):
            watts = sum(self.powers.get(m[0], 0.0) for m in s.modules)
            self.keys.update((m[0], m[1]) for m in s.modules)
            self.modules += len(s.modules)
            self.watts += watts
            self.by_string.append(watts)


def optimizers_in(state):
    """How many optimizers and which, on the inverters that have them: none, and it says nothing."""
    units = [u for u in state.units if u.optimized and u.choice is not None]
    if not units:
        return None
    count = 0
    for s in state.strings:
        unit = state.unit(s.inverter)
        if unit is not None and unit.choice is not None:
            count += len(s.optimizer_group_sizes) or math.ceil(len(s.modules) / max(1, unit.choice.per))
    names = list(dict.fromkeys(u.choice.optimizer.name for u in units))
    return f"{number(count, 0)} · {names[0]}" + (f" +{len(names) - 1}" if len(names) > 1 else '')


def totals(project, results, state, connected):
    """The three figures of the totals (R794): the power laid, the inverters' power, the ratio of the two; each with its
    rows for the tooltip. The labels are the bar's (context «bar»): the summary stands at its end, or above the plan."""
    laid, watts = laid_now(project, results)
    left = max(0, laid - connected.modules)
    left_watts = max(0.0, watts - connected.watts)
    modules = [row(pgettext('bar', 'Modules laid'), amount(laid, watts), strong=True),
               row(_('Connected'), amount(connected.modules, connected.watts)),
               row(pgettext('bar', 'Not connected'), amount(left, left_watts), tone='text' if left else 'muted', mark='warn' if left else ''),
               row(_('Strings'), number(len(state.strings) if state is not None else 0, 0))]
    units = [u for u in state.units if u.entry >= 0] if state is not None else []
    used = sum(1 for slot in state.inputs.values() if slot.strings) if state is not None else 0
    inputs = sum(u.inputs for u in units)
    free = _('{used} used, {free} free').format(used=number(used, 0), free=number(max(0, inputs - used), 0))
    if units:
        names = list(dict.fromkeys(f'{u.spec.manufacturer} {u.spec.model}'.strip() for u in units))
        which = f'{len(units)} × {names[0]}' if len(names) == 1 else \
            _('{n} inverters, {m} models').format(n=len(units), m=len(names))
        ac = core.rated_power(units)
        power = _('{kw} kW AC').format(kw=number(ac / 1000, 1)) if ac else _('to be checked')
        if ac > 0 and watts > 0:
            power += ' · ' + _('DC/AC {r}').format(r=number(watts / ac, 2))
        inverter = [row(_('Inverters'), which, strong=True), row(_('Power'), power),
                    row(_('Inputs'), free)]
    else:
        inverter = [row(_('Inverters'), _('none chosen'), tone='muted', strong=True)]
    fitted = optimizers_in(state) if state is not None else None
    loss = None
    if fitted:
        inverter.append(row(_('Optimizers'), fitted))
    elif state is not None and units:
        loss = core.dcac(state)[1]
        if loss is not None:
            inverter.append(row(_('Energy cut'), _('{pct} %').format(pct=number(loss, 1))))
    strings = len(state.strings) if state is not None else 0
    shown = [figure('modules', number(watts / 1000, 1), unit_of(_('{kwp} kWp'), kwp=''),
                    ngettext('{n} module', '{n} modules', laid).format(n=number(laid, 0)) + ' · '
                    + ngettext('{n} string', '{n} strings', strings).format(n=number(strings, 0)),
                    modules, not_connected(left, left_watts) if left else '')]
    # the alarm only for a cut the figure shows: «0,0 %» is nothing wrong
    cut = f"{_('Energy cut')} {_('{pct} %').format(pct=number(loss, 1))}" if loss is not None and round(loss, 1) > 0 else ''
    if units and not ac:
        shown.append(figure('inverters', '?', '', which, inverter, power))
        shown.append(figure('ratio', '', '', '', []))
    elif units:
        shown.append(figure('inverters', number(ac / 1000, 1), unit_of(_('{kw} kW AC'), kw=''), which, inverter, cut))
        ratio = number(watts / ac, 2) if ac > 0 and watts > 0 else '0'
        shown.append(figure('ratio', ratio, unit_of(_('DC/AC {r}'), r=''), _('{used} of {total} inputs').format(
            used=number(used, 0), total=number(inputs, 0)), [row(_('Power'), power), row(_('Inputs'), free)]))
    else:
        shown.append(figure('inverters', number(0, 1), unit_of(_('{kw} kW AC'), kw=''), _('none chosen'), inverter))
        shown.append(figure('ratio', '', '', '', []))
    return shown


def of_modules(title, keys, connected):
    """Any set of modules: how many, their power, how many are in a string."""
    by = Counter(k[0] for k in keys)
    watts = sum(n * connected.powers.get(sf, 0.0) for sf, n in by.items())
    inside = [k for k in keys if (k[0], k[1]) in connected.keys]
    in_watts = sum(connected.powers.get(k[0], 0.0) for k in inside)
    rows = [row(_('Modules'), amount(len(keys), watts), strong=True),
            row(_('Connected'), amount(len(inside), in_watts)),
            row(pgettext('bar', 'Not connected'), amount(len(keys) - len(inside), watts - in_watts),
                tone='text' if len(inside) < len(keys) else 'muted', mark='warn' if len(inside) < len(keys) else '')]
    many = ngettext('{n} module', '{n} modules', len(keys)).format(n=number(len(keys), 0))
    return figure('selection', number(watts / 1000, 1), unit_of(_('{kwp} kWp'), kwp=''),
                  f'{title} · {many}' if title else many, rows,
                  not_connected(len(keys) - len(inside), watts - in_watts) if len(inside) < len(keys) else '', title)


def selection(plant, plan, session, results, connected):
    """The column of what is selected, the first of: the string being drawn, the modules swept, a string, an input, an
    inverter, a module, a row, a sub-field; None with nothing selected."""
    card = plant.draftCard
    if card:
        rows = [row('', card['count'], strong=True, mark=card.get('mark', ''))]
        rows += [row('', line, tone='muted') for line in card['keys'].splitlines()]
        return column('selection', rows, card['title'])
    swept = plan.editor.swept if plan is not None else []
    if swept:
        return of_modules(_('Modules selected'), swept, connected)
    if plant.selected >= 0 and plant.chosen:
        s = plant.chosen
        watts = connected.by_string[plant.selected] if plant.selected < len(connected.by_string) else 0.0
        rows = [row(_('Modules'), amount(s['modules'], watts), strong=True), row('', s['where'])]
        rows.append(row('', ' · '.join(f"{b['label']} {b['text']}" for b in s['bars'][:2]) or s['stateText']))
        title = _('String {name}').format(name=s['label'])
        many = ngettext('{n} module', '{n} modules', s['modules']).format(n=number(s['modules'], 0))
        return figure('selection', number(watts / 1000, 1), unit_of(_('{kwp} kWp'), kwp=''), f'{title} · {many}', rows,
                      s['stateText'] if s.get('state') not in (None, '', 'ok') else '', title)
    place = plant.chosenInput
    if place:
        found = next((i for i in plant.inputs if [i['unit'], i['mppt']] == list(place)), None)
        if found:
            strings = f"{number(len(found['strings']), 0)} / {number(found['allowed'], 0)}"
            rows = [row(_('Strings'), strings, strong=True),
                    row(_('Power'), _('{kwp} kWp').format(kwp=found['power'])),
                    row(pgettext('modules in series', 'Series'), f"{found['series'][0]}-{found['series'][1]}")]
            return figure('selection', found['power'], unit_of(_('{kwp} kWp'), kwp=''),
                          f"{found['place']} · {_('Strings')} {strings}", rows, '', found['place'])
    if plant.unitChosen:
        unit = next((u for u in plant.units if u['number'] == plant.working), None)
        if unit:
            rows = [row(_('Modules'), f"{number(unit['modules'], 0)} · {_('{kwp} kWp').format(kwp=unit['dc'])}", strong=True),
                    row(_('Power'), _('{kw} kW AC').format(kw=unit['power']) + (' · ' + _('DC/AC {r}').format(r=unit['ratio']) if unit['ratio'] else '')),
                    row(_('Strings'), number(unit['strings'], 0))]
            caption = unit['label'] + (' · ' + _('DC/AC {r}').format(r=unit['ratio']) if unit['ratio'] else '')
            return figure('selection', unit['power'], unit_of(_('{kw} kW AC'), kw=''), caption, rows, '', unit['label'])
    kind, oid = session.selection
    sfid = oid.partition('/')[0] if kind == 'row' else oid if kind == 'subfield' else ''
    module = session.selected_module
    if module and module[0] and module[1]:
        return of_modules(_('Module {key}').format(key=module[1]), [tuple(module)], connected)
    result = results.get(sfid)
    if sfid and result is not None and not isinstance(result, Exception):
        sf = session.subfield(sfid)
        placed = result.modules
        title = imported.subfield_name(session.project, sf) if sf is not None else ''
        if kind == 'row':
            rid = oid.partition('/')[2]
            placed = [m for m in placed if m.rid == rid]
            title = _('{name}, a row').format(name=title)
        return of_modules(title, [(sfid, m.key) for m in placed], connected)
    return None


def module_identity(project, sfid):
    """Product and sub-field shared by both views, including fields with no electrical layout."""
    sf = next((field for field in project.subfields if field.id == sfid), None)
    if sf is None:
        return ''
    product = project.modules.get(sf.module) or model.GENERIC_MODULES["generic-450"]
    name = f"{product.get('manufacturer', '')} {product.get('model', '')}".strip()
    watts = number(product["power_kw"] * 1000, None)
    field = imported.subfield_name(project, sf)
    return f"{name} · {watts} {unit_label('Wp')}\n{_('Sub-field')}: {field}"


def module_words(state):
    """Electrical detail per module (R425) and optimizer grouping per inverter (R424)."""
    tips = {}
    fitted = {u.number: u.choice.per for u in state.units if u.optimized and u.choice is not None}
    for s in state.strings:
        head = (_('String {name}: inverter {i}, input {m}, {n} modules').format(
            name=s.label, i=s.inverter, m=s.mppt, n=len(s.modules))
            if s.inverter and s.mppt else _('String {name}').format(name=s.label))
        if s.why:
            head += f'\n{s.why}'
        total = len(s.modules)
        per = fitted.get(s.inverter)
        groups = {}
        if per:
            try:
                parts = optimizers.module_groups(list(range(total)), per, s.optimizer_group_sizes or None)
            except ValueError:
                parts = optimizers.module_groups(list(range(total)), per)
            groups = {at: (n, len(parts)) for n, part in enumerate(parts, 1) for at in part}
        on = set(getattr(s, 'optimized', None) or ())
        partial = getattr(s, 'optimized', None) is not None
        for at, module in enumerate(s.modules):
            line = _('Module {k} of {n}').format(k=at + 1, n=total)
            if at in groups:
                line += ' · ' + _('optimizer {k} of {n}').format(k=groups[at][0], n=groups[at][1])
            elif partial:
                # R456: optimizers on some modules only
                line += ' · ' + (_('with optimizer') if f'{module[0]}/{module[1]}' in on else _('without optimizer'))
            tips[(module[0], module[1])] = f'{line}\n{head}'
    return tips, _('Outside a string'), fitted


def loose_module_words(key, status):
    return _('Module {key}').format(key=key) + ' · ' + (status or _('Outside a string'))


class PlantSummary(QObject):
    """The totals and the selection for the bar. Told by the session, the plant and the plan; a burst of them is read
    once, on the next turn of the loop."""

    totalsChanged = Signal()
    selectionChanged = Signal()

    def __init__(self, plant, session, plan, parent=None):
        super().__init__(parent)
        self.plant, self.session, self.plan = plant, session, plan
        self._totals, self._selection = [], {}
        self._connected = Connected(None, session.project)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(0)
        self._timer.timeout.connect(self.refresh)
        plant.wiringChanged.connect(self._built)
        plant.selectionChanged.connect(self._timer.start)
        plant.appearanceChanged.connect(self._timer.start)
        session.subscribe(self._session)
        if plan is not None:
            plan.overlayChanged.connect(self._timer.start)
        self.refresh()

    totals = Property('QVariantList', lambda self: self._totals, notify=totalsChanged)
    selection = Property('QVariantMap', lambda self: self._selection, notify=selectionChanged)

    def _session(self, topics):
        if 'selection' in topics:
            self.plant.clear_choice()
        self._timer.start()

    @Slot(object)
    def _built(self, state):
        self._connected = Connected(state, self.session.project)
        self._timer.start()

    @Slot()
    def refresh(self):
        results = self.session.good_results()
        totals_now = totals(self.session.project, results, self.plant.state, self._connected)
        if totals_now != self._totals:
            self._totals = totals_now
            self.totalsChanged.emit()
        chosen = selection(self.plant, self.plan, self.session, results, self._connected) or {}
        if chosen != self._selection:
            self._selection = chosen
            self.selectionChanged.emit()

    def close(self):
        self._timer.stop()
        if self._session in self.session.listeners:
            self.session.listeners.remove(self._session)

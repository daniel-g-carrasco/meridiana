"""Catalogue-driven shell and coarse-grained commands over the shared session."""
from dataclasses import asdict
from PySide6.QtCore import QLocale, QObject, Property, Signal, Slot, QTimer
from PySide6.QtGui import QFont, QPainterPath

from meridiana.app.interface import arrangement, help as help_catalog, layout_commands, phases, shortcuts
from meridiana import i18n
from meridiana.core.model import model
from meridiana.core.geometry import props
from meridiana.i18n import _, ngettext, number
from meridiana.gui.style.design import Button, Layout, Motion, Size, Space
from meridiana.gui.style.theme import background_names, colour_names

from .settings_schema import font_names

# the row of the phases and the bar of each phase (they were the Widgets' ui/phasebar.py's own)
TALL = 72                   # the bar with the words under the icons (design 5.3): what the bar must not exceed;
                            # 68 until R179 (Daniel 26/10/2026: «le descrizioni dei singoli strumenti vengono
                            # tagliati in basso»): the buttons were 4 px short of the line the word needs
LOW = 44                    # the icons alone
LOW_WINDOW = arrangement.LOW_WINDOW     # a lower window has no words under the icons (the laptop, a column)
TAB_HEIGHT = Size.CONTROL + Space.XS    # a compact control with equal breathing room above and below
BADGE = Button.SMALL[0]     # the disc of a phase's number
TAB_PAD = (Space.L, Space.L)            # equal space before the disc and after the name
CARD_PAD = (Space.L - 2, Space.S, Space.L - 2, Space.S - 1)   # inside the card of the bar
BAR_SIDES = 2 * (Layout.EDGE + CARD_PAD[0])     # what the window takes off its width before the bar


def labels():
    """All shell copy is translated in Python, through the existing catalogue."""
    words = {key: _(value) for key, value in dict(
        title='Meridiana', file='File', more='More', model='Modelling', production='Production',
        project='Project', properties='Properties', checks='Checks', name='Name', height='Height',
        undo='Undo', redo='Redo', rectangle='Rectangle', select='Select', fit='Fit', calculate='Compute',
        all='All', fail='To fix', warn='To check', ok='Passed', info='To know', calculating='Computing…',
        ready='Select, inspect, change', modules='modules', year='Production', daily='Energy, kWh',
        empty='Nothing selected', meridio='Meridio',
        enableMeridio='Enable Meridio', disableMeridio='Disable Meridio',
        plan='Plan', view3d='3D', both='Plan and 3D side by side', close='Close', closeCard='Close the panel; View > Panels brings it back',
        altTabs='Alt: as tabs',
        zoomIn='Zoom in', zoomOut='Zoom out', help='Help', panels='Panels',
        plant='Plant', deliverables='Deliverables', data='Data',
        site='Site', buildings='Buildings', subfields='Sub-fields', exclusions='Exclusions',
        latitude='Latitude', longitude='Longitude', address='Address',
        base='Base', newVariant='New variant', settings='Settings',
        appearance='Appearance', theme='Theme', light='Light', dark='Dark', accent='Accent colour',
        font='Font', textSize='Size of the text', small='Small (12 px)', medium='Medium (13 px)', large='Large (14 px)',
        reducedMotion='Less motion', restore='Restore the default layout',
        dock='Dock', float='Float', group='Group', ungroup='Ungroup', cancel='Cancel',
        noSelection='Nothing selected',
        placeholder='not available', guide='Help',
        system='System', backgrounds='Backgrounds',
        selectHint='Click: select · Wheel: zoom · Middle button: pan',
        drawHint='Drag: rectangle · Esc: select',
        saveAs='Save as…', retry='Try again', details='Details', privacy='Privacy', unsaved='Changes not saved yet: Ctrl+S saves them',
    ).items()}
    locale = QLocale(i18n.current().locale)
    words.update(jan=locale.monthName(1), dec=locale.monthName(12))
    return words


class ShellController(QObject):
    closeRequested = Signal()
    changed = Signal()
    commandEnabledChanged = Signal()
    catalogChanged = Signal()
    commandRequested = Signal(str)
    toolRequested = Signal(str)
    panelRequested = Signal(str)
    phaseRequested = Signal(str)
    objectRequested = Signal(str)
    # R375: a kind with the way to place it (ObjectPicker.qml): {mode: place | line | group, step, align, radius,
    # variation, asset, repeat}
    objectWanted = Signal(str, 'QVariantMap')
    escapeRequested = Signal()
    fileRequested = Signal(bool)
    variantRequested = Signal(str)
    # R23 F6 (docs/studio/39-contratto-backend-qml.md): what the backend asks of the window, answered by Workbench.qml in
    # its Connections on `shell`; the backend never looks an item up nor writes its properties. panelRequested(id)
    # opens the panel and brings it forward; focusRequested(name) gives the keyboard to the item so named (the visit by
    # name is made in QML, Workbench.findNamed); menuBarRequested(open, always), `always` only when it is not null.
    viewModeRequested = Signal(str)
    fileOpenRequested = Signal(bool)
    focusRequested = Signal(str)
    toolbarModeRequested = Signal(str)
    toolbarPositionRequested = Signal(str)
    menuBarRequested = Signal(bool, 'QVariant')
    projectDirtyChanged = Signal()
    planStatusChanged = Signal()
    noticeChanged = Signal()
    # the assistant connected with Help > Connect an assistant (backend/mcp_link.py): the kit's ShellController part
    assistantChanged = Signal()
    messageChanged = Signal()
    closed = Signal()               # the window is going: the link ends (QuickWindow.close)

    def __init__(self, bridge, parent=None):
        super().__init__(parent)
        self.bridge = bridge
        self._project_dirty = False
        self._plan_status = ''
        self._commands = {command.id: command for command in shortcuts.commands()}
        self.command_ids = tuple(self._commands)
        self._bindings = shortcuts.bindings({})
        self._handlers = dict(undo=bridge.undo, redo=bridge.redo, compute=bridge.recompute,
                              new_variant=self._new_variant)
        self._notice = ''
        self._notice_kind = ''          # R537: 'busy', 'done', 'error' or '' (a plain sentence)
        self._notice_fading = False
        self._notice_generation = 0
        self._notice_of = ''            # the sentence the kind belongs to
        from .shell_tips import tips
        self.tips = tips()
        bridge.stateChanged.connect(self.changed)
        if hasattr(bridge, 'progressChanged'):
            bridge.progressChanged.connect(self.changed)
        if hasattr(bridge, 'noticed'):
            bridge.noticed.connect(lambda text: self._tell(text, 20000))
        bridge.objectsChanged.connect(self.changed)
        bridge.selectionChanged.connect(self.changed)
        self._command_enabled = None
        self._assistant = self._assistant_review = None
        self._message = {}
        self.changed.connect(self._enabled_changed)

    def _enabled_state(self):
        session = self.bridge.session
        kind, oid = session.selection
        sfid = oid.partition('/')[0] if kind in ('subfield', 'row') else ''
        sf = next((s for s in session.project.subfields if s.id == sfid), None)
        # R564: «Fill» is off on a sub-field it cannot fill, with the reason beside it (layout_commands.fill_state)
        can, note, _whole = layout_commands.fill_state(sf)
        return (can, sf is not None and sf.filled, session.undo.can_undo(), session.undo.can_redo(),
                note if sf is not None else '')

    def _enabled_pair(self):
        state = self._enabled_state()
        return state, dict(fill=state[0], empty=state[1], refill=state[1], undo=state[2], redo=state[3])

    @Property('QVariantMap', notify=commandEnabledChanged)
    def commandNote(self):
        """Why a command of the bar is off, in a word beside it in its menu (R564); nothing when it is on."""
        if self._command_enabled is None:
            self._command_enabled = self._enabled_pair()
        return {'fill': self._command_enabled[0][4]} if self._command_enabled[0][4] else {}

    def _enabled_changed(self):
        """The 300 tools and menu entries bound to commandEnabled re-read it only when what it says changes."""
        pair = self._enabled_pair()
        if self._command_enabled is None or self._command_enabled[0] != pair[0]:
            self._command_enabled = pair
            self.commandEnabledChanged.emit()

    def commands_known(self):
        return list(self._commands)

    @Slot(str, int, int, str, result=float)
    def glyphCenter(self, family, size, weight, text):
        font = QFont(family)
        font.setPixelSize(size)
        font.setWeight(QFont.Weight(weight))
        path = QPainterPath()
        path.addText(0, 0, font, text)
        return path.boundingRect().center().y()

    @Slot(str, int, int, str, float, result=str)
    def glyphPath(self, family, size, weight, text, disc):
        """The same unhinted outline the Widgets phase disc fills."""
        font = QFont(family)
        font.setPixelSize(size)
        font.setWeight(QFont.Weight(weight))
        path = QPainterPath()
        path.addText(0, 0, font, text)
        center = path.boundingRect().center()
        path.translate(disc/2-center.x(), disc/2-center.y())
        commands, index = [], 0
        while index < path.elementCount():
            element = path.elementAt(index)
            if element.isCurveTo():
                points = [path.elementAt(index+i) for i in range(3)]
                commands.append('C'+' '.join(f'{p.x:.4f},{p.y:.4f}' for p in points))
                index += 3
            else:
                commands.append(('M' if element.isMoveTo() else 'L')+f'{element.x:.4f},{element.y:.4f}')
                index += 1
        return ' '.join(commands)

    @Slot('QVariantMap', 'QVariantMap', bool, result='QVariantMap')
    def arrangedSay(self, was, new, remembered):
        """ui/window.py _say_arranged: a line with what changed. The fields, for its Undo."""
        before, now = arrangement.from_dict(was), arrangement.from_dict(new)
        if before is None or now is None:
            return dict(fields=[])
        fields = arrangement.changes(before, now)
        if remembered:
            self._tell(_('The arrangement you left for this shape of the window is back.'))
        elif fields:
            what = {'views': {'side': _('plan and 3D side by side'), 'stacked': _('plan and 3D one above the other'),
                              'one': _('one view at a time')}[now.views],
                    'panels': _('the side panels together') if now.panels == 'together' else _('the side panels apart'),
                    'bar': {'under': _('the words under the icons'), 'beside': _('the words beside the icons'),
                            'icons': _('the icons alone')}[now.bar]}
            self._tell(_('The window changed shape: {what}.').format(what=', '.join(what[f] for f in fields)))
        return dict(fields=list(fields))

    @Slot('QVariantMap', 'QVariantMap', 'QVariantList', result='QVariantMap')
    def arrangePinned(self, pins, was, fields):
        return arrangement.pinned(pins, arrangement.from_dict(was), tuple(fields))

    @Slot()
    def arrangeBack(self):
        self._tell(_('Back as it was: this shape of the window stays so until «Restore the default layout».'))

    def set_notice_text(self, text):
        if self._notice != text:
            self._notice = text
            self.noticeChanged.emit()

    def _tell(self, text, ms=15000):
        self.set_notice_text(text)

        def clear():
            if self._notice == text:
                self.set_notice_text('')
        QTimer.singleShot(ms, self, clear)

    @Slot(str, result=bool)
    def checksDefault(self, phase):
        return arrangement.checks_default(phase)

    @Slot(int, int, str, 'QVariantMap', result='QVariantMap')
    def layoutFor(self, width, height, phase, options):
        """Same responsive policy as Widgets, called only after a settled resize."""
        previous = arrangement.from_dict(options.get('previous', {}))
        choices = arrangement.Choices(previous=previous, pins=options.get('pins', {}),
                                      toolbar=options.get('toolbar', 'text'),
                                      needs=options.get('needs', {}), bar_sides=BAR_SIDES,
                                      columns=tuple(options.get('columns', [310, 370])),
                                      checks=options.get('checks', 220))
        return asdict(arrangement.arrangement(width, height, phase, choices))

    def register_command(self, command, handler):
        """A page installs its real implementation once, never once per frame."""
        if command not in self._commands:
            raise KeyError(command)
        self._handlers[command] = handler
        self.catalogChanged.emit()

    def register_menu_action(self, command, handler):
        """Plain Widgets menu actions have no entry in the editable key catalogue."""
        self._handlers[command] = handler
        self.catalogChanged.emit()

    def set_bindings(self, overrides):
        self._bindings = shortcuts.settle(overrides)[0]
        self.catalogChanged.emit()

    @Slot()
    def escape(self):
        self.escapeRequested.emit()

    # R537: something to save (the dot on File), measured by app.py once per change; Workbench.projectDirty binds it
    @Property(bool, notify=projectDirtyChanged)
    def projectDirty(self):
        return self._project_dirty

    def _get_plan_status(self):
        return self._plan_status

    def _set_plan_status(self, text):
        if self._plan_status != (text or ''):
            self._plan_status = text or ''
            self.planStatusChanged.emit()

    # QML -> Python: the plan's status line (PlanHost.statusText), written by Workbench.qml; plan_part reads it
    planStatus = Property(str, _get_plan_status, _set_plan_status, notify=planStatusChanged)

    def set_project_dirty(self, dirty):
        if self._project_dirty != bool(dirty):
            self._project_dirty = bool(dirty)
            self.projectDirtyChanged.emit()

    @Property('QVariantList', constant=True)
    def objectKinds(self):
        names = model.prop_names()
        return [dict(title=_(title), kinds=[dict(id=k, text=names[k]) for k in kinds])
                for title, kinds in [('Trees', props.TREE_KINDS),
                                     ('Roof obstacles', tuple(k for k in props.OBSTACLE_KINDS if k != 'opening')),
                                     ('People', props.PERSON_KINDS), ('Cars', props.CAR_KINDS)]]

    @Property('QVariantList', constant=True)
    def objectGroups(self):
        """R374, R375: the picker's groups, every active model of the catalogue reachable (models3d.GROUPS)."""
        from .models3d import groups
        return groups()

    @Property('QVariantMap', constant=True)
    def objectPickerTexts(self):
        return dict(place=_('Choose and place'), line=_('Along a line'), group=_('Small family'),
                    placeHint=_('Click the plan to place a copy at each click; Esc ends.'),
                    lineHint=_('Click the start and the end of the line: a copy every step. A fence, a hedge and a walkway follow the line drawn.'),
                    groupHint=_('Click the plan: a small group with light differences in size and turn.'),
                    step=_('Step'), align=_('Turn along the line'), radius=_('Radius'), variation=_('Variation'))

    @Slot(str, result=str)
    def helpText(self, phase):
        topic = help_catalog.texts().get('phase.' + phase)
        return topic.text if topic else ''

    @Property('QVariantList', constant=True)
    def accents(self):
        return [dict(id=key, text=text) for key, text in colour_names().items()]

    @Property('QVariantList', constant=True)
    def fonts(self):
        return [dict(id=key, text=text) for key, text in font_names().items()]

    @Property('QVariantList', constant=True)
    def backgrounds(self):
        return [dict(id=key, text=text) for key, text in background_names().items()]

    @Slot(str, str, bool, bool, result=str)
    def panelTip(self, command, title, seen, covered):
        """What a click on a card's button does, said as it is: hidden or shown, never closed."""
        what = _('Hide the {card} panel') if seen else _('Bring back the {card} panel') if covered else _('Show the {card} panel')
        keys = self._bindings.get(command, ())
        what = what.format(card=title)
        return f'{what} ({keys[0]})' if keys else what

    @Slot(str, 'QVariant', result=str)
    def sideTip(self, edge, cards):
        """R549: a side's button says the side and what stands there now («Left side: Project»), or, hidden, what a
        click brings back; the left side with its key (Ctrl+B, as in VS Code)."""
        cards = cards.toVariant() if hasattr(cards, 'toVariant') else dict(cards or {})
        side = {'left': _('Left side'), 'bottom': _('Bottom side'), 'right': _('Right side')}[edge]
        names = ', '.join(cards.get('titles') or ())
        what = (_('{side}: {cards}') if cards.get('shown') else _('{side}, hidden: {cards}')).format(side=side, cards=names)
        keys = self._bindings.get('side_left', ()) if edge == 'left' else ()
        return f'{what} ({keys[0]})' if keys else what

    @Property('QStringList', notify=changed)
    def stalePhases(self):
        return ['production', 'consumption', 'economics'] if self.bridge.session.energy_outdated() else []

    @Property('QVariantMap', notify=changed)
    def yearState(self):
        """R437: one state of the numbers, the same everywhere: `none`, `current`, `stale`, with what changed."""
        session = self.bridge.session
        if not session.energy:
            return dict(state='none', text='', fingerprint='')
        if not session.year_outdated():
            return dict(state='current', text='', fingerprint=session.year_fingerprint())
        changes = session.year_changes()
        text = (_('Not up to date: {what} changed after this computation. The numbers are those of before.').format(what=', '.join(changes))
                if changes else _('Not up to date: the project changed after this computation. The numbers are those of before.'))
        updating = bool(getattr(self.bridge, 'updating', False))
        if updating:            # R461
            text = _('Updating in the background: {what} changed. The numbers are those of before.').format(
                what=', '.join(changes) or _('the project'))
        return dict(state='stale', text=text, fingerprint=session.year_fingerprint(), updating=updating)

    @Property(str, constant=True)
    def yearComputing(self):
        return _('Computing: until it ends the numbers are those of before.')

    @Property(str, constant=True)
    def staleTip(self):
        return _('To update: the project changed after this computation; «Compute» (F5) computes it again')

    @Slot(bool)
    def layoutRestored(self, previous):
        text = (_('The panels are back as they were before.') if previous else
                _('The panels are back as at the first start. {keys} again within {seconds} seconds brings back the arrangement before.').format(
                    keys=', '.join(self._bindings.get('default_layout', ())), seconds=15))
        self._tell(text)

    @Slot(str)
    def show_notice(self, text, ms=15000, kind='', action=''):
        """A sentence of a part in the status bar for a while (QStatusBar.showMessage): one line. R537: `kind`
        'busy' (a save going on), 'done' (the save done: it fades out at its end, Theme.motion.SLOW), 'error' or
        'error-open' (they stay until closed, a plain sentence of another part does not cover them); `ms` 0: until
        replaced. The kind belongs to its sentence: another one written in its place (_tell) has none."""
        if self._kind().startswith('error') and not kind:
            return
        self._notice = self._notice_of = ' · '.join(line for line in str(text).splitlines() if line)
        self._notice_kind = kind
        self._notice_action = action        # R734: a command the sentence offers (a failed job's retry), "" for none
        self._notice_fading = False
        self._notice_generation += 1     # Repeating the same sentence starts a fresh interval.
        generation = self._notice_generation
        notice = self._notice
        self.noticeChanged.emit()
        if not ms:
            return
        fade = Motion.SLOW if kind == 'done' else 0

        def fading():
            if self._notice_generation == generation and self._notice == notice:
                self._notice_fading = True
                self.noticeChanged.emit()

        def clear():
            if self._notice_generation == generation and self._notice == notice:
                self._notice, self._notice_kind, self._notice_fading = '', '', False
                self.noticeChanged.emit()
        if fade:
            QTimer.singleShot(max(0, ms - fade), self, fading)
        QTimer.singleShot(ms, self, clear)

    @Slot()
    def dismissNotice(self):
        """The cross of a notice that stays (R537: an error of a save)."""
        self._notice, self._notice_kind, self._notice_fading = '', '', False
        self.noticeChanged.emit()

    def _kind(self):
        return self._notice_kind if self._notice and self._notice == self._notice_of else ''

    noticeKind = Property(str, _kind, notify=noticeChanged)
    # the words the kit's shell parts read from the shell (Shell/StatusBar.qml: saveAs, close, undo): the window's own
    words = Property('QVariantMap', lambda self: labels(), constant=True)
    noticeAction = Property(str, lambda self: getattr(self, '_notice_action', '') if self._kind() else '', notify=noticeChanged)
    noticeFading = Property(bool, lambda self: self._notice_fading and bool(self._kind()), notify=noticeChanged)

    # --- the assistant's link: its request in the DialogLayer, its trust in the status bar, its messages (the kit's
    # gui/casa/shell.py, ee6873b; Meridiana's messages with actions are its own dialog, DialogLayer's assistantMessage)
    assistantReview = Property(QObject, lambda self: self._assistant_review, notify=assistantChanged)
    # the sign of a trusted session in the status bar (review B3 of 11/12/2026): a padlock, a click ends the trust
    assistantLinked = Property(bool, lambda self: bool(self._assistant and self._assistant.linked),
                               notify=assistantChanged)
    assistantTrusted = Property(bool, lambda self: bool(self._assistant and self._assistant.trusted),
                                notify=assistantChanged)
    assistantTip = Property(str, lambda self: self._assistant.command.tip if self._assistant else '',
                            notify=assistantChanged)
    message = Property('QVariantMap', lambda self: {'title': self._message.get('title', ''),
                                                    'message': self._message.get('message', ''),
                                                    'actions': [{'text': a['text']} for a in self._message.get(
                                                        'actions', ())]}, notify=messageChanged)

    def use_assistant(self, link):
        """The window's assistant link (backend/mcp_link.py)."""
        self._assistant, self._assistant_review = link, link.review
        link.changed.connect(self.assistantChanged)
        self.assistantChanged.emit()

    @Slot()
    def endAssistantTrust(self):
        if self._assistant is not None:
            self._assistant.end_trust()

    def tell(self, title, text, actions=()):
        """A sentence in a window of its own with the actions it offers besides Close: [{'text', 'run'}]; one closes the
        window and runs (the kit's tell, Quotario's of 27/11/2026)."""
        self._message = {'title': title, 'message': text, 'actions': list(actions)}
        self.messageChanged.emit()

    @Slot(int)
    def messageAction(self, index):
        actions = self._message.get('actions', ())
        self.closeMessage()
        if 0 <= index < len(actions):
            actions[index]['run']()

    @Slot()
    def closeMessage(self):
        if self._message:
            self._message = {}
            self.messageChanged.emit()

    @Slot(str, result=bool)
    def available(self, command):
        return command in self._handlers

    @Property('QVariantMap', notify=commandEnabledChanged)
    def commandEnabled(self):
        if self._command_enabled is None:       # the first read: no emit inside a binding (a binding loop)
            self._command_enabled = self._enabled_pair()
        return self._command_enabled[1]

    def _tool(self, tool):
        command = self._commands.get(tool.command)
        label = tool.label or (command.text.replace('&', '') if command else tool.command)
        tip = command.text.replace('&', '') if command else label
        if command and self._bindings.get(command.id):
            tip += ' (' + ', '.join(self._bindings[command.id]) + ')'
        explanation = self.tips.get(tool.command)
        if explanation:
            tip += '\n' + explanation
        family = [self._tool(t) for t in tool.more]
        strip = _('All of them: {names} (the right button too)').format(names=', '.join([label, *(t['label'] for t in family)]))
        face_tip = tip
        if family:
            face_tip += '\n' + ngettext('{n} more in the arrow', '{n} more in the arrow', len(family)).format(n=len(family))
        return dict(command=tool.command, label=label, icon=tool.icon or tool.command, tip=tip,
                    title=command.text.replace('&', '') if command else label,
                    keys=list(self._bindings.get(tool.command, ())), faceTip=face_tip, stripTip=strip,
                    enabled=self.available(tool.command), more=family,
                    danger=tool.danger, fixed=tool.fixed, primary=tool.primary)

    @Property('QVariantList', notify=catalogChanged)
    def phases(self):
        return [dict(id=p.id, number=p.number, title=p.title, inspector=p.inspector,
                     groups=[dict(id=g.id, title=g.title, small=phases.small_bar(g.id),
                                  tools=[self._tool(t) for t in g.tools if not t.planned]) for g in p.groups])
                for p in phases.phases()]

    @Property('QVariantList', notify=catalogChanged)
    def menus(self):
        def action(cid, title):
            return dict(id=cid, text=title.replace('&', ''), keys=list(self._bindings.get(cid, ())),
                        tip=self.tips.get(cid, ''), enabled=self.available(cid))

        def commands(group):
            rows = [action(c.id, c.text) for c in self._commands.values() if c.group == group]
            if group == 'variants':
                rows[1:1] = [action('variant_rename', _('Rename the variant…')), action('variant_delete', _('Delete a variant…'))]
            elif group == 'site':
                rows = [action('find_site', _('Find the site…'))]
            elif group == 'catalogues':
                from .catalog_i18n import kind_titles
                rows = [action('browse_' + kind, title+'…') for kind, title in kind_titles().items()]
                rows += [action('product_module', _('Import a module from PVsyst (.PAN)…')),
                         action('product_inverter', _('Import an inverter from PVsyst (.OND)…'))]
            return rows
        titles = {key: _(title) for key, title in dict(file='&File', edit='&Edit', draw='&Draw', view='&View',
                  catalogues='&Catalogues', site='&Site', compute='Co&mpute', variants='V&ariants', help='&Help').items()}
        return [dict(id=group, title=title.replace('&', ''),
                     mnemonic=title.partition('&')[2][:1], commands=commands(group),
                     submenus=[dict(title=shortcuts.groups()[g], commands=commands(g)) for g in ('phases', 'panels')]
                     if group == 'view' else []) for group, title in titles.items()]

    @Property('QVariantList', notify=catalogChanged)
    def keyCommands(self):
        return [dict(id=cid, keys=keys) for cid, keys in self._bindings.items() if keys and self.available(cid)]

    @Property('QVariantMap', constant=True)
    def metrics(self):
        return dict(tabHeight=TAB_HEIGHT, tabPad=list(TAB_PAD), badge=BADGE,
                    tall=TALL, low=LOW, cardPad=list(CARD_PAD),
                    lowWindow=LOW_WINDOW, headerGap=Space.XXS,
                    leftWidth=310, rightWidth=370,
                    checksHeight=230,
                    titleHeight=Size.CONTROL+Space.S)

    @Property('QVariantList', notify=changed)
    def variants(self):
        return [dict(id=v['id'], text=_(v['name']) if v['name'] == 'Base' else v['name'])
                for v in self.bridge.session.project.variants]

    @Property(str, notify=changed)
    def currentVariant(self):
        return self.bridge.session.project.variant

    @Property(str, notify=noticeChanged)
    def notice(self):
        return self._notice

    @Property(bool, notify=changed)
    def canRedo(self):
        return self.bridge.session.undo.can_redo()

    @Property('QVariantMap', notify=changed)
    def site(self):
        p = self.bridge.session.project
        return dict(name=p.name, latitude=number(p.site.lat, 6), longitude=number(p.site.lon, 6),
                    address=p.site.address)

    @Slot(str, result=bool)
    def trigger(self, command):
        handler = self._handlers.get(command)
        if handler is None:
            self.set_notice_text(_('not available'))
            return False
        if self._notice and not self._kind().startswith('error'):      # R537: an error stays until closed
            self._notice, self._notice_kind = '', ''
            self.noticeChanged.emit()
        handler()
        self.commandRequested.emit(command)
        return True

    def _new_variant(self):
        session = self.bridge.session
        session.edit(_('New variant'), lambda p: p.add_variant(
            _('Variant {n}').format(n=len(session.project.variants))))

    @Slot(str)
    def chooseVariant(self, vid):
        if vid == self.currentVariant:
            return
        if not any(v['id'] == vid for v in self.variants):
            raise ValueError('Unknown variant: ' + vid)
        session = self.bridge.session
        session.edit(_('Change variant'), lambda p: p.switch_variant(vid))

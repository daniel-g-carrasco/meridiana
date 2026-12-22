"""R407, R406: the right panel of the Plant says, shows and does what the Widgets' plant page did, inside its card.

The words against those the Widgets said (recorded on 10/11/2026, quick/aiuti/riferimenti.py); the shape on the real
workbench, walked by quick/confini.py."""
import os
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import QPointF, Qt
from meridiana import i18n
from meridiana.app import jobs
from meridiana.core.energy import plant as core
from meridiana.gui.application import QuickWindow, create_app
from meridiana.gui.backend import plant_presenter as presenter
from quick import confini
from quick.aiuti import riferimenti
from quick.gestures import click, item, key, point, pump, wait_for, wait_for_layout, wheel
from quick.aiuti.differential import connected_fixture

setUpModule = _setup.keep_global_state

# Offscreen, Qt Quick's threaded render loop dies with an access violation while a job imports pvlib or fits a module
# (8 runs out of 8; 0 out of 8 with the basic loop; real windows not seen to: docs/quick/r14-impianto-esito.md).
if os.environ.get('QT_QPA_PLATFORM') == 'offscreen':
    os.environ.setdefault('QSG_RENDER_LOOP', 'basic')


def section_of(head):
    """The section a head belongs to (R633: the head is the section's SectionHead, one item down)."""
    node = head.parentItem()
    while node is not None and node.property('sectionControl') is not True:
        node = node.parentItem()
    return node


def built(project):
    results, _keys, _laid = jobs.layout_of(project)
    return core.build(project, results)


class Words(unittest.TestCase):
    """The words the Widgets said for the same plant, recorded when they went."""

    @classmethod
    def setUpClass(cls):
        i18n.setup('it')
        cls.addClassCleanup(i18n.setup, i18n.language())
        cls.project = connected_fixture()
        cls.state = built(cls.project)

    def test_the_lines_of_the_panel(self):
        riferimenti.check(self, {'summary': presenter.summary(self.state), 'totals': presenter.totals(self.state),
                                 'units': [presenter.unit_lines(self.state, unit) for unit in self.state.units]})

    def test_a_string_says_its_rows_as_the_group_of_the_string_chosen(self):
        riferimenti.check(self, [[(r['level'], r['text']) for r in presenter.rows_of(s)] for s in self.state.strings])

    def test_an_input_says_its_state_and_what_it_takes(self):
        words = {'ok': i18n._('correct'), 'warn': i18n._('to be checked'), 'fail': i18n._('out of limit')}
        for unit in self.state.units:
            for k in range(1, unit.inputs + 1):
                slot = self.state.inputs.get((unit.number, k))
                said = presenter.input_words(self.state, unit, k, slot)
                strings = list(slot.strings) if slot is not None else []
                self.assertEqual(said['level'], slot.level if strings else 'info')
                self.assertEqual(said['room'], slot is None or not slot.allowed or len(strings) < slot.allowed)
                self.assertTrue(said['tip'].startswith(words.get(said['level'], i18n._('empty'))), said['tip'])
                self.assertIn(str(unit.number), said['addTip'])


class CheckMarks(unittest.TestCase):
    def open_plant(self, project):
        self.app = create_app()
        results, keys, _laid = jobs.layout_of(project)
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        host = QuickWindow(project, Path(folder.name), real_views=True, theme={'reducedMotion': True})
        self.addCleanup(self.close_plant, host)
        host.bridge.configure_background(enabled=False)
        host.bridge.accept_layout(host.bridge.session.generation, results, keys)
        self.win = host.window
        _setup.show_fixture(self.win)
        host.shell.trigger('phase_plant')
        self.plant = host.parts.controllers['plant']
        self.checks = host.parts.controllers['checks']
        self.actions = host.parts.controllers['plantActions']
        wait_for(lambda: self.win.property('phase') == 'plant' and not self.plant.busy and len(self.plant.units) == 2, 60)
        self.actions.openSection('inverter')
        self.panel = item(self.win, 'checksPanel')
        wait_for(lambda: item(self.win, 'inverter-card-2', required=False) is not None, 10)

    def close_plant(self, host):
        host.close()
        self.app.processEvents()
        self.assertEqual(host.warnings, [])

    def folds(self):
        return [item(self.win, f'inverter-card-{n}').property('expanded') for n in (1, 2)]

    def check_symbol(self, name, level, location, *, input_card=None):
        def find_mark():
            if input_card is None:
                return item(self.win, name, required=False)
            card = item(self.win, input_card, required=False)
            pending = [card] if card is not None else []
            while pending:
                node = pending.pop()
                if node.objectName() == name:
                    return node
                pending.extend(node.childItems())
            return None

        if self.panel.property('opened'):
            self.win.runCommand('panel_checks')
        wait_for(lambda: not self.panel.isVisible())
        wait_for_layout(self.win)
        wait_for(lambda: find_mark() is not None)
        page = item(self.win, 'plant-page')
        mark = find_mark()
        y = mark.mapToItem(page, QPointF()).y()
        page.setProperty('contentY', max(0, page.property('contentY') + y - page.height()/2))
        wait_for_layout(self.win)
        mark = find_mark()
        self.assertEqual(mark.property('level'), level)
        self.assertTrue(mark.property('actionable'))
        selection = self.plant.working, self.plant.selected, self.plant.chosenInput, self.plant.draftInput
        folds = self.folds()
        click(self.app, self.win, point(mark))
        wait_for(self.panel.isVisible)
        self.assertGreaterEqual(self.checks.currentIndex, 0)
        chosen = self.checks.items[self.checks.currentIndex]
        self.assertEqual(chosen.level, level)
        self.assertIn(location, chosen.plant_locations)
        self.assertIn(level, self.checks.shownLevels)
        self.assertEqual((self.plant.working, self.plant.selected, self.plant.chosenInput, self.plant.draftInput), selection)
        self.assertEqual(self.folds(), folds)
        self.assertEqual(self.win.property('phase'), 'plant')

    def test_error_symbols_reveal_their_plant_check_without_changing_the_card(self):
        project = connected_fixture()
        project.energy['inverters'][0]['record']['dc_voltage_max_v'] = 300
        self.open_plant(project)
        wait_for(lambda: sum(row['level'] == 'fail' and row['area'] == 'strings'
                             for row in self.checks.rows) >= 4, 60)
        self.assertFalse(self.folds()[1])
        self.check_symbol('plant-inverter-mark-2', 'fail', (2, 1))
        self.check_symbol('plant-input-mark', 'fail', (1, 2), input_card='plant-input-1-2')
        self.actions.setStringsView('diagram')
        wait_for(lambda: item(self.win, 'plant-diagram-mark-2', required=False) is not None)
        self.check_symbol('plant-diagram-mark-2', 'fail', (1, 2))

    def test_yellow_symbols_reveal_only_a_matching_warning(self):
        project = connected_fixture()
        inverter = project.energy['inverters'][0]
        record = inverter['record']
        project.energy['inverters'] = [
            dict(inverter, count=1, record=dict(record, dc_current_max_per_mppt_a=[26, 1])),
            dict(inverter, count=1, record=dict(record, mppt_voltage_min_v=0)),
        ]
        project.energy['strings']['runs'][0]['modules'].append('s1/removed')
        self.open_plant(project)
        wait_for(lambda: any(row.level == 'warn' and (1, 2) in row.plant_locations for row in self.checks.items), 60)
        self.checks.setLevels(['fail'])
        self.check_symbol('plant-inverter-mark-1', 'warn', (1, 2))
        self.assertEqual(self.checks.shownLevels, ['fail', 'warn'])
        self.check_symbol('plant-input-mark', 'warn', (1, 1), input_card='plant-input-1-1')
        self.check_symbol('plant-input-mark', 'warn', (1, 2), input_card='plant-input-1-2')
        self.actions.setStringsView('diagram')
        wait_for(lambda: item(self.win, 'plant-diagram-mark-2', required=False) is not None)
        self.check_symbol('plant-diagram-mark-2', 'warn', (1, 2))

        self.check_symbol('plant-inverter-mark-2', 'warn', (2, 1))
        self.plant.selectUnit(2)
        self.actions.setStringsView('cards')
        self.check_symbol('plant-input-mark', 'warn', (2, 1), input_card='plant-input-2-1')
        self.assertIn('MPPT', self.checks.items[self.checks.currentIndex].text)


class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(i18n.setup, i18n.language())      # the next module's language is its own
        cls.app = _setup.qt_or_skip()
        create_app()
        i18n.setup('it')
        project = connected_fixture()
        results, keys, _laid = jobs.layout_of(project)
        cls.folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.host = QuickWindow(project, Path(cls.folder.name), real_views=True,
                               theme={'theme': 'light', 'accent': 'indigo', 'backgrounds': 'grey'})
        cls.host.bridge.accept_layout(cls.host.bridge.session.generation, results, keys)
        cls.win = cls.host.window
        _setup.show_fixture(cls.win)
        cls.plant = cls.host.parts.controllers['plant']
        cls.actions = cls.host.parts.controllers['plantActions']
        cls.host.shell.trigger('phase_plant')
        wait_for(lambda: not cls.plant.busy and cls.plant.units, 60)

    @classmethod
    def tearDownClass(cls):
        cls.host.close()
        cls.folder.cleanup()

    def setUp(self):
        self.actions.openSection('inverter')
        self.plant.selectString(-1)
        pump(350)

    def test_selection_title_above_products_follows_string_and_subfield_across_sections(self):
        head = item(self.win, 'panelContextTitle')
        products = item(self.win, 'plant-section-products')
        self.assertLessEqual(head.mapToScene(QPointF(0, head.height())).y(),
                             products.mapToScene(QPointF(0, 0)).y())
        self.plant.selectString(0)
        string = self.plant.strings[0]
        expected = f"Stringa {string['label']} · Inverter {string['inverter']}"
        for section in ('storage', 'panels', 'inverter'):
            self.actions.openSection(section)
            pump(80)
            self.assertTrue(head.isVisible())
            self.assertEqual(head.property('text'), expected)
        sf = self.plant.session.project.subfields[0]
        self.plant.session.select('subfield', sf.id)
        pump(200)
        self.assertEqual(head.property('text'), f'Sottocampo «{sf.name}»')
        self.plant.session.select('site', '')
        pump(200)
        self.assertEqual(head.property('text'), 'Posa predefinita')

    def assertInBounds(self):
        found = confini.audit(self.win)
        self.assertEqual([str(f) for f in found if 'plant' in f.where], [])

    def test_r343_the_groups_inside_a_section_have_no_frame(self):
        strings = item(self.win, 'plant-strings')
        self.assertTrue(strings.property('nested'))
        panel = item(self.win, 'plant-inverters')
        group = item(self.win, 'plant-inverters-group')
        scene = group.mapToScene(QPointF(0, 0))
        self.assertEqual(scene.x(), panel.mapToScene(QPointF(0, 0)).x())         # R631: the section's margins only
        self.assertEqual(strings.mapToScene(QPointF(0, 0)).x(), scene.x())       # nothing round them
        self.assertEqual(strings.width(), group.width())
        # R631, R637: the section as wide as the panel's page, the bar's room (R100) in the card's margin beyond it
        page = item(self.win, 'plant-page')
        section = section_of(item(self.win, 'plant-section-inverter'))
        right = page.mapToScene(QPointF(page.width(), 0)).x() - section.mapToScene(QPointF(section.width(), 0)).x()
        self.assertEqual(right, 0)

    def test_r406_the_panels_sentences_go_to_the_status_bar_and_never_under_the_sections(self):
        long = ' '.join(['Impianto > Stringhe: 57 stringhe assegnate; 76 moduli restano senza collegamento.'] * 8)
        self.plant.tell(long + '\nsecond line')
        pump(350)
        self.assertInBounds()
        self.assertIn('second line', item(self.win, 'statusHint').property('text'))
        self.assertNotIn('\n', item(self.win, 'statusHint').property('text'))
        side = item(self.win, 'plant-inspector')
        self.assertFalse(any(long in str(c.property('text') or '') for c in side.childItems()))
        self.plant.tell('')

    def test_r337_r631_one_section_as_tall_as_what_it_holds_and_the_panel_scrolls_it(self):
        side = item(self.win, 'plant-inspector')
        page = item(self.win, 'plant-page')
        self.actions.openSection('storage')
        pump(350)
        self.assertLess(item(self.win, 'plant-section-storage').height(), side.height())
        self.actions.openSection('inverter')
        pump(350)
        # R631: the Inverter section is as tall as all it holds; the panel's page scrolls it, nothing inside it does
        panel = item(self.win, 'plant-inverters')
        section = section_of(item(self.win, 'plant-section-inverter'))
        self.assertEqual(item(self.win, 'plant-section-body-inverter').height(), panel.implicitHeight())
        self.assertGreater(section.height(), panel.implicitHeight())
        self.assertEqual(page.property('contentY'), 0)               # another section opened: from the top
        self.assertGreaterEqual(page.property('contentHeight'), section.y() + section.height())
        self.assertInBounds()

    def test_r341_narrow_the_rows_go_under_their_labels_and_nothing_is_cut(self):
        space = item(self.win, 'workspace')
        before = space.property('rightExtent')
        self.addCleanup(space.setProperty, 'rightExtent', before)
        wide = item(self.win, 'plant-ratio-row')
        self.assertFalse(wide.property('stacked'))
        space.setProperty('rightExtent', 213)
        pump(350)
        self.assertInBounds()
        self.assertTrue(wide.property('stacked'))

    def test_r298_a_string_chosen_opens_its_group_with_its_commands_and_menu(self):
        strings = self.plant.strings
        self.assertGreater(len(strings), 0)
        self.actions.openSection('panels')
        pump(300)
        self.plant.selectString(0)
        pump(350)
        self.assertEqual(self.actions.section, 'inverter')
        group = item(self.win, 'plant-string-chosen')
        self.assertTrue(group.isVisible())
        item(self.win, 'plant-page').setProperty('contentY', 0)
        pump(150)
        self.assertInBounds()
        for name in ('plant-string-redraw', 'plant-string-move', 'plant-string-delete'):
            self.assertTrue(item(self.win, name).isVisible(), name)
        panel = item(self.win, 'plant-page')
        held = next(c for c in panel.childItems() if c.objectName() == 'heldHeads')
        button = item(self.win, 'plant-string-move')
        for _attempt in range(30):
            y = button.mapToItem(panel, QPointF(button.width()/2, button.height()/2)).y()
            if held.property('topInset') < y < panel.height() - held.property('bottomInset'):
                break
            wheel(self.app, self.win, point(panel), notches=1, dy=-120 if y > panel.height()/2 else 120)
        click(self.app, self.win, point(button))
        pump(250)
        shown = [t for p in _popups(self.win) for t in _texts(p)]
        name = strings[0]['label']
        for word in (f'Inverti la stringa {name}', f'Sposta la stringa {name} su', f'Elimina la stringa {name} (Canc)'):
            self.assertTrue(any(word in t for t in shown), (word, shown))
        key(self.app, self.win, Qt.Key.Key_Escape)
        pump(150)

    def test_r507_a_click_on_the_open_section_closes_it_and_another_opens(self):
        side = item(self.win, 'plant-inspector')
        self.assertEqual(self.actions.section, 'inverter')
        editor = self.actions._plan.editor
        self.assertTrue(editor.strings_mode)
        strings_mode = False        # R529: with no section open a click on a module selects it, as with Panels
        heads = [item(self.win, f'plant-section-{k}') for k in ('panels', 'inverter', 'storage')]

        def closed():           # all three closed: each section is its head and its line, its fold ended
            return all(section_of(h).height() < h.height() + 4 for h in heads)

        seen = {}

        def opened(name):       # the section open and its unfolding ended: its height the same as at the last look
            head = item(self.win, f'plant-section-{name}')
            height = section_of(head).height()
            still, seen[name] = seen.get(name) == height, height
            return self.actions.section == name and height > head.height() + 4 and still
        click(self.app, self.win, point(item(self.win, 'plant-section-inverter')))
        wait_for(lambda: self.actions.section == '' and closed(), 10)
        self.assertEqual(editor.strings_mode, strings_mode)      # closing gives the modules' clicks back
        click(self.app, self.win, point(item(self.win, 'plant-section-storage')))
        wait_for(lambda: opened('storage'), 10)
        click(self.app, self.win, point(item(self.win, 'plant-section-storage')))
        wait_for(lambda: self.actions.section == '' and closed(), 10)
        click(self.app, self.win, point(item(self.win, 'plant-section-inverter')))
        wait_for(lambda: opened('inverter'), 10)
        self.assertGreater(section_of(item(self.win, 'plant-section-inverter')).height(), side.height() / 3)

    def test_r297_the_cards_only_of_the_inverters_chosen_and_the_working_one_filled(self):
        cards = [u for u in self.plant.units if u['card']]
        # R732 adds the cards to their model over several event-loop turns.
        wait_for(lambda: self.plant.cards.rowCount() == len(cards), 10)
        for unit in cards:
            self.assertIsNotNone(item(self.win, f"inverter-card-{unit['number']}"))
        self.plant.selectUnit(cards[0]['number'])
        pump(100)
        card = item(self.win, f"inverter-card-{cards[0]['number']}")
        self.assertEqual(card.property('current'), True)
        self.assertEqual(item(self.win, 'plant-working-summary').property('text'), cards[0]['summary'])

    def test_r517_the_datasheet_of_an_inverter_opens_from_its_menu(self):
        # Daniel 07/11/2026: «non si riesce ad aprire la scheda inverter»: «Scheda tecnica…» of the card's menu closed
        # the menu and opened nothing (seen with the native mouse too, tools/quick_native_input.py).
        number = next(u for u in self.plant.units if u['card'])['number']
        item(self.win, 'plant-page').setProperty('contentY', 0)
        pump(150)
        card = item(self.win, f'inverter-card-{number}')
        more = next(c for c in _all(card) if c.property('iconName') == 'ellipsis')
        click(self.app, self.win, point(more))
        pump(300)
        entry = next(i for p in _popups(self.win) for i in _all(p) if i.property('text') == 'Scheda tecnica…')
        click(self.app, self.win, point(entry))
        pump(400)
        sheets = [p for p in _popups(self.win) if 'Scheda tecnica' in _texts(p)]
        self.assertEqual(len(sheets), 1, [_texts(p)[:4] for p in _popups(self.win)])
        self.assertGreater(len([t for t in _texts(sheets[0]) if ': ' in t]), 5, _texts(sheets[0])[:8])
        key(self.app, self.win, Qt.Key.Key_Escape)
        pump(300)
        self.assertEqual(_popups(self.win), [])


def _all(root):
    pending, found = [root], []
    while pending:
        current = pending.pop()
        pending.extend(current.childItems())
        found.append(current)
    return found


def _popups(window):
    pending, found = [window.contentItem()], []
    while pending:
        current = pending.pop()
        pending.extend(current.childItems())
        # the stage of Meridio (Controls/Stage.qml, R628) is a popup open for as long as the window, 0 x 0: not one of these
        if (current.metaObject().className().startswith('QQuickPopupItem') and current.isVisible()
                and current.width() * current.height() > 0):
            found.append(current)
    return found


def _texts(root):
    pending, found = [root], []
    while pending:
        current = pending.pop()
        pending.extend(current.childItems())
        text = current.property('text')
        if isinstance(text, str) and text:
            found.append(text)
    return found


if __name__ == '__main__':
    unittest.main()

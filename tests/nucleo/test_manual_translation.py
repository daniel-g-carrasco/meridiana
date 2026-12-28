"""Keep translated chapters, command explanations and gettext terminology together."""
import re
import unittest

import _setup
from _knowledge_text import command_entries, command_heading, explained, fold
from meridiana import i18n
from meridiana.app.assistant import tools
from meridiana.app.interface import help as helps, shortcuts

ROOT = _setup.ROOT / 'docs/manuale'
HEADINGS = {
    'README.md': ('Meridiana manual', 'A first job, from survey to issue', 'Variant, copy and revision',
        'Layout and keyboard', 'The chapters', 'How to ask for help', 'Text menus', 'Settings',
        'Appearance, navigation and keyboard', 'Privacy, permissions and external sources',
        'Conversation, report and performance', 'Clients and jobs', 'Registry and shared folders',
        'Layout, canopies and BIM model', 'Sizing and calculation limits', 'Catalogue data and storage',
        'Exporting the PV variant', 'Report profiles', 'How to read the numbers', 'Meridio, the assistant',
        'Documents and images in a conversation', 'Local projects and tasks', 'A local model in a few steps',
        'Installing and updating', 'Updates, documents and support', 'MCP server', 'Reading a saved project',
        "Meridiana's open window",),
    '1-modello.md': ('1. Modelling', 'Checks and panel layout', 'The site', 'Maps and privacy',
        'Scaling a site plan', 'Row pitch from the sun', 'Day and hours of the sub-field',
        'Connection and obligations', 'The buildings', 'Guides and check measurements', 'Roof',
        'Offset ridges and free pitches', 'Saddle-backed bands and plant rooms', 'Building from a template',
        "From the architect's model (IFC)", 'Placing and checking an IFC model',
        'Starting from a PVsyst project', 'Sides', 'Moving and rotating', 'Fire brigade',
        '3D inspection and sections', 'Parking canopies', 'Ground and fixed racks', 'The sub-field',
        'Auxiliary support plane', 'Rows by hand', 'Adjusting individual modules', 'Mounting',
        'Modules per table, across', 'Module placement', 'Power asked', 'Gaps and margins',
        'From the edge of the area', 'Between rows', 'Row pitch', "Out of the obstacles' shadows",
        'The exclusions', 'Individual and linear objects', 'Reading the sun map',),
    '2-impianto.md': ('2. Plant', 'The panel on the right', 'Dimensions in the Modules panel',
        'Project and sub-field products', 'The product catalogue', 'Personal records and PVsyst import',
        'Reading input data', 'Sizing the inverters', 'Extending a wired plant', 'Inverter cards and numbering',
        'Three views of strings and MPPTs', 'The strings are yours', 'Setting the proposal scope',
        'Choosing the string path', 'Conditions of the checks', 'Drawing a string by hand',
        'Redrawing, reversing or changing input', 'Removing a unit while retaining routes',
        'Comparing imported connections', 'Single, dual and partial optimization', 'On the plan',),
    '3-producibilita.md': ('3. Production', 'Module connection', "The site's weather", 'PVGIS',
        'Choosing a station and importing an EPW', 'Managing the OneBuilding fallback',
        'Interpreting the second opinion', 'Shadows and the sun map', 'Following a day and reading the planes',
        'Choosing what to compare', 'Separating horizon, obstacle and row shading', 'The results',
        'Energy a year', 'Specific yield', 'Performance ratio', 'Power', 'Reading and saving a chart', 'Losses',
        'Transposition, reflection and temperature', 'Distinguishing electrical losses',
        'Setting operating losses', 'How it is computed',),
    '4-consumi.md': ('4. Consumption', 'Where it comes from', 'Choosing a basis and preserving readings',
        'From an annual total to a working week', 'Preserving seasonal demand when entering bills',
        'Preparing the meter CSV', 'Importing and checking units', 'Checking the calendar and missing readings',
        'Reconstructing demand at a mixed-use site', 'The results', 'Consumption a year', 'The bands',
        'Shape of the consumption',),
    '5-bilancio.md': ('5. Balance and economics', 'Self-consumption', 'Self-sufficiency',
        'Setting an export limit', 'Configuring an actual battery', 'Checking the daily cycle', 'The first year',
        'Modelling an energy community', 'Net present value', 'Return', 'Prices',
        'From sizing curves to variants', 'Comparing two buildable designs',),
    '6-relazione.md': ('6. Report', 'Preparing a deliverable for its audience',
        'Heading information and revision', 'Choosing the signatory and logo',
        'Including the map and component documents', 'Navigating the preview', "Copying a page's text",
        'Exporting the report and notes', 'Exporting hourly series', 'Preparing the DXF plan',
        'Choosing the coordinate frame', 'Selecting drawing content', 'Reading and printing sheets',
        'Delivering the IFC model', 'Transferring the PV variant as JSON', 'Scope of the regulatory profile',),
    'verifiche.md': ('Checks', 'Finding the panel', 'The symbols', 'To fix', 'To check', 'To know', 'Passed',
        'Source',),
    'laboratorio.md': ('Design workshop', '01 · Arts courtyard, three zones on a U-shaped roof',
        '02 · Harbour workshops, three roofs from a section',
        '03 · School, irregular outline and hand-drawn rows', '04 · Two parking islands, structure and modules',
        '05 · Nursery, distributed ground tables', '06 · Campus, forty buildings from IFC',
        '07 · Distribution hub, 104 strings and a sector issue', '08 · Market, opposing slopes in one circuit',
        '09 · Spinning mill, rebuilding sawtooth roofs with free pitches',
        '10 · Library, the same annual consumption and two opening schedules',
        '11 · From geometry to a decision, back to the courtyard',
        'A final exercise without step-by-step guidance',),
    'comandi.md': ('Command reference', 'File', 'Edit', 'Draw', 'View', 'Phases', 'Panels', 'Computation',
        'Variants', 'Help',),
    'agente.md': ('Operating manual for the agent', 'Agreeing the scope', 'Keeping permissions separate',
        'Reading a saved issue', 'Checking the authorised source', 'Opening and identifying the snapshot',
        'Interpreting missing data', 'Handling consent in the client', 'Connecting the window',
        'From the Help menu to the client in Paseo', 'Identifying the document and variant',
        'Reading an MCP response', 'Versions and units', 'Retrieving all pages',
        'Searching the manual without changing projects', 'Adapting the brief to geometry and layout',
        'Reading the selection before making a proposal', 'L-shaped school with manually revised roof pitches',
        'An IFC logistics site with two north references', 'Flat roof with parapets and plant equipment',
        'East and west pairs on a roof with interruptions', 'Ground array with tables and manual rows',
        'Parking canopies beside a roof', 'From checks to a controlled change', 'Narrowing down the problem',
        'Choosing between an edit and a fix', 'Recognising editable fields', 'Grouping related operations',
        'Applying once', 'Resolving an uncertain outcome', 'Managing trust and history',
        'Following the calculation through to the report', 'Plant and connections', 'Production and shading',
        'Tracing a formula', 'Consumption at a site with shift work',
        'Balance and economics with storage and a quotation', 'Report and revision on disk',
        'Working with Meridio in the window', 'Turning on and testing the model', 'Checking where the data goes',
        'Guiding the designer to the right control', 'Reading and proposing in conversation',
        'Distinguishing rules from product choices', 'Handling attachments and the personal catalogue',
        'Preparing text', 'Distinguishing a photograph from the current view',
        'Submitting a datasheet for review', 'Resuming and closing an assignment', 'Finding a useful revision',
        'Leaving a verifiable task', 'Distinguishing access errors from defects', 'Handing over the comparison',),
    'glossario.md': ('Interface glossary',),
}


def glossary():
    rows = re.findall(r'^\| ([^|]+) \| ([^|]+) \|$', (ROOT / 'glossario.md').read_text(encoding='utf-8'), re.M)
    return [(it.strip(), en.strip()) for it, en in rows if it not in ('Italiano', '---')]


def prose(text):
    """Exclude identifiers and explicitly marked verbatim Italian legal quotations."""
    text = re.sub(r'<q lang="it">.*?</q>', '', text, flags=re.S)
    text = re.sub(r'```.*?```|`[^`]*`|<[^>]*>', '', text, flags=re.S)
    return re.sub(r'\]\([^)]*\)', ']', text)


def contains(text, term, *, case_sensitive=False):
    flags = 0 if case_sensitive else re.I
    return re.search(r'(?<!\w)' + re.escape(term).replace(r'\ ', r'\s+') + r'(?!\w)', text, flags) is not None


def interface_term_in(text, term, terms):
    """Match the longest interface label, not a shorter label embedded in it."""
    for longer, _ in sorted(terms, key=lambda pair: len(pair[0]), reverse=True):
        if len(longer) > len(term) and contains(longer, term, case_sensitive=True):
            text = text.replace(longer.rstrip('…'), '')
    return contains(text, term.rstrip('…'), case_sensitive=True)


class ManualTranslation(unittest.TestCase):
    def test_files_headings_and_anchors_match_in_order(self):
        self.assertEqual({p.name for p in ROOT.glob('*.md')}, {p.name for p in (ROOT / 'en').glob('*.md')})
        for p in ROOT.glob('*.md'):
            it = p.read_text(encoding='utf-8')
            en = (ROOT / 'en' / p.name).read_text(encoding='utf-8')
            with self.subTest(file=p.name):
                self.assertEqual([l for l, _ in helps.headings(it)], [l for l, _ in helps.headings(en)])
                self.assertEqual(tuple(title for _, title in helps.headings(en)), HEADINGS[p.name])
                self.assertEqual(helps.anchors(it), helps.anchors(en))
                self.assertTrue(all(title for _, title in helps.headings(en)))
                self.assertEqual(len(re.findall(r'^\|', it, re.M)), len(re.findall(r'^\|', en, re.M)))
                if p.name != 'glossario.md':
                    self.assertEqual(re.findall(r'`([^`]+)`', it), re.findall(r'`([^`]+)`', en))

    def test_reference_has_an_instruction_and_current_keys_for_every_command_in_both_languages(self):
        self.addCleanup(setattr, i18n, '_translation', i18n._translation)
        for language in ('it', 'en'):
            with self.subTest(language=language):
                i18n.setup(language)
                entries = command_entries(helps.manual_text('comandi.md'))
                self.assertCountEqual(entries.keys(), [command_heading(c) for c in shortcuts.commands()])
                self.assertEqual(len(set(entries.values())), len(entries))

    def test_commands_explained_in_italian_are_explained_in_english(self):
        kept = i18n._translation
        self.addCleanup(setattr, i18n, '_translation', kept)
        i18n.setup('it')
        italian = [fold(f'{heading} {text}') for _, heading, text in tools.manual_passages()]
        required = {c.id for c in shortcuts.commands() if explained(c.text, italian)}
        self.assertGreater(len(required), 30, 'the guard must cover the manual commands of study 50')
        i18n.setup('en')
        english = [fold(f'{heading} {text}') for _, heading, text in tools.manual_passages()]
        missing = [c.id for c in shortcuts.commands() if c.id in required and not explained(c.text, english, language='en')]
        self.assertEqual(missing, [], 'commands with an Italian explanation need an English explanation too')

    def test_glossary_terms_use_the_gettext_english_in_the_same_section(self):
        terms = glossary()
        # Read the actual compiled catalogue, also used by the program, not a second glossary.
        catalogue = i18n.translation_for('it')
        displayed = {(en.replace('&', ''), it.replace('&', ''))
                     for en, it in catalogue._catalog.items() if isinstance(en, str)}
        for it, en in terms:
            self.assertIn((en, it), displayed, en)
        for name in helps.CHAPTERS:
            italian = helps.sections((ROOT / name).read_text(encoding='utf-8'))
            english = {a: (h, body) for _, h, a, body in helps.sections((ROOT / 'en' / name).read_text(encoding='utf-8'))}
            for _, heading, anchor, body in italian:
                source = prose(heading + '\n' + body)
                target = prose('\n'.join(english[anchor]))
                for it in {it for it, _ in terms}:
                    # Capitalised interface labels, not homographs in running prose:
                    # "File" is a menu, "file" can mean rows; "Modifica" is Edit,
                    # whereas "modifica" in a sentence can mean a change.
                    if interface_term_in(source, it, terms):
                        choices = [en for term, en in terms if term == it]
                        with self.subTest(file=name, section=anchor, term=it):
                            self.assertTrue(any(contains(target, en) for en in choices), choices)

    def test_no_italian_glossary_term_leaks_outside_legal_quotations(self):
        terms = glossary()
        # Identical words and words contained in legitimate English labels are not leaks.
        shared = {it for it, _ in terms if any(contains(en, it) for _, en in terms)}
        for name in helps.CHAPTERS:
            text = prose((ROOT / 'en' / name).read_text(encoding='utf-8'))
            for it, _ in terms:
                if it not in shared:
                    with self.subTest(file=name, term=it):
                        self.assertFalse(contains(text, it), it)


if __name__ == '__main__':
    unittest.main()

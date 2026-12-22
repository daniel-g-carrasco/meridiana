"""Translated presentation of the existing Config, without a second settings format."""
from meridiana.app.interface import navigation
from meridiana.app.report import reports
from meridiana.app.maps import tiles
from meridiana.i18n import LANGUAGES, _
from meridiana.gui.style.theme import background_names, colour_names, theme_names


# Keep this table literal: Meridio's knowledge check reads it without importing Qt.
SECTIONS = {
    'appearance': ('theme', 'accent', 'backgrounds', 'text_size', 'font', 'density', 'icon_stroke', 'icon_ink', 'icon_duo',
                   'toolbar', 'toolbar_place',
                   'menu_bar', 'language', 'reduced_motion', 'phase_animations', 'strings_view', 'help_open'),
    'navigation': ('navigation', 'orbit', 'pivot', 'pivot_hint', 'ground_map'),
    'keyboard': ('shortcuts',),
    'assistant': ('assistant', 'assistant_prepare_on_start', 'assistant_docked', 'assistant_animated',
                  'assistant_width', 'assistant_height', 'assistant_provider', 'assistant_local_url',
                  'assistant_local_model', 'assistant_local_runtime', 'assistant_cloud_model',
                  'assistant_cloud_profiles', 'assistant_consent', 'assistant_voice', 'assistant_voice_engine',
                  'assistant_voice_name', 'assistant_voice_pitch', 'assistant_voice_speed', 'assistant_kokoro_dir',
                  'assistant_kokoro_python'),
    'report': ('report_profiles', 'report_profile'),
    'maps': ('background', 'map_sources', 'veil'),
    'privacy': ('network_geocoding', 'network_pvgis', 'network_tiles', 'check_updates', 'auto_install_updates',
                'mcp_reserved_policy'),
    # the 3D's edges (study 41, slice E, config v31), the memory (R548, config v32: in place of the share of R435,
    # config v27) and the year computed again in the background (R461, config v28)
    'performance': ('edges_3d', 'memory_mode', 'background_year', 'background_year_wait_s', 'background_year_workers',
                    'background_year_battery_factor'),
}
# Optional switches in Config.extra default to off. Only appearance switches configure the theme.
EXTRA_FLAGS = ('reduced_motion', 'phase_animations', 'ground_map')
THEME_FLAGS = tuple(key for key in EXTRA_FLAGS if key in SECTIONS['appearance'])

# Application bookkeeping is preserved, never presented as a user preference.
INTERNAL_FIELDS = ('assistant_style', 'extra', 'notices', 'pending_update', 'tour_status', 'tour_step', 'last_update_check',
                   'last_folder', 'last_project', 'recent', 'recent_products', 'inverter_brand_favourites', 'assistant_introduced',
                   'layout_defaults',       # R523: kept from the Plant's Panels card («Keep in the profile»)
                   'memory_share',          # R548: the share of versions 27-31, kept for them (memory_mode now)
                   'checks_view',           # R793: the Checks' view of versions 12-42, kept (one table now)
                   'tree_folds',            # R575: the groups of the Project tree kept open, per project (v33)
                   # R588: the sun map's choices, set from its panel in the plan (v34)
                   'sun_map_quantity', 'sun_map_colour', 'sun_map_step', 'sun_map_day', 'sun_map_scale',
                   'report_outline_open')  # R696: the report's contents panel, open or closed as it was left
TABLE_FIELDS = {'shortcuts', 'report_profiles', 'map_sources', 'assistant_cloud_profiles', 'assistant_consent'}


def toolbar_names() -> dict:
    """The bar of the phase (task 17b, design C1): the words under the icons, or the icons alone."""
    return {"text": _("Words under the icons"), "icons": _("Icons only"), "small": _("Small buttons on two rows")}


def place_names() -> dict:
    return {"top": _("Under the row of the phases"), "left": _("On the left side, icons only")}


def text_size_names() -> dict:
    """The sizes of the text (design.TEXT_SIZES): the text at 12, 13 or 14 px."""
    return {"small": _("Small (12 px)"), "medium": _("Medium (13 px)"), "large": _("Large (14 px)")}


def density_names() -> dict:
    """The density of the trees and lists (design.Rows, the kit's key «density»)."""
    return {"normal": _("Normal"), "compact": _("Compact")}


def icon_names() -> dict:
    """The icons' choices (gui/style/icons.py, the kit's Icons group): stroke, its colour, the second colour."""
    return dict(icon_stroke={"regular": _("Normal"), "light": _("Thin"), "auto": _("Automatic: thin from 24 px")},
                icon_ink={"soft": _("Soft"), "full": _("Full, as the text")},
                icon_duo={"neutral": _("Neutral"), "warm": _("Warm")})


def font_names() -> dict:
    """The fonts of the window (theme.FONTS)."""
    return {"inter": "Inter", "plex": _("IBM Plex Sans, condensed in the bar")}


def orbit_names() -> dict:
    return {"turntable": _("Turntable: the vertical stays vertical"), "arcball": _("Arcball: free")}


def pivot_names() -> dict:
    return {"cursor": _("The point under the cursor"), "selection": _("The middle of the selection"),
            "centre": _("The middle of the view")}


def categories():
    return [{'key': key, 'label': label} for key, label in (
        ('appearance', _('Appearance')), ('navigation', _('Navigation')), ('keyboard', _('Keyboard')),
        ('assistant', _('Assistant')), ('report', _('Report')), ('maps', _('Maps')), ('privacy', _('Privacy')),
        ('performance', _('Performance')))]


def labels():
    return dict(theme=_('Theme'), accent=_('Colour'), backgrounds=_('Backgrounds'), text_size=_('Size of the text'), density=_('Density of the lists'),
                icon_stroke=_('Stroke of the icons'), icon_ink=_('Colour of the icons'), icon_duo=_('Second colour of the icons'),
                font=_('Font'), toolbar=_('Bar of the phase'), toolbar_place=_('Where'), menu_bar=_('&Menu bar').replace('&', ''),
                language=_('Language'), reduced_motion=_('Reduce motion'),
                phase_animations=_('Animations when changing phase'), strings_view=_('Strings'),
                help_open=_('Help'), navigation=_('Mouse style'), orbit=_('Orbit'),
                pivot=_('Centre of the orbit'), pivot_hint=_('Show the pivot on passing over'),
                ground_map=_('Map on the ground'),
                assistant=_('Enable Meridio'),
                assistant_docked=_('Dock the conversation in the panels, as Project and Properties'),
                assistant_prepare_on_start=_('Prepare Meridio when the program starts'),
                assistant_animated=_('{name} animated: he follows the pointer with his eyes, blinks, moves with inertia, a face now and then').format(name='Meridio'),
                assistant_width=_('Width of the speech bubble'), assistant_height=_('Height of the speech bubble'),
                assistant_provider=_('Where {name} thinks').format(name='Meridio'), assistant_local_url=_('Local server'),
                assistant_local_model=_('Local model'), assistant_local_runtime=_('Kind of server'),
                assistant_cloud_model=_('Claude model'), assistant_voice=_('{name} reads his answers aloud, in the language of the program').format(name='Meridio'),
                assistant_voice_engine=_('Voice'), assistant_voice_name=_('Who speaks'),
                assistant_voice_pitch=_('Pitch, in semitones'), assistant_voice_speed=_('Speed'),
                assistant_kokoro_dir=_("Kokoro's model"), assistant_kokoro_python=_('Python for Kokoro'),
                report_profile=_('For the projects that choose none'), background=_('Start from'), veil=_('Veil over the map'),
                network_geocoding=_('Find the site'), network_pvgis=_('Weather and PVGIS'),
                network_tiles=_('Map tiles'), check_updates=_('Check for updates at start'),
                auto_install_updates=_('Install signed updates automatically'),
                mcp_reserved_policy=_('MCP access to reserved projects'),
                edges_3d=_('Quality of the edges in the 3D'),
                memory_mode=_('Memory for what is kept and prepared ahead'),
                background_year=_('Compute the year again by itself when the changes stop'),
                background_year_wait_s=_('Seconds without changes before it starts'),
                background_year_workers=_('Processes for it'),
                background_year_battery_factor=_('On battery, the wait times'))


def choices(cfg):
    from meridiana.app.assistant.setup import CLOUD
    from meridiana.app.assistant.speech import voice_names
    return dict(theme=theme_names(), accent=colour_names(), backgrounds=background_names(),
                text_size=text_size_names(), density=density_names(), **icon_names(), font=font_names(), toolbar=toolbar_names(), toolbar_place=place_names(),
                language={'': _('Desktop language'), **{code: entry.name for code, entry in LANGUAGES.items()}},
                strings_view={'cards': _('Inputs as cards'), 'diagram': _('Single-line diagram in miniature')},
                navigation=navigation.style_names(), orbit=orbit_names(), pivot=pivot_names(),
                edges_3d={'full': _('Highest'), 'moving': _('Reduced while the view moves'), 'low': _('Always reduced')},
                memory_mode={'save': _('Save memory'), 'auto': _('Automatic'), 'all': _('Use all of it')},
                mcp_reserved_policy={'ask': _('Ask'), 'block': _('Always block'), 'allow': _('Always allow')},
                assistant_provider={'local': _('Local model, on this PC'), **{k: v.name for k, v in CLOUD.items()},
                                    'claude': 'Claude / Anthropic'},
                assistant_local_runtime={'': _('OpenAI-compatible (llama-server, LM Studio, Jan…)'), 'ollama': 'Ollama'},
                assistant_voice_engine={'auto': _('Automatic'), 'kokoro': 'Kokoro', 'system': _('System')},
                assistant_voice_name={'': _('Automatic: Sara in Italian, Michael in English'), **voice_names()},
                report_profile={reports.NOBODY: _('Nobody'),
                                **{p.get('name', ''): p.get('name', '') for p in cfg.report_profiles}},
                background={'auto': _('Automatic'), 'none': _('None'),
                            **{k: tiles.display_name(s) for k, s in tiles.catalogue(cfg.map_sources).items()}})


def descriptions():
    return {
        'assistant_voice_pitch': _('Higher is younger: the voice is resampled, so its pitch and its timbre rise together. Daniel chose +1 with Sara (R492).'),
        'assistant_voice_speed': _('1 is the speed of the model; Daniel chose 1.15. «Listen» reads a sentence with these settings.'),
        'density': _('The air above and below each row of the trees and the lists: Compact shows more rows in the same room.'),
        'icon_stroke': _('The line of the icons: Normal, Thin, or thin only on the larger icons (from 24 px).'),
        'icon_ink': _("Soft draws the icons in a tone a little lighter than the text; Full in the text's own colour."),
        'icon_duo': _('The colour of the soft second layer of every icon: Neutral, a slate grey, or Warm, an ochre.'),
        'ground_map': _('Show the plan background on the 3D ground using the same cached images.'),
        'phase_animations': _('Off, the new phase shows at once. On, the tab slides and the pages fade in and out; never with Reduce motion.'),
        'assistant': _('Turn Meridio on or off. The button in the status bar uses the same setting. Ctrl+L turns him on and opens the conversation.'),
        'assistant_prepare_on_start': _('Off by default. Prepare the local model three seconds after the window opens, only when free memory is sufficient. You can already type while it prepares.'),
        'assistant_docked': _('Off, it floats over the views and the conversation opens as its speech bubble. The conversation is the same either way; the button at its head does the same.'),
        'assistant_animated': _('Off, or when the desktop asks for less motion, the character only changes expression with its state, and the speech bubble opens and closes at once.'),
        'network_geocoding': _('Only an explicit online search sends the address to OpenStreetMap Nominatim.'),
        'network_pvgis': _('PVGIS receives the site coordinates. Turning this off also blocks OneBuilding. Allow EPW backup in Site Properties.'),
        'network_tiles': _('The map provider receives the area shown at the current zoom.'),
        'mcp_reserved_policy': _('With Always allow, MCP clients can read authorized reserved projects without confirmation and may send data to external services or the cloud. Every reserved reading is logged.'),
        'check_updates': _('Updates: once a day at start, the Windows program asks GitHub whether a newer version is out; nothing about you or your projects is sent'),
        'auto_install_updates': _('Automatic installation waits until your project has no unsaved changes. You can cancel the download or turn this option off at any time.'),
        'font': _('The font of the whole window. The reports keep theirs'),
        'language': _('The language changes at the next start.'),
        'assistant_local_model': _('the one the server serves'),
        'background': _('Automatic takes the best source for the site of each project.'),
        'edges_3d': _('Smooth edges are the heaviest work of the graphics card on a 4K screen. Reduced while the view moves: while you turn, pan or zoom the 3D its edges are a little jagged and it runs smoother; they are smooth again as soon as you stop.'),
        'background_year': _('At low priority, with few processes: the numbers stay those of before until it ends.'),
        'background_year_workers': _('Processes of the electrical network, at low priority, from 1 to 8.'),
        'background_year_battery_factor': _('On battery it waits this many times longer, with one process; 0: never on battery.'),
    }


# the numbers' ranges in the Settings: the speech bubble's size (the default), the veil, the voice's pitch and
# speed (R492) and the background year (Performance, R435 R461); settings.py checks them
RANGES = {'size': dict(minimum=160, maximum=2400, decimals=0, step=10),
          'veil': dict(minimum=0, maximum=1, decimals=2, step=0.05),
          'assistant_voice_pitch': dict(minimum=-3, maximum=4, decimals=0, step=1),
          'assistant_voice_speed': dict(minimum=0.8, maximum=1.4, decimals=2, step=0.05),
          'background_year_wait_s': dict(minimum=1, maximum=120, decimals=0, step=1),
          'background_year_workers': dict(minimum=1, maximum=8, decimals=0, step=1),
          'background_year_battery_factor': dict(minimum=0, maximum=10, decimals=1, step=0.5)}


def fields_for(section, cfg, memory=True, options=None):
    """`memory` False: the memory's description without what is held now (the window reads that on a thread of its
    own, SettingsBackend.memoryNote, R630). `options`: the choices already made for the other sections (they are
    the same for all: the names of the map sources are most of their cost)."""
    from meridiana.app import updates
    names, options, notes = labels(), options if options is not None else choices(cfg), descriptions()
    result = []
    for key in SECTIONS[section]:
        if key in TABLE_FIELDS:
            continue
        value = cfg.extra.get(key, False) if key in EXTRA_FLAGS else getattr(cfg, key)
        kind = 'choice' if key in options else 'bool' if isinstance(value, bool) else 'number' if isinstance(value, (int, float)) else 'text'
        enabled = not (key == 'auto_install_updates' and (not cfg.check_updates or not updates.automatic_install_supported()))
        if key == 'pivot_hint':
            enabled = bool(navigation.orbit_key_text(cfg.navigation))
        note = memory_note(memory) if key == 'memory_mode' else notes.get(key, '')
        help_id = {'network_tiles': 'privacy.tiles', 'mcp_reserved_policy': 'privacy.reserved'}.get(key, '')
        result.append(dict(key=key, label=names[key], kind=kind, description=note, enabled=enabled, helpId=help_id,
                           options=[dict(value=k, label=v) for k, v in options.get(key, {}).items()],
                           **RANGES.get(key, RANGES['size']),
                           action='listen' if key == 'assistant_voice_speed' else '',
                           actionLabel=_('Listen') if key == 'assistant_voice_speed' else ''))
    return result


def memory_note(now: bool = True) -> str:
    """What the three choices of the memory do, and what Meridiana holds now (R548): read when the section is shown.
    `now` False: the first part only, without reading the processes."""
    from meridiana.core.compute import resources
    from meridiana.i18n import number
    head = _('Save memory: little is kept, nothing prepared ahead. Automatic: what the PC has free, less 2 GB for the rest, '
             'and the report and the IFC model prepared ahead when there is room. Use all of it: the same with 1 GB '
             'left, also on battery.')
    if not now:
        return head
    use = resources.in_use()
    gb = lambda b: number(b / resources.GIB, 1)
    if not use['total']:
        return head
    now = _('Now: {window} GB the window, {helpers} GB the calculations; {free} GB free of {total}; '
            'what is kept may reach {budget} GB.').format(window=gb(use['window']), helpers=gb(use['helpers']),
                                                          free=gb(use['available']), total=gb(use['total']),
                                                          budget=gb(use['budget']))
    return head + ' ' + now

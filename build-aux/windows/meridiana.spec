# -*- mode: python ; coding: utf-8 -*-
# The Windows bundle of Meridiana: PyInstaller 6.22 with the Python of python.org (3.12) in a venv of its own with
# requirements.txt, where Qt comes as its three wheels (PySide6_Essentials, _Addons, _Pdf: no WebEngine). From the
# repository root:
#   python tools/compile_po.py                 (msgfmt, or the compiler of that file where there is none)
#   python tools/make_ico.py
#   pyinstaller --noconfirm build-aux/windows/meridiana.spec
#   dist\Meridiana\Meridiana.exe -m meridiana.gui.package_check PROJECT OUT   (offscreen; 0 when the year and
#                                                                 the report came; build.ps1 runs it)
# A folder, never one file: a single exe would unpack some 400 MB at every start.
# The Qt Quick window is the one the package opens (`Meridiana.exe`); the whole build, with the version of
# src/meridiana/__init__.py, is build-aux/windows/build.ps1.
#
# What goes in: the program; Qt Quick 3D and the QML modules the 3D scene imports; QtPdf, QtSvg, QtMultimedia and
# QtTextToSpeech (Meridio's voices: the system's through SAPI or WinRT); Qt's own translations in Italian and
# English; Typst (the typst wheel) for the report's layout, its template beside its module; matplotlib for the
# formulas (Agg only), pvlib with the tables its functions read at run
# time, scipy, shapely, requests, anthropic and keyring; Meridiana's catalogues (share/locale), icons and
# fonts (share/), the manual (share/manuale), the 3D scene and the product catalogue (next to their modules), and
# Kokoro's worker and runtime. Model weights are not shipped or downloaded by the build.
#
# What is left out: the Qt modules Meridiana does not use, which the QML hook would bring for their QML plugins
# (Qt 3D, Charts, Graphs, Data Visualization, Location, Positioning, Web*, Sensors, Scxml, Remote Objects, the
# virtual keyboard, Quick 3D's physics, XR, particles and asset tools, the designer), FFmpeg (the Windows media backend
# plays the voice's sound), Qt's OpenSSL (Schannel does TLS), the QML debugger, the Direct2D platform, the mock voice
# of the tests and every translation but Italian and English. A part
# left out comes back by itself when a binary kept imports it (prune() reads the import tables): pruning never
# breaks a library, at worst it keeps it.
import re
import sys
from pathlib import Path

import pefile
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_all

ROOT = Path(SPECPATH).parent.parent
SRC = ROOT / 'src' / 'meridiana'

if not all((ROOT / 'locale' / po.stem / 'LC_MESSAGES' / f'meridiana.{kind}').is_file()
           for po in (ROOT / 'po').glob('*.po') for kind in ('mo', 'qm')):
    sys.exit('locale/ is missing: run python tools/compile_po.py first (the bundle would speak English only)')
if not (ROOT / 'build-aux' / 'windows' / 'meridiana.ico').is_file():
    sys.exit('build-aux/windows/meridiana.ico is missing: run python tools/make_ico.py first')
for language in ('', 'en'):
    if not (ROOT / 'docs' / 'manuale' / language / 'README.md').is_file():
        sys.exit('Both Italian and English manuals are required in docs/manuale and docs/manuale/en')

# Every module of the program goes in by name: the Quick finds its parts by name (parts.discover) and the workers start
# as `Meridiana.exe -m meridiana...`. collect_submodules imports the package in a child process that sees only this
# process's sys.path: build.ps1 sets PYTHONPATH, the release workflow does not, and the empty answer used to be taken
# without a word (the runner's bundle lost 115 modules, among them the voice's, and with it Qt's speech plugins).
sys.path.insert(0, str(SRC.parent))
PROGRAM_MODULES = collect_submodules('meridiana')
LOST = sorted({'.'.join(path.relative_to(SRC.parent).with_suffix('').parts).removesuffix('.__init__')
               for path in SRC.rglob('*.py')} - set(PROGRAM_MODULES))
if LOST:
    sys.exit(f'collect_submodules did not find {len(LOST)} modules of the program, for example {LOST[:3]}: '
             'is src/ the package root it imports from?')

import pvlib  # noqa: E402  (the venv's: its tables)

PVLIB_TABLES = Path(pvlib.__file__).parent / 'data'

datas = [
    (str(ROOT / 'LICENSE'), 'share'),
    (str(ROOT / 'ATTRIBUTIONS.md'), 'share'),
    (str(ROOT / 'data' / 'icons'), 'share/icons'),
    (str(ROOT / 'data' / 'fonts'), 'share/fonts'),
    (str(ROOT / 'data' / 'natural_earth'), 'share/natural_earth'),
    (str(ROOT / 'data' / 'istat'), 'share/istat'),
    (str(ROOT / 'docs' / 'manuale'), 'share/manuale'),          # recursive: Italian, en/ and both glossaries
    (str(ROOT / 'locale'), 'share/locale'),
    # r28: the Qt Quick window, the program's own since R542 (gui/application.py; parts.py, plan.py, tokens.py... load
    # them beside their modules): its QML modules with their scripts and shaders, and the two loose views
    (str(SRC / 'core' / 'rules' / 'country_shapes.json.gz'), 'meridiana/core/rules'),
    (str(SRC / 'gui' / 'qml'), 'meridiana/gui/qml'),
    (str(SRC / 'gui' / 'Plan.qml'), 'meridiana/gui'),
    (str(SRC / 'gui' / 'YearChart.qml'), 'meridiana/gui'),
    (str(SRC / 'gui' / 'paper' / 'ReportScene.qml'), 'meridiana/gui/paper'),   # the report's 3D pictures (report_3d.QML_FILE)
    (str(ROOT / 'data' / 'models'), 'share/models'),            # the 3D props and their previews (scene_assets.py)
    (str(ROOT / 'data' / 'meridio'), 'share/meridio'),          # Meridio's drawing (gui/application.py, mascotSource)
    (str(SRC / 'data' / 'catalog' / 'data'), 'meridiana/data/catalog/data'),  # catalog.DATA
    (str(SRC / 'app' / 'report' / 'template.typ'), 'meridiana/app/report'),   # the report's look (R314)
    # run as a file by LibreOffice's own Python to measure the editable copies (office.SCRIPT, R506): a module frozen in
    # the archive is not a file it can run
    (str(SRC / 'app' / 'report' / 'lo_measure.py'), 'meridiana/app/report'),
    (str(ROOT / 'data' / 'typst'), 'share/typst'),              # the mitex package of the formulas (R460)
    (str(SRC / 'app' / 'assistant' / 'kokoro_worker.py'), 'meridiana/app/assistant'),
    (str(SRC / 'app' / 'assistant' / 'reading_it.json'), 'meridiana/app/assistant'),       # how Meridio reads aloud (R493)
]
# pvlib's tables read at run time (the Linke turbidity of the Ineichen sky, the altitude of a place, the reference
# spectrum); not its copies of the CEC and Sandia libraries (Meridiana has its own catalogue) nor its sample years
datas += [(str(PVLIB_TABLES / name), 'pvlib/data') for name in ('LinkeTurbidities.h5', 'Altitude.h5', 'ASTMG173.csv')]
# IFC API utilities load schema/type maps and other resources beside their modules.
datas += collect_data_files('ifcopenshell')
# the report's editable copies (R460): python-docx's blank document and styles, latex2mathml's table of symbols
datas += collect_data_files('docx') + collect_data_files('latex2mathml')
# the plan as a DXF (R513): ezdxf reads its resources (fonts' measures, line types) beside its modules
datas += collect_data_files('ezdxf')
# EXPRESS checks for a physical parser file before importing it. Without it, the
# library invokes sys.executable as Python, recursively launching the frozen app.
datas += collect_data_files('ifcopenshell.express', include_py_files=True)
voice_binaries, voice_imports = [], []
for voice_package in ('kokoro_onnx', 'onnxruntime', 'phonemizer', 'espeakng_loader'):
    package_data, package_binaries, package_imports = collect_all(voice_package)
    datas += package_data
    voice_binaries += package_binaries
    voice_imports += package_imports

a = Analysis(
    [str(Path(SPECPATH) / 'meridiana_main.py')],
    pathex=[str(ROOT / 'src')],
    datas=datas,
    binaries=voice_binaries,
    # keyring finds its Windows backend by entry point (hook-keyring)
    # IfcOpenShell's api.run resolves these export operations by name at run time.
    # typst: the report's layout, a compiled module (typst._typst) imported only when a report is made
    # r28: every module of the program: the Quick finds its parts by name (parts.discover) and starts its workers as
    # `Meridiana.exe -m meridiana.gui.backend...` (meridiana_main.py), which no import of the window names
    hiddenimports=[*PROGRAM_MODULES, *voice_imports, 'keyring.backends.Windows', 'ifcopenshell.geom', 'typst', 'typst._typst',
                   *collect_submodules('ifcopenshell.express.rules'),
                   *['ifcopenshell.api.' + family for family in
                     ('project', 'root', 'unit', 'context', 'georeference', 'aggregate')]],
    hooksconfig={'matplotlib': {'backends': ['Agg']}},
    excludes=['tkinter', 'PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets', 'PySide6.QtWebEngineQuick',
              'PySide6.Qt3DCore', 'PySide6.QtCharts', 'PySide6.QtGraphs', 'PySide6.QtDataVisualization',
              'PySide6.QtLocation', 'PySide6.QtPositioning', 'PySide6.QtDesigner', 'PySide6.QtTest',
              'IPython', 'pytest', 'sphinx'],
)

# -- what the QML hook and the Qt hooks bring and Meridiana does not use ------------------------------------------
QML = 'PySide6/qml/'
QML_LEFT_OUT = ('Qt3D', 'Qt5Compat', 'QtCharts', 'QtDataVisualization', 'QtGraphs', 'QtLocation', 'QtMultimedia',
                'QtPositioning', 'QtRemoteObjects', 'QtScxml', 'QtSensors', 'QtTest', 'QtTextToSpeech', 'QtWebChannel',
                'QtWebEngine', 'QtWebSockets', 'QtWebView', 'QtQuick/VirtualKeyboard', 'QtQuick/Scene2D',
                'QtQuick/Scene3D', 'QtQuick/LocalStorage', 'QtQuick3D/Physics', 'QtQuick3D/Xr',
                'QtQuick3D/SpatialAudio', 'QtQuick3D/Particles3D', 'QtQuick3D/ParticleEffects',
                'QtQuick3D/MaterialEditor', 'QtQuick3D/lightmapviewer', 'QtQuick3D/AssetUtils', 'QtQuick/Pdf',
                'QtQml/StateMachine', 'QtQml/XmlListModel')
PLUGINS_LEFT_OUT = ('qmltooling', 'assetimporters', 'sceneparsers', 'geometryloaders', 'renderers', 'renderplugins',
                    'geoservices', 'position', 'sensors', 'canbus', 'sqldrivers', 'designer', 'webview',
                    'scxmldatamodel', 'texttospeech/qtexttospeech_mock', 'multimedia/ffmpegmediaplugin',
                    'platforminputcontexts/qtvirtualkeyboardplugin', 'platforms/qdirect2d', 'tls/qopensslbackend')
DLL_LEFT_OUT = re.compile(r'^(qt63d|qt6(charts|datavisualization|graphs|location|positioning|webengine|webchannel|'
                          r'websockets|webview|designer|sensors|scxml|statemachine|remoteobjects|virtualkeyboard|'
                          r'bluetooth|nfc|serialbus|serialport|httpserver|help|spatialaudio|quick3dphysics|quick3dxr|'
                          r'quick3dparticle|quick3dspatialaudio|quick3dassetimport|quick3dassetutils|pdfquick|qmlxmllistmodel)|'
                          r'(avcodec|avformat|avutil|swresample|swscale)-\d+\.dll$)', re.I)
TRANSLATION = re.compile(r'^PySide6/translations/.*\.qm$', re.I)


def left_out(dest: str) -> bool:
    d = dest.replace('\\', '/')
    name = d.rsplit('/', 1)[-1]
    if d.startswith(QML):
        return any(d[len(QML):] == m or d[len(QML):].startswith(m + '/') for m in QML_LEFT_OUT)
    if d.startswith('PySide6/plugins/'):
        rest = d[len('PySide6/plugins/'):]
        return any(rest == p or rest.startswith(p + '/') or rest.startswith(p + '.') for p in PLUGINS_LEFT_OUT)
    if TRANSLATION.match(d):
        return not re.search(r'_(it|en)\.qm$', name, re.I)
    if name.lower() in ('libssl-3-x64.dll', 'libcrypto-3-x64.dll'):     # Qt's OpenSSL: Qt uses Schannel here
        return True
    return d.startswith('PySide6/') and bool(DLL_LEFT_OUT.match(name))


def imports(path: str) -> set:
    """The DLLs a binary loads by its import tables (and the delayed ones), lower case."""
    try:
        pe = pefile.PE(path, fast_load=True)
    except (pefile.PEFormatError, OSError):
        return set()
    try:
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT'],
                                               pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT']])
        found = getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) + getattr(pe, 'DIRECTORY_ENTRY_DELAY_IMPORT', [])
        return {e.dll.decode('ascii', 'replace').lower() for e in found}
    finally:
        pe.close()


def prune(binaries, datas):
    """The entries left out, but for those a binary kept still imports (followed until nothing changes)."""
    out = [e for e in binaries if left_out(e[0])]
    kept = [e for e in binaries if not left_out(e[0])]
    needed = set()
    for e in kept:
        needed |= imports(e[1])
    while True:
        back = [e for e in out if Path(e[0]).name.lower() in needed]
        if not back:
            break
        for e in back:
            print(f'meridiana.spec: kept, a binary kept imports it: {e[0]}')
            out.remove(e)
            kept.append(e)
            needed |= imports(e[1])
    dropped = [e for e in datas if left_out(e[0])]
    print(f'meridiana.spec: left out {len(out)} binaries ({sum(Path(e[1]).stat().st_size for e in out) / 2**20:.1f} MB) '
          f'and {len(dropped)} data files')
    return kept, [e for e in datas if not left_out(e[0])]


a.binaries, a.datas = prune(a.binaries, a.datas)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name='Meridiana',
    console=False,
    icon=str(ROOT / 'build-aux' / 'windows' / 'meridiana.ico'),
    manifest=str(Path(SPECPATH) / 'meridiana.manifest'),
    version=None,
)

coll = COLLECT(exe, a.binaries, a.datas, name='Meridiana')

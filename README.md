<h1 align="center">
  <img src="data/icons/hicolor/scalable/apps/io.github.daniel_g_carrasco.meridiana.svg" alt="" width="64" align="absmiddle">
  Meridiana
</h1>

<p align="center">
  Photovoltaic design on the desktop: draw the site, connect the modules, calculate the year and explain the results.
</p>

<p align="center">
  <a href="https://github.com/daniel-g-carrasco/meridiana/releases/latest">Download</a> ·
  <a href="docs/manuale/en/README.md">Manual (English)</a> ·
  <a href="docs/manuale/README.md">Manual (Italian)</a> ·
  <a href="docs/funzionalita.md">Functions and their state (Italian)</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

Meridiana is a desktop program for designing photovoltaic plants, for Windows and Linux. It is written in Python with
Qt 6.12 (PySide6, Qt Quick and Qt Quick 3D) and pvlib, and it is free software under the GPL-3.0-or-later.

It is made for designers working with Italian connection, electrical and fire prevention rules, across the whole
country. A project's regulatory profile records its scope and timezone; the generic IEC scope supports declared
equipment and manual strings, without assessing local obligations or conformity. Additional profiles for Austria, Belgium, France,
Germany, the Netherlands, Poland, Portugal, Spain, Switzerland and the UK offer selected checks on declared
data and documentary guidance. Building rules can be regional. Check the scope in site properties.
The built-in manual follows the interface language.

> [!WARNING]
> Meridiana is in **alpha** (version 0.2). Every result carries its pedigree (the formula, the values, their source),
> but check the numbers before using them in a real project, and expect rough edges on large models. Checks help
> review a design; they do not certify compliance. The calculation's assumptions and limits remain explicit.

> [!NOTE]
> This page and its screenshots show the version in development. The latest release (0.2.1) is older: part of what
> is described here, among them the window shown below, arrives with the next release.

![Modelling: a purpose-built demonstration site, with the plan and 3D view side by side](docs/images/modelling.png)

<details>
<summary>More screenshots</summary>

![The Plant phase: sub-fields, inverters and strings on the plan, with the defaults for the panels](docs/images/plant.png)

![Production: the calculated year, monthly energy and losses](docs/images/production.png)

![The Balance and economics phase: self-consumption, savings, NPV, IRR, payback and the monthly balance](docs/images/economics.png)

![Report: the technical report preview and its chapter outline](docs/images/report.png)

![Meridio: an offline answer in the real assistant panel](docs/images/meridio.png)

![The same demonstration site in the dark theme](docs/images/modelling-dark.png)

</details>

These are captures of the running application in English, on Linux, using a fictional demonstration project drawn
over the national orthophoto and recorded test weather. Meridio's example uses a built-in offline command, without a
language model.

## What it does

The work follows six phases, shown as tabs at the top of the window. Each phase has its tools and its page of
results. Modelling and Plant keep the plan and 3D view together; the remaining phases show charts and documents.

1. **Modelling.** The site from an address or coordinates, on the national orthophoto, OpenStreetMap or other public
   map sources. Buildings traced with CAD-like aids (guides, typed lengths and angles, rectangles, squaring,
   snapping), flat and pitched roofs, canopies for car parks, exclusions, 3D objects for the shadows (trees, vehicles,
   chimneys, tanks), and buildings imported from an architect's IFC model.
2. **Plant.** Panels first: sub-fields with their own mounting, tilt, orientation and margins, laid automatically or
   row by row by hand, keeping the margins, the fire brigade distances and the row pitch the sun asks for. Then the
   inverter (from the catalogue or sized by the program), the storage (AC or DC battery) and the strings: proposed,
   completed or drawn by hand, checked against CEI 64-8/7 and the inverter's limits, with optimizers where used.
3. **Production.** Hourly production from a PVGIS typical meteorological year, with a chain of modelled losses (pvlib):
   horizon, shading between rows and from obstacles and the IFC context, soiling, mismatch, cables, inverter
   efficiency and clipping. Only modules connected to an existing inverter input produce energy. PVGIS's own
   estimate is available beside it, as a second opinion. Variants let you compare layouts. Recorded weather can
   travel with a saved project for offline calculations.
4. **Consumption.** The loads of the supply point: standard profiles, bills, measured curves, ARERA time bands.
5. **Balance and economics.** Self-consumption with or without a battery, savings, dedicated withdrawal, renewable
   energy communities, NPV, IRR, payback, LCOE.
6. **Report.** A technical report in PDF, ODT or DOCX, in the program's language, where every calculation shows its
   formula, its values and their origin. The preview has a chapter outline; report templates, signature profiles
   and datasheet attachments let you prepare the deliverable.

Across the phases:

- a **Checks** panel that lists what is not yet right against the standards and the plant's own limits;
- a **product catalogue** of modules, inverters, microinverters, optimizers and batteries: the NREL CEC lists, a
  curated set read from the manufacturers' datasheets, and a personal catalogue;
- **exchange with other tools**: IFC import (IFC2X3 and IFC4, the model as context and shadow), IFC4 export of the
  plant (also appended to the architect's file), DXF export of the plan, CSV of the hourly values, and the import of
  **PVsyst** projects and variants (read only);
- **Meridio**, an assistant that answers questions about the open project with a language model running on the
  computer by default. You can also configure a cloud provider and consent to sending context. Meridio keeps
  questions about reserved projects local. External MCP clients have separate permissions. See the
  [assistant guide](docs/manuale/en/README.md#meridio-lassistente) before connecting one.
- a **manual** inside the program (F1 for contextual help), also readable in
  [English](docs/manuale/en/README.md) and [Italian](docs/manuale/README.md), with automatic translations in
  [German](docs/manuale/de/README.md), [French](docs/manuale/fr/README.md), [Spanish](docs/manuale/es/README.md),
  [Portuguese](docs/manuale/pt/README.md), [Dutch](docs/manuale/nl/README.md) and [Polish](docs/manuale/pl/README.md)
- **background work with progress and cancellation** for lengthy calculations, IFC imports and report generation.
  Heavy jobs use separate processes so you can keep working in the window.

## Install

### Windows

Windows 10 or 11, 64 bit. Download `meridiana-setup-vX.Y.Z-windows-x64.exe` from the
[latest release](https://github.com/daniel-g-carrasco/meridiana/releases/latest) and run it.

- It installs for your user only, without administrator rights, and opens the `.mer` project files.
- Once a day the program asks GitHub whether a newer version is out (Settings > Privacy turns it off; Help > Check
  for updates asks at once). A new version is downloaded, checked against its SHA-256 and the project's signature,
  and installed only when both match.

> [!NOTE]
> The installer is not signed with an Authenticode certificate yet, so the first time Windows SmartScreen shows
> "Windows protected your PC": choose **More info**, then **Run anyway**. Each file of a release has a
> [minisign](https://jedisct1.github.io/minisign/) signature (`.minisig`): the key and the command that checks a
> download are in [CODE_SIGNING.md](docs/CODE_SIGNING.md).

Settings stay in `%APPDATA%\Meridiana`, caches and recovery copies in `%LOCALAPPDATA%\Meridiana`; uninstalling
leaves them.

### Linux (Flatpak)

The Flatpak is not published in a repository yet. It is built from
[`build-aux/flatpak`](build-aux/flatpak/io.github.daniel_g_carrasco.meridiana.yaml) on the KDE runtime
6.11, with Qt 6.12 supplied by the PySide6 wheels inside the package:

```bash
flatpak install --user flathub org.kde.Platform//6.11 org.kde.Sdk//6.11 org.flatpak.Builder
flatpak run org.flatpak.Builder --user --install --force-clean build-dir \
    build-aux/flatpak/io.github.daniel_g_carrasco.meridiana.yaml
flatpak run io.github.daniel_g_carrasco.meridiana
```

In the Flatpak, Meridio speaks with the system's voice (the Kokoro voice is not packaged).

### From the sources

Python 3.12 or newer. Qt comes as three wheels (Essentials, Addons, Pdf), so the download stays small.

```bash
git clone https://github.com/daniel-g-carrasco/meridiana.git
cd meridiana
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt     # on Windows: .venv\Scripts\pip ...
.venv/bin/python tools/compile_po.py          # the Italian catalogue (without it the window is in English)
.venv/bin/python bin/meridiana [PROJECT]
```

Optional parts, imported only when used: `ifcopenshell` for the IFC import and export, `anthropic` and `keyring` for
Meridio with Claude, `kokoro-onnx` for Meridio's natural voice (its model is downloaded separately).
For a wheel installation, the `meridio` extra adds the Claude provider and system key storage.

`python -m meridiana.gui.package_check PROJECT OUT [--language en]` checks the window from end to end without a
screen and without touching your settings: it opens the project with a profile of its own, computes the year, shows
every phase, writes the report and says in `OUT/check.json` what it saw. The installed program runs the same check as
`Meridiana.exe -m meridiana.gui.package_check ...`.

## What leaves the computer

Review network preferences, project permissions and assistant settings before using online services.
A reserved project can have separate permissions for maps and weather. Granting access to an MCP client
can also disclose project information to a provider chosen by that client.

| Service | What it receives | What for |
|---|---|---|
| Nominatim (OpenStreetMap) | the address you type | finding the site |
| PVGIS (European Commission, JRC) | the site's coordinates | weather year, horizon, reference estimate |
| Map tile servers | the area in view | the background map or orthophoto |
| GitHub (Windows program only) | a version request | checking for updates |
| OneBuilding (optional fallback) | requests for station data and the selected archive | EPW weather data |
| Meridio cloud provider, if enabled | questions, authorised context and any attachments you agree to send | answers about a project |
| External MCP client, if authorised | permitted project data, which can include names and location | reading and assisted changes in an open window |

## Development

```bash
python -m ruff check --select F,E9,B .                   # lint, the whole repository (rules in pyproject.toml)
python tools/compile_po.py                               # the catalogues the tests load
python tools/compile_po.py --check                       # every string of the window has its translation
QT_QPA_PLATFORM=offscreen python tools/run_tests.py tests/nucleo     # one group of tests, offscreen
```

Run the groups one at a time: the window's groups open many windows, and two of them in parallel slow each other
down. The tests are grouped in packages under `tests/`:

| Group | What it covers |
|---|---|
| `nucleo/` | the core without Qt: geometry, sun, roofs, layout, rules, checks, IFC reading, project file |
| `calcoli/` | the energy pipeline against recorded PVGIS answers (`calcoli/riferimenti/`) |
| `formati/` | project and settings files of every format version, frozen (a new format adds a file, never rewrites one) |
| `quick/` | the Qt Quick window, offscreen: controls, plan, 3D view, pages, shell, Meridio, system rules |
| `esterni/` | what needs real PVsyst files or an idle machine; run only on request |

The CI ([`.github/workflows/test.yml`](.github/workflows/test.yml)) runs the lint and the suite on Linux offscreen on
every push; [`.github/workflows/release.yml`](.github/workflows/release.yml) builds and checks the Windows package on a
`v*` tag or by hand, and publishes the signed release. The Windows installer is built by [`build-aux/windows/build.ps1`](build-aux/windows/build.ps1)
(PyInstaller and Inno Setup); how versions are raised and releases are made is in
[`docs/progetto.md`](docs/progetto.md), section 4 (in Italian).

### Repository layout

```
bin/                    the launcher
src/meridiana/core/     the computations, plain Python without Qt: geometry, model, layout, rules, energy
src/meridiana/data/     the formats and stores: project file, registry, cached years, the catalogue and its data
src/meridiana/app/      what joins them, without Qt: the session, the jobs, paths and settings, IFC, DXF and
                        PVsyst, the report, Meridio, the updates
src/meridiana/gui/      the Qt Quick window: the QML in qml/, the bridges to the layers below in backend/
                        (the rules of the layers: tests/nucleo/test_strati.py, docs/progetto.md section 2)
tests/                  the suite, by group
po/, locale/            translations (gettext)
data/                   fonts, icons, 3D models, ISTAT municipalities, Natural Earth outlines, Meridio's drawings
build-aux/              Windows (PyInstaller, Inno Setup) and Flatpak packaging
docs/                   the manual, the function list, the window's rules, design studies (mostly in Italian)
tools/                  helper scripts: catalogues, translations, icons, map coverage, PVsyst comparison, tests
```

## Data, services and credits

Meridiana stands on the work of others. The libraries (Qt for Python, pvlib, shapely, numpy, scipy, pandas,
matplotlib, Typst, IfcOpenShell, ezdxf), the fonts, the Phosphor icons, the 3D models, the NREL CEC module
and inverter lists, the ISTAT municipalities, the Natural Earth outlines and every map source with its attribution
are listed with their licences in [ATTRIBUTIONS.md](ATTRIBUTIONS.md). The squaring of a traced outline is ported from
the OpenStreetMap editor iD. PVGIS, OpenStreetMap, OpenTopoMap and the national and regional orthophoto services are
used under their own terms: check them before a commercial use.

The references for the functions are PVsyst (what a PV design program computes), Aurora (the modelling and the use)
and PVGIS (the weather data). Comparisons with PVGIS and PVsyst are in
[`docs/validazione-pvgis.md`](docs/validazione-pvgis.md) and [`docs/validazione-pvsyst.md`](docs/validazione-pvsyst.md).

Meridiana is licensed under the GPL-3.0-or-later ([LICENSE](LICENSE)). Qt Quick 3D, which draws the 3D view, is
available under the GPL v3 or a commercial licence: the program as a whole is GPL v3.

To refresh the screenshots after a UI change, run `python tools/readme_screenshots.py` from the checkout with the
development dependencies installed. The [capture script](tools/readme_screenshots.py) builds its own demonstration
project, computes recorded test weather offline and captures the real window offscreen at 1600 × 1000 pixels.
It uses a temporary profile and replaces only the seven README PNGs in `docs/images/`. With `--live` it captures
the window full screen on the real desktop instead, with the map tiles from the network (the images above).

# Attributions

Meridiana is free software under the GNU General Public License, version 3 or later (`LICENSE`). It stands
on the work of others: the libraries it runs on, the fonts, icons and product data it carries, and the
services it asks for maps and weather. This file lists each with its licence, as read in the package
metadata or in the licence file kept beside the data. Local paths below refer to the source tree. The original
library list records `requirements.txt` and the development environment on 23/10/2026.

Help, About Meridiana shows a short version of this list; the full one is this file, which has to travel with
every distribution (source, wheel, Windows installer and Flatpak).
`LICENSE` and `ATTRIBUTIONS.md` are at the source root, in `.dist-info/licenses/` inside the wheel,
in `_internal/share/` in the Windows installer and portable distribution, and in `/app/share/meridiana/`
inside the Flatpak.

## Libraries the program runs on

| Component | Version | Licence |
|---|---|---|
| Qt for Python: PySide6, shiboken6, PySide6_Essentials, PySide6_Addons, PySide6_Pdf | 6.12.0 | LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only |
| Qt Quick 3D (inside PySide6_Addons) | 6.12 | GPL-3.0 or commercial: the program uses it under the GPL-3.0 |
| pvlib python | 0.16.1 | BSD-3-Clause |
| shapely | 2.2.0 | BSD-3-Clause |
| numpy | 2.5.4 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| scipy | 1.18.1 | BSD |
| matplotlib | 3.11.2 | the matplotlib licence (PSF-style, BSD-compatible) |
| pypdf (the report's attachments, merged into its PDF) | 6.21.2 | BSD-3-Clause |
| typst, the Python binding of the Typst compiler (the report's layout, R314) | 0.15.0 | Apache-2.0 |
| mitex, the Typst package that composes the TeX of the report's formulas (carried in `data/typst/mitex`, R460) | 0.2.7 | Apache-2.0 (`data/typst/mitex/LICENSE`) |
| odfpy, the report as an editable ODT (R460) | 1.4.1 | Apache-2.0, or GPL-2.0-or-later, or LGPL-2.1-or-later |
| defusedxml, brought by odfpy | 0.7.1 | PSF-2.0 |
| python-docx, the report as an editable DOCX (R460) | 1.2.0 | MIT |
| lxml, brought by python-docx (and the report's OMML formulas) | 6.1.3 | BSD-3-Clause |
| latex2mathml, the TeX of the formulas into MathML for the ODT and the DOCX (R460) | 3.81.1 | MIT |
| pandas | 3.0.6 | BSD-3-Clause |
| requests | 2.34.2 | Apache-2.0 |
| urllib3 (weather transport) | 2.8.0 | MIT |
| anthropic (Claude's SDK, for Meridio in the cloud: optional, imported only when used) | 2.3.0 | Apache-2.0 |
| keyring (the cloud key in the system's keyring: optional, imported only when used) | 25.7.0 | MIT |
| kokoro-onnx (Meridio's natural voice, in a process of its own: optional) | 0.6.1 | MIT |
| onnxruntime (runs the voice's model) | 1.31.0 | MIT |
| phonemizer, espeakng-loader (the voice's phonemes, with espeak-ng) | 3.4.0, 0.2.4 | GPL-3.0, GPL-3.0 (espeak-ng) |
| IfcOpenShell (the IFC models, export and import: optional, imported only when used; the reading runs in a process of its own) | 0.9.0.post1 | LGPL-3.0-or-later |
| lark, isodate (brought by IfcOpenShell) | 1.3.1, 0.7.2 | MIT, BSD |
| ezdxf (the plan as a DXF, R513: imported only when a plan is exported) | 1.4.5 | MIT |

What these bring along (h5py, contourpy, cycler, fonttools, kiwisolver, pillow, pyparsing, python-dateutil,
pytz, tzdata, idna, charset-normalizer, certifi, colorama; for anthropic and keyring: httpx2, httpcore2,
anyio, h11, sniffio, pydantic, pydantic-core, jiter, docstring-parser, truststore, opentelemetry-api, the jaraco
packages, more-itertools) is under BSD, MIT, MIT-CMU, Apache-2.0 or, for certifi, MPL-2.0 licences; each package carries its own licence file in the installed environment.
PyInstaller (GPL-2.0-or-later with the bootloader exception) and Inno
Setup are build tools and are not distributed.

## Optional MCP host

The server runs in a separate Python environment with the extra declared in `pyproject.toml`.
The Windows installer and the Flatpak do not bundle this SDK. The Flatpak carries the local
window bridge's JSON validator independently of the host.

| Component | Version checked on 26/11/2026 | Licence and notice |
|---|---|---|
| `mcp` and `mcp-types` | 2.3.0 | MIT, each with its own `License-File: LICENSE` in the wheel metadata |
| `pywin32` (Windows host only) | 312 | PSF in the wheel metadata. The component notices listed by the wheel include `win32/License.txt` |
| `jsonschema` (SDK dependency and Flatpak window bridge) | 4.26.0 | MIT, `License-File: COPYING`. Flatpak dependencies are pinned in `build-aux/flatpak/python3-jsonschema.json` |

## Code adapted from other projects

| Component | Licence | Where |
|---|---|---|
| The squaring of a traced outline (`Q` on the plan), ported from the OpenStreetMap editor iD: `modules/actions/orthogonalize.ts` and `modules/geo/ortho.ts`, copyright (c) iD Contributors | ISC | `src/meridiana/core/geometry/squaring.py` (the notice is at the top of the file) |

## Fonts, icons and data carried in the program

| Component | Licence | Where |
|---|---|---|
| IBM Plex Sans (Light, Light Italic, Regular, Italic, Medium, SemiBold, Bold), IBM Plex Sans Condensed (Light, Regular, Medium, SemiBold, Bold), IBM Plex Mono (Regular), IBM Plex Math (Regular), by IBM Corp. (Reserved Font Name «Plex», unchanged): a font of the window to choose, and the report's fonts since 06/11/2026 (R460), embedded in its ODT and DOCX | SIL Open Font License 1.1 | `data/fonts/ibm-plex/OFL.txt`, `data/fonts/ibm-plex-report/OFL.txt` |
| Inter (Regular, SemiBold, Bold), by Rasmus Andersson and the Inter Project Authors: the text's font since 25/10/2026 | SIL Open Font License 1.1 | `data/fonts/inter/OFL.txt` |
| Titillium Web (Regular, SemiBold, Bold), by the Accademia di Belle Arti di Urbino: the text's font until 25/10/2026, kept for a return | SIL Open Font License 1.1 | `data/fonts/titillium-web/OFL.txt` |
| Phosphor Icons, `@phosphor-icons/core` 2.1.1, Duotone and Light weights (only the drawings the window uses, unchanged, in `data/icons/phosphor`), Copyright (c) 2023 Phosphor Icons | MIT | `data/icons/phosphor/LICENSE` |
| Meridiana's photovoltaic signs (`data/icons/fv`: pitch, ridge, canopy, sub-field, row, east-west layout, inverter, MPPT input, string, optimizer, load curve, the export sheets, Meridio's sign), drawn for the program on Phosphor's grid | GPL-3.0-or-later, as the program | `data/icons/fv/` |
| The CEC lists of PV modules and inverters, as NREL publishes them with the System Advisor Model (SAM), copyright (c) Alliance for Energy Innovation, LLC (modules: list 2026.7.3 of 23 June 2026, rebuilt with `tools/update_cec.py` from `CEC Modules.csv`) | BSD-3-Clause: the notice must go with every distribution | `src/meridiana/data/catalog/data/LICENSE-NREL-SAM.txt`, `src/meridiana/data/catalog/data/modules_cec.json.gz`, `src/meridiana/data/catalog/data/inverters_cec.json.gz` |
| The curated catalogue (modules, inverters, microinverters, optimizers, batteries) | Technical data read from the manufacturers' datasheets, each record with the datasheet's address and the date it was read; the manufacturers' names and models are theirs | `src/meridiana/data/catalog/data/*_curated.json` |
| The application icon, adopted on 16/11/2026 (R93) | GPL-3.0-or-later, as the program | `data/icons/hicolor/`, drawing in `docs/design/meridiana-icona.svg` |
| The outlines of the areas the map sources cover (countries, Italian provinces, Belgian provinces, German Länder, minor islands), simplified by `tools/map_coverage.py` | Natural Earth 1:10m, public domain (https://www.naturalearthdata.com/about/terms-of-use/) | `src/meridiana/data/tables/mapcoverage.py` |
| The offline world map, Natural Earth 1:110m admin 0 countries (source and terms checked on 26/10/2026) | Public domain | `data/natural_earth/LICENSE.txt`, `data/natural_earth/ne_110m_admin_0_countries.geojson.gz` |
| ISTAT municipalities, current names and codes at 21/02/2026 and representative points computed from the administrative boundaries at 01/01/2026 | CC BY 4.0, attribution and modifications in the notice | `data/istat/LICENSE.txt` |
| Meridio, the assistant's character. The R34 reference SVGs are the smooth drawing on a grid of 24 and the pixel one on a grid of 17. The live figure is drawn from `src/meridiana/app/assistant/figure.py` by `src/meridiana/gui/backend/assistant.py` | GPL-3.0-or-later, as the program | `data/meridio/` |
| Static 3D context meshes, including baked poses and staged alternatives. The catalogue records each model's author, source, licence evidence and SHA-256 of the delivered mesh | CC0-1.0 per recorded source | `data/models/catalog.json`, `data/models/sources.json`, `data/models/licenses/`, `data/models/CC0-1.0.txt` |

The voice's model, Kokoro 1.0 (hexgrad, Apache-2.0, the files of kokoro-onnx: `kokoro-v1.0.onnx`,
`voices-v1.0.bin`), is not carried by the program: the designer puts it on the PC (`src/meridiana/app/assistant/speech.py`).

The tests read two of buildingSMART's IFC4 samples, «Simple-Scene» `Building-Architecture.ifc` and
`Building-Hvac.ifc`, copyright (C) buildingSMART International Ltd., under the Creative Commons Attribution 4.0
International License, unchanged (`tests/data/ifc/README.md`); they are not part of the program.

## Services the program asks (nothing of them is in the project file)

These are requested while the program runs, kept in the cache folder of the user's disk, and never saved in
a project. Their own terms apply: check them before a commercial use.

| Service | What for | Terms |
|---|---|---|
| PVGIS, European Commission, Joint Research Centre | typical meteorological year, horizon and the production estimate shown beside Meridiana's | the JRC's terms for PVGIS |
| OpenStreetMap tile servers | background map, with the attribution "© OpenStreetMap contributors" on screen | data under the ODbL, and the tile usage policy |
| OpenTopoMap | topographic background, with the attribution "© OpenStreetMap contributors, SRTM, © OpenTopoMap (CC-BY-SA)" on screen | CC-BY-SA 3.0 |
| Geoportale Nazionale, Ministero dell'Ambiente e della Sicurezza Energetica (MASE), national orthophoto 2012 (PCN, AGEA) | background orthophoto | declared without access constraints or fees |
| The other map sources of `src/meridiana/app/maps/tiles.py` (R36): the orthophotos of South Tyrol, Trentino, Tuscany, Friuli Venezia Giulia, France (IGN), Spain (PNOA), Portugal (DGT), the Netherlands (PDOK), Flanders, Wallonia, Brussels (UrbIS), Luxembourg, Switzerland (swisstopo), Austria (basemap.at), Czechia (ČÚZK), Poland (GUGiK), Slovenia (GURS), thirteen German Länder, the United States (USGS), EOX's Sentinel-2 cloudless 2016, basemap.de | background orthophotos and maps, each with its attribution on the plan | the licence of each source, with the address where it was read on 25/10/2026: in the source itself and in `docs/fonti-mappe.md` (CC BY 4.0, CC0, dl-de/zero-2-0, dl-de/by-2-0, Licence Ouverte 2.0, IODL 2.0, CC BY 2.5 IT, public domain, viewing services) |
| Nominatim, OpenStreetMap | search of an address | the ODbL and the Nominatim usage policy |

## How to keep this file true

Record new dependencies in the applicable dependency list and here with their licence. Record a new font,
icon or data family here with its notice. Write checkout paths in code spans so
`tests/nucleo/test_attributions.py` can verify that they resolve.

The offline regulatory country outlines (Italy and Poland, including islands and interior rings) are a subset of [Natural Earth 1:10m Admin 0 Countries v5.1.2](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_10m_admin_0_countries.geojson), [public domain](https://www.naturalearthdata.com/about/terms-of-use/). Coordinates near a border or coastline are cartographic approximations.

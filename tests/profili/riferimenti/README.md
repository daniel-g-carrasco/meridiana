# Italian parity references, study 44

Acquired from `236dcc12101869a291653423cf1e8187cffc47eb` before changing any production source.
The environment and acquisition command are recorded in `it/metadata.json`.

Each bank runs in a fresh process with its language set **before** importing the producers.
This matters: some legacy descriptions are translated at import time and Meridio caches its passages.
The preliminary acquisition in one process did not repeat reliably and was archived outside these references,
before freezing this baseline. No production code was changed to make the snapshots repeatable.

The full local group is `python tools/run_tests.py tests/profili`. The portable contracts run with
`python tools/run_tests.py --names profili.contracts` on Linux CI and Windows release. Windows CI runs all exact
banks with `python tools/run_tests.py --names profili.test_it_parity` and requires 22 completed cases with zero skips.
For the child processes, put the absolute `src` and `tests` paths on `PYTHONPATH` and compile the current translations
with `python tools/compile_po.py`. Run offscreen with `QT_QPA_PLATFORM=offscreen` and `QT_QUICK_BACKEND=software`.
Acquisition was a separate, explicit command: `python -m profili.snapshot --capture`.
It refuses to overwrite a reference. Tests never call acquisition or update a reference.

## Banks

- `rules`: all 26 existing rules, ordered paragraphs, sources, Item fields, report filters, notes and actions;
  powers just below, at and above every threshold, AC/DC ordering, design and renewable obligation cases,
  installations, storage, activities and connection combinations. The baseline has no N17: none is invented.
- `layouts`: four shared fixture projects, automatic and deterministic manual rows, complete projects,
  effective parameters, ordered placed modules with keys and corners, exclusions, guides, bands and checks.
- `electrical`: temperature known/missing, missing module coefficients and limits, MPPT/current/series/fuse
  cases, suggestions and manufacturer/market advice. Full plans and provenance records are frozen.
- `optimizers`: four inverter models crossed with four optimizer models, one/two modules per optimizer,
  one/two/three strings, short/valid/long strings, market restrictions and complete checks/provenance.
- `calendar`: every hourly timestamp in UTC and local time, band masks, leap-year and normal-year holidays,
  every synthetic consumption profile, annual/monthly/band/measured curves and their figures;
  ordinary/community economics in all three zones, with/without storage, grant, TRASE, deduction,
  complete hourly/monthly/yearly flows, KPIs and size/storage sensitivities.
- `pipeline`: synthetic cached weather, with/without a chimney and with/without a catalogue inverter.
  The two connected cases must produce positive energy. Complete pipeline output and composed reports.
- `reports_geometry`: complete and compact report documents for each geometry fixture, including manual rows.
- `pdf`: extracted text, page by page, of the actual complete and compact PDFs at a fixed date.
  An unavailable renderer is reported as a skipped test, never as a verified PDF.
- `interface`: property schemas, tool specifications and responses, every individual rule, activity catalogue,
  assistant persona, passages and help. No model or network request.
- `charts`: consumption modes and economic schemas, with/without community membership.
- `persistence`: every historical project file, migrated, serialized and reopened; malformed/future files
  retain their exact exception type/message. `historical-sha256.json` also guards all format fixtures, ignoring
  Git's normal LF/CRLF checkout conversion for text; archive bytes are hashed without normalization.

Every bank was acquired in both Italian and English. The frozen JSON/NPZ outputs were converted without
calling any producer on 12/11/2026. Each `it/<bank>-<language>.json.gz` contains canonical UTF-8 JSON
(sorted keys, fixed `(',', ':')` separators, no NaN), compressed with gzip level 9, `mtime=0`,
no embedded filename and a fixed OS header byte of 255.
The complete canonical JSON has a SHA-256 fingerprint. No tolerance is used.

## Lightweight storage and diagnostics

- `rules`, `layouts`, `electrical`, `optimizers`, `interface`, `persistence`, `charts`, `reports_geometry`,
  `pdf`: complete JSON values remain in gzip, including every text and list in its original order.
- `calendar`, `pipeline`: lists longer than 64 elements are replaced with the SHA-256 of their complete
  canonical form, their length and their first/last two elements. All other JSON remains readable in gzip.
  The digest checks every middle element too, including hourly ISO timestamps and object arrays.
- All numeric arrays from `calendar`, `pipeline` and `layouts`: each original array name retains its dtype,
  shape, SHA-256 of the complete C-order bytes and first/last two values. Both languages are still checked
  independently, including every array. No numerical output is omitted or inferred from the other language.
  Byte fingerprints also detect signed-zero and NaN-bit changes, which are stricter than array equality.
- `metadata.json`, debt lists, historical fixture fingerprints and `generic/declared.json`: unchanged in
  plain text. The generic bank is already only 385 bytes and contains no hourly arrays.

All `source`/`reference` string values are also retained in a separate inventory, including those in the
middle of hashed lists. The source-inventory test visits all 22 compressed references and cannot pass on
an empty file glob.

On failure, the parity test prints a sample of differences from the later decisions and the frozen reference.
It saves all differing JSON pointers with complete values or fingerprints in `differences.txt`, alongside
the complete current JSON and NPZ, inside a new directory whose absolute path is printed. The directory is under
`MERIDIANA_PROFILE_EVIDENCE` when set by the caller, or under the system temporary directory by default.
The Windows CI artifact includes the summary and the complete difference lists. For a hashed list/vector,
its pointer identifies the changed section;
the old middle values are intentionally represented only by their digest and cannot be reconstructed.
The original frozen capture remains available in the local branch history, never reacquired from new code.

To regenerate the complete current output independently, create a new empty temporary directory and run
`python -m profili.worker <bank> <it|en> <new-folder>` with `PYTHONPATH=tests;src` and the assignment environment.
This is also the exact worker run by the parity tests. It refuses to overwrite existing output files.
To inspect a stored reference: `python -m gzip -d <file.json.gz>` on a **temporary copy** of the file.
Acquisition refuses to overwrite either the original JSON or its compressed replacement. Tests never update
references. Original-to-lightweight conversion was checked for all 22 JSON outputs and 2,276 named arrays;
all original files were copied to ignored local scratch before replacement.

Text, list order, counts, timestamps, masks, floats, array dtype and shape are all still checked.
Only generated project identities, project creation/modification dates and the report's date are fixed,
with explicit keys in the metadata. No numeric fields, sources, paragraphs or list ordering are discarded.
Physical geometry and computation algorithms have not been changed.
The version the report prints under its title is fixed too, to the 0.2.1 of the day the references were
recorded (`fixtures.fixed_report`, with the date): the program's own version goes on with every release.

### Later decisions on the calculation record

`calcoli-successivi.json` records the individual fields approved after the original capture:

- `9b169375` (R661) supplies the worked economic equations. The calendar and pipeline banks
  were run on that commit in each language. The complete report repeats the record's equations.
- `e4cd4a37` localizes the decimal separator in the Italian consumption estimate. The expected
  sentences come from changing the separator of the displayed kWp in the historical sentences.
- `b24671d2` (R740) adds the simulation diagnostic. All four completed synthetic pipeline cases
  have the empty diagnostic. The frozen pipeline reference includes the earlier vector change at `93e815e8`.

- The Italian unit terminology in 67b804b5 uses DC, AC and DC/AC. Exact wording is checked in the
  electrical, interface and pipeline banks, including repeats inside the complete report body.

Each path must first equal its exact later value. The parity test then substitutes its historical
value (or removes a key introduced later) in memory and checks the entire original document and
every vector. A missing path or a regression to the old output fails. The compressed references
remain the original input to the comparison.

On 04/12/2026 the two `pipeline` references were written again from the parity worker's output, with the
functions the test compares with, as at `93e815e8`: the energy model had changed on purpose. `0ab5acf0` casts the
shadows of modules and obstacles on the finite modules, in one way for the irradiance and for the electrical
production (the step of the rows' mutual shading goes, with its pvlib references and the note on the statistical
overlap of rows and obstacles); `c97cdff2` adds one diffuse reflection from the visible surfaces; `648f598c` keeps
a module's curve apart when its diffuse sky or its reflected light differ. The connected case without the chimney
goes from 23,922.25 to 23,877.13 kWh in the year (-59.84, +26.27 and -11.56 kWh at those three commits, each one
measured; no other commit between `9192c830` and `6c70ba84` moves it), the one with the chimney from 23,920.69 to
23,875.41 kWh, and every number that follows the energy moves with it. Each language now has 1,788 vectors
instead of 640. The worked equations of R661 in `calcoli-successivi.json` carry the new numbers in the same text.
The references before this are in the history (`93e815e8`).

On 12/12/2026 four references were written again in the same way (the parity worker's output, then the functions the
test compares with), each for a change made on purpose; a second run gave the same bytes:
- `interface-it` and `interface-en`: R785 named «Posa predefinita» (Default layout) what was «Predefinite per i prossimi
  sottocampi» (Defaults for the next sub-fields): the title of the sub-field's section `defaults_own`, in the frozen
  reference, and the title of the help `plant.defaults`, in `interfaccia-successiva.json`. Nothing else of the bank
  moves.
- `pdf-it` and `pdf-en`: R790 turned the hyphenation off in the report's tables and keeps every column as wide as its
  longest word: «Inclinazio-ne», «GAU-DÌ» and «Tilted rows, an-chored» are whole words, and in English the hyphens of
  the standards' codes (CEI 64-8/7, 0-21:2026-07) are read as hyphens, no longer as soft ones. The frozen pages are the
  worker's, less R588's heading and warning that `report_reference.py` still adds, and less the regulatory profile's
  line that the test takes off the worker's pages.
The references before this are in the history (`40377b6e`).

`interfaccia-successiva.json` describes the UI changes since the interface bank was frozen.
The two additional Meridio tools come from `68118de0` and `4ceed551`. The local persona follows
`c0c9a472` and `96b35294`, the Plant vocabulary `7a0327ff`, and the Fill and Empty commands
`c0bc1e77` and `ae8495f1`. Those values were read from the base `955c7e9f`. The help and
product fields were read separately from the R629 parent `597b8f06` (feature `80f61f11`).
The reserved-project field uses the label and empty tooltip from `cbfddac4` and its Italian catalogue.
The comparison applies these decisions to a copy of the historical UI in memory. Every other
field, the order of tools and controls, the technical rules and their passages remain subject
to the full comparison in each language.

For `reports_geometry` and `pdf`, `report_reference.py` adds the R588 heading and missing-map warning to a copy of
the frozen complete report. The wording and chapter placement come from `a16ec8cd` and its Italian catalogue.
The PDF also checks the new entry in the contents, including the page number and the dot count from the historical
template and font metrics. The entire resulting document or page list and the compact report are compared exactly.

The `calendar` and `pipeline` banks check the worked examples added by `eaff19e4` against arithmetic on the
hourly vectors and annual inputs, including the displayed units and the provenance of the explicit zone.
The pipeline also checks the three report assumptions, the missing MPPT data, R588 at the end of production,
and the known weather fingerprint for the synthetic input (`c8d04146`). Each checked change is restored to the
frozen form. Report insertions are checked in place before the older R661 paths are compared, and each worked
line in the report has to belong to its matching record step. The original digests still cover the complete
report bodies and all hourly vectors, with no dependency on the private acquisition files at runtime.

For release 0.2.5 the interface bank checks the bilingual weather help and the unchecked OneBuilding
fallback after the Reserved field. Layout and rule fixtures have no wired-plant locations, so
each of their check items must carry exactly an empty `plant_locations` list. The four pipeline
cases check the synthetic weather provenance in the result and both report templates, the sun
step's explanation, and the edited model limits. The report notes are checked before restoring the
historical report indices for the worked examples. The digests of the frozen bodies and every
hourly vector still apply.

`debiti-iniziali.json` is the immutable initial census; `debiti.json` is the active, exact debt list. Each entry
has a path, symbol/JSON pointer, complete exact string, count and reason. Both additions and paid entries left
in the active list fail. The active list must remain a subset of the original. Only the three layers'
`profiles/it` folders are allowed by position. The test's synthetic counterexamples cover Python, QML, JSON,
Italian imports, removed debt and a core profile importing data/gui.

The generic profile's executable counterproofs, registry equality and format-31 migration tests belong to
their implementation steps. This baseline does not claim these future behaviors already exist.

<a id="manuale-di-meridiana"></a>
# Meridiana manual

**Start with what the client sent.** With a dimensioned outline and a section you can start modelling. With a bill and a requested rating you can already prepare consumption assumptions while keeping layout decisions provisional. With an IFC, check the spatial frame first. If you have inherited a project, reconstruct what was calculated before touching any parameter.

For practical work open the [Design workshop](laboratorio.md). To find a specific action open the [Command reference](comandi.md). For an issue on the drawing start with [Checks](verifiche.md). Before delegating to an external assistant, read [MCP server](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## A first job, from survey to issue

**Start a job record.** For each input note source, date, unit and confidence. Distinguish slope length from horizontal projection, height above a roof from elevation above ground and nameplate power from energy over an interval. Request missing levels from the surveyor. If work must continue, record which variant or revision contains the assumption.

**Choose File > New.** Name the project, locate the site, check the regulatory profile and decide which services may receive information. Link the local job if appropriate. Save the first `.mer` before drawing. For an incoming document verify name, site, variant and weather source. Use Save as to work on a copy.

**Set up the views.** In Modelling keep the plan and 3D side by side. Pick a building in the tree, check its highlighted outline and read Properties. Hide a panel temporarily if space is tight. Isolate an area with the section box to read a height difference. If an item disappears, reset the box and fit the drawing before recreating it.

**Move between phases.** Use the tabs or the wheel over them. In Plant compare placed modules, connected modules and inputs. In Production check the weather year and causes of loss. In Consumption verify the load source. In Balance and economics compare exchanges, storage and financial assumptions. In Report review warnings and open the exported PDF. A visible result can belong to a previous run. Wait for the update to finish.

<a id="copie"></a>
### Variant, copy and revision

**A variant** compares alternatives at the same site. From the current configuration choose New variant from this one, name it after the change and vary one input family at a time. Layout, products, circuits and economics may differ. Buildings, exclusions, consumption and report settings are shared. Changing the obstacle shading two fields changes the basis of both alternatives.

**A revision** records a new common baseline or freezes an issue. Use Save as a new revision and check the title. Keep two files to test different load profiles. Record input dates and program version in the comparison. When recovering a session closed without the expected save, check which version you are opening before accepting recovery. Save the recovered copy separately and compare the latest changes.

<a id="disposizione"></a>
### Layout and keyboard

The Project panel helps identify and select objects. Properties changes the active object. Closing the tree persists across phase changes within the window. When reopening, Project and Properties return on their respective sides or together on the right in a narrow window. Column width and manual per-phase Checks choices can be restored from the local profile. Check filters and current row belong to the window. Do not rely on two windows synchronising preferences in real time.

For repeatable work record the command name as well as the shortcut. In a text field Undo may affect the draft being edited. Confirm or leave the field before undoing geometry. If a shortcut appears inactive, read the saved combination and check focus, phase and selection first.

<a id="i-capitoli"></a>
## The chapters

1. [Modelling](1-modello.md): the site, buildings, sub-fields, exclusions, module layout.
2. [Plant](2-impianto.md): inverters and strings.
3. [Production](3-producibilita.md): the year hour by hour, results, losses.
4. [Consumption](4-consumi.md): where consumption comes from and its shape.
5. [Balance and economics](5-bilancio.md): self-consumption, bill, cash flows.
6. [Report](6-relazione.md): deliverables.
7. [Checks](verifiche.md): levels, sources, Fix.
8. [Design workshop](laboratorio.md) with eleven practice files.
9. [Command reference](comandi.md) with default shortcuts.
10. [Operating manual for agents](agente.md) for Meridio and MCP clients.

<a id="come-chiedere-aiuto"></a>
## How to ask for help

- **Contextual help.** Click the question mark beside a Properties group or a result. The help box explains the item and shows the source when available. If Meridio is enabled, **Ask Meridio** opens the conversation with a draft question. You can edit it before sending.
- For more detail, choose a chapter from the contents of this manual. To follow a calculation, open **How it is computed** on the results page. The help box has no direct links to either destination.
- **F1** explains the field with keyboard focus, throughout the window.
- **Shift+F1** (What's this?) turns the pointer into a question mark: the next click explains what it touches.
- **Ctrl+?** opens the keyboard shortcuts list.

The three commands are also in the Help menu. An F key is never the only route (on laptops F keys are often media keys).

**View > Full screen** (F11) fills the screen without the window frame and taskbar. F11 again restores the window as it was, maximised or in its position. Esc does not leave full screen, because tools use it. The window never starts in full screen.

<a id="menu-del-testo"></a>
## Text menus

In a field, open the menu with the right mouse button, the Menu key or Shift+F10.
A long press is available when the platform recognises it. The menu offers Undo,
Redo, Cut, Copy, Paste, Delete and Select all; unavailable commands are disabled.
Delete applies to the selection. While editing, shortcuts act on the text;
opening the menu keeps the draft. Passwords cannot be copied.

In reading text you can select an extract. Copy uses the selection, or the whole
text when there is no selection. With a partial selection, Copy all or Copy message
is also available. Shortened values are copied in full. In Meridio bubbles Copy
produces readable text; Copy as Markdown appears only when the message has a
formatted source and copies the whole message already shown. The text is fixed
when the menu opens, even while a response is still arriving.

For numbers, Paste and Ctrl+V accept a decimal comma or point and the field's unit
suffix. Unit conversions, such as centimetres to metres, and expressions are
available in quantity fields that already support them. An ambiguous value such
as 1.500, an incompatible unit, multiple lines or an out-of-range number is rejected
without changing the field. A valid paste can be undone with one Undo.

Tables copy a cell with its unit or selected rows as TSV, in the displayed order.
Charts copy the active point with its series and units; formulas offer Copy formula
(LaTeX). Checks retain Ask Meridio; copying a row includes its detail and source,
without duplicates.

<a id="impostazioni"></a>
## Settings

Open **File > Settings** with `Ctrl+,`. Edit one value at a time. Preferences apply immediately. Use Undo last change to go back. Restoring defaults affects the current section and requires confirmation. Local profile settings may differ on another computer.

<a id="scrivania"></a>
### Appearance, navigation and keyboard

In **Appearance** choose theme, accent, backgrounds, font, text size and list density. Increase type size while viewing a table with long units, then check legibility. Adjust icon stroke, colour and second colour. On a laptop consider phase toolbar position, menu bar and room for Help. Reduce motion or phase transitions as needed. Distinguish the display of strings from electrical assignments.

In **Navigation** try the mouse style, orbit and orbit centre on a corner. With the pivot shown on hover, zoom in and check the reference stays under the pointer. The ground map uses the map service. In **Keyboard** find an action by name, assign its shortcut, resolve conflicts and test it after leaving the search field.

<a id="consensi"></a>
### Privacy, permissions and external sources

**Decide before opening.** For local work, check the global site lookup, weather, tiles and update switches in Privacy. Use a reserved project. Disable external connections and work with verified local inputs. Reserved is an application access policy. To protect exported copies and shared folders you must also control destinations and permissions.

**Address.** Search sends the entered text to Nominatim. In a reserved project enter coordinates locally. Check the site preview before starting. The name given to a project does not determine its position.

**Maps.** Map service requests reveal the area on screen. If maps are globally disabled, a project grant alone is insufficient. A reserved project also needs its own permission. A cached tile may remain visible after revocation. In Maps choose the initial source, check map sources and adjust the map veil for line contrast. Avoid sharing customised URLs containing credentials.

**Weather.** PVGIS receives coordinates. To permit only this service on a reserved project, keep maps off and enable both weather access and the project grant. OneBuilding fallback also has its own permission. Station selection happens locally and the provider sees the archive request. Check provenance on the result. With an existing EPW compare period and distance before replacing it.

**Assistants.** Distinguish the local model, cloud profile and MCP client. Map permission does not enable any of them. Check reads, attachments and recipient even when a client runs on the same PC. A client may forward content to a remote provider. Revoking consent limits future communication without retracting data already sent.

<a id="operativo"></a>
### Conversation, report and performance

In **Assistant** decide whether to prepare Meridio on startup and dock the conversation with the panels. For a floating bubble adjust width and height before reviewing two views. Check the local model and server type, cloud profiles and consents. If spoken replies are enabled, choose the voice engine, speaker, pitch and speed. For local Kokoro check the model and Python interpreter. Test with a sentence without project data.

In **Report** set the designer’s profile to use for projects without their own selection. Inspect the heading in the open project. Designer details, regulatory profile and chapter selection are three separate settings.

In **Performance** start with automatic memory management. For a large campus try memory saving and check 3D edge quality separately. For background year calculations set the idle time before starting and the number of processes. On a laptop check the wait on battery too. To measure the effect repeat the same action without changing geometry or weather between attempts.

<a id="clienti-e-commesse"></a>
## Clients and jobs

**File > Clients and jobs** shows three columns: clients, jobs and details with linked projects and folders. **New client** and **New job** add them without separate windows. The job code has five digits and stays text, preserving leading zeros. The register is a SQLite database on the PC, with transactions and a `.bak` copy updated after every write. If the database cannot open, Meridiana warns without overwriting it and uses a temporary register, so projects remain usable.

In **File > New**, under optional data, choose a client and job. The client name goes into the report. A reserved job stops online search and tiles as soon as you select it. On saving, Meridiana links the file to the job and writes the series IDs into the project, from format 18. Saving R02 and reopening R01 preserves the same link.

**File > Open** opens a Meridiana project (.mer) or a PVsyst project (.PRJ, also with Ctrl+I). The PVsyst project and its variants become a new project; Meridiana first says what it approximated or could not find. Other files are imported where needed: the IFC model in Modelling (Building button dropdown, From IFC), PVsyst modules (.PAN) and inverters (.OND) from their catalogues in Plant (Import from PVsyst…), the PVGIS typical year and horizon in Production, the load curve in Consumption, an image under the drawing from the Background menu on the plan bar.

<a id="registro"></a>
### Registry and shared folders

On the register page, **Link folder…** adds an existing folder to the job without moving files. Each folder has its checkbox. Only when enabled does Meridiana write and update `.meridiana-commessa.json`. Disabling it removes the manifest and its copy. A reserved job never has a manifest. If a folder is unreachable, the error is displayed and the operation is retried on the next write without stopping other folders.

**Export registry…** creates a JSON of clients, jobs, projects and folders. If it contains reserved jobs, Meridiana warns that the file is not encrypted before writing it. Folder consents do not travel in the file: they stay local and an imported folder always starts without a manifest. Changing path or job requires new consent. **Import registry…** first shows new, updated, unchanged and conflicting records. **Apply import** merges by ID and keeps records absent from the file. Invalid codes, paths or fields block everything, without silent duplicates or partial writes.

<a id="posa-pensiline-e-modello-bim"></a>
## Layout, canopies and BIM model

The **Modelling** phase is only for the model: Edit, Draw (building, from a template, canopy, pitch, ridge, exclusion) and Precision. Modules are laid in the **Plant** phase, in the order modules, inverters, storage. The Modules group has one button, **Lay** (S), which draws the sub-field with its modules. Its menu also has **Row of modules** (L), **Area with automatic layout** (an area filled by automatic layout with margins, fire brigade rules and target power, the same entry as right-clicking a roof), **Fill** and **Empty** (for the selected sub-field, as in its menu).

For East-west pairs, choose the East-west pairs mounting in the sub-field's Properties, then **Fill** or **Row of modules**. The electrical proposal separates the two orientations.

**Canopy** draws the structure: spaces per row, one or two rows, space width and depth, clear height, slope, rotation and columns (cantilevered on one row, or on two rows). Columns and beams appear in the 3D view, shadows, report and IFC. Lay the modules afterwards in Plant by right-clicking the canopy (on the plan or in the 3D view): **Modules on a canopy…**. Structural checks are not included.

The **Auxiliary support plane** can also be enabled on an existing sub-field: centre elevation, tilt and azimuth are independent of the received model's edges. When disabled, they remain stored and the original building/pitch reference applies again. Moving and rotating the sub-field also moves the plane. During IFC import, surfaces that cannot be represented exactly by the pitch boundary generate explicit auxiliary areas in the summary, initially without modules.

The exported IFC4 retains module identifiers, types and catalogue/layout/plant properties. Auxiliary planes are virtual references, separate from built elements. IFC properties do not automatically amount to native Revit parametric families. The `.mer` project embeds data and resources; schema 20 preserves BIM identities, support planes and physical groups of modules on optimizers.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## Sizing and calculation limits

**Size** searches for inverters and strings in a cancellable task. If you change the project meanwhile, the previous proposal is not applied. The criterion prefers fewer inverters, then fewer models, then the closest DC/AC ratio. The search checks the global assignment within the supplied constraints and catalogue, with a declared budget. If it does not finish, it neither applies a choice as optimal nor declares a solution impossible. **Propose** and **Complete** also run in cancellable tasks and keep connections until the new search finishes and is verified. If inputs are insufficient, they can connect some modules and report how many remain disconnected; **Size** instead requires a solution for all modules. MPPT count, physical connector pairs and shared current limits are distinct information. Inputs on the same MPPT share the operating voltage. Limits conditional on string count are applied when present in the model's datasheet.

An unconnected module does not contribute to production. Shade affects the string's common current: it does not switch off all modules after the shaded one. The calculation combines sampled current-voltage curves of cell groups, bypasses, strings and MPPTs. Where the manufacturer's internal diagram is missing, cell positions and connections are declared assumptions. Hot spots, reverse avalanche and proprietary firmware are not simulated; numerical comparisons do not replace experimental measurements.

Two modules on one optimizer share its MPPT. In the string menu, **Modules on each optimizer** distinguishes pairs and single modules. Groups are preserved after removals and string reversal. Supported SolarEdge models apply documented hourly input and output limits. Missing data and unsupported architectures are reported. Each inverter has its own conversion and limitation: spare capacity on another unit does not compensate for its clipping. The report and CSV give results per inverter; assumptions remain in **How it is computed > What the model does not include**.

<a id="prodotti"></a>
### Catalogue data and storage

Catalogue windows let you add personal products, copy one to correct it and compare two to four rows. Each personal record requires essential data and a source. Human review does not inherit a previous attestation that values were verified. Additional technical fields are currently editable in JSON with explicit units. An inconsistent record cannot be selected.

Configure storage in Plant, beside the inverters. AC coupling requires its own converter; DC coupling requires a hybrid inverter, a documented pairing and voltage, current, power and quantity limits. Brand alone does not prove compatibility. Parallel quantities require a declared limit. Apply records one undoable change. Results stay in the energy and economic balance. The current model uses an AC-bus equivalent and an overall efficiency entered by the designer: it does not recover PV energy lost to clipping on the DC side.

<a id="esportazione-della-variante-fv"></a>
## Exporting the PV variant

**File > Export the PV variant (JSON)…** saves a standalone copy of the active variant in open PV core 0.1.0. To export another variant, select it and run the command again, choosing a new file. The JSON contains the placed modules, layout groups, configured inverters and representable connections, in Meridiana's string traversal order. That order does not certify terminal polarity.

The document extension lists coverage and omissions, including other variant data, structures, optimizers, results and attachments. Fixed racks are represented by their module rows. In other sub-fields, each exchange table corresponds to a row and its face. The `.mer` project retains the working data.

Subsequent exports use the `pv-export-identities` registry in the Meridiana profile data. Keep the registry to continue exporting with the same IDs. Automatically placed modules are identified by their grid slots. Identical, unwired inverters can only be distinguished as numbered units. Identities that the native format cannot distinguish, such as a replacement with the same key between exports, need to be checked against the source project.

With the source variant open in a saved `.mer` project, use **File > Import PV connections (JSON)…** to compare a proposal with the revision exported from the same profile. The preview shows coverage, changes to MPPT destinations and series order for existing strings, and conflicts. Each string retains its modules. When the proposal has no conflicts, **Save the project copy…** applies the changes together in a new file.

Re-exporting the copy preserves compatible optional extensions and carries received results as historical records with their input digests. An incompatible dependency, an unknown critical extension or a file change after the preview blocks the save.

<a id="profili-della-relazione"></a>
## Report profiles

As well as Full and Compact, choose **Client presentation**, **Electrical design review** or **Energy and assumptions**, then adjust the chapters. The three new profiles retain checks. Tables repeat their header across pages and the ledger states formulas, inputs, units, sources and results.

<a id="come-leggere-i-numeri"></a>
## How to read the numbers

Every number says where it comes from, with one of six source types: a value you entered; a Meridiana default, identified as such; data (PVGIS, a datasheet, a catalogue); a standard with edition, article and page; a published model (Perez 1990, the PVsyst thermal model); the result of a previous step. How it is computed, on every results page, shows steps with formulas. The PDF report includes them and lists values still at their defaults at the end.

<a id="meridio-lassistente"></a>
## Meridio, the assistant

To try Meridio, select an object and ask “Which input in this check is still an estimate?” Open the cited source and compare it with the field in the window. For a proposed change, request the object, current value and new value. Check the difference before applying it.

- **Meridio** on the status bar toggles the character. This choice is shared with Settings and remembered on restart.
- **Ctrl+L**, or a click on the character, opens the conversation. Meridio reads the project (checks, results, rules, manual) and answers with sources. If a figure comes from a default or estimate, it says so. It changes nothing by itself: it proposes, and you apply the proposal with a click and undo it with Ctrl+Z.
- **Where it gets standards and thresholds**: only from sources bundled with the program, namely rules and checks with their sources, the 80 activities in Allegato I of DPR 151/2011, this manual and documents you attach. It answers the question first, then says what it relies on and which project data it read. If the answer depends on missing data, it explains each case and asks for those data. If no source has the answer, it says so and names the document that would provide it. It does not write a figure from memory.
- **Choosing a model.** Meridio uses the local model on your PC by default. In **Settings > Assistant** you can configure a cloud profile for GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral or DeepSeek. Check the model and API address, enter your key and grant consent for the selected provider. For a reserved project Meridio uses only the local model.

<a id="allegati"></a>
### Documents and images in a conversation

Meridio accepts text PDFs and UTF-8 TXT/MD/CSV files, also by drag and drop: at most four files, 10 MB per file, 40 pages per PDF and 60,000 characters overall. Extraction is local; scans need OCR first. Text is sent only with the message. Cloud use requires specific consent even when a later message resends documents already in the conversation. Reserved projects stay local. When a conversation contains documents, tools acting on the project are disabled: start a new conversation to use them again. A proposed card remains a draft to review.

Meridio also sees images (PNG, JPEG, WebP, GIF): use Attach…, drag them into the chat or paste with Ctrl+V in the field. The image button beside Attach… shows it the phase view as you see it, without the bubble and windows. Before sending, the image is reduced on the PC (longest side 1568 px, no metadata, at most 5 MB). The cloud asks for consent every time: a screenshot may show addresses and names that aliases do not cover. Local use needs models with vision (Gemma 4, Qwen VL, LLaVA); if the model cannot see, Meridio says so.

<a id="progetti-e-attività-locali"></a>
### Local projects and tasks

- Meridio searches `.mer` files in folders linked to jobs. The index stays on the PC and updates in the background. Search by text, job, client, type, power, date or distance. "The latest similar shed" shows only one valid revision per series and explains type, power, mounting, tilt, distance and revision. It helps you search; it is not a technical assessment.
- Before opening, Meridio shows a card with the path and revision. Only **Open** proceeds, with the usual prompt to save or discard unsaved work. **Cancel** in that prompt keeps both project and card.
- **List tasks** reads text, due date and state from the local register. Creation and completion always go through a confirmation card. Meridio does not complete tasks by itself.
- The index stays on your PC. For searches using a cloud model, Meridio excludes reserved projects from the results and replaces recognised names, paths and job codes with aliases. Questions about reserved projects stay on your PC. When you switch from a local model to the cloud or change cloud providers or API addresses, your first message starts a new conversation without sending the previous history.

<a id="un-modello-locale-in-pochi-passi"></a>
### A local model in a few steps

File > Settings > Assistant > **Local models on this PC** automatically finds model-serving programs (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, any OpenAI-compatible server). It says which are running and which are only installed, lists models and recommends a lightweight model that can use tools: among suitable models it prefers one that fits in graphics memory or leaves more RAM free.
- **Use it** puts the server, model and server type into the fields. The choice applies and saves immediately.
- **Test** asks a short question: it must return a tool call, like those Meridio uses. The first time, the model loads from disk; this may take a minute.
- **If nothing is installed**, the page gives steps with commands to copy: install Ollama (from ollama.com/download, or `winget install Ollama.Ollama`) and download the model suited to the PC, for example `ollama pull qwen3.5:9b` on a PC with 32 GB RAM and an 8 GB graphics card. Ollama needs no other setup: Meridiana requests the context and disabled reasoning itself.
- If you prefer llama.cpp: `winget install llama.cpp`, then `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (port 9931 is Meridio's default).
- If the local model does not respond while you ask a question, Meridio finds another model on the PC and offers it with a click.

- The default recommendation is **Qwen3.5-9B**, a download of about 6.6 GB, estimated to fit an 8 GB graphics card; with little memory it suggests the 4B. An explicit saved choice is preserved. Larger models remain available to select.
- Opening Meridio or focusing the question field prepares the local model in the background if it is not already loaded. **Preparing the model…** appears in the field: you can type and send; the question waits for preparation. If free memory is insufficient or cannot be read, preparation is skipped and the field explains why; you can still send a question.
- **Prepare Meridio when the program starts**, in Settings > Assistant, is off by default. When enabled, work starts three seconds after the window opens, at low priority in the job queue, with the same free-memory check.
- Windows share the model on the same server. Ollama keeps it loaded for 30 minutes; closing Meridiana does not unload it because another window may be using it.

<a id="installare-e-aggiornare"></a>
## Installing and updating

- **Windows**: the `meridiana-setup-vX.Y.Z-windows-x64.exe` installer from releases on GitHub installs the program only for you, without administrator rights, and opens `.mer` files with Meridiana. The portable zip is the same program in a folder. Settings stay in `%APPDATA%\Meridiana`, recovery copies and caches in `%LOCALAPPDATA%\Meridiana`: uninstalling does not touch them.
- **Linux** · For Flatpak check the repository origin and stable branch. For a new installation from the shared repository, use the `neitela` remote with the descriptor `https://flatpak.neitela.com/neitela.flatpakrepo`. If you already have the `neistar` remote, keep using it without adding `neitela`. The branch identifier is `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** It uses the local model for reserved projects. If you choose a cloud model, provide the API key and consent, Meridio sends the conversation and the data it reads to answer, such as summaries, checks and results, to the configured API address for non-reserved projects. It replaces recognized identifiers with aliases and asks before sending extracted document text and attached images, including when it resends them in the same conversation. Images can show names or addresses. Meridio sends this content without uploading the project file.
- **MCP clients.** The [read-only server](#server-mcp-in-sola-lettura) lets clients read listed projects by handle, subject to access permissions for reserved projects. The summary can include the project name, site address and building names. The client can forward data to external services, including cloud services. Changes require an [open Meridiana window](#sessione-aperta-di-meridiana) with editing enabled for the session. By default, Meridiana asks you to confirm each action. You can grant trust for the session within the limits described there.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Updates, documents and support

In Settings > Privacy you can allow update checks and, on installed Windows, automatic installation of signed updates. A project with unsaved changes blocks installation; you can cancel the download or withdraw consent. Portable and source versions are updated manually. Flatpak follows the configured repository and the system's software centre: a new version number on GitHub does not prove an installable Flatpak exists.

From Help or File > Help you can start the guided tour and prepare an issue report. Meridio also recognises "Start the guided tour" and "Report a bug" without connecting to a model. The tour can be skipped, paused and resumed; it does not change the project. To try it without the menu: `meridiana --tour 5` opens it at the fifth step (the number or name of the step); `meridiana --tour nuovo` simulates first startup. They use temporary settings and do not touch yours. The issue report shows an editable draft, with optional system data, context and selected diagnostic lines. The preview masks recognised paths and credentials: always check it. Open GitHub draft opens a public form without sending the report. You can instead copy or save the draft in a new file.

<a id="server-mcp-in-sola-lettura"></a>
## MCP server

Distinguish reading an authorised file from connecting to the open window. Before writing an operational brief, read the [agent manual](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Reading a saved project

From a source checkout, install the optional dependencies with `python -m pip install ".[mcp]"`. Configure the client to start `python -B -m meridiana.app.mcp` as a separate stdio process. Pass absolute paths to `--profile` and `--allowlist`. Use an existing profile outside the authorized project directories. The server reads preferences from `quick-profile/config/config.json` in that profile.

Prepare a private JSON list readable by your account and system administrators. List individual files to authorize. Generate each handle with `python -c "import secrets; print(secrets.token_hex(16))"` and replace the value in the Windows example.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

On Linux restrict permissions with `chmod 600`. On Windows remove ACL inheritance on the list alone, grant your account read access and keep it as owner. The server refuses shared lists and lists with unverifiable permissions.

Give the client the handle. `get_active_project` opens the snapshot on disk and returns its revision, `headless_read_only` mode, availability and `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` and `read_pedigree` require the handle and revision. `search_manual` reads the public manual using the profile specified in the request, `it` for Italy, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` for Standard or `pl` for Poland. The profile determines which sections you can find, independently of the manual language. `read_more` uses the response ID, page number and original context. Pages stay within 16 KiB, expire after five minutes and can be read by the issuing process.

Missing annual results and calculation pedigree return `not_computed`. Unsaved checks return `pending`. Selection is empty with reason `headless_no_selection`. Available numbers retain their units and ratios.

In **Settings > Privacy > MCP access to reserved projects**, **Ask** is the default. The client must support confirmation. Consent applies to the process, handle and revision. If the client lacks support, the server returns `consent_required`. **Always block** denies reserved reads. **Always allow** grants read access to reserved projects on the list. The warning explains that the client may forward data to external services or the cloud.

The server records each project read in `mcp-audit.log` before returning data. The audit records opaque IDs, tool, protocol and outcome. If logging fails, the server denies the read. Changing the file, list or policy revokes grants and pages. A `stale_context` response requires reopening. Closing the client or stdin ends the process.

<a id="sessione-aperta-di-meridiana"></a>
### Meridiana's open window

Open the project in Meridiana and choose **Help > Connect an assistant…**. Choose what the assistant may do: **Read only**, or **Read, navigate and change**. Meridiana copies a line with the session code to the clipboard. The first time, use **Copy for Claude Code** or **Copy for Codex**, paste the line in a terminal and restart the client. At later connections **Copy the code** and a restart of the server in the client are enough. The code serves one client and stops working when the window disconnects. Meridiana never writes in the client's files.

From a source checkout, install the optional dependencies with `python -m pip install ".[mcp]"`. The client starts the launcher Meridiana keeps in its data folder: it runs `python -m meridiana --mcp --window clipboard` with the same installation as the window. With the **Flatpak** the launcher runs `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` and the channel is under `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

The client reads the open project, including unsaved changes. By default, before applying a proposal, undoing or redoing a step, Meridiana shows the operations and the before and after values in its window. Choose **Yes** to proceed. **No** is selected by default. Pressing Enter or Esc or letting 60 seconds pass without answering also counts as No.

To authorise subsequent edits, tick **Allow for this session** in the Meridiana window before choosing **Yes**. The client’s own form accepts only Yes or No. An open padlock appears on the status bar while trust is active. Click it to revoke trust. Meridiana still asks for confirmation to undo or redo a manual step. It also asks again after 30 automatically approved requests in 60 seconds or 500 in the session.

For a reserved project, the choices in **Settings > Privacy** apply. **Always block** prevents a connection. With **Ask**, read the warning before deciding. **Help > Connect an assistant…** also offers **Stop trusting** and **Disconnect**. Opening another project disconnects the assistant.

| Tool | Open-window operation |
| --- | --- |
| `open_document` | The handle, revision and summary of the open project. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Read the project, selection, checks, results and their provenance in memory. |
| `search_manual`, `read_more` | Search the manual and retrieve the pages of a long answer. |
| `edit`, `fix` | Preview a permitted edit (buildings, sub-fields, exclusions, energy, consumption, economics) or a check's direct fix. |
| `propose_group` | Preview an ordered group of `edit` and `fix`. |
| `apply_change` | Apply the proposal as one undo step after confirmation or under the trust granted for the session. |
| `change_status` | Read the outcome of a proposal. |
| `undo`, `redo` | Undo or redo one step under the session’s confirmation rules. |

If the project changes between the preview and the confirmation, the answer is `stale_context`: read again and prepare a fresh preview. MCP changes enter the window's history. Use **Save**, **Save As** or **Save as a new revision** (Ctrl+Shift+R), which writes a new file beside it with the suffix `_R01`, `_R02`… and leaves the previous one as it was. The technical log `mcp-audit.log`, in the profile's state folder, records changes and answers without project titles, paths or values. Requests up to 32 KiB, responses up to 16 KiB. Fixes involving commands, calculations or network requests remain window operations.

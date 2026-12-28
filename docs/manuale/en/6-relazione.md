<a id="6-relazione"></a>
# 6. Report

Select the variant to deliver before preparing files. For an estate with industrial roofs, canopies and several inverters, check modules laid, modules connected, string allocation and the weather source in that order. Compare the chosen design with the [variant table](5-bilancio.md#confrontare-due-progetti-realizzabili). The report covers the active variant. Keep a separate copy of the comparison that informed your decision.

Open **Report** with Ctrl+6. If the preview is empty, choose **Compute** and wait for the pages to appear. Review outstanding corrections, items to check, estimates and remaining defaults under **Checks**. If a client appraisal still uses an indicative price, correct it in **Balance and economics** and recompute. Editing a caption in an exported document would leave charts and results unchanged.

<a id="preparare-la-consegna-per-il-destinatario"></a>
## Preparing a deliverable for its audience

Choose **Template** in the report panel. Watch **Chapters** and the preview change. Templates select different material from the same project. Keep the chapters that let the recipient trace conclusions to the inputs relevant to their decision.

**Complete** includes the cover, contents and technical chapters from summary to calculation register, covering site, layout, electrical system, production, consumption, economics, checks, methods and components where available. Use it for handover to someone who needs to reconstruct the calculation. **Compact** brings together the overview, monthly energy, modules by sub-field, electrical design and parameters. Use it for an initial check against a quotation.

For a discussion with a hotel operator choose **Client presentation**. Compare monthly energy and costs with the opening season and keep relevant checks visible. For an engineer reviewing inputs and connections on an east-west roof, select **Electrical design review** and supply the DXF diagram with the report. For a reviewer assessing an estimate based on fallback weather choose **Energy and assumptions** and include the hourly series.

Under **Chapters**, clear an unnecessary section and check that it disappears from the contents. If an entry is disabled, hover over it to read the reason. For example, an electrical design lacking inverter data requires a return to **Plant**. If the economics chapter is missing, also check whether the balance completed. Recompute after correcting the cause and review the selection. Changing templates cannot supply missing data.

<a id="intestazione-e-revisione"></a>
### Heading information and revision

Enter **Client** as it should appear in the document, choose whether to include **The site's address** and fill in **Revision**. Check the cover or header of the chosen template. Hiding the address does not anonymise the deliverable. Also inspect coordinates, building names, images, signatory details, attachments and register headers.

Distinguish the printed revision label from saving the project. Use **File > Save as a new revision** (Ctrl+Shift+R) to keep a separate file beside the previous one with a sequential suffix such as `_R01`. Check the actual filename and use the same identifier on deliverables. If you change a string after export, regenerate at least the outputs that show its layout, data and results. For previous outputs check filename, export time and destination. Treat a copy as outdated if the project has changed since export.

<a id="scegliere-la-firma-e-il-logo"></a>
### Choosing the signatory and logo

Create a professional profile under **File > Settings > Report**. Enter the name and title, professional registration, practice or company, address, phone, email, website and logo as appropriate for the deliverable. Check the accent colour in the preview. Set the default under **For the projects that choose none**. The first profile created becomes the default. If only one profile is available the program uses it for projects without a specific choice.

In **Report**, use **Signed by** to select a name for the current project. **Default** follows settings. **Nobody** leaves only the project and date and remains selected even if you later add a profile. If a name is flagged as missing from settings, check whether the profile was renamed or removed. This choice controls the professional details on the document. Any digital signing requires a separate step.

Profiles stay on the computer. Saving also embeds a copy of the active profile and logo in the project. On another workstation check **As it was saved** and verify the contact details. A local profile with the same name can take precedence over the embedded one. Check the actual heading in the preview before sending the project.

In the **Signature** group on the bar choose **Logo** and select a PNG, JPEG, GIF, WebP or SVG. With an active profile the image goes into that profile. Without a selection the program may use the default, create **My profile** if none exists or ask you to choose among several. **Profile** opens the signatory's settings and Back returns to the report. The commands are also available on the File menu.

If the logo is missing, compare the edited profile name with the one under **Signed by**. Select the intended profile there and check the page again. An unreadable image is rejected and the previous logo remains. Open the source image to check it, then retry with a valid copy. Review apparent size and contrast on the full page.

<a id="inserire-la-mappa-e-i-documenti-dei-componenti"></a>
### Including the map and component documents

To show how a plant enclosure affects nearby rows, update the [sun map](3-producibilita.md#ombre-e-mappa-di-irraggiamento) in the design view and wait for module results. Enable **Include the sun map**. It starts enabled in the complete template. In the complete template check the figure in the Energy yield chapter. If a message says the map is missing or outdated, return to the design, update it and reopen the report.

The figure shows annual irradiation loss due to nearby obstacles on the module plane, relative to conditions after row shading. Even if you were viewing December sunshine hours on screen, the document presents this annual quantity. If you excluded chapters that can contain it, restore the production or layout chapter and recheck the contents.

Under **Attachments**, choose **Add PDF files…**. Select datasheets matching the actual model codes and wait for page checks. Give each attachment a title distinguishing model and revision. Use **Move up** and **Move down** to place the optimizer datasheet next to its paired inverter. Use **Remove** to take the superseded version off the list. Check the order in the contents and open the first page after each separator.

In the PDF, attachments follow the final chapter. A readable protected document may be included as page images. If a datasheet is excluded, read the reason and obtain an accessible copy. Saving the `.mer` project embeds available attachments, which are reconstructed in the cache when opened. If an older project retains only a broken path, recover the original PDF, add it again and save a revision.

<a id="navigare-nellanteprima"></a>
## Navigating the preview

Open **Contents** beside the pages. Expand a chapter with the arrow and click a section to jump to the top of its page. As you scroll, the program highlights the current entry. Close the contents with the cross to gain width and reopen them with **Contents**. The program remembers the choice between sessions.

Read the current page and total on the fixed bar. Enter a number between 1 and the total and press Enter. With focus on the preview, use Page Up and Page Down to move between pages, Home and End for the first and last pages, also with Ctrl. Scroll with the wheel or touchpad and zoom with Ctrl+wheel. If the keys move a text cursor in a field, click the preview first.

To check a long table, go to its section and change a composition option. After regeneration the program looks for the same section or chapter on its new page. If you excluded it, the preview stays around the nearest chapter or page. Recheck any manually written page references before exporting.

<a id="copiare-il-testo-di-una-pagina"></a>
## Copying a page's text

On a page, right-click or press Menu or Shift+F10. **Copy page text** places the whole page's text on the clipboard. **Read page text…** opens a selectable panel without changing the clipboard. Use the latter to extract just the description of the weather source, for instance. Wait for background extraction. If you change or close the preview, outdated results are discarded.

On an image-only page copying may be disabled after checking. The reader does not perform OCR. For tables and formulas compare text order with the original and check signs, subscripts and units. For spreadsheet work use the register. A lack of extractable text does not prevent report export.

<a id="esportare-la-relazione-e-le-note"></a>
## Exporting the report and notes

Choose **File > Export the report (PDF)…** or Ctrl+E. In the dialog choose a format and a new filename identifying variant and revision. If **Numbers not up to date** appears, choose **Compute and then export** for the current issue. **Export with these numbers** retains the earlier results. If you cannot establish which configuration they represent, cancel and recheck the design. If the preview is being prepared, wait for the file to finish writing before opening it.

Choose PDF to preserve page layout and review text and attachments together. For further editing use the **OpenDocument text, editable** filter for `.odt` or **Word document, editable** for `.docx`. Text and tables are editable, formulas are converted to the target format and charts and cards may be images. Attachments are named as separate files. Supply them with the editable document when required.

Reopen the document in the target application. Check page breaks, contents, long formulas, split rows and equipment models. Different pagination can change page numbers. If an editable format dependency is missing, retain the message and check the available PDF output. Edits to the external document do not flow back into the project and must be accounted for at the next revision.

Use **File > Copy the notes for the report** to copy passages from the rules applied by the program with their sources. Paste them into a draft and check that the stated conditions match the variant being delivered. These notes serve a different purpose from text extracted from a single page. Keep them within the scope of the work described by the project.

<a id="esportare-le-serie-orarie"></a>
### Exporting hourly series

With production computed, choose **File > Export the hourly series (CSV)…** or **CSV** on the report bar. To deliver both data and method, enable **Export the register of the calculations too** and export the report. Look beside it for the two files sharing its base name, the calculation register CSV and the “How it is computed” PDF. The **Register of the calculations** chapter controls pages inside the document. Check the separate option for additional files.

Import the CSV as UTF-8 text. Retain the opening `#` lines to document the project, variant, sources and column definitions. Start the table at **Local time**. The field separator is a semicolon for decimal commas and a comma for decimal points. If all values stay in the first column, correct the delimiter. If they appear as text or are multiplied by a thousand, check the number format.

Check the 8,760 typical-year hourly rows, excluding comments and headings. The **UTC** column beside local time gives the offset. Keep it to distinguish repeated hours in autumn. Compare horizontal and in-plane irradiance in W/m², air temperature and, where available, cell temperature in °C. Sum **Produced** in kWh to check the annual total. Individual inverter DC and AC columns, where present, break down performance. Adding them to production would double-count energy.

With a balance available, look for **Consumed**, **Self-consumed**, **Fed in** and **Drawn**. If columns are missing, check that consumption and the balance were computed successfully. For an hour with 5 kWh consumed and 3 self-consumed, expect 2 drawn. With storage, self-consumption includes useful discharge. The CSV does not itemise all internal storage flows and curtailment. If generation differs from self-consumption plus exports, return to the [balance](5-bilancio.md#autoconsumo).

<a id="preparare-la-pianta-dxf"></a>
## Preparing the DXF plan

Choose **File > Export the plan as DXF…** or **DXF** on the bar. Enter a new name, then select **Coordinates** and **What goes in the plan**. The drawing follows the actual layout. An empty sub-field outline is insufficient for a module layout sheet. For an electrical handover, first check that connections, optimizers and inputs are resolved. The program can still produce geometry if it cannot reconstruct strings.

<a id="scegliere-il-riferimento-delle-coordinate"></a>
### Choosing the coordinate frame

**Local coordinates of the project (m)** places the site point at the origin with X east and Y true north. Choose this for a standalone detail of a canopy drawn in Meridiana. In CAD measure the distance between two columns and check the direction of the row relative to north.

**UTM coordinates of the site (m)** uses WGS 84 in the site zone and accounts for meridian convergence. For buildings spread along a plot check the zone, stated EPSG code and receiving survey units. If the origin matches but the far end diverges, check the rotation between grid north and true north before moving blocks.

**Coordinates of the file the buildings came from** uses the available drawing or IFC model frame. Choose it to overlay the layout on the original. If the option is disabled, read the reason. A building drawn directly may have no imported reference. Check the origin and anchor geometry in the correct project copy. Switching to local coordinates requires agreement with the recipient on placement.

The model is always 1:1 in its own units. A source drawing can use metres, centimetres or millimetres. Check `$INSUNITS` and measure between two known points. A 12 m side should measure 12,000 units in a millimetre drawing while the printed dimension remains in metres. If the error is a factor of a thousand, check insertion units in both drawings before applying a manual scale.

<a id="comporre-i-contenuti-del-disegno"></a>
### Selecting drawing content

All seven options start selected. For a CAD overlay keep only the required content. For installation sheets keep geometry, constraints and wiring together. Check each choice in the reopened file.

**Buildings, pitches, ridges and parapets** provides the architectural reference. On hipped roofs check ridges, hips, valleys and pitch directions. On a canopy check columns and beams. If the recipient already has the base drawing, you can omit this part after verifying alignment.

**Obstacles and areas kept free** retains the obstructions and reserved areas. On a roof with rooflights and projecting plant, check positions, obstacle heights and clearances. A gap between modules without the corresponding outline might be mistaken for available space.

**Modules and sub-fields** exports the layout with blocks and attributes. If one roof carries modules of similar dimensions but different wattages, check the model and power of one block per type and the schedule count. An oblique projection may use an anonymous block with the type in its description. A projected rectangle alone cannot identify the product.

**Strings and optimizers** adds circuits. Trace an identifier from schedule to plan. For instance, `S03` corresponds to layer `FV-S03`. Turn it off to isolate the route and check that the associated terminals and optimizers disappear too. Turn it back on and compare module order with the diagram. With paired optimizers also check any devices serving just one module.

**Inverters and their inputs** records device and input assignments. For a plant with several identical units check the inverter and input numbers as well as the model. Without sheets, the input list accompanies the geometry in model space. A string without a valid input calls for an electrical design check before issuing wiring instructions.

**Main dimensions** adds dimensions in metres. Check an overall dimension and a local one with CAD tools. Native dimensions and leaders can be inspected in the drawing. After a geometry change regenerate the deliverables from the project to update the schedules too.

**A0 sheets with scales and space for an A4 title block** creates print layouts. Clear it to deliver just the unframed 1:1 model. Select it for a laid-out general plan, sectors, diagrams and schedules. Choose **Export**, wait for completion and inspect both model space and the requested layouts in CAD.

<a id="leggere-e-stampare-le-tavole"></a>
### Reading and printing sheets

Open `FV-A` for the general plan. For a small model without drawn strings this may be the only sheet if the overall scale suffices. On a site with widely spaced buildings locate the sector containing the roof to inspect and open the `FV-B` series, for example `FV-B01`. The layout view and connection diagram serve different purposes. Read the scale beside each view. The diagram is schematic and a break symbol shortens long strings. Use the schedule for the actual module count.

If tables or diagrams continue, follow references to `FV-C` sheets for additional schedules and `FV-D` for connections. Check the last string before the break and the first after it. Sheet count depends on extents, products, sectors and circuits. Sheet viewports reference the same model. Modules seen again in details do not count as additional units.

Reserve the lower right space for a portrait A4 title block. Print the layout on A0 at 100% with fit-to-page disabled. As a check, a 10 m line in a view labelled 1:100 should measure 100 mm on paper. If model measurements are correct but the print is reduced, check paper size, plot area and output scale before editing the drawing.

<a id="consegnare-il-modello-ifc"></a>
## Delivering the IFC model

Choose **File > Export the model as IFC4…** or **IFC4** on the bar. Choose content in the dialog filter before entering a new name. For a building modelled directly and a recipient without an architectural base, choose **IFC4, the whole model**. Check site, buildings and storeys, roof pitches, parapets, obstacles and modules in the viewer. Distinguish the simplified construction geometry of the PV model from the architect's details.

For a coordinator keeping discipline models separate, choose **IFC4, the plant alone**. The file retains the spatial reference for overlaying modules, canopy structures and the electrical system without duplicating buildings. Load it alongside the architectural model and check two distant corners on plan and a module's elevation above the roof in section. A vertical offset can escape detection in a top view alone.

For a single file retaining the original architecture, choose **IFC, the plant added to the architect's model it came from**. The source IFC and a valid import reference must be available. The program adds entities to a copy using the source schema. Use a different filename from the original. If the file moved, restore access to the original at the expected path. If it already contains the plant, start from the clean architectural model.

Reshaping buildings can invalidate the anchor. If flagged, re-establish the reference in a separate revision or agree on a standalone delivery and verify its positioning. For a rotated model check north and orientation as well. The DXF filter in the same dialog opens the options for a two-dimensional plan. IFC and DXF can use the available geometry even before an annual calculation. If the program reports that IfcOpenShell for IFC or ezdxf for DXF is missing, keep the project and use a workstation with the indicated component.

In the IFC4 file inspect a module as an `IfcSolarDevice`, its sub-field group, the string circuit and the inverter. Check product properties as well as object counts. A shape may be reused for many instances. An electrical inverter can be present without a physical location. Installation requires a drawing defining its position.

On a complex roof also check any auxiliary planes. IFC4 represents them as virtual `IfcAnnotation` references even before placement. A plane without modules is not an additional slab. To check panel quantities, filter solar device instances and compare them with modules laid, including any still outside strings. Exchange properties do not guarantee native parametric families in the receiving application.

<a id="trasferire-la-variante-fotovoltaica-in-json"></a>
### Transferring the PV variant as JSON

To exchange data for the active configuration choose **File > Export the PV variant (JSON)…**. Specify a new `.json` file. The exporter rejects an existing destination. Check the variant identifier, site coordinates and time zone, module models, mounting tables, modules and DC connections in the receiving application. If placement cannot be resolved, check the specified sub-field, component dimensions and rated power before retrying.

The JSON describes one variant. For a returned wiring proposal follow the [PV variant exchange procedure](README.md#esportazione-della-variante-fv). Retain the native project for the other alternatives, working data and further design work. Review the location data included in the file before sharing it.

<a id="ambito-del-profilo-normativo"></a>
## Scope of the regulatory profile

The regulatory profile is saved in the project and is separate from the professional profile signing the report. Changing language or signatory does not change calculations. Earlier project formats use Italy. The signature controls do not select a regulatory profile.

With the generic IEC profile, check the scope notice. The document covers physical calculations and declared data and leaves local obligations and regulatory compliance unassessed. Electrical checks cover known physical data. Missing information cannot constitute a pass. Manual strings and declared equipment data are required.

Geometry, sun, shading, simulation, storage and the common financial calculations remain available. Without explicit consumption the profile uses zero. It distributes declared totals uniformly over actual hours and retains imported hourly readings. It uses a single `ALL` band and defaults to UTC without an explicit time zone. It adds no national holidays or fire safety distances.

Unspecified prices and costs are zero. Enter bill and quotation data before judging the investment. CER, TRASE, national grants and deductions do not apply even if stored. IEC references are bibliographical. The report neither certifies compliance nor authorises construction. Local obligations require a separate assessment.

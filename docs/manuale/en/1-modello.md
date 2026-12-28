<a id="1-modellazione"></a>
# 1. Modelling

Before filling a roof, identify the plane that will support the modules. In **Modelling**, build the structure, check the levels and distinguish usable surfaces from obstructions. Switch to **Plant** to outline the sub-fields and lay out the rows. If a row appears to cross a ridge, return to the model and check the roof pitch before reducing the module count.

For a new survey, start with the site and a check dimension. If you receive a model, begin with the import preview and check the roof position against the survey. Use a separate file to try changes to the building. Variants within a project share buildings and obstacles.

<a id="verifiche-e-disposizione-dei-pannelli"></a>
## Checks and panel layout

Use **View > Side by side** to draw on the plan while checking the location of the selection in 3D. Ctrl+Shift+2 expands the plan, Ctrl+Shift+3 the 3D view. Repeat the command to restore both views. If you lose the model while zooming, move the pointer into the affected view and press F to frame the selection. Clear the selection and repeat to fit everything. If the menu bar is hidden, press Alt to reveal it. **Small buttons on two rows** reduces the width of the toolbar groups. Find any groups that still do not fit under **More**.

Choose **Select** (V), click the object and read the **Properties** heading (Ctrl+P). When you switch between objects with the same fields, the page retains its scroll position. Check the name before typing. The help pane explains the active field. F1 opens **Help on this field**. The tool keys shown here are the defaults. Change them in **File > Settings > Keyboard**. When editing a field, finish or cancel the edit before pressing a tool key.

**Checks** (Ctrl+J) initially opens in **Plant**. Click a status bar count to reach the first item at that level. For a particular object, use its error or warning symbol on the plan, in 3D or in the plant panel. This keeps the current phase and opens the panel until the next phase change. Use the tab command or its close button for a lasting choice. Ctrl+Shift+M takes you to the checks. Read the item before using **Fix the check in hand** (Ctrl+.) to apply the available fix.

Meridiana remembers preferences by phase and layouts by window shape. **Project** and **Properties** appear again on startup. Windows already open keep their own arrangements. If only the drawing is visible, try Ctrl+0. Ctrl+Shift+0 restores the default layout.

<a id="il-sito"></a>
## The site

The site fixes the drawing origin and the location used for solar position and weather. In **File > New**, enter a town, address, coordinates or map link. Suggestions as you type come from the included ISTAT municipalities and recent projects on this computer. **Search** sends the address query to OpenStreetMap's Nominatim when allowed. For an industrial building, check the marker against the building itself. The town centre and even the vehicle entrance may be some distance from the roof.

Recognised formats include decimal degrees, degrees and decimal minutes, degrees with minutes and seconds, Google Maps, OpenStreetMap and Apple links, WGS84 or ED50 UTM and Gauss-Boaga Roma40. Compare the detected format and datum below the field with the survey title block. If the entry is ambiguous, correct the detail flagged. If the position looks plausible but offset, check the coordinate system too. You can pick the point on the map. Press **Create and draw** after this check. Finish relocating the site before drawing, while you can still change the origin.

Open **Optional project data** to record what you already know. Each row has a tip explaining how its value is used. Clear a voltage or power field or enter zero to mark it as unspecified. In the Italian profile the voltage guides the proposed connection rule. These fields do not affect solar position or weather.

In the site properties, read the country and the applied **Regulatory profile**. **Automatic** uses coordinates and offline boundaries. At sea or in a country without a profile, the program uses **Standard**. Pay particular attention along coasts and borders. An explicit choice stays fixed if the site moves. When reopening an older project, check its saved profile. **The designer's profile…** in the **File** menu identifies the report signatory separately. For Italy, check the region inferred from the address, particularly for the Lombardy version of the checks.

For Poland, enter the applicable building regime. If you select the 2026 regulation, enter the declared roof sector dimensions and DC shutdown method. In **Checks**, distinguish numerical comparisons with paragraph references from outstanding documentary checks. Retrieve any missing dimension from the design drawings.

Select the applicable regime in site properties. Each country profile covers only the cases studied. The Austrian building rules cover Vienna and the German ones Bavaria. For Belgium, France, the Netherlands, Portugal, the United Kingdom, Spain and Switzerland read the scope before choosing. An address alone does not determine applicability.

For an industrial roof in Spain, declare the type of work and review the exemptions. If array measurements appear, obtain them from the plan and enter them in the properties. Leave unknown values unset. Open the row in Checks, read the reference and distinguish binding limits from recommendations. The result only concerns the declared data. Document the grid connection, sales terms and incentives separately.

<a id="cartografia-e-riservatezza"></a>
### Maps and privacy

For a local survey, enable **Reserved project**. Address lookup and attachments used by Meridio stay on the computer. In **New** and in the site properties you can allow maps and PVGIS separately, withdraw either permission and save. The map provider receives the area in view and the zoom level. PVGIS receives the coordinates. Turning project privacy off restores the general preferences, including external address lookup.

Check **File > Settings > Privacy** for services disabled across all projects. Project permission cannot turn them back on. Check MCP access separately, as an authorised assistant may transmit data it reads from the project. If tiles are missing, read the reason on the plan before changing source under **Background**. Reuse available data, choose another map or select **None** to clear the background and its warnings. **Map on the ground** uses cached map imagery in 3D. Check levels against an independent survey.

<a id="mettere-in-scala-una-planimetria"></a>
### Scaling a site plan

For this example, start with a dimensioned PDF. You need a known length, a north reference and a point you can also identify on the plan. Choose a long line with clear endpoints. Reserve a second dimension, preferably across the first, as a check. An eave in plan and the sloping length of a roof pitch represent different measurements.

1. Frame the area and choose **Background > Import an image or PDF…**. You can use PNG or JPEG. The first PDF page is read as an image. If the drawing is on another page or the PDF reader is unavailable, prepare an image of the sheet. The sheet initially appears centred in the view at a provisional width.
2. In the image menu choose **In scale with two points…**. Click both endpoints on the sheet, even if the line is diagonal, then enter the true distance in metres. The first point stays fixed as the whole sheet changes scale. Coincident points and non-positive distances are rejected.
3. Use **Rotate…** to correct orientation. A positive angle turns the sheet anticlockwise about its centre. With **Move with two points…**, pick the reference on the image first, then its destination. Translate last because rotation can move the reference.
4. Adjust **Transparency**, toggle **Show** and measure the second dimension with D. If the first point matches but the error grows with distance, check units and angle. If only one direction agrees, look for distortion in the scan. Uniform scaling cannot correct perspective. Obtain a consistent base before tracing.

The image stays in the project. Hide it to inspect the linework by itself. To discard it, use **Remove** on the correct image. If you calibrated the wrong sheet, undo the transformation before continuing. Outlines already traced are independent objects.

<a id="passo-delle-file-dal-sole"></a>
### Row pitch from the sun

To compare two layouts on the same flat roof, keep the building, obstacles, module and tilt unchanged. In **Plant**, select the sub-field with tilted rows, open **Row pitch** and choose **From the sun**. Change the design window in just one variant. Read the calculated pitch and count the complete rows that fit. Even a shorter pitch may leave too little room for an extra row.

<a id="giorno-e-ore-del-sottocampo"></a>
#### Day and hours of the sub-field

The initial **Project default** is 21 December from 10 to 14 in apparent solar time, sampled every 10 minutes. Editing the day or hours sets a local window. **Use for all sub-fields** replaces the default and clears individual windows in one undoable step. If you meant to change only the south roof, undo immediately and edit just that sub-field.

At a site in northern Italy, moving the date towards the equinox may reduce the pitch. Recalculate **Production** and compare row shading under **Losses**. The window controls geometric spacing and the obstacle shade filter. Shading can still occur at other times of year.

<a id="connessione-e-obblighi"></a>
### Connection and obligations

In the Italian profile, open **Connection and obligations**. With automatic selection by power, compare the proposed voltage level with the connection offer. If they differ, enter the documented level. For **Minimum renewable capacity**, check the work category, public building status, footprints included and regional data. A building duplicated during import can distort the area even before modules are counted.

Enter **Contracted power**, **Floor area of the premises**, **Premises** and special risk conditions from the relevant records. In [Checks](verifiche.md), identify the data behind the result on designer qualifications and any assumptions made for missing entries. Verify a precautionary note based on missing data before using it in the report.
<a id="gli-edifici"></a>
## The buildings

To trace a workshop at an angle to north, choose **Building** (B). Click the outside corners in sequence, including the re-entrant corners. Watch the length, direction and area as you go. Close on the first point or right-click and choose **Close the outline** after at least three vertices. Backspace removes the last point and Esc cancels the drawing. If a side cuts across the yard, return to the last reliable corner before closing. Check the selected footprint and the volume in 3D.

For a rectangular bay, enable **Rectangle by three clicks** (R) in the drawing tool. Click a corner, then the end of the reference side, then set the depth on the required side of that line. If you know the length, point in the required direction, type the distance and press Enter. To adjust the direction of the first side, go back and correct that side before the third click.

<a id="guide-e-misure-di-controllo"></a>
### Guides and check measurements

In **Precision**, use F3 for snaps and F8 for orthogonal drawing. The initial axes are east and north. Once the first side is drawn, orthogonal directions follow it. Follow polar guides, extensions, parallels, perpendiculars and intersections. Shift holds the direction and Ctrl frees the pointer. When references crowd together during a measurement, Shift+right-click and choose a snap such as **Midpoint** for the next point. Check the marker before clicking. To work along a skewed façade, press A for **Align the view to a side…** and click the highlighted side. N restores north up. The building keeps its orientation. To check a survey marker, right-click the point, open **Coordinates of this point** and copy local, UTM, geographic or decimal GIS coordinates. Compare values in the same system.

In **Measure** (D), choose **Distance**, click one corner and double-click the other to finish. For a route around a plant room, click each bend and press Enter. Read the individual spans and the total at the end. On the plan, return to the first point to close the polygon and read its area. For a level difference, choose **Height** in 3D, pick the foot and move up the constrained vertical. Compare snapped endpoints. A free point on a pitch may give an approximate measurement.

You can start on the plan and finish in 3D. Distinguish the projection from the length along the slope. A fine halo keeps the line visible against the background. Text follows the line and in 3D sits on the visible portion if there is room. Change the view if a solid obscures it. Return to **Select** to click a dimension, Shift-click to add measurements, copy with Ctrl+C or remove with Delete. A click with the ruler still active adds a point. **Remove all measurements** clears the drawing. Record useful measurements before closing as the project does not store them.

<a id="tetto"></a>
### Roof

Select the building, set **Eave height** and open **Roof > Type**. On a **Flat** roof, enter a parapet height only if it runs around the whole perimeter at that height. The parapet casts shade on the inner rows. For a raised section along just one side, model an obstacle of the actual extent. Check in section that the level corresponds to the finished surface.

For a **Mono-pitch** shelter, use **Pick on the plan** and click the low side. Under **Covering**, check the material and the suggested slope for tiles, pantiles, sheet metal or panels. Enter the surveyed **Slope** in the appropriate degree or percentage field. Check the resulting high edge in section. Check the option to keep the ridge height when changing slope. With a fixed ridge the eave moves, while a fixed eave allows the ridge to move. If the fall is reversed, check the low side.

For an L-shaped building, choose **Gable** and hover over the building to see the ridges on the plan. Check the proposed gable ends at the tips of the wings. **Hip** starts with no gable ends. Each **Eave** generates a pitch with the common slope. A **Gable end** extends the wall up to the roof. Toggle the numbered side or use **Pick on the plan**. If you know the high point, enter **Ridge height** and read the derived slope. Watch where hips and valleys meet. At a recess, a side that cannot form a gable end remains an eave and the panel explains why. If the outline crosses itself, correct it before assessing a roof that has stayed flat.

For projects predating format 9 with irregular footprints, check the opening notice. The roof now follows the outline and each sub-field is initially assigned to the pitch under its centre. Check both ends of long rows.

<a id="colmi-decentrati-e-falde-libere"></a>
### Offset ridges and free pitches

For two slopes with different runs, use **Ridge** (C, in the **Pitch** menu). Click the start within the building, set a level above the eave and trace the ridge where the section shows it. The midpoint triangle and dashed perpendicular help with a centred ridge. For an offset ridge, snap to the survey reference instead. On an L, include the bend and press Enter to finish. If the segments cannot define the pitches, correct the last point with Backspace or construct each plane separately.

For a stepped roof, choose **Pitches drawn by hand**. Use **Pitch** (P) to close each outline within the building. Set the eave side, level and slope or ridge for each one. Compare the indicated depth with the surveyed transverse distance. **Swap eave and ridge** corrects a plane facing the wrong way. If two pitches must meet, enable **Join the pitches into one roof** and check the resulting levels along the shared edge. For a genuine change in level keep planes separate where they should not meet.

With **Select**, choose the building and drag a ridge point on the plan. To change its level, click the vertex in 3D or drag vertically. The dimension follows the drag and a dashed preview appears on the plan. Use Ctrl or Shift to select several vertices. An absolute level brings them to the same elevation. A signed value applies the same offset and preserves differences. If a sloping ridge becomes horizontal when you raise it, undo and use an offset.

The first direct edit of an automatic ridge can convert the roof to joined manual pitches. If the vertices are not coplanar, check how many parts the panel reports and which one carries the sub-field. Moving a corner on a flat roof can tilt the entire plane. **Make it level** returns the corners to eave height. Use **Make it pitched** in the context menu to form separate pitches. If vertices are missing, turn the section box off.

Where two edges should share an endpoint, open the menu at the vertex to retain, choose **Weld with…** and pick the second one. The second moves to the first in plan and elevation. **Part** retains the position and allows separate edits. If a level change folded a pitch and the survey confirms a single plane, **Back on one plane** removes individual levels on the folded part. Check the resulting eave and slope. For a uniform vertical offset combine **Choose all the corners** and **Raise or lower by…**.

<a id="schiene-dasino-e-locali-tecnici"></a>
### Saddle-backed bands and plant rooms

For a workshop with repeated bays, choose **Saddle-backed bands**. Set **Ridge of the bands** and **Direction of the bands** relative to north. To take the direction from the survey, use **Trace on the plan** and click two points along the same bay. Enter the band width and slope, channel width and depth below adjacent edges. Use **Offset of the pattern** to align the first channel with the survey. If the first matches but the last drifts, correct the widths or bearing. Each band creates two pitches and each channel one. Check the count and edge cuts before creating multiple areas.

For rooftop services, use B to draw a second building wholly inside the first. Meridiana creates a plant room. Check **Stands on**, **Base height** and the eave, particularly on a slope. Moving the main building carries the room with it and its footprint excludes modules below. **Part of** groups bodies under a common name and fire data. If the room appears to rise from the ground, correct its support and check for a projecting outline.

<a id="edificio-da-modello"></a>
### Building from a template

In **Draw > Building from a template…**, also available from **Template**, choose a rectangle, L, T, U or trapezoid. For a U-shaped warehouse, set the outer dimensions and recess while watching the preview. Adjust rotation until the yard opens in the right direction. Press **Place it on the plan** and click the intended south-west corner. Check the yard width and wing lengths under **Sides**. For an asymmetric opening, adjust the individual side before defining the roof.

<a id="dal-modello-dellarchitetto-ifc"></a>
### From the architect's model (IFC)

Open **File > Import an IFC model…** or **From IFC** in the **Building** menu. For a complex with a workshop, walkways and services, have the IFC2X3 or IFC4 `.ifc` or `.ifczip` file, a reference plan, north direction and at least one known level ready. Follow progress on the jobs bar. You can cancel reading. If the process reaches its time or memory limit, request a smaller export with the relevant roofs, structures and obstructions. A services-only file may supply no building. For a `.rvt` file the dialog can identify the Revit version and explain how to obtain an IFC. It cannot read Revit geometry directly.

1. Review the bodies, roof planes, obstacles, approximations and omissions. Where roofs are missing, the reader may reconstruct them from slabs or walls. Compare the resulting height with the section. Mistaking an internal slab for a terrace would affect every subsequent level.
2. If STEP geometry references are missing, identify which parts were skipped. If the geometry cannot be displayed, the preview explains the problem and blocks import. Even when you can continue, defer layout on the affected surface until you have checked the gaps.
3. For an initial review, choose only roofs and what stands on them. To follow complex machinery, choose one body per group, or one per element to distinguish adjacent obstructions. Filter by building, services or both. Where available, restrict storeys and drag a rectangle on the preview to isolate the area of interest. Check elements with no storey assignment too.
4. For shading, choose outlines with heights, geometry above the modules within the offered distances or the whole model. A projecting canopy or suspended machine may admit light underneath. Assess whether a solid outline represents the situation. The full model takes longer to compute. Check terrain display separately, particularly when a large extent makes the building appear tiny in the frame.

<a id="posizionare-e-controllare-un-ifc"></a>
### Placing and checking an IFC model

Under **Where the buildings go**, for a georeferenced file compare the proposed location with the site. Keep the site and use model coordinates or, when offered, move the site to the model. If map conversion and **TrueNorth** disagree, compare the file's Y axis with survey north before choosing. A sample address or sample coordinates in the model are unreliable. Without trustworthy references, use the site origin or manual placement.

Press **Add the model**. For manual placement, follow the preview outline on the plan. Bring it to a known corner, hold Ctrl to avoid unwanted snaps and use R or Shift with the wheel to orient it. For numerical placement press C and check the selected system, whether UTM, latitude and longitude or local coordinates. If the indicated distance is excessive, check system, units and origin. Click to place or press Esc to cancel. A red overlap preview calls for a decision on whether to replace a preliminary survey, place a body alongside it or keep both. If uncertain, return to placement.

After placement, check two widely separated corners, eaves, parapets, base levels and the ground at the foot of the building. Compare basements and absolute elevations with the reconstructed zero. Allow the detailed 3D geometry to load. Derived support planes and obstructions may be hidden beneath the original geometry to avoid drawing them twice. Still check exclusions on the plan and the initially empty auxiliary areas. Ctrl+Z undoes the import in one step.

Rename the imported model with F2 in the tree. If a body is missing from the main list, expand **Other bodies** before repeating the import. If a complex arrived as many bodies, **The bodies of the model are one building** groups them under the selected one. Before correcting just one body, check **Moves with the imported model**. Clear it to move that body independently and check alignment afterwards. When returning the work via **File > Export the model as IFC4…**, distinguish the whole model, the plant alone and adding to the source file when available. Preserve the original. Check coordinate system, module identifiers and strings. Auxiliary planes are virtual references. Exported properties do not automatically create native families in the BIM software.

To identify a suspended machine that appears to touch the roof, enable **IFC properties** on the 3D toolbar once the model geometry is available. Click the machine and compare the title and properties with the expected element. If you select cladding in front of it, move the cut or change viewpoint. Esc clears the selection. Switch inspection off to resume editing project objects. If the panel requests another import, retrieve the source file before attributing properties to the element.

<a id="riprendere-un-progetto-pvsyst"></a>
### Starting from a PVsyst project

Keep the `.PRJ` project and its variant files, for example `.VC0` and `.VC1`, in the same folder. Choose **File > Import a PVsyst project…** (Ctrl+I), select the project and check the selected variants. If the list is empty, check names and folder. Press **Read the variants**. Repeat after any selection change. Compare the site, orientations, arrays and components in the preview with the variant you intend to use. Review data marked as read, approximated, not imported or missing before choosing **Create the project**. Check any imported scene on the plan, then module count, inverters and losses. To bring in just a datasheet, use the [catalogue](2-impianto.md#il-catalogo-dei-prodotti).

<a id="lati"></a>
### Sides

To extend a rectangular body, select the outline and change the length in **Sides** or double-click the dimension on the plan. The endpoint and the following part move together. To set the whole façade back, drag the side parallel to itself, type the offset and press Enter. Check the adjacent corners. If the outline would vanish or cross itself, reduce the offset or first adjust the vertex that limits the change.

To add a recess, right-click the side and choose **Add vertices on this side**. Insert one at the indicated point or divide the side into two, three or four equal parts. Drag vertices to survey references, holding Ctrl for free movement. After tracing, use **Square the corners** (Q) on near-right angles. Check the diagonal and any intentional chamfers. If squaring altered them, undo and correct individual points.

<a id="spostare-e-ruotare"></a>
### Moving and rotating

With **Move** (M), take the selected object or click the one to move. Pick a base point and its destination. Check the preview before the second click. To translate along a direction, point, type the distance and press Enter. Tab switches to bearing from north. You can also enter east and north components separated by a semicolon. The normal step is one metre. Ctrl allows free movement. For fine adjustment the arrows move 10 cm, Shift one metre and Ctrl one centimetre, following screen directions even on a rotated plan.

Within **Move**, press R for **Rotate**. Rotation is about the centre unless you set a base point first. Move in 5° steps, hold Ctrl for fine adjustment or Shift for quarter turns, or type the angle. Outside the command R returns to rectangle drawing. Drag the centre handle to move or the northernmost handle to rotate. In 3D use the east and north arrows, XY handle or ring. Typing a digit opens a field by the handle. Esc cancels the preview, then leaves the tool.

To copy, hold Alt at the final click or release, including in 3D. On the plan you can press C during a move. Check the tree for the original and inspect what the copy contains. Moving a building carries its free pitches, exclusions and sub-fields with it. Check other variants. A sub-field rotates in its roof plane even on the plan, taking any explicit azimuth with it. If it would leave the pitch, change the pivot or reduce the angle.

To replicate a layout on the opposite slope, use **Copy** and **Paste** from the sub-field context menu. Follow the preview, check the support name and click the destination. Esc cancels placement. A similar plane can retain manual rows while a different slope can require a new arrangement. Strings are not copied. If part of the area would project beyond the roof, bring the whole outline inside before confirming. To transfer the original use **Cut** and check the remaining connections in the source area.

<a id="prevenzione-incendi"></a>
### Fire brigade

In the Italian profile, complete **Fire brigade** on the building concerned. Search by number or keyword, for example the Italian list entry for garages. Compare the displayed description, threshold and page with the project records. Meridiana enables the control flag and offers the relevant **Category** entries, selecting the only one when unique. If several are possible, you need the activity details. **No activity subject to control** clears the category too. In projects predating format 24, **Subject, activity not specified** retains the flag for completion.

In **Checks**, review the notes for the report. On the plan inspect setbacks, groups, corridors and space around openings and equipment. Distinguish roof-mounted and integrated installations. The roof menu lets you add fire-brigade bands as obstacles on this roof or all relevant roofs. Check the scope first, then inspect the exclusions created. **Fire-resistant roof slab** records the declared condition. Underlying compartment walls do not appear automatically. Where a strip must remain clear, trace it from the drawing as an explicit exclusion. Isolation, signage and documentation require checks outside the drawing.

<a id="controllo-in-3d-e-sezioni"></a>
### 3D inspection and sections

To inspect a walkway above a row, open **File > Settings > Navigation** and read the gestures for the active style. In CAD style, drag with the middle button to pan and use the middle and left buttons together to orbit. Zoom with the wheel. Click a cube face for a straight-on view or an edge or corner for an oblique view. Hover highlights the region while keeping its name legible. Double-click to fit the drawing.

The view controls beside the cube include **Go to Home**, **Parallel projection**, **Fit to the drawing** and **Set this view as Home**, followed by section and zoom controls. Pin an oblique view to recall it with Home. Enable parallel projection to compare alignments and check that the button stays pressed. In a narrow view look below the cube and scroll the bar horizontally.

Enable **Section box** on the toolbar or with Ctrl+Shift+X. Bring the faces in with the six handles until the cut passes through the walkway and modules. Orbit to regain a dimmed handle. For an oblique bay, activate box rotation and drag in the view. Before dragging, choose the axis with X, Y or Z. If you know the angle, enter it and press Enter. **Look at section** turns the view towards the cut and **Return to previous view** restores the framing.

With IFC geometry visible, choose **Align to edge or face**. For an elevation, select the face and check the suggested side in the preview. Use **Place at point** to put the cut on the surface or **Orient only** to change direction without requesting placement. For a beam, choose the edge and axis. Use **Invert** if the direction is reversed. Confirm the position and inspect the handles on the new axes. With the box active in the 3D view, Ctrl+Z and Ctrl+Y act on section history.

Esc cancels the current gesture. **Reset section box** (Ctrl+Shift+Y) restores the original bounds and orientation. Turn sectioning off to see the entire terrain, buildings, IFC geometry, modules and map. If an obstacle is missing only in section, check the cut before drawing it again.

<a id="pensiline-per-parcheggi"></a>
### Parking canopies

In **Draw > Parking canopy…** start with bay dimensions and spaces per row. Choose one row with a single slope for a boundary strip or two back-to-back rows for a central island. Set clear height, slope and rotation. Compare cantilever columns on one line with columns on two lines. Enter the columns per line or check the proposal. Check the access side in the preview and inspect the beams and columns relative to the traffic lanes in 3D.

If the module grid is known, use **Insert modules** and choose the product, orientation and rows. If the grid exceeds the space inside the margins, reduce the rows or change orientation. To establish the footprint first, place the bare structure on the plan and switch to **Plant**. Right-click the canopy on the plan or in 3D, choose **Modules on a canopy…**, check the name and choose **Along the slope** or **Across the slope**. Set the module gap, overhang **Beyond the structure** and **Free edge**, then confirm. Inspect the sub-field on each slope and both aspects before proposing strings. Beams and columns contribute to shading and appear in the report and IFC. Structural sizing is outside the calculation.

<a id="terreno-e-tavoli-fissi"></a>
### Ground and fixed racks

For an open plot, distinguish a boundary to fill from a predefined run of structures. For the former, draw a ground area in **Plant** and choose [the mounting](#montaggio). For the latter, open **Draw > Fixed ground racks…**. Start with one rack, use **Choose module…** and set orientation, modules per row, rows along the slope and gaps. Check width and depth in the preview. Changing orientation swaps the effective dimensions and may put the last rack outside the plot.

Click the low edge elevation to raise or lower the whole rack. Edit the high edge to keep the low edge fixed and change the slope. Set azimuth and increase **Number of racks** beyond one to enable **Row pitch**. If adding rows causes overlap, read the minimum displayed and increase pitch. The preview retains the last valid arrangement until corrected. Choose whether to **Insert modules**, confirm and place the group.

For a revision, select the group and use **Edit fixed ground racks…**. Check the count and pitch retained in older groups too, then both ends of the revised footprint and the low edge elevation. On sloping ground compare several sections with survey levels. Displaying IFC terrain does not guarantee that a regular run follows each change in level. Where sections need different elevations, model separate runs and check foundations and transitions externally.

<a id="il-sottocampo"></a>
## The sub-field

A sub-field ties a module model and rows to a surface. In **Plant**, first decide whether to retain a usable boundary or define the grid directly. With nothing selected, set the **Default layout** for future sub-fields. To reuse an existing solution, select the sample sub-field and choose **Use as defaults**. Check the first new placement, particularly when moving from roof to ground.

1. To occupy a specific part, use **Layout** (S). Draw around the intended module positions and check the preview before closing. The resulting outline fits the modules closely. Starting inside an existing area can add modules using its product and mounting. If the gesture would merge two separate areas, shorten it and work on one at a time.
2. To study alternatives, open the **Layout** menu or right-click the roof and choose **Area with automatic layout**. Close the empty boundary, select it and set the module, mounting, margins and optional target power. Press **Fill**. **Empty** removes the layout and keeps the boundary. On an automatic area with manually removed modules, **Fill** can restore them. On an already full area, read the reason beside the disabled command.
3. For a hip roof, choose **A sub-field on each pitch** from the roof menu. Check triangular surfaces where a complete table may not fit. If an area crosses two slopes, compare the indicated pitch with the section and use **Split on the ridge** when available. Check both parts and their orientations. If the menu offers **Leave the group**, separate the sub-field before moving it on its own.

For several empty areas grouped in one check, review the list before choosing **Fill all**. A single Ctrl+Z undoes the entire fill. Wait for the pending layout notice to clear. Figures shown in the meantime may describe the previous drawing. Read module count, Po,cc power, azimuth and tilt, then pitch, clear gap, limit angle and groups where present. If modules are missing, first check usable space and then [exclusions](#le-esclusioni).

<a id="piano-di-posa-ausiliario"></a>
### Auxiliary support plane

On an IFC surface the boundary may be correct while the reconstructed plane misses the brackets. Locate the auxiliary area reported on import or select an existing sub-field. Under **Auxiliary support plane**, enable **Use an independent placement plane**. Enter elevation at the area centre, plane tilt and azimuth from south, positive towards the west. A level measured on the low edge differs from the centre elevation. Derive the latter from the section before entering it.

Fill the area if empty and compare clearances at both edges in section. If one side penetrates the roof, check the azimuth sign, slope and vertical datum. The plane moves and rotates with the sub-field. Disabling it restores the original building and pitch references while retaining the parameters. The received model remains unchanged.

<a id="le-file-a-mano"></a>
### Rows by hand

To fill a narrow strip, use **Row of modules** (L). Click the start of the front edge and then its end, or type the length and press Enter. Check which side the row occupies. You can trace the line in reverse. In an existing layout the row uses the sub-field's module and mounting. Check the defaults for a first placement. A red row may remain in place even across a skylight. Undo or shorten it and check clearance on both sides.

To place a different product alongside, choose **Row > Row in a new area**. Set the module and mounting for new areas and start in clear space next to the first. Check for separate sub-fields in the tree. If the new run joins the previous one, undo and start farther away using the new area command. The first stays in place.

Click once to select a module and again on that same module to select the row. Alternatively right-click and choose **Select the row**. Drag the end square to lengthen or shorten the row or use the corresponding menu command. Move it with M, including in 3D, and check that it stays inside the area. **Add a row at the back** adds one pitch behind the last row. Read the selection before pressing Delete, as removing the row removes all its positions.

The first manual row edit retains the arrangement reached. Subsequent pitch changes do not automatically realign the rows. **Checks** flags clashes, margins, shading and, where applicable, groups and corridors. **Lay again automatically** asks for confirmation because it rebuilds the rows. Individual omissions remain where a corresponding position exists. Use Ctrl+Z if you lose a necessary correction. A new model of similar dimensions may allow automatic adaptation. If offered a choice between adapting and laying again, check which preserves alignment with the physical constraint.

<a id="correggere-singoli-moduli"></a>
### Adjusting individual modules

To clear access to a hatch, Shift-click the modules. Ctrl-click toggles a module in the selection. Drag left to right to include only fully enclosed objects, right to left to include anything touched. For an irregular hatch outline, hold the left button still before dragging freehand. The initial stroke determines the selection rule. To switch from panels to rows, right-click and choose **Select their rows**. Check the count and press Delete once. In the context menu distinguish removing modules from deleting the whole sub-field. To restore one position, right-click the gap and use **Add a module here**. Even beyond the end of a short row the command adds just one module if the area has space.

To turn one panel beside a chimney, use **Explode the row**. **Explode the rows** extends the operation to the sub-field. Positions become independent rows. For a single-module position, double-click or turn it by 90° and move it. For stacks and pairs, first check what a position contains. Identifiers preserve string and omission references where possible. Still inspect the electrical route after a geometry change, especially if you removed a module from the middle.

<a id="montaggio"></a>
### Mounting

Before changing **Mounting** on a wired plant, use **File > Save as a new revision** and check the surface. The proposal distinguishes ground, flat roof and sloping pitch. In the defaults, **Flat roof up to** controls the initial proposal while **Steepest pitch for tilted rows and east-west** limits available choices. If a mounting is missing, check the selected plane and measured slope before adjusting defaults. There is no elevation layout editor for vertical façades.

- **Coplanar on the pitch**. On a sheet metal roof choose portrait or landscape, fill and compare the fall in section with the eave. The surface determines the module plane. For a reversed fall check the roof first.
- **Integrated in the roof (BIPV)**. Outline the part that replaces the covering and select integrated mounting. Check joints and flush rows and read the specific checks. Record any sections mounted above the covering separately, even at the same slope.
- **Tilted rows, anchored**. On a roof terrace choose module tilt and azimuth. Clear **Automatic** for an explicit value and read the field convention, from south with west positive. Set pitch and compare the high edge with the next row in section. If the row faces elsewhere, check whether you entered a bearing measured from north.
- **Tilted rows, ballasted**. Keep the same geometry to compare a ballasted solution. Review space, shading and the module restraint warning in **Checks**. The drawing does not size the ballast or verify the slab.
- **East-west pairs**. On a suitable roof or on the ground, choose the mounting before using **Fill** or **Row of modules**. Check both arrows falling from the ridge, the aisle between pairs and the margins of both halves. The calculation uses the ridge gap and the aisle between pairs. To convert an existing single row, first change the sub-field mounting. Check that the electrical proposal separates the two aspects.
- **Ground-mounted rows**. Outline the plot outside building footprints, verify the ground reference and orient the first row. Set breaks between tables and check pitch in the narrowest part. If a roof mounting appears, look for a building beneath the area. For dimensioned structures use [fixed racks](#terreno-e-tavoli-fissi).
- **Canopy or carport**. Start with the [structure](#pensiline-per-parcheggi), verify the plane over each row of spaces and check that modules follow the support. To change parking capacity, edit the bays first, then recheck the flush rows.

<a id="moduli-per-tavola-in-altezza"></a>
### Modules per table, across

For a 2V table choose portrait modules and set **Modules per table, across** to two. This dimension runs across the row along the module plane. Set the gap along the slope. Compare sections before and after, since both depth and rise change and solar pitch may increase.

Use **Modules per table, along** to divide the row into repeating groups. Zero keeps continuous rows. Enter the **Between tables** gap and inspect the last table before an obstacle. If an entire group disappears, check the space for the complete group including joints. One spare position may be insufficient.

<a id="la-posa-dei-moduli"></a>
### Module placement

In **Module placement**, compare alignments on a trapezoidal automatic area. With **Aligned**, the initial choice, rows share a grid whose origin favours module count. Inspect the columns along the diagonal edge. With **Staggered by half a module** a row can gain space by shifting half a module relative to its neighbour. With **Free**, each row uses its own span and may stand farther apart than the pitch. Compare row ends and continuity of access as well as the total.

An older sub-field marked **As it was saved** retains its arrangement until you change mode. Check manually omitted positions, which stay excluded where the new grid repeats a module. If alignment is unavailable, check for manual rows before deciding whether to lay out again.

<a id="potenza-richiesta"></a>
#### Power asked

Set **Power asked** in kWp to approach a target, which the result may exceed. For example, 45 kWp divided by 475 W per module gives about 94.7. With enough space and single positions, 95 modules give the nearest value, rounded to 45.13 kWp. A tie favours the lower value. For a strict project cap, check the result and reduce the target if necessary. Zero uses the available space.

Choose where to take rows from. Start at the eave or ridge to keep the opposite side clear. The least-shaded option compares contiguous groups, allowing a partial last row and favouring the front in a tie. It estimates obstacle shadows in the design window and on the same day extended by two hours at either end. Then check the year in **Production**. Tables and modules at a single position stay together. Manual omissions do not count. If short of space, read the maximum capacity and the shortfall.

<a id="distanze-e-margini"></a>
### Gaps and margins

Open **Gaps and margins** and identify the endpoints of the distance to change. Ordinary starting values are 2 cm between modules, 2 cm between flush rows, 0.5 m from the area edge and 0.3 m between tables. Check the actual sub-field values as project defaults may differ. If the profile applies additional strips or corridors, review [Fire brigade](#prevenzione-incendi) before reducing the margin.

<a id="dal-bordo-dellarea"></a>
#### From the edge of the area

**From the edge of the area** reserves space inside the usable polygon. **From the perimeter of the roof** refers to the roof boundary. For adjacent sub-fields check the internal boundary and the distance from the eaves separately. If you drew modules directly, the outline follows the grid and the internal margin has no effect. If the perimeter setback consumes the area, check the shape and units before changing the constraint.

<a id="tra-le-file"></a>
#### Between rows

On flush mountings **Between rows** is the gap between successive rows. Distinguish it from the joint between modules on the same table. On manual rows, module and row gaps can move the selected modules or all modules if none are selected. Check the selection before confirming. Margins and table divisions apply to new rows or on relaying, depending on the outline type.

<a id="passo-delle-file"></a>
### Row pitch

For individual tilted or ground rows, read the distance between corresponding points on successive rows in section. Pitch includes projected depth and clear gap. With **From the sun** the gap depends on rise, orientation and [day and hours](#giorno-e-ore-del-sottocampo). With **Given pitch**, enter the design spacing. If it is less than the depth, the calculated gap stops at zero. Compare actual and requested pitch.

With **Ground cover ratio** (GCR), the program divides the table dimension along the slope, including gaps, by the specified ratio. The initial value is 0.5. Check the limit angle after each change. Avoid deriving this ratio by dividing total module area by the entire site area, which includes roads and exclusions.

<a id="fuori-dalle-ombre-degli-ostacoli"></a>
### Out of the obstacles' shadows

With a bank of chimneys to the south, record the initial count and enable **Out of the obstacles' shadows** on an automatic area. Compare the gap created behind the chimneys for the design window and the number of modules lost. On manual rows, read the warnings and adjust the affected positions. If **Checks** suggests the filter, compare annual energy with and without those modules too. A lower percentage loss can coincide with lower total energy.

<a id="le-esclusioni"></a>
## The exclusions

With **Exclusion** (X), trace a skylight, smoke vent, opening, machine or access route. Choose the kind in properties and set extra clearance from the outline. For a flush walkway without raised parts check that height is zero. For a chimney enter the height measured above the roof. Suggested heights by type are indicative. Inspect the clear strip on the plan and the solid in 3D. Tracing an enlarged outline and adding the same clearance again needlessly reduces usable area.

For a suspended duct enter the top as **Height** and the underside as **Base height**, both relative to the roof or ground. Dashes identify the raised obstacle. Light can pass underneath while the footprint remains excluded from layout. If the base reaches or exceeds the top, the solid disappears and casts no shadow. Correct the levels before interpreting the map.

<a id="oggetti-puntuali-e-lineari"></a>
### Individual and linear objects

To represent a row of trees or a fence, open **Draw > 3D object…** (O). Choose the type and check in properties whether it contributes to shading. With **Choose and place**, click the intended ground or roof on the plan or in 3D. Each click on the plan places a copy. Finish with Esc. Set height, crown or body dimensions and rotation using the fields available. A person gives scale to the scene and casts no calculated shadow. For a neighbouring building with several heights, model its actual bodies and roofs instead.

For regularly spaced trees choose **Along a line**, set **Step** and consider **Turn along the line**. Click the start and end and check the last instance. For an irregular cluster choose **Small family**, set **Radius** and **Variation** and click at its centre. Where individual positions have been surveyed, place them one by one. Fences, hedges and walkways follow the drawn line. Click each change of direction and finish the path. Check thickness and the shadow from each segment, particularly at corners. If access must also stay clear, check the reserved area in the layout and draw any missing exclusion without duplicating the shading volume.

<a id="leggere-la-mappa-di-irraggiamento"></a>
### Reading the sun map

To distinguish chimney shade from that of the neighbouring building, set a date and time in the sun controls and watch the shadow move across the roof. Open the calendar from the date and adjust the local clock slider or play the day from dawn to sunset. Pause when the shadow reaches the edge of interest. Returning to the design day selects solar noon for the general window. Check any individual sub-field windows. Then enable **Sun map** (I) from **View** or **Analysis** in **Modelling** and **Plant**. Read the shared legend for the plan and 3D. Hover over the same roof or module location and compare obstacle loss, annual irradiation and sunshine hours for the selected day. Units change with the quantity.

After an edit the previous map may remain dimmed until the new result arrives. Wait before moving a row. A surface omitted for lack of memory cannot be treated as loss-free. If an area appears clipped only in 3D, turn the section box off. Switch the map off to recover the [string colours](2-impianto.md#sulla-pianta). Local irradiation loss and electrical string loss are assessed in different phases.

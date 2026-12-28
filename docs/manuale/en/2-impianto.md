<a id="2-impianto"></a>
# 2. Plant

In **Plant**, start with the modules actually laid out. For a school with a main roof, a gym facing a different direction and a canopy, first check each [sub-field](1-modello.md#il-sottocampo). Then choose the components, assign strings to inputs and inspect the connections on the plan. A change to the row layout can leave modules disconnected even when the total kWp matches the target.

Distinguish a module outside a string from a string without an input. In the first case the module has no place in a connection sequence. In the second the sequence exists and you can recover it by assigning a destination. Resolve both before calculating. **A disconnected module contributes no production**, even though it takes up space and can cast shade. Keep a variant with the original wiring to assess the effect of changes.

<a id="il-pannello-di-destra"></a>
## The panel on the right

Press Ctrl+2. Read the summary for installed peak power with module and string counts, AC power with inverter count, and DC/AC ratio with inputs used. Select a sub-field and then a string. The heading identifies the current object. In a narrow window the selection figure may replace an overall figure. Hover over the column for the details. If a disconnection warning appears, note both the count and the power affected. Clipped energy requires a calculation result.

Open **Modules**, **Inverter** or **Storage** according to the value to edit. Click the heading again to collapse the section. In **Modules**, with no sub-field selected, you are defining the **Default layout**. To correct an existing roof pitch, click its area and verify the name before changing the module or orientation. To add a row of a different product alongside, use **Row in a new area** as described in [Rows by hand](1-modello.md#le-file-a-mano).

<a id="quote-nella-scheda-moduli"></a>
### Dimensions in the Modules panel

Compare the typical plan and section. The bottom row on the plan corresponds to the left row in section. Arrows point downhill, starting on opposite sides of the ridge for east-west pairs. A single row appears on its own. For many rows the diagram shows a pair to explain their relationship. Read the overall count on the sub-field.

Hover over a dimension to highlight its span. Check the end marks even when the figure sits on an extension line. Click an editable dimension, type in the displayed unit and press Enter. Esc keeps the previous value. Dimmed figures are results. To increase a clear gap shown as a result, edit the controlling parameter, for example [row pitch](1-modello.md#passo-delle-file). Check the new section and footprint.

<a id="prodotti-del-progetto-e-dei-sottocampi"></a>
### Project and sub-field products

In **Products**, use the **Module**, **Inverter** or **Battery** row. Type a make, part of the designation or a power rating and choose the full result. If two models differ only by a suffix, open the datasheet before deciding. For a module check length, width and rated power too. Two classes in the same family can give the same grid with different voltages and currents.

To replace the school panels while retaining the canopy panels, first select the canopy sub-field and assign its product explicitly. Then change the project module. Sub-fields set to **As the project** follow the new choice. An explicitly assigned model stays pinned even if it temporarily matches the overall model. Check the first and last modules on each surface after layout updates. If the change reached too many areas, press Ctrl+Z, review which areas follow the project and repeat.

In the **Inverter** row check the tick before searching. It identifies the model to replace. For more identical units, change the quantity. To add a different unit, choose **Add a model**. **One more model** immediately lists the selected make and its products. Clear the proposed make to switch manufacturers. Check that the first unit remains listed and that AC power matches the intended units. Adding a unit does not assign strings to it.

The **Battery** quantity counts systems in parallel. Open **Storage** and check AC coupling with an independent converter or DC coupling with a hybrid inverter. For DC coupling check the inverter model and declared battery limits. If the configuration is invalid, read the item preventing application and correct the component or number of systems. Check the summary after applying the configuration and continue to [consumption](4-consumi.md) to assess storage use.

<a id="il-catalogo-dei-prodotti"></a>
## The product catalogue

Open **Product catalogue…** and keep the window alongside the plan. Choose the product type tab before searching. To investigate a replacement for a discontinued module, follow these steps.

1. Check the initial market and status filters. A former model may be missing when limited to current products for Europe. Show all products and search for the exact designation. Remove unnecessary words as search terms must match.
2. Expand the family and check **Power classes**. The preselected value may be a middle class. Select the one on the document. If a class lacks essential data, read why it is unavailable. If a range filter returns fewer products than expected, remove the limit and check for unknown values.
3. Sort by a relevant quantity and select candidates. Use **Compare** to view up to four products side by side. Check dimensions first, then voltages, currents, temperature coefficients and datasheet references. An empty field cannot establish equivalence.
4. Return to the required product and class. **Use** applies the module or battery and **Add** inserts the inverter. Check the result in the relevant row and panel. For an optimizer open the catalogue from the intended inverter to assess compatibility in context.

<a id="schede-personali-e-importazione-da-pvsyst"></a>
### Personal records and PVsyst import

For an unlisted unit open **New product…** under the correct type. The editor distinguishes modules, inverters, microinverters, optimizers and batteries. Start with the exact manufacturer and model. Record the datasheet source and revision. Enter values in the indicated units. If a sheet covers several sizes, follow the same column throughout and check footnotes for exceptions. A catalogue category alone does not guarantee calculation support for every architecture.

If you have the datasheet, drop it in the designated area or use **Choose the datasheet…**. Reading prepares fields for review. Check the page and confidence of extracted entries, particularly where one table cell spans several models. Correct inconsistent data and leave undocumented optional limits unknown. If an essential calculation input is missing, stop and obtain the appropriate sheet.

For a component file choose **Import from PVsyst…**. Use `.PAN` for a module and `.OND` for an inverter. Compare the name and import notes before accepting the product. When importing into the personal editor you can correct fields before saving. For the site and variants follow the [PVsyst project](1-modello.md#riprendere-un-progetto-pvsyst) procedure.

Check the destination in the personal catalogue. For a duplicate, first check the designation and revision of the existing entry. **Save and use** records the product and applies it in the originating context. Check the personal listing and project choice separately. The project keeps a copy of the data it used. To adopt a revised sheet, check the assigned product and repeat the layout and wiring checks.

<a id="leggere-i-dati-degli-ingressi"></a>
### Reading input data

Consider an inverter with several connector pairs assigned to the same MPPT. Use the datasheet to identify the independent trackers, the connectors sharing each tracker and the limits that apply in aggregate. In the editor distinguish DC input pairs, strings per MPPT, maximum current per input, tracker limit and overall limit. Record the source of the limits and any stated conditions based on the number of parallel strings.

A spare connector on the same tracker does not provide a second independent operating point. Strings share operating voltage and their currents add. If the document gives only an overall maximum, do not apportion it arbitrarily across trackers. Check short-circuit currents and the MPPT window separately from operating current and maximum DC voltage. Resolve unknown data warnings even when the wiring diagram is complete.

<a id="dimensionare-gli-inverter"></a>
## Sizing the inverters

Check the profile applied to the site. **Standard** does not provide automatic electrical sizing or automatic string proposals. Use declared equipment data and [manual drawing](#disegnare-una-stringa-a-mano). Where the search is available, complete the layout for a new plant and wait for updated counts. In **Inverter**, set **DC/AC ratio wanted**, the ratio of module peak power to nominal inverter AC power. Compare it with the current ratio in the summary. Editing the value changes the search target. Existing units remain in place so you can compare the two values.

1. Open **Choose the inverters automatically…**. Find the manufacturer and check whether its available records support sizing. The star adds the make to favourites. If no candidates appear, check the filter and the availability of electrical limits.
2. Check whether the search covers the whole plant or disconnected modules only. When resizing the whole plant, allow for replacement of units and strings. Confirm the make and follow the search on the jobs bar. If you cancel or edit the project during the search, the outdated proposal is discarded.
3. Inspect **Inverters sized** and **Other valid proposals** when available. Compare quantities, models and the ratio per unit. Within the target ratio band, the search favours fewer inverters, then fewer models and closeness to the ratio. To select an alternative choose **Use this** and recheck the allocation. Use Ctrl+Z to recover the previous configuration if needed.

Full sizing seeks a solution for every module. The ratio alone might suggest a unit with enough power but too few trackers for the gym and the two canopy slopes. If no combination is found, check whether the issue concerns possible lengths, physical inputs, currents or missing data. A time or search limit does not establish electrical impossibility. Keep the initial solution and investigate the reported constraint. If the program repeatedly stops unexpectedly during a search, record the step and message for **Help > Report a problem…**.

If changing the target puts the configuration outside the band, **Resize the inverters** appears. With a recorded sizing manufacturer the command can restart the search directly. Otherwise it opens the selection dialog. After the annual calculation inspect clipping for each unit. Unused capacity on the gym inverter cannot recover energy clipped on the school inverter.

<a id="ampliare-un-impianto-già-collegato"></a>
### Extending a wired plant

To add an array without rewiring existing strings, first check that the only modules outside strings are the intended ones. Right-click on the plan in **Plant** and choose **Propose inverters and strings for the modules in no string**. Check the count in the dedicated box. To restrict the search to favourites, star the eligible makes. If no preferred make is present, clear the restriction and adjust the selection.

Read how spare inputs on existing units were used and which units were added. In this search **Stop the search** requests the best proposal found so far, if available. **Cancel** abandons the search. Compare at least one existing string before and after and recheck remaining free modules. To use only the installed inverters, start with [Complete the strings](#le-stringhe-sono-tue).

<a id="schede-degli-inverter-e-numerazione"></a>
### Inverter cards and numbering

Choose an inverter from its card or from the **Strings** selector. Selecting one of its strings also brings it into focus in the panel. Compact cards show number, name, power, string and used-input counts and a status symbol. Click the heading to expand or collapse. Cards with errors stay open. Expansion is a view setting and is not recorded as electrical project data.

For identical units, rename each with F2 or the card menu and check **Datasheet…**. Drag the number by the dotted handle to the insertion line, or focus the card and press Alt+Up or Alt+Down repeatedly. Each move can be undone. Strings follow their unit and the first number in their names changes. After reordering, match the names before comparing an old print with the project.

<a id="tre-viste-delle-stringhe-e-degli-mppt"></a>
### Three views of strings and MPPTs

In **Strings**, choose the unit and open the view menu. The view choice is remembered. When switching views, check which inverter is shown and follow the same string by name. A name such as `1.3.2` identifies the inverter, input and string sequence number on that input, in that order.

- **Inputs as cards**. To distribute strings among trackers, read each card heading, the worst-status symbol and the connections below. An unused input is marked free. A plus sign appears where there is room for another string. If absent, inspect capacity and limits before choosing another MPPT. Click the status symbol to open the corresponding check when available.
- **Single-line diagram in miniature**. Each row represents an input. Bars use the plan colours and their lengths represent module counts. For parallel strings look for unequal lengths, click each bar and compare the counts. Double-click to redraw or right-click for the menu. Start a string in a free dotted box. The diagram does not show cable lengths.
- **Table**. To spot exceptions across the list compare string, modules, Uoc, Umpp and state. Scroll horizontally if the state column is out of sight. Select the row for details and double-click only to redraw. The summary gives the number of strings and the modules outside them.

In **String chosen**, inspect the electrical quantities against their limits on the bars, then the destination and route. For a bar close to a limit check which condition produced the value. If an input still shows an alarm after one string is corrected, open the parallel strings and read the combined check.

<a id="le-stringhe-sono-tue"></a>
## The strings are yours

A new layout, module change or additional inverter does not instruct the program to redo the wiring. Saved strings remain the starting point. Even in projects predating format 14, earlier proposed strings are retained on opening without marking a change. Distinguish a sizing choice that includes connections from simply adding a catalogue product.

In the panel use **String automatically…** to seek a new distribution across available inverters. In the edit history you can identify the change by **Propose the strings** followed by the path. With replacement enabled, strings in scope are rebuilt. To retain connections use **Complete the strings** from the automatic stringing menu on the toolbar. The search considers free modules and remaining capacity, including any room for compatible parallel strings. If all selected modules are wired, there is nothing to complete.

A completed search can leave some modules free if the inputs are insufficient. Check the remainder in the table and on the plan. An unfinished search or one superseded by an edit leaves previous wiring in place. To clear all wiring deliberately, choose **Delete all the strings** and read the confirmation. The layout stays intact. Ctrl+Z restores the connections.

<a id="delimitare-la-proposta"></a>
### Setting the proposal scope

Open **String automatically…**. Check **On what** and **Strings there are** before pressing **String**. With free modules the dialog may already suggest completion only. You can select modules on the plan while the dialog is open. To work on the gym select its modules and check **Modules selected**. With replacement enabled, a string crossing the selection can be affected in full. Check modules outside the selection too.

To review one unit's strings, open its menu and choose **String this inverter…**. Confirm the scope before replacement. To specify a future destination, select the area on the plan and in **Sub-field selected** set **Inverter of the proposal** and optionally **Input of the proposal**. Automatic selection leaves allocation open. If an explicit assignment leads to an inadequate input, correct it before trying again. To change an existing string use **Move to…**.

Under **Roof faces**, specify whether the route may continue onto another face of the same building. Initially separate an unobstructed face from one shaded by a plant room. To assess a continuation, review the notices about different exposures. With optimizers, single-face mode allows continuation when necessary. Proximity on the plan alone cannot establish compatibility.

<a id="scegliere-il-percorso-delle-stringhe"></a>
### Choosing the string path

Under **Path of the strings**, start from the row geometry. Leave **Modules in series** at **suggested** to see a solution derived from the inputs. To compare it with a design length, enter the count and check remainders and limits again. Proposal settings affect new connections. Inspect the resulting route for each strategy.

- **Back and forth along the rows** follows one row and returns along the next. Try it where a chimney interrupts a row and the next row can complete the run. Check where the connection changes row.
- **One row per string** keeps each sequence within a row. A long row can hold several complete strings. If the division leaves a remainder, inspect the free modules at the ends and compare a different length.
- **U on two rows** runs half the string along one row and returns along the other. To bring both ends to the same side, compare adjacent rows of similar length and an even series count. A lone row is handled separately. Inspect surplus modules if one row is shorter.
- **One row per MPPT** aims to collect a row's strings on the same input. Where shade varies between rows, compare tracker allocation in the diagram. If a row requires too many parallel connections, review the division or the unit.

<a id="condizioni-delle-verifiche"></a>
### Conditions of the checks

Open **Conditions of the checks** and enter **Lowest temperature of the site** from the design data. Verify the starting value for the location. Profiles that supply design conditions use them before the annual calculation. With **Standard** some data may be missing at this stage. Afterwards, inspect the string details to identify cell temperature extremes taken from the year and values still set explicitly. Keep the same conditions when comparing two configurations and check that results are current.

For a flagged string, open **String chosen** and compare the following values in turn with the component datasheet and the source in [Checks](verifiche.md).

1. **Cold open-circuit voltage**. Compare Uoc with inverter and module maxima. If excessive, verify model and series count. Try redistributing modules into shorter strings and recheck hot voltage.
2. **MPPT window**. Compare both Umpp extremes. A string shortened to meet the cold limit may now fall below the window when hot. If no length meets both conditions, evaluate a suitably rated alternative input or another model.
3. **Currents and parallel strings**. Check operating and short-circuit currents separately for the input, MPPT and unit where available. An alarm appearing only after a second connection may concern the sum or a conditional limit. Move one string to an independent tracker and check both source and destination.
4. **Compatibility and protection**. Read notices on lengths, orientations, protection of parallel strings and manufacturer limits. Missing information requires verification against the actual component. A tick confirms only the checks performed with the data available.

<a id="disegnare-una-stringa-a-mano"></a>
## Drawing a string by hand

To route around a skylight between unequal rows, zoom into the area. In **Plant** the strings are already visible. In other phases with a plan use **Strings on the plan** (W). Identify the inverter and input in **Inputs as cards**. If the unit is missing, add it from the catalogue first.

1. Press the input's plus sign to set the destination. **Draw a string** on the toolbar reuses the selected string's input or looks for the first free input on the active inverter, falling back to the first listed input. Check the highlighted card before the first module.
2. Click the first module and follow the connection order. On regular runs drag through the panel centres. Use individual clicks near the opening. Check sequence numbers, the highlighted last module and the count against the input range. Investigate an unexpected jump before continuing.
3. If a module belongs to another string, the message identifies it. To transfer it deliberately, Shift-click. After confirming, check the original string too, as it may now be too short. You cannot include the same module twice in the sequence.
4. Backspace removes the last module. Enter or double-click finishes the route, while Esc discards the draft. During drawing the context menu offers **Close the string**, **Take back the last module** and **Give up the string**. After committing the change, Ctrl+Z restores the previous wiring.

<a id="ridisegnare-invertire-o-cambiare-ingresso"></a>
### Redrawing, reversing or changing input

If the route is correct but runs the wrong way, right-click the string on the card or diagram and choose reverse. Check which module now carries the first number. To change the start, end or a middle section, choose **Redraw** in **String chosen** or double-click the string in the panel. Trace all modules to retain in the intended order, skipping any to leave out. Press Esc to exit unchanged. Confirming an empty redraw can delete the string.

To correct only the destination, use **Move to…** and choose the unit and input. Follow the new name on the plan and check whether you created a parallel connection. To delete a route, select the string in the list and press Delete or use the card command. With focus on selected modules on the plan, Delete can remove panels from the layout. If so, undo immediately and repeat from the panel.

<a id="togliere-una-macchina-conservando-i-percorsi"></a>
### Removing a unit while retaining routes

When replacing a unit while retaining series order, distinguish **Take out of the plant** from **Empty its strings** in the inverter menu. The first removes the unit and leaves its strings without an input. The second keeps the unit and clears its strings. After removing the unit alone, select each unassigned string and assign it to the new unit. Check unit numbers as subsequent inverters may have been renumbered.

To work from the plan, choose **Delete a string**, **Delete an inverter** or **Delete an inverter and its strings**. Check the tip on a module wired to the intended unit and click that module. The last command also affects the unit's other strings. Press Esc to exit. A module outside a string lacks the connection needed to identify an inverter. For a string without an input, delete the string itself or recover it from the panel.

<a id="confrontare-collegamenti-importati"></a>
### Comparing imported connections

To review a different MPPT allocation received in JSON format, open the source variant in the saved `.mer` project used for **File > Export the PV variant (JSON)…**. Choose **File > Import PV connections (JSON)…**. Check proposal coverage in the preview and review input changes separately from series order changes. Strings retain their own modules. To change string membership, work on the drawing.

If the revision differs, the proposal is incomplete or there are conflicts, stop and check the exported variant and profile used. Do not edit identifiers to force a match. When the comparison allows you to proceed, choose **Save the project copy…** and a new name. Reopen the copy and check the changed string in the diagram and on the plan.

<a id="ottimizzatori-singoli-doppi-e-parziali"></a>
### Single, dual and partial optimization

Open **Optimizers…** on the unit card and check the proposed model, compatible components and **Datasheet…**. Set the maximum modules per optimizer if offered. The model determines whether a pair is connected in series or parallel. Check input, output and power limits, device counts and inverter-specific conditions. If you revert to the program's proposal, check which product it selected for the module.

For a row interrupted by an opening, open the menu of an optimized string and choose **Modules on each optimizer…**. Start with **One module each** or, when allowed, **Pairs in string order**. A tick joins that module to the preceding one. Clear the tick on the first panel after the opening if it should start a new group. Check the device and module totals, then press **Apply**. If the permitted count is exceeded, split the oversized group. Recheck the retained physical groups after reversing a string or removing a module.

Two modules on one optimizer share its MPPT. Check the model, orientation and tilt of both. For partial optimization, select modules on the plan and right-click to add or remove optimizers or limit them to modules shaded by obstacles. Check the tips to identify fitted panels. If the combination requires manufacturer software, lacks data or uses an unsupported architecture, stop at the available check. For supported SolarEdge models the calculation considers documented hourly limits. It does not reproduce proprietary firmware.

<a id="sulla-pianta"></a>
## On the plan

Hover over a module on the plan or in 3D. Read the make, model, power in Wp, sub-field, string position, inverter and input. For an unconnected module look for its identifier and **Outside a string**. With wiring visible, inspect modules marked by a red border. If the tip identifies a string but no unit, look for **Without an input** in the panel before attempting completion.

Colour distinguishes nearby strings even across adjacent rows. Removing one string preserves the other colours. Follow the name near the first module and its leader to the location. A green tick indicates a correct result, a yellow triangle calls for review and a red symbol indicates an error such as voltage outside the window or a missing input. Labels follow the string direction while the symbol stays upright. Overlapping names disappear when zoomed out. Zoom in or use the tip. Circular counters expand for multiple digits in **Checks** too.

Select the string to highlight it and read its order. Neighbouring modules have a direct link. A dashed arc identifies a jump even during drawing. Follow the numbers before and after the arc to distinguish a deliberate skip from an omission. With optimizers, check links between devices too. The route shows the electrical sequence. Actual lengths, changes in level and terminal polarity require separate verification.

Before moving to [Production](3-producibilita.md), compare installed and connected modules, check units with no strings and resolve missing inputs. After calculation revisit strings closest to their limits and clipping on each inverter. The annual total combines contributions from individual units and can mask uneven loading.

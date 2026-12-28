<a id="comandi"></a>
# Command reference

Search for a menu label. Key names follow the default international notation. Check the Keyboard page for custom bindings. Entries without a listed key can still be used from the interface. Availability and contextual actions depend on phase, object and data.

<a id="cmd-file"></a>
## File

**New** · `Ctrl+N` • Choose the site and privacy before drawing. Use a name you will recognise outside the local register.

**Open…** · `Ctrl+O` • Check name, variant and site. For PVsyst, review the approximations before saving in Meridiana format.

**Save** · `Ctrl+S` • Store the current document. Start a new revision first if a previous issue must remain intact.

**Save as…** · `Ctrl+Shift+S` • Pick another path for the copy. Read the window title before the next change.

**Save as a new revision** · `Ctrl+Shift+R` • Create a milestone in the same series. Reopen the previous issue to trace a decision without changing it.

**Import a PVsyst project…** · `Ctrl+I` • Select the project and check the variants found. Inspect imported modules, inverters and obstacles separately.

**Import PV connections (JSON)…** • Open the original variant. Check module references before accepting the connections brought back.

**Import an IFC model…** • After reading the model, compare a known length and plan north. Correct the base before placing modules.

**Export the report (PDF)…** · `Ctrl+E` • Check the variant, remaining defaults and preview. Reopen the PDF and inspect at least one chart page.

**Export the hourly series (CSV)…** • Export a computed year. Preserve time zone and repeated hours on import and compare sums against the balance.

**Export the model as IFC4…** • Choose the recipient’s reference system. Reopen the model with the base and check two points far apart.

**Export the plan as DXF…** • Check coordinates, units and contents. In the layouts verify scale, sector, legend and a long string up to its input.

**Export the PV variant (JSON)…** • Freeze the configuration to exchange. Archive the source revision together with the exported document.

**Copy the notes for the report** • Paste the notes into a working document. Check the references before quoting the paragraphs in the final report.

**Logo…** • Choose an approved logo. Inspect its proportions and background in both preview and PDF.

**The designer's profile…** • Verify the details of the designer responsible for this report. Keep this identity separate from client details.

**Settings…** · `Ctrl+,` • Open the relevant section and change one preference. Inspect the effect immediately and undo if needed.

**Quit** · `Ctrl+Q` • Resolve save prompts on exit. First check whether the requested outputs have finished.

<a id="cmd-edit"></a>
## Edit

**Undo** · `Ctrl+Z` • After an unintended action, check which object reverts. Check focus if you are typing in a field.

**Redo** · `Ctrl+Y`, `Ctrl+Shift+Z` • Restore the step just undone before making another edit. Recheck the affected placement.

**Delete** · `Del` • Check the selection in the tree and view. Inspect remaining connections after removal.

<a id="cmd-draw"></a>
## Draw

**Select** · `V` • Leave drawing mode and pick the object in the view. Confirm its identity in the properties heading.

**Building** · `B` • Trace the closed footprint before adding pitches. Compare the outline against a measured extent.

**Pitch** · `P` • Work on the intended building. Inspect the downhill direction and neighbouring roof intersections in 3D.

**Ridge** · `C` • Mark the ridge line. Compare the direction of both pitches with a known section.

**Layout** · `S` • Define the usable boundary on the intended surface. Check one corner’s support and edge clearance.

**Exclusion** · `X` • Outline the area to keep clear. Review the new placement and any modules removed from strings.

**3D object…** · `O` • Choose the obstacle type. Inspect its base and height from the side before assessing its shadow.

**Row of modules** · `L` • Place a row in the sub-field. Inspect its first and last positions and the direction of growth.

**Row in a new area** • Start a new area from a row. Check the new object in the tree before continuing.

**Move** · `M` • Pick a recognisable reference and move it to the target. Check alignment in the other view too.

**Rotate** • Check the rotation centre. Compare an edge with the design reference after rotating.

**Measure** · `D` • Measure a known span before correcting geometry. Repeat the reading after the edit.

**Distance** • Snap to both ends of the span. Check units and endpoints before recording the distance.

**Height** • Use an identifiable base point. Compare the vertical difference with the expected height and check the datum.

**Remove all measurements** • Record useful readings before removing all measurements. Check that the measurement marks have disappeared from the view.

**Rectangle by three clicks** · `R` • Set one side with two points and depth with the third. Check which side the rectangle occupies.

**Square the corners** · `Q` • Use on corners intended to be square. Compare extents before and after, especially on skewed buildings.

**Building from a template…** • Enter dimensions for the closest template. Inspect eaves, ridge and orientation in the resulting model.

**Parking canopy…** • Set spans and orientation. Check clearance in section and possible conflicts between supports and parking bays.

**Fixed ground racks…** • Define the ground layout area. Compare pitch, table count and shading between rows.

**Modules on a canopy…** • Place the modules on the selected canopy. Check the array against the canopy boundary before defining connections.

**Snaps** · `F3` • Enable snapping to pick an existing vertex. If a neighbour captures the point, zoom in and try again.

**Ortho** · `F8` • Constrain direction while drawing. Release the constraint before following a sloping edge.

**Area with automatic layout** • Draw the usable area. Check the resulting layout settings before repeating the operation elsewhere.

**Fill** • Populate the prepared area. Count edge modules and check exclusions.

**Empty** • Clear the placement. Inspect the remaining boundary and electrical assignments.

**Lay again automatically** • Keep manual choices in a variant before rebuilding placement. Compare quantities and row positions.

<a id="cmd-view"></a>
## View

**Plan** · `Ctrl+Shift+2` • Work from above to snap vertices. Confirm any point where height matters in section.

**3D** · `Ctrl+Shift+3` • Inspect the model from several sides. Check continuity between pitches and look for overlapping solids.

**Side by side** • Select an item in plan and locate it in the model. Temporarily widen the view that needs precision.

**Sun map** · `I` • Compare surfaces against the same colour scale. Read period and units before interpreting dark regions.

**Fit to the drawing** · `F` • Recover the overall view after zooming. If the model becomes tiny, look for distant objects or mismatched origins.

**Zoom in** · `+`, `Ctrl++` • Zoom in on the joint. Locate the exact reference point before drawing.

**Zoom out** · `-`, `Ctrl+-` • Pull back until nearby obstacles are visible. Check whether they belong to other buildings.

**Section box** · `Ctrl+Shift+X` • Isolate the joint in 3D. Inspect what lies above and below the supporting surface.

**Reset section box** · `Ctrl+Shift+Y` • If the target has been clipped away, reset the section volume to its initial extent. Check that the target is visible again.

**Align the view to a side…** · `A` • Pick a representative side to read an offset. Aligning the view leaves geometry in place.

**North up** · `N` • Restore north to the top of the plan. Compare building orientations with the plan facing the same way.

**Strings on the plan** · `W` • Trace a circuit by label from end to end. With many circuits, check the label even where colours repeat.

**Small buttons on two rows** • Reduce toolbar space on small screens. Locate the groups you use most often.

**Text under the icons** • Display labels while learning the commands. Check which icons open a menu.

**Menu bar** • Display menus to find an action outside the current phase. Check availability for the current selection.

**Full screen** · `F11` • Use it to review a drawing. Repeat the command to restore the window frame.

<a id="cmd-phases"></a>
## Phases

**Modelling** · `Ctrl+1` • Define the support before modules. Check footprint, height and obstacles in two views.

**Plant** · `Ctrl+2` • Lay out modules, assign products and check wiring. Compare placed modules with connected ones.

**Production** · `Ctrl+3` • Read source and period before annual results. Investigate losses on the most affected array.

**Consumption** · `Ctrl+4` • Choose measurements or a declared estimate. Check the total and one representative day.

**Balance and economics** · `Ctrl+5` • Compare exchanges and load coverage before returns. Keep assumptions consistent across solutions.

**Report** · `Ctrl+6` • Open the report preview. Review defaults and chapter order before producing the final PDF.

**Next phase** · `Ctrl+Tab`, `Ctrl+PgDown` • Move on after confirming the focused field. Check which page opens.

**Previous phase** · `Ctrl+Shift+Backtab`, `Ctrl+PgUp` • Return to the input that needs fixing. Check whether downstream results need recomputing after the edit.

<a id="cmd-panels"></a>
## Panels

**Left side** · `Ctrl+B` • Show or hide the panels on the left. Check the available space before resizing the workspace.

**Project** • Find an obscured object in the tree. Compare the selection with the view.

**Properties** · `Ctrl+P` • Read the selected object’s name. Check the unit before editing a value.

**Checks** · `Ctrl+J` • Show or hide the list in this phase. For temporary access use the issue symbol.

**Help** • Open the explanation if a parameter is unfamiliar. Match it to the active field.

**Go to the checks** · `Ctrl+Shift+M` • Focus the list and move between rows with the arrow keys. Check the indicated object.

**Fix the check in hand** · `Ctrl+.` • Read the suggested effect for the selected row. Inspect other warnings afterwards and undo if needed.

**Assistant** · `Ctrl+L` • Bring up Meridio for a focused question. Check model and recipient before attaching content.

**Only the drawing** · `Ctrl+0` • Clear space to inspect the whole drawing. Return to the working layout before editing data.

**Restore the default layout** · `Ctrl+Shift+0` • Reset when panels are hard to find. Recheck visibility in each phase afterwards.

<a id="cmd-compute"></a>
## Computation

**Compute** · `F5` • Check the variant before computing. Wait for completion and inspect the source of the results.

**Import weather from EPW** • Check the station, distance and period in the file. Recheck the source once the computation finishes.

**Fetch the weather from PVGIS** • Check site and permissions. If you have a local year, compare sources before replacing it.

**Product catalogue…** • Filter products by model. Compare input limits and missing data before choosing.

**Choose the inverters automatically…** • Review the proposal against product availability and design constraints. Inspect exclusions before accepting.

**String automatically…** • Preserve manual choices in a variant. Check occupied inputs and modules left out of the proposal.

**Complete the strings** • Start from the connections to retain. Check which free modules were connected and which remain unassigned.

**Draw a string** • Follow module order on the plan. Check both ends of the route and the assigned input.

**Delete all the strings** • Save a variant before clearing the wiring. Verify that placement is still as intended.

**Delete a string** • Identify the string by label and input. Count the modules to reconnect after clicking.

**Delete an inverter and its strings** • Review circuits on the target unit. After removal check the remaining units and free modules.

**Delete an inverter** • Identify the unit to remove. Check where affected connections lead before recomputing.

**Import a load curve…** • Specify whether values are energy or power. Reconcile one day, one month and the year against the source.

**Base of the consumption** • Identify the plant and period covered by the consumption data. Check that the variants share the same baseline before comparing them.

**Configure storage…** • Check compatibility, quantities and converter limits. Compare the balance with and without storage.

<a id="cmd-variants"></a>
## Variants

**New variant from this one…** · `Ctrl+Shift+N` • Use a name that states what is being tested. Distinguish shared data from variant-specific inputs.

**Compare the variants…** · `Ctrl+Shift+C` • Wait for all columns to finish calculating. Check that results are current and share a baseline before ranking the alternatives.

<a id="cmd-help"></a>
## Help

**Help on this field** · `F1` • Focus the field and request help. Confirm that the explanation matches the selected parameter.

**What's this?** · `Shift+F1` • Use the help pointer on the control to identify. Leave help mode before working.

**Manual** • Choose the phase chapter or open the workshop. Repeat the steps in a separate copy.

**Keyboard shortcuts** · `Ctrl+?` • Search for the command by name. If the key differs from the manual, read the saved binding.

**Check for updates…** • Check the offered version and installation channel before updating. Save open work.

**Guided tour…** • Choose a relevant step. Pause the tour to try the action on a copy.

**Connect an assistant…** • Grant only what the session needs. Check the exposed document and close the link when finished.

**Report a problem…** • Describe reproducible steps with fictional data. Inspect attachments and diagnostics before sharing the report.

**About Meridiana** • Record the exact version when reproducing a test. When comparing exports across two computers, check the version on each.

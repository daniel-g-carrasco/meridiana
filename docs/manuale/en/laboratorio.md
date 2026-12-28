<a id="laboratori"></a>
# Design workshop

**A client sends a drawing. What should you create first?** The starting point here can be a measured survey, a roof section, an image, a federated model or an electrical record. The decision changes even if the client always asks the same question, “How many modules will fit?”.

The `Esempi` folder in the illustrated edition contains independent training projects. Open a copy with **File > Open**, save under a different name and work on that copy. Alternatively, rebuild from the dimensions and compare the junctions described here. The files are reserved, with embedded synthetic weather and no network permissions. Sites, equipment, loads and distances serve the exercise. The illustrations are training examples only.

**Working method.** Write down a rejection criterion first. For example, an alternative is incomparable if it has lost an obstacle or uses a smaller load. Check two independent clues after each operation, such as the count and the last row actually drawn. In cases 01 to 06 and 09 the intermediate deliverable is the support or placement. The reader chooses the electrical design. Cases 07, 08 and 10 include circuits for critical inspection.

<a id="caso-01"></a>
## 01 · Arts courtyard, three zones on a U-shaped roof

**Brief.** The operator wants as many modules as possible. The maintenance team needs access to equipment. The stair tower in the yard rises above the roof. Masking the courtyard with an exclusion on a rectangle would leave a fictitious surface in the model. Open `01.mer` and inspect the void between the two wings.

**1 · Build the volume.** In Modelling choose Building from a template and the U shape. Enter 36 × 25 m, a base depth of 11 m and 9 m wings. Use the southwest corner as local reference. Choose a flat roof at 8 m with a 0.50 m parapet. The courtyard removes 18 × 14 = 252 m² from a 900 m² extent. The gross roof area is 648 m². A reading of 900 indicates the bounding rectangle.

**2 · Separate elevation and extent.** From (14, 11) build a 6 × 6 m stair tower, 13 m high from ground. Search for a 5 m step in section. On the west wing find the 4 × 3 m volume whose base stands 1.10 m above the roof and whose own height is 1.20 m. Its upper edge is 10.30 m above ground. If it starts on the roof, the void is missing. Check the placement exclusion beneath a raised object separately.

**3 · Draw three sub-fields.** A starts at (1, 1) and measures 34 × 9 m. B and C start at (1, 12) and (28, 12), each 7 × 12 m. Retain the 3 × 2 m vent at (5, 4) and the 2 × 4 m chimney at (21, 3) on A. Keep the aisle between the fields in both alternatives. Test the layout on one wing before extending the choice to all three.

**4 · Change mounting.** In variant `S 15°` read 46, 5 and 15 modules. Switch to `E–W 10°` and repeat by zone. The figures are 56, 10 and 18. At 450 W per module the total rises from 29.70 to 37.80 kWp, a gain of 8.10 kWp. Just a few places double the count on wing B. Find which pairs survive around the raised equipment.

**5 · Challenge the proposal.** Inspect the map on both wings over the same interval. Compare how five isolated modules could be wired with ten positions facing opposite directions. Ask where cables run and who services the raised unit. If the answer requires moving the stair tower, save a new revision. Variants share the building geometry.

<a id="caso-02"></a>
## 02 · Harbour workshops, three roofs from a section

**Brief.** The survey shows a gabled workshop, a mono-pitch store and a taller hipped building. In `02.mer` they measure 32 × 18, 15 × 18 and 9 × 10 m. Eaves are at 7, 9 and 14 m. Check the small southern building first. It affects its neighbours despite having no modules.

**From rectangle to ridge.** Use a three-click rectangle with its first side along the long eave. Choose a gable roof, enter 25° and inspect the gable ends. In cross-section the horizontal half-span is 9 m. Expected ridge elevation is about 11.20 m, adding 9 times the tangent of 25° to 7. If the ridge runs parallel to the short side, correct the ends before placement.

**Distinguish mounting systems.** The first pitch carries 41 flush-mounted modules. The other carries 50 integrated ones. Discuss both construction assumptions with the roof designer. The nine-module difference alone cannot measure the advantage of either method, since the first pitch also contains a vent and chimney. For a controlled comparison duplicate the variant and change mounting on the same pitch.

**Cross-check.** Find the third field’s 60 modules on the 16° store. In a copy temporarily lower the hipped building, regenerate the map over the same period and see which area changes. If none changes, inspect the period, sun direction and volume location. Restore survey height before saving.

<a id="caso-03"></a>
## 03 · School, irregular outline and hand-drawn rows

**Brief.** You receive a plan with an unreliable print scale and two check dimensions. The outline in metres is (0,0), (24,0), (24,9), (17,9), (17,15), (0,15). Close on the first point. Work vertex by vertex this time. An L shape that is smaller or larger than the underlying image is an early warning.

**If starting from a local image.** Import it from the background menu. Calibrate using the two ends of the long 24 m side. With Measure, immediately recheck the 15 m depth and 7 m setback in different directions. If only the first side agrees, look for scan distortion or perspective. Keep surveyed dimensions and request a corrected base before deriving other distances.

**Build the interruption.** In `03.mer` the roof is at 6 m and the parapet is 0.35 m high. Equipment occupies 4 × 2 m starting at (10, 6). Sub-field A runs from (1, 1) to (16, 14). With 12° anchored tilted mounting draw three rows from west to east. The first runs from (2, 2) to (15, 2), the second from (2, 6) to (9, 6) and the third from (2, 10) to (15, 10).

**Check.** There are 28 places, eleven plus six plus eleven. Check that the gap faces the equipment. Test a longer middle row, inspect the warning and return to the previous length. Try automatic placement on a variant and identify the access lost if you accepted every available position.

<a id="caso-04"></a>
## 04 · Two parking islands, structure and modules

**Brief.** The owner shows two opposing lines of parking spaces and a separate diagonal row. The same module is requested on both alignments. In `04.mer` look from below. The open space under the roofs reveals how supports run. An enclosed building with a pitched roof would introduce walls absent from the car park.

**Structure first.** In Modelling place a canopy with eight spaces per row and two rows, 2.70 m clearance, 8° slope and 12° rotation. Place the second 30 m horizontally from the origin, with six spaces, one row and −18° rotation. Inspect beam ends in plan and the low-side underside in section. The structural designer still needs to assess supports and foundations.

**Then the array.** In Plant choose Modules on a canopy… from the object menu. Use portrait modules, 0.02 m gaps, 0.20 m overhang and 0.10 m edge allowance. Search for three surfaces, with 34 places on each pitch of the first island and 26 on the other. If there are only two sub-fields, first check the number of parking rows in the structure.

**Decision.** Inspect the sports hall shadows on both islands. Highlight the end of the nearest row and follow it at different times. To rotate the entire island, edit the structure in a separate revision. Check the cable route to the other island before proposing a shared input.

<a id="caso-05"></a>
## 05 · Nursery, distributed ground tables

**Brief.** An aisle separates two groups, with a smaller plot to the northeast. Survey origins are (0, 0), (27, 0) and (58, 29). The first check in `05.mer` is the absence of buildings. Looking for a roof pitch to support a table would already introduce an unnecessary reference.

**Reconstruction.** Use fixed ground tables with two modules up and eight along, in landscape. Enter 18° tilt, 6 m pitch and 0.90 m clearance. Repeat the table four, three and two times. Each table holds 16 places. Check 64 + 48 + 32 = 144 modules. Where names repeat, select the series in the tree and see which one is highlighted in plan.

**Cross-check.** Measure pitch between matching corners of successive rows. The clear gap between the high and low edges is smaller. On a copy increase pitch while holding row count constant. Check whether the last row reaches the aisle. To hold a boundary instead of a table count, draw the available area and study ground mounting within that polygon. Keep orientation constant.

<a id="caso-06"></a>
## 06 · Campus, forty buildings from IFC

**Brief.** The BIM coordinator supplies a rotated model. Place it in plan, identify supports and return a drawing that overlays correctly. Keep the input `06.ifc` separate from `06.mer`, the state after reading. Loading both into the same document can duplicate the context.

**Controlled input.** In a new project choose Import an IFC model. Check origin, units and orientation before confirming. The file carries a 30° true north. In the training reference the imported origin is placed at (330, −170) m. Adding another manual rotation to the one already read would change exposure and alignment. Use the prepared copy to reproduce a numerical check.

**Sample check.** The starting model has ten groups of four buildings. Look for a flat roof, a mono-pitch, a gable and a hip in each group. Expect 40 bodies and 120 obstacles. In the first and last groups select a plant unit, chimney and vent. Check that their bases stand on the intended roofs in section. A correct total can coexist with a misplaced support.

**Proceed in batches.** Select a pitch, isolate it in 3D and draw a first placement area inside it. Check the plane before filling. If the imported support is fragmented, survey elevation and slope at several points. Use an auxiliary plane only when the points genuinely belong to a surface that can be represented as a plane. If you have an internal slab instead of a roof, revisit selection.

**Return.** Export the plan to DXF once in local coordinates and once in the imported frame. Reopen both files. Compare distances and coordinates separately for two distant vertices. A correct distance with a shifted origin suggests a frame mismatch. If distances differ by a factor of a thousand, check units before editing vertices. Record the frame required by the recipient.

<a id="caso-07"></a>
## 07 · Distribution hub, 104 strings and a sector issue

**Brief.** Installers work on four separate warehouses. The site team needs to identify circuits even on monochrome prints. In `07.mer` each roof contains 468 modules rated at 450 W. The site has 1,872 modules, 842.40 kWp nominal, 104 strings of 18 and eleven training units with ten inputs each. The products and combinations are synthetic and require independent electrical verification.

**Start with the exception.** On the last unit search for four occupied and six free inputs. Compare the total with 11 × 10 − 104. Now move to the boundary between the first and second building. Each roof carries 26 strings. The inverter taking circuits 21 to 30 receives modules from two buildings. Trace the routes before accepting that allocation. A power table alone cannot reveal the need to cross a yard.

**Issue test.** Request a DXF with strings. Find `FV-S100` in the CAD model and match its label to the register. Turn its layer off on a copy. Inspect the route for leftover marks, turn the layer back on and trace it to the diagram. Change the colour of a nearby string in the group. Identification by label must remain possible when colours repeat.

For printing, inspect the overview first, then the sector crossing a sub-field boundary. Separate the local count from the overall total. Follow any continuation sheets. Measure a known dimension in model space and check the scale stated on the layout. Withhold the issue if the last callout cannot be distinguished on paper.

<a id="caso-08"></a>
## 08 · Market, opposing slopes in one circuit

**Brief.** An existing wired design looks complete. Open `08.mer`, inspect the roof rotated by 17° and identify the east-west pairs. In plan trace a twelve-module string. The previous designer went along six modules on one side and back along six on the other. Record the change of exposure even when the physical route is short.

**Count by route type.** Six strings of twelve and three of six give 90 modules. Follow one short circuit across the gap between adjacent pairs. Check electrical values and temperature conditions separately for both lengths. In a new variant group by exposure, then recheck inputs, lengths and leftover modules. If a module is left over, disclose it in the comparison.

**Reference result.** With the original connections and synthetic weather the engine returns approximately 52,621.49 kWh on 40.50 kWp. Recompute after the change, keeping the same year and load profile. Energy can be available even when a circuit needs revision. Read input checks before proposing it.

<a id="caso-09"></a>
## 09 · Spinning mill, rebuilding sawtooth roofs with free pitches

**Brief.** The plan is a 42 × 24 m rectangle. The section shows three 8 m teeth. A single 24 m pitch would preserve the projected footprint but produce the wrong final height. In `09.mer` inspect the profile from a short side with the section box.

**Construction.** Start with the envelope, then define three 42 m wide free pitches. The lower edges lie at ordinates 0, 8 and 16 m. Restart each pitch at 7 m with 16° tilt. The rise per tooth is about 2.29 m. If the second pitch starts at 9.29 m you have carried over the top of the first. Check which edge you picked as the eave too.

**Layout review.** On each pitch draw a flush-mounted 40 × 6 m field set back one metre in projection. A, B and C each hold 66 modules. On the west side the archive stands higher than the mill. Inspect shadows from each tooth onto the next, then the effect of the neighbouring building. If the old drawing is schematic, request the glazing and junction section before representing it as an opaque volume.

<a id="caso-10"></a>
## 10 · Library, the same annual consumption and two opening schedules

**Brief.** The operator plans longer evening opening. Consumption will remain close to 35 MWh, but how much electricity will still be purchased? Open `10.mer`. The initial office load is an estimate. The two import files represent occupancy scenarios designed to isolate the effect of timing.

**From survey to string.** The library measures 18 × 14 m, with 7 m eaves and an 18° pitch. There is a tower to the southwest. In the usable rectangle from (1, 1) to (17, 13) locate four rows of ten. They start at ordinates 1.4, 4.4, 7.4 and 10.4 m. Start 2 m from the left and end at 13.7 m. When the last started at 11 m, the program rejected ten modules outside the field. Reposition the row and preserve the margin.

**Before computing.** Forty 450 W modules give 18 kWp. On the fictitious `LAB-20` find two inputs with one twenty-module string each. Check the roof routes and read the related messages. In Production press Compute, wait for completion and check the source badge. Synthetic weather gives 24,760.59 kWh annually. If you have downloaded a different year, recover the original file.

**Two separate copies.** In Consumption import `10-A-UTC.csv` in kWh. Times are local with explicit UTC offsets, including daylight saving changes. There are 8,760 intervals, eight at 8 kWh from 08:00 to 16:00 and sixteen at 2 kWh on an ordinary day. The check day totals 96 kWh. Save case A and start again from the original for `10-B-UTC.csv`. The higher load moves to 16:00–24:00. Variants within the same project share consumption.

**Balance without storage or an export cap.** In A the program gives 19,739.43 kWh of direct self-consumption, 5,021.16 exported and 15,300.57 imported. B gives 9,032.70 self-consumed, 15,727.89 exported and 26,007.30 imported. Always add self-consumption and imports to recover 35,040 kWh. Add self-consumption and exports to recover production. Allow for rounding only after both checks.

**Rejection test.** The shorter files `10-A.csv` and `10-B.csv` simulate a portal with 24 fixed columns per day for a different year without a UTC offset. The initial sums match the main files. Import and alignment to the reference year instead give 34,994 and 35,066 kWh. Check calendar, civil time and missing intervals first. Never adjust module efficiency to repair a load total.

**Decision to present.** The time shift moves about 10,707 kWh from direct use to grid exchanges. Before assigning an economic value to storage, check several days for available surplus and subsequent demand. Prepare both reports using the same structure and identify the selected curve on the first page.

<a id="caso-11"></a>
## 11 · From geometry to a decision, back to the courtyard

**The client returns.** Will the eighteen extra modules in case 01 avoid grid purchases? Trying to read production from `01.mer` alone gave zero for both placements in the exercise. The drawing contains modules but lacks wiring. Open `11.mer` instead and verify the configuration before comparing variants.

**Common constraint.** Both use the six-input training unit `LAB-36`. In the south variant check four circuits with 16, 15, 15 and 20 modules. Trace the fourth, combining five on wing B with fifteen on C. In the east-west variant find three circuits of fourteen per exposure, six in total. Each input stays on a single orientation. Actual routes between wings, voltage and current limits and product compatibility must be established before treating the solution as feasible.

**Fix the comparison basis.** Import `10-A-UTC.csv` from the previous case into a copy. Both variants share it. Leave storage off and export unrestricted. Compute the two alternatives, check the synthetic weather and record both production and energy used on site. Only then compare differences.

**Production.** The 29.70 kWp south layout produces 39,568.93 kWh. The 37.80 kWp east-west layout produces 43,759.74 kWh. The increase is about 4,191 kWh. Dividing by installed capacity gives approximately 1,332 and 1,158 kWh/kWp. A decision based on total output differs from one based on yield per kWp.

**Avoided purchases.** With load A imports fall from 12,799.51 to 12,710.32 kWh. The extra reduction is about 89 kWh per year. Almost all the extra generation is exported. Repeat on another copy with `10-B-UTC.csv`. Imports drop from 24,563.81 to 23,950.49 kWh, about 613 kWh less. State which profile you used. These differences are specific to these inputs.

**Present the decision.** Prepare both plans, mark the route to verify between B and C and place the balances side by side. If the goal is to cut purchases during daytime opening, request the full cost of eighteen extra positions, wiring and any adaptations. Before deciding, assess export value, a possible export cap and storage. Vary one factor at a time.

<a id="verbale"></a>
## A final exercise without step-by-step guidance

Return to the campus in case 06. Choose a gabled building, a flat roof with a dominant obstacle and a third building further away. Document the measurement used to check each model. Create one high-coverage variant and another with wider access and more uniform strings. Reject one proposal using a view, a check and an hourly value to explain why.

Submit a reopenable copy, a PDF stating assumptions, a DXF checked at two points and an hourly series reconciled with the balance. Ask a colleague to locate the module that made you change your decision. If they need to call you to find it, at least one cross-reference is missing.

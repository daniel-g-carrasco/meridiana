<a id="3-producibilità"></a>
# 3. Production

An unobstructed roof pitch, a flat roof with tilted rows and a canopy beside a building can have the same rated power. They differ in when they receive sunlight, how hot their cells run and how shadows move across strings. To explain a difference in production, keep a baseline variant and change one condition at a time.

Open **Production** with Ctrl+3. In the properties, review arrays by orientation, cooling, inverters and losses. Check the weather, then select **Compute** or press F5. Follow progress on the status bar. Once complete, check the calculated plant summary and **Source**. If an edit makes the results outdated, any figures still visible describe the previous run. If an error occurs, read the details and resolve the cause before recording them.

<a id="collegamento-dei-moduli"></a>
## Module connection

Start with the count under **Arrays**. For each orientation compare module count, kWp, tilt and azimuth with the layout. Two roof pitches can give two separate contributions. An east-west layout on one roof can do the same. If you expected two directions and see only one, review the layout and orientation in **Plant** before changing loss coefficients.

Then compare connected modules with modules laid. Only modules in a string connected to an input of an inverter present in the design generate energy. With no modules laid there is no array to compute. With modules laid but none connected, production is zero. The PVGIS comparison also takes connections into account. A module outside a string remains on the plan, contributes to installed DC capacity and can cast a shadow.

If you add a row beyond a rooflight, choose **Go to the Plant** and locate the unconnected modules. Check the inverter and input, complete the strings if the configuration allows it or redraw the affected connection. Review **Checks** and press F5. If capacity stays the same while connected module count and kWh rise, you have brought part of the existing layout into service. Record any modules intentionally left disconnected.

<a id="il-meteo-del-sito"></a>
## The site's weather

Hover over **Source** above the results. Read the origin and period and, for an EPW, the station and distance. Distinguish the weather selected for the next run from the source attached to the figures on display. Check the latter also in **Balance and economics**, in **Consumption** when demand is estimated from production, in **Plant** for conditions derived from the year and in the map legend. Identify synthetic weather explicitly.

A typical year combines hourly solar radiation, temperature and wind and can bring together months from different years. Use it to compare designs on the same weather basis. Explaining a meter reading for a particular past month would also require that month's weather and actual operating conditions. A discrepancy against a typical year alone cannot establish a fault.

<a id="pvgis"></a>
### PVGIS

Check the map location and available elevation first. With permission enabled, Meridiana may already have requested the data. Choose **From PVGIS** to update them. The European Commission's Joint Research Centre service supplies the typical year and, separately, the distant horizon profile. For these two datasets the program tries version 5.3 and, if necessary, 6 beta.

If the year arrives but the horizon does not, the weather may still be usable. In a valley, specifically check the horizon source before assessing early morning production. A tick enables use of the available profile. It cannot reconstruct the ridge by itself. Open **Details** on the status bar to distinguish maintenance, connection problems and missing data. Use **Retry** when the service becomes available again.

A valid year for the site remains available if an update fails. Acquired data stay in the cache and are included when you save the project, allowing offline recalculation on another computer. If you move the site, check that new data have been obtained. The program does not reuse weather from the old location for the new point. Under **File > Settings > Privacy** you can disable network access for weather.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Choosing a station and importing an EPW

For an industrial roof on the coast compare station and site wind exposure, elevation and distance from the sea. A nearby station across a ridge may be less representative than a more distant one on the same coast. Keep the rationale and a revision with the previous weather. Weather belongs to the shared site, so a new variant alone cannot separate the two datasets.

Choose **From EPW…** and select the local file. Import supports undo and works without network permission. It requires a complete hourly period from January to December with 8,760 data rows in calendar order. If rejected, check the header, frequency, missing values and extra days. Obtain a consistent file without filling gaps with zeroes. Check station, distance and period after F5 and again in the report. If the source years are missing, retain that qualification in the deliverable.

The horizon remains separate from the EPW. In fractional time zones one production interval can overlap two consumption hours. If 2 kWh span equal portions of each, the balance allocates 1 kWh to each hour, assuming constant mean power within the interval. Compare intervals on the same time basis when checking the register.

<a id="gestire-la-riserva-onebuilding"></a>
### Managing the OneBuilding fallback

In **New project** or site **Properties**, enable **OneBuilding** to allow a fallback EPW. The option starts off. A confidential project also requires permission for PVGIS. Disabling online weather in privacy settings keeps both services off.

When PVGIS cannot supply the year and the site lacks usable data, the program searches the local European catalogue for the nearest station within 30 km. This radius is a program setting for station selection. The search uses precise coordinates on the computer. Requesting the archive from climate.onebuilding.org reveals the station area. If no suitable station is available, use a checked local EPW.

With fallback weather in use and permissions enabled, the program checks PVGIS again on reopening and every 30 minutes. **Keep EPW** retains the figures. **Use PVGIS** changes the year and starts recalculation. **Undo** restores the previous data. Revisit the choice with **From PVGIS**. A manually imported EPW does not trigger periodic checks.

<a id="interpretare-il-secondo-parere"></a>
### Interpreting the second opinion

When available, **PVGIS, second opinion** displays the PVcalc result alongside the simulation. Read the period shown on the tile, the crystSi2025 technology and the 2005-2023 average from the SARAH3 database. The comparison uses its own model and aggregate losses. The multi-year mean can differ from the typical year even with identical geometry. A missing comparison response does not zero the local simulation.

If Meridiana gives 10,500 kWh against 10,000 kWh, the difference relative to PVGIS is +5%. Use **Months** to locate it. A winter discrepancy for a warehouse behind a tall building suggests checking shading at low sun angles. A uniform difference calls for checking connected capacity and loss assumptions first. Test these leads by changing one input at a time in the comparison copy.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Shadows and the sun map

Use the 3D view to identify the object casting the shadow, the map to locate its effect on the relevant plane and the annual calculation to quantify the electrical consequence. On a roof terrace with a stair enclosure, first check that the volume actually projects above roof level. An exclusion without height can keep modules clear without representing the volume that intercepts sunlight.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Following a day and reading the planes

On the 3D view's sun bar open the calendar from the date, choose the day and move the time slider to the start of the shift. Read site clock time. Start playback, stop when the shadow reaches the first row and compare morning and afternoon. Repeat in winter and summer from the same viewpoint. If the sun is below the horizon, change the time. Before correcting a shadow on an unexpected side, check north, site location and imported model orientation.

On the plan or in 3D, call up **View > Sun map** with I. Wait for the preview and then the detailed result. If the legend says **to be updated**, let processing finish or check the weather before reading values. Under **Colour**, choose **Roofs** to study available surfaces before placement or **Modules** to assess the actual layout. If no modules have been laid yet, switch back to roofs.

In **Automatic** mode, where modules tilt away from the roof, the annual irradiation map gives priority to the module plane. To compare a flush layout with a ballasted one, read the plane, unit and source in the legend and hover over the same locations. Similar colours on different scales can represent different values.

On an IFC model with an irregular pitch, some modules may sit on an auxiliary support plane. In section check the centre elevation and tilt relative to the imported roof. If the module map shows a band of shade that you cannot identify on the roof, check which plane the shadow crosses and at what height. Correct the reference geometry in a revision and compare the same modules with weather and connections unchanged.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Choosing what to compare

Under **Show**, choose **Loss %** to isolate the effect of obstacles relative to the same point without their effect. If a location would receive 1,000 kWh/m² and receives 900, the loss is 10%. Do not apply that 10% to the output of the entire string. Switch to **kWh/m²** to compare annual solar energy on each plane. A lightly shaded pitch can still receive less energy than a better oriented one.

With **Hours of sun**, choose 21 December, 21 June or the equinox reference of 20 March. Compare the edge next to the parapet with the centre of the pitch. The duration of solar access describes geometric obstruction on the chosen day. Two hours of low sun do not deliver the same energy as two hours near noon. Return to annual irradiation and recompute the variant before making a final choice.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Separating horizon, obstacle and row shading

In **Losses** record the settings for **Shading of the far horizon** and **Shading of the obstacles of the scene**. In a diagnostic variant switch off only the latter, recompute and record the kWh difference. Restore it before testing the horizon. The first test covers objects such as parapets, roof structures and neighbouring buildings, the second the distant terrain profile. Rows can still shade one another with scene obstacles disabled.

For tilted ground-mounted rows compare two pitches with the same tilt and module model. Check whether wider spacing has cost a whole row. On an east-west roof inspect both orientations at opposite times of day. For a canopy crossed diagonally by a tower shadow, compare two string layouts with the same modules. The shaded area may stay identical while electrical loss changes. Always check that the revised connections are feasible.

<a id="i-risultati"></a>
## The results

Read the four main figures together. When comparing two layouts on the same building, also record the connected modules, weather dataset, losses and AC power. This separates a higher yield per kWp from the effect of installing more modules.

<a id="energia-allanno"></a>
### Energy a year

The tile shows typical-year AC energy in kWh at the meter after simulated losses. This is the starting point for the balance. Sales still depend on demand, storage and export limits. In **Months**, check that monthly energies add up to the total within rounding. **Typical day** instead shows average power by hour and month. A higher morning curve can explain a bakery's preference for the east-facing pitch.

<a id="producibilità-specifica"></a>
### Specific yield

Divide annual energy by the rated kWp laid. With 12,000 kWh and 10 kWp you get 1,200 kWh/kWp. A 9 kWp variant producing 11,250 kWh reaches 1,250 kWh/kWp but supplies 750 kWh less per year. If you widened row spacing, compare total energy and self-consumption before choosing the second option.

<a id="indice-di-prestazione"></a>
### Performance ratio

PR compares specific yield with incident solar energy on the module planes, weighted by array capacity. With 1,200 kWh/kWp and 1,500 kWh/m² on the plane at a reference of 1 kW/m², the ratio is 0.80 or 80%. For multiple orientations use the weighted figure in **How it is computed**. Horizontal station data or a single roof value would give different denominators.

<a id="potenza"></a>
### Power

Read module kWp under standard test conditions (STC), inverter AC kW and the DC/AC ratio. With 10 kWp on 8 kW AC the ratio is 1.25. To quantify clipping, look for overload loss and individual inverter data. A rounded monthly average for a given hour may conceal the few hours when one inverter saturates while another runs below capacity.

<a id="leggere-e-conservare-un-grafico"></a>
### Reading and saving a chart

Hover over a bar, point or cell to read its category, series and value. With several series, click a legend entry to hide it and click again to restore it. In the shared tab header switch from **Chart** to **Table** to read values side by side and copy selected rows. Check whether columns represent energy, averages or percentages before adding them.

On long curves such as **Duration** in Consumption, use the wheel over the point of interest or drag with the left button to zoom into a range. Drag with the middle button to pan and double-click or choose **Show all** to reset the range. On charts without zoom the wheel scrolls the page.

To copy with the keyboard, click the point and press Ctrl+C. Menu or Shift+F10 opens its menu. Right-click a point and choose **Copy values** for a spot check, **Save SVG…** for a vector drawing or **Save PNG…** for an image. Check zoom and visible series first. Reopen the image and check the title, units and range before placing it in an external report. For complete hourly data use the [register](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Losses

Use the **Losses** chart to follow the steps from sunlight to the meter. Each change relates to its own step. For example, losing 10% of 100 and then 10% of the remaining 90 leaves 81. Adding the two percentages would incorrectly give 80. To explain a difference between variants, find the first step where values diverge.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transposition, reflection and temperature

**Transposition model** offers Perez 1990 as the starting point, Hay and Davies and the isotropic model. Compare them with identical weather if diffuse radiation matters when choosing between a sloping façade and a roof. **Ground reflectance (albedo)** starts at 0.20 and is a fraction. A higher value changes reflected radiation. It does not calculate rear-side generation for a bifacial module.

For glass reflection check whether the module has an incidence angle modifier (IAM) profile, for instance from a PAN file. Otherwise the ASHRAE model starts with b0 of 0.05. Before attributing a morning discrepancy to soiling, check behaviour at grazing incidence.

Under **Arrays**, set rear cooling for each sub-field to match the construction detail. The thermal model offers free air circulation (Uc 29), a ventilated duct behind roof-parallel modules (Uc 20) or an integrated insulated back (Uc 15). For an open canopy and an integrated roof, compare cell temperatures during high irradiance hours. A more insulated back dissipates less heat. Check the temperature loss and updated conditions in Plant.

<a id="distinguere-le-perdite-elettriche"></a>
### Distinguishing electrical losses

Follow the sequence from light reaching the cells to DC power. The program separates the effect of irradiance level from that of temperature. A module may receive the same annual irradiation as another yet spend more time in low light. Before attributing the difference to module type, check the behaviour described in the steps and any approximations reported for the available datasheet.

For a stepped building, identify a string crossed by the shadow of the upper storey. Lost light and the electrical consequence for modules in series are separate contributions. By default the calculation applies the full electrical effect of shading. When assessing optimizers, check which modules share each device and compare net energy after conversion. Device losses or subsequent clipping may absorb part of an upstream gain.

<a id="impostare-le-perdite-di-esercizio"></a>
### Setting operating losses

In **Losses** start with the values stated in the project. A new configuration starts at 2% soiling, zero module quality loss and 1% mismatch. A negative quality loss represents a gain. Document each change. For a dusty depot compare two annual soiling assumptions without treating a reading after months of drought as a reliable annual average.

Keep **LID from the module's datasheet** selected to use the stated first-year loss or the 1% fallback if absent. To specify a percentage, clear the box, enter the figure and check its origin in the calculation steps. Avoid counting it again in the annual degradation used for the balance.

Initial wiring losses are 1.5% DC at STC and 1% AC at rated AC power. These are reference conditions. Annual losses depend on hourly loading. For a canopy far from the substation, enter estimates from the cable calculations at the corresponding conditions. Unavailability starts at zero and represents an overall reduction. For a planned midsummer shutdown, assess the specific hours separately.

<a id="come-è-calcolato"></a>
## How it is computed

Open the tab of this name or follow the link from the help panel to the relevant step. Read the formula, explanation, figures and units, origin of each input, result and reference. Distinguish designer choices from defaults, datasheets, weather sources and modelled quantities. With multiple arrays, check which orientation each step refers to before comparing it with the total.

When a step includes a numerical example, identify the hour or array it concerns and compare the substituted values with the quantities below the formula. Right-click the expression and choose **Copy formula (LaTeX)** to retain its source. Include values, units and sources when quoting it in a calculation note.

Finish with **What the model does not include**. If the design depends on snow, spectral response, bifacial gain or transformer losses, identify what the calculation actually covers and keep supplementary calculations separate. For a multi-input inverter check the available data for each input before extending an overall result to individual MPPTs. State any approximations that could affect the choice in the deliverable.

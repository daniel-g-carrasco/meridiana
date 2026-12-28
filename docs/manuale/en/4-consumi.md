<a id="4-consumi"></a>
# 4. Consumption

How much energy will the workshop use while the rooftop array is generating? Two sites using 12,000 kWh a year can give very different answers. One works Monday to Friday, the other runs cold stores overnight. Before sizing the system, establish when the site draws power and check that the simulation reflects its closing hours.

<a id="da-dove-vengono"></a>
## Where it comes from

Open **Consumption** with Ctrl+4 and choose **Base**. Use a bill to identify the supply point. Enter the **POD code**, choose **Supply** from Domestic, Other uses at low voltage and Medium voltage, and enter **Contracted power** in kW. If the code is flagged, check the sequence IT, three digits, E and eight digits. This checks the format. Entering the code does not retrieve meter readings.

Define the load boundary. If the roof supplies only the workshop, leave out the separate office meter. Where a generator already operates, grid imports may omit demand met on site. Reconstruct demand over matching intervals from the available records before modelling a replacement. If you have only import readings, identify exactly which load you are modelling.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Choosing a basis and preserving readings

Use readings if they cover representative operation, monthly bills if you know the seasonal pattern, or annual bands if all you have is a tariff breakdown. With one total you can explore several plausible schedules. Record the period and distinguish actual readings from estimates and adjustments. Adding twelve bills with overlapping dates counts part of the load twice.

Save a revision before changing the basis. Switching away from a measured curve removes the readings from the calculation and the current data. Returning to an annual total clears the finer breakdowns. Undo the change immediately to recover them, or reopen the revision or import the original file again. Variants in the same project share consumption data.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### From an annual total to a working week

Choose **Yearly total**, enter 12,000 under **Yearly consumption** and select a **Typical profile**. With **Office**, check **Week** for the difference between a weekday afternoon and Sunday. Switch to **Constant** without changing the total and recompute. Average load remains about 1.37 kW, or 12,000 kWh divided by 8,760 hours. In the second case the duration curve becomes horizontal. If the total changes too, check whether the field is still set to automatic.

For a home, distinguish daytime occupancy from absence during working hours. For industry, compare one weekday shift, two shifts including Saturday morning and continuous operation. Shops, schools and hotels each have their own profile. The shape weights hours, day types and months differently. Even if the total comes from a bill, the resulting peak hour is still an estimate.

Under the Italian profile, zero in the annual field invokes the automatic estimate. Up to 20 kWp the program assumes a home. Above that size it assumes a single-shift business with demand based on production where available, or estimated from system capacity. This is a modelling convention. On a warehouse, similar annual production and consumption may therefore be a consequence of the estimate itself. Check the explanation below the fields and the source before drawing conclusions about site operations.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Preserving seasonal demand when entering bills

Under **Yearly, by band**, try 6,000 kWh for F1, 4,000 for F2 and 2,000 for F3. Select **Compute**, check the 12,000 kWh total and compare the three sums in the **Months** table. Changing the profile redistributes energy within each band while preserving the three energy totals. A band left at zero alongside two completed bands contributes nothing. Obtain the missing reading before accepting the split.

If the workshop closes in August, switch to **Month by month and band (bills)**. The grid may initially contain rounded figures from the previously calculated load. Replace them all, one month per row, confirming each cell. Compare the three August cells together with standby consumption, then the twelve rows with the annual statement. The calculation now preserves each month and band combination. The profile still determines which hours within each combination account for those kWh.

<a id="preparare-il-csv-del-contatore"></a>
### Preparing the meter CSV

Work on a copy with one header row and one metering point. Put the day before the month and use the start time of each interval. If the supplier stamps readings at the end of intervals, move each reading to its start, including the midnight reading. Keep the original to check day boundaries. The reader recognises tabs, commas and semicolons. With a decimal comma, use one of the other two delimiters.

**One row per interval.** Keep the date and time together or in two columns, plus a single value column. For example, with the header `Data,Ora,kW`, the row `15/01/2025,08:15,4` represents an average of 4 kW. Remove counters, totals, reactive energy and exports from the copy. The reader may treat the last numeric column as the reading and combine other fields with the date. A plausible total alone cannot identify the correct column.

**One row per day.** Keep the date followed by 24, 48 or 96 numeric columns in sequence, for hours, half-hours or quarter-hours respectively, starting at midnight. Remove the daily total column. Check that the number of readings is consistent. For days with repeated hours, prefer individual interval rows with explicit UTC offsets.

<a id="importare-e-controllare-le-unità"></a>
### Importing and checking units

Select **Measured curve (CSV)**. Before choosing **Import a CSV…**, set **energy per interval (kWh)** or **average power (kW)**. You can also open the file picker with **Curve** or **Computation > Import a load curve…**. Check the number of imported values and compute the year. The count refers to recognised readings, which can outnumber the resulting hours.

Four successive quarters averaging 4 kW each represent 1 kWh apiece, or 4 kWh in total. If the hour shows 16 kWh, you probably read kW as kWh. Conversely, if the file already shows four readings of 1 kWh, choosing kW would give just 1 kWh in total. Correct the unit and import again. For timestamped rows, the program converts power using the median spacing between distinct instants. Standardise the data first if the sampling frequency changes.

<a id="verificare-calendario-e-lacune"></a>
### Checking the calendar and missing readings

Readings in the same hour are added together. Duplicate rows can inflate demand, while a missing quarter can reduce it without leaving a missing hour. Check for duplicates, negative signs, gaps and changes of scale before importing. If no valid pairs are found, check the header, delimiter, date and decimal separator on an ordinary row and one with fractional values.

When clocks go back, two local readings at 02:00 may represent different instants. ISO timestamps such as `2025-10-26T02:00:00+02:00` and `2025-10-26T02:00:00+01:00` let the program distinguish them. Without offsets, ambiguous hours may be lost and nonexistent spring hours may shift forward. A gap in the calendar alone is insufficient evidence of a shutdown.

The calculation maps days onto the reference year by looking near each date for the same weekday. It rejects a curve if more than 20% of hours are missing after alignment. Within that limit it interpolates gaps and may extend values at the ends. This tolerance gives no assurance of data quality. If the peak season is missing, recover that period or use bills and disclose the approximation.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Reconstructing demand at a mixed-use site

Consider a covered market with continuously running cold stores and PV canopies above van bays. If refrigeration and charging share a meter, check whether the main meter curve already includes the chargers before adding readings. In a quarter-hour with 6 kWh at the main meter, including 2 at the chargers, site consumption is still 6 kWh. Adding them again would raise it to 8 kWh precisely when you want to assess solar coverage.

To model new chargers, prepare a separate series of forecast increments outside the program, align it with meter intervals and import the sum into a separate revision. In **Week** look for the increase when vehicles return, then check that overnight base load is unchanged if charging ends during the day. If demand also rises on Sundays when vehicles are away, check the calendar used to construct the series.

At a school with a pitched roof and an evening sports hall, the hall may stay open when classrooms close. Compare the School profile with tariff bands in a holiday month and a teaching month. If evening use is significant, retain at least the monthly bills and state that training times remain estimated. Deciding whether the west pitch serves that load requires readings that distinguish late afternoon from evening.

<a id="i-risultati"></a>
## The results

In **How it is computed**, identify the basis actually used. If a synthetic profile still appears when you expect readings, check that the import finished and that you have not switched modes. For the shared inspection and copy commands see [charts](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Consumption a year

Compare the tile with the supply statement and **Months** with individual bills. For measured data, also investigate differences due to calendar mapping. In **Year**, each column is a day and each row an hour. A strong horizontal band suggests recurring use. An isolated column warrants checking that day's readings. **Typical day** averages by hour and month, smoothing away these very exceptions.

To display each day in 24 rows, the **Year** matrix averages the repeated autumn hour and interpolates the missing spring hour from its neighbours. The annual matrix of energy used on site follows the same convention. To reconcile totals use the hourly series with UTC offsets and avoid summing map cells.

<a id="le-fasce"></a>
### The bands

In the program's Italian calendar, **F1** covers working days Monday to Friday from 08:00 up to but excluding 19:00. **F2** covers 07:00 to 08:00 and 19:00 to 23:00 on those days and 07:00 to 23:00 on Saturdays. Other hours, Sundays and public holidays fall in **F3**. Check starts at 07:00 and 08:00 on an ordinary Tuesday. The difference affects savings when [prices](5-bilancio.md#prezzi) differ.

<a id="la-forma-dei-consumi"></a>
### Shape of the consumption

Read **Highest hour** as the highest hourly mean power. A brief start-up can exceed it. **Base load** is the fifth percentile, a level met or exceeded for about 95% of hours. An average load of 2 kW and a peak of 8 kW give a **Load factor** of 25%. **Duration** ranks hours by descending load. A peak on the left followed by a long low section indicates a few demanding hours but does not tell you when they occur.

Return to **Week** to locate them in the average week. Compare **Between 8 and 18** and **Weekends and holidays** with the stated opening hours. These shares can overlap. Saturday at 10:00 belongs to both. If the site operates only at night and the chart rises at noon, check the profile and time zone before proceeding to the balance.

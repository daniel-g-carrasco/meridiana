<a id="5-bilancio-ed-economia"></a>
# 5. Balance and economics

At a distribution centre with east-facing loading bays and a west-facing warehouse, the highest-yield design may still leave the morning conveyor start-up dependent on the grid. Start with a variant without storage or an export limit. Compute production with the chosen weather, check shifts under [Consumption](4-consumi.md) and open **Balance and economics** with Ctrl+5. After each change, select **Compute** and check the variant, source and calculated plant summary before comparing figures.

<a id="autoconsumo"></a>
## Self-consumption

This figure answers a producer's question. How much of all energy generated reaches local loads, directly or from the battery? Without storage, an hour with 6 kWh of generation and 2 kWh of demand gives 2 kWh of local use and 4 kWh of exports. If the next hour has no sun or storage and requires another 3 kWh, the grid supplies those 3 kWh. Self-consumption over both hours is 2 out of 6, about 33%. Netting two months of demand against generation would conceal this exchange.

In **Balance**, start with the monthly breakdown of production. With storage, the self-consumed segment of the bar represents direct use and **Into the battery** represents charging. The percentage tile counts energy actually returned to loads in addition to direct use. Adding both charge and discharge as useful energy would count the same energy twice.

<a id="autosufficienza"></a>
## Self-sufficiency

From the user's perspective, the 2 kWh supplied in the example cover 40% of the 5 kWh demand. In the second **Balance** breakdown, add direct supply, battery discharge and grid imports for each month. The sum should match monthly consumption. If self-consumption is high but self-sufficiency low, examine expansion onto unused roof pitches. If you already export heavily yet buy power in the evening, try a later generation profile or shift demand before sizing storage.

In **Year**, each column represents one day and each row one hour of energy used on site. Read light and dark areas against the chart scale. To interpret a weekend lull, compare the same period in **Consumption > Year**. If refrigeration demand continues but solar supply falls away, check the hourly register. If demand also drops, site operation is the constraint.

<a id="imporre-un-limite-allo-scambio"></a>
### Setting an export limit

In the economics properties under **Energy fed in**, distinguish **no limit** from zero in **Export limit**. Zero prevents all exports. Enter the limit in kW, recompute and look for the curtailed kWh in the details. In the 6 kWh hour above, without a battery and with a 1 kW limit, 2 kWh are used, 1 exported and 3 curtailed. Available production remains 6 kWh. Include curtailment alongside the bar segments to reconcile the total.

The limit applies after direct use and charging. If a parking canopy supplies weekday charging only, inspect summer Sundays separately. A battery already full on Saturday cannot absorb surplus indefinitely. The hourly step supports an energy estimate. Transient behaviour and export controller performance require separate data and checks.

<a id="configurare-una-batteria-reale"></a>
### Configuring an actual battery

In **Plant > Storage > Configure**, use **Choose battery…**. Identify the complete system and its usable energy. For a retrofit with an independent converter choose AC coupling and a battery specified for that use. For DC coupling select the project's hybrid inverter under **Storage inverter**. If the expected unit is missing, check the inverters installed in the variant first.

Enter the number of **Complete battery systems in parallel**. Two systems with 5 kWh usable each provide 10 kWh if the pairing allows it. Do not enter the number of internal modules in a single system. A shared converter may limit power even as capacity increases. Efficiency must cover a full AC round trip, either explicitly specified on that basis in the datasheet or entered by the designer. Discharge efficiency alone is insufficient.

Read the result before applying. For **Incompatible configuration**, correct the coupling, model or quantity. For **Compatibility unknown**, look for evidence covering the exact models, even within one brand. A documented pairing can still lack voltage, current, charge or discharge power limits or the permitted quantity. If calculation stops, supply documented data or revert to the case without storage. Reassign the battery after replacing a hybrid inverter. Use **Remove storage** to take the system out of the design from this dialog.

Choose **Apply storage configuration** and check the model, **How many** and installed cost per usable kWh under **Balance and economics > Storage**. You can also reopen the catalogue or choose **No battery** here. If you change the quantity, recheck the limits in Plant. After computing, compare capacity and energy supplied to loads in the summary. Capacity measures how much you can store at once. The second figure adds up discharges over the year.

<a id="controllare-il-ciclo-giornaliero"></a>
### Checking the daily cycle

The balance starts with empty storage. It charges from surplus PV and discharges against residual demand within power and capacity limits. As a check, in a complete cycle 4 kWh taken in at 90% round-trip efficiency can return 3.6 kWh given enough demand and time. Allow for energy still in storage at the end of the period. Compare cases from the same initial state and inspect the first active hours in the register.

The program uses AC production and applies equivalent round-trip efficiency once, even with DC coupling. It gives no credit for recovering inverter clipping. The result does not represent tariff arbitrage, overnight grid charging or backup autonomy. If storage contributes little, look first for surplus hours and then for subsequent grid demand. A school closed for weeks may lack the second condition.

<a id="il-primo-anno"></a>
## The first year

Open **Bill** and compare the columns with and without the system month by month. The calculation covers the variable component at the prices entered. Avoiding 100 kWh at €0.25/kWh saves €25. Selling 40 kWh at €0.10/kWh over the same period earns a separate €4. Do not subtract it again from the column with the system. Sum the monthly differences and compare with **Saving, first year**, allowing for rounding.

<a id="simulare-una-comunità-energetica"></a>
### Modelling an energy community

Under the Italian profile, keep a baseline variant and enable **The system is in a community (CER)** in the other. Enter the shared percentage, expected zonal price in €/MWh, TRASE in €/kWh and capital grant percentage. Check the zone inferred from the address or select North, Centre or South and islands explicitly. In **How it is computed**, check the zone, tariff and incentive separately from sales.

With 1,000 kWh exported, a 60% share gives 600 kWh of modelled shared energy. The estimate applies the percentage to annual exports without reconstructing the other members' hourly imports. An export limit or storage can reduce this basis. The model applies the premium tariff and TRASE component to shared energy for the first twenty years of the analysis. The grant affects the tariff adjustment and is not automatically deducted from investment. Document eligibility and the basis for the assumptions separately.

<a id="valore-attuale-netto"></a>
## Net present value

Under **Financial parameters** set the term, discount rate, energy price growth, running cost growth and module degradation. The Italian profile starts at 25 years, a 4% discount rate and 2% annual growth for both series. Minus one for degradation requests the datasheet value. If absent, the calculation uses 0.4% per year. Degradation reduces production from year two. Keep it separate from initial light-induced degradation.

In net present value (NPV), initial expenditure counts in full. At 4%, a net receipt of €104 one year from now is worth €100 today. The program sums discounted flows and deducts the initial outlay. A positive NPV indicates a surplus under the stated assumptions. To test dependence on price growth, duplicate the design and set price growth to zero, leaving everything else unchanged. Check the difference in NPV alongside energy in kWh, which should stay unchanged in this test.

<a id="il-rendimento"></a>
## Return

Under **Investment and running costs** choose between turnkey cost per kWp and a total quotation. A positive total takes precedence and is assumed to include the battery. Without a total, take for example 10 kWp at €1,300/kWp plus 5 usable kWh at €650/kWh. The **Investment** tile should show €16,250. With an all-inclusive quotation of €15,000 it should show €15,000. When removing storage, update the quotation total too.

In the Italian profile, running costs start at €20/kWp per year. Inverter replacement defaults to year 12 at €150/kW of AC power. Set the year and cost from the quotation, or use year zero to exclude the event. With 8 kW AC, look for a €1,200 replacement in the chosen year. The optional **Tax deduction over 10 years** divides the specified percentage of investment into ten equal instalments. Enter it only as a documented assumption.

In **Year by year** look for a dip in net cash flow when the inverter is replaced and for the effect of deductions ending. In **Cash flow**, see where cumulative cash flow recovers the investment. Distinguish simple payback from discounted payback in the details. If recovery falls outside the study period, report it as such. Lengthening the analysis changes the economic assumption.

The **Internal rate of return** is the rate that makes NPV zero. If the program cannot determine it, inspect the signs of the cash flows and use NPV at the stated rate. **Levelised cost** divides the present value of investment, operation and replacement by discounted production. It covers all generation, including energy that displaces no purchases. With limited exports, check curtailment and actual savings as well.

<a id="prezzi"></a>
## Prices

Under **Energy bought** enter the avoidable variable cost for F1, F2 and F3, including applicable taxes. Leave out fixed charges that remain even with no imports. For a flat tariff enter the same value three times. Under **Energy fed in** enter the sale value per kWh. A price of €100/MWh is €0.10/kWh. If sales unexpectedly dominate NPV, check this conversion first.

The initial Italian prices of €0.25/kWh for purchases and €0.10/kWh for sales are indicative. Review remaining defaults in **How it is computed** and **Checks**. For a workshop with an evening shift, change only F2 and check that the change in savings reflects the kWh actually supplied in that band. A battery discharging in the evening avoids purchases at the discharge hour's price.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## From sizing curves to variants

Open **Size**. Compare self-consumption and self-sufficiency as kWp changes, then read NPV at the same horizontal position. The reference marks the current design. The sweep scales generation, rated powers and any total quotation proportionally. It keeps the load and storage configuration. A second north-facing roof with a high parapet will have a different profile. Before adopting the chart maximum, lay out that roof in a variant and recompute shading.

Under **Storage** compare self-sufficiency and NPV against capacity instead. These curves explore generic batteries with power in kW equal to half their capacity in kWh, 90% round-trip efficiency and the specified unit cost. For a total quotation the comparison replaces the original battery, estimating its cost at the same unit price. If coverage flattens and NPV falls between 5 and 10 kWh, check the smaller commercial model and its actual power.

<a id="confrontare-due-progetti-realizzabili"></a>
### Comparing two buildable designs

Choose **Variants > New variant from this one…** (Ctrl+Shift+N). Give the options clear names such as “East bays without storage” and “East bays with storage”. You can rename the active variant from the menu. Select the one to edit on the bar. Site, buildings, obstacles and consumption are shared. Sub-fields, equipment, connections, losses and economics distinguish the options. Use separate revisions to compare different building geometries or shift patterns.

Run **Variants > Compare the variants…** (Ctrl+Shift+C). Wait for every column to finish computing. If an error replaces values, return to that variant and correct the cause. Compare capacity, yield and shading first, then coverage, investment, NPV and payback. Each row's highlighted best value may belong to a different design. Copy the table and record the weather, load profile and quotation dates. To delete a variant, switch to another one first and check the name to be removed.

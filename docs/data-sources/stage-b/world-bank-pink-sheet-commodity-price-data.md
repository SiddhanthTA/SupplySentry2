# Stage B source assessment — World Bank Commodity Markets Pink Sheet

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; downloadable workbook retrieval and workbook-level schema inspection remain pending.  
**Source role:** Supporting global commodity-price context and historical price benchmarking.

## 1. What this source provides

The World Bank's Commodity Markets “Pink Sheet” publishes prices for a broad basket of internationally traded commodities. It groups series into energy, agriculture/food, beverages, raw materials, fertilizers, metals and minerals, and precious metals, alongside category/total price indices.

Examples visible in the December 2, 2026 release include:
- energy: Australian/South African coal, crude oil benchmarks (Brent, Dubai, WTI), natural gas and LNG;
- agriculture and food: cocoa, coffee, tea, oils/meals, grains, and other food commodities;
- raw materials: timber, cotton and rubber;
- fertilizers: DAP, phosphate rock, potassium chloride, TSP and urea;
- metals and minerals: aluminum, copper, iron ore, lead, nickel, tin and zinc;
- precious metals: gold, platinum and silver.

Each series is reported with a unit (for example USD per metric ton, USD per barrel, USD per kilogram or an index base). The December 2026 Pink Sheet includes annual averages, quarterly averages and monthly averages through **November 2026**.

## 2. SupplySentry2 relevance

The Pink Sheet can provide a broad global benchmark for changes in commodity prices. It may help answer questions such as:
- Is a particular input becoming more expensive over several months?
- Did a commodity price spike coincide with a conflict, disaster, trade restriction or transport disruption?
- Is a commodity's price moving unusually compared with its previous monthly/annual levels?

This is a **context/market signal**, not an operational logistics source. A higher benchmark price does not prove a shortage, delayed shipment, supplier shutdown, port closure or transport disruption. Prices can move because of demand, inventories, production, currency movements, policy, weather and other factors.

### Fit for EV/battery-material examples

The published December 2026 metals table includes **copper and nickel**, which are relevant to battery and electrical supply chains. It does **not** list lithium, cobalt, graphite or rare-earth magnets among the displayed Pink Sheet metal/mineral series. Therefore, it cannot by itself monitor all of the project's potential battery-material watchlist. Do not assume that “global commodity prices” means every strategic mineral is represented.

## 3. Official access points

- World Bank Commodity Markets landing page: https://www.worldbank.org/en/research/commodity-markets
- Pink Sheet detail page: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/world-bank-commodities-price-data-the-pink-sheet
- December 2026 PDF snapshot: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Pink-Sheet-December-2026.pdf
- Historical monthly workbook: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx
- Historical annual workbook: https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Annual.xlsx
- World Bank Data Catalog metadata: https://datacatalog.worldbank.org/search/dataset/0038238/commodity-prices-history-and-projections
- World Bank summary dataset terms: https://data.worldbank.org/summary-terms-of-use

The landing page, at the time of this assessment, identified the latest monthly release as **December 2, 2026**, containing November 2026 prices, and listed the next update as **January 5, 2027**.

## 4. Access method, authentication and data formats

- The Pink Sheet is delivered as downloadable files and publications, not as a documented live REST API in the materials reviewed.
- The landing page exposes a monthly XLS workbook and an annual XLS workbook.
- Monthly PDF releases provide a static, human-readable price table.
- No API key, OAuth token or user account is stated as necessary for the public downloads.
- **Formats verified from official listings:** XLS/XLSX workbook downloads and PDF monthly reports.
- The historical monthly workbook is the likely machine-ingestion target; PDF should be treated as a human-readable publication/snapshot, not the primary data source.
- The Data Catalog exposes dataset metadata in machine-readable formats such as JSON, but that metadata interface is not itself a commodity-price timeseries API.

The actual monthly workbook could not be retrieved by the hosted research runtime during this pass. The XLSX sheet names, exact column layout, date encoding, missing-value markers, revision behaviour and full monthly start/end range therefore remain **unverified at workbook level**. This is a research-environment retrieval limitation, not evidence that the World Bank download is unavailable to the user.

## 5. Geographic and temporal coverage

- The dataset is a global set of benchmark commodity prices, not a country-by-country supplier or transaction database.
- The Pink Sheet landing page lists monthly prices and annual prices separately.
- The December 2, 2026 PDF has annual values for 2023–2025, quarterly values from 2025 onward, and monthly values for September, October and November 2026.
- The Data Catalog metadata (last updated May 14, 2025) reports world geographic coverage and temporal coverage 1960–2030. However, that same metadata page labels periodicity as “Annual”, while the current Pink Sheet page provides a monthly workbook and monthly PDF tables. Treat the catalog period field as stale/ambiguous until the actual workbook has been inspected. Do not claim that every series has uninterrupted monthly observations from 1960.

The landing page's next scheduled update is a publication schedule, not a guaranteed service-level commitment.

## 6. Update frequency and historical depth

- The World Bank Data Catalog metadata says commodity prices are updated on the **second business day of each month**.
- The live Commodity Markets page at the research date listed the December 2, 2026 release and January 5, 2027 as the next update. This is consistent with a monthly cadence, although the precise date can shift with the calendar.
- Forecasts are updated twice a year, in April and October, according to the Data Catalog description. Forecasts should be kept separate from observed historical prices.
- The official catalog metadata reports temporal coverage 1960–2030, but its periodicity field is inconsistent with the current monthly workbook listings; verify each series' historical coverage from the workbook before designing any analysis.

This is appropriate for monthly trend context and retrospective analysis, not minute-by-minute disruption detection.

## 7. Pricing, quota and rate limits

- The monthly and annual files are publicly listed as downloadable XLS workbooks; the PDF reports are publicly listed.
- No paid subscription or API key requirement is shown for the public Pink Sheet files.
- Since the Pink Sheet is a file-download publication rather than a documented API, an API requests-per-minute quota is not applicable.
- The public pages reviewed do not specify a numeric file-download request quota or a formal polling rate. Avoid repeatedly downloading the same workbook; check the monthly release page on a monthly schedule instead.
- “No documented API quota” must not be interpreted as permission to mirror the site aggressively.

## 8. Licensing and reuse

World Bank dataset summary terms state that, unless dataset/indicator metadata say otherwise, data may be copied, distributed, adapted, displayed or included in products for commercial or non-commercial purposes at no cost under **CC BY 4.0**. Attribution to the World Bank and data providers is required, and the terms say that dataset APIs may be used to facilitate access. The terms also warn that third-party data can carry additional restrictions and that the actual dataset metadata/terms control.

The Commodity Prices Data Catalog record classifies the dataset as Public and lists CC BY 4.0. That metadata record was last updated May 14, 2025, so the specific licence notice attached to the file/current release should be checked again when retrieving the workbook. Do not use the World Bank name/logo in a way that implies endorsement.

## 9. Data-quality and interpretation risks

Potential strengths:
- global benchmark series from a recognised international institution;
- clearly labelled commodity names and measurement units in the published report;
- multiple time aggregations (monthly, quarterly and annual);
- categories and indices useful for macroeconomic comparison;
- historical dataset downloads and public licensing metadata.

Limitations:
- benchmark/representative prices may not match a specific buyer's contract, supplier, grade, region, currency or delivered cost;
- the series do not identify individual shipments, suppliers, factories or inventory levels;
- global price data can be affected by demand and financial-market factors unrelated to a local disruption;
- some strategic minerals relevant to EV batteries are not in the displayed Pink Sheet metal basket;
- workbook-level missing values, revisions and per-series history are not yet inspected;
- monthly update frequency is too slow for live operational alerts.

Preserve the original commodity name, unit, observation period, publication date and source version. Never combine price series with different units without an explicit normalisation step.

## 10. Complementarity within SupplySentry2

The Pink Sheet could complement:
- UN Comtrade, which provides country/product trade values and quantities rather than global reference prices;
- geopolitical/news sources, which can describe events that may affect supply or demand;
- transport feeds, which can report actual movement incidents, delays or closures;
- weather/disaster sources, which may provide an environmental context for agricultural or mining supply.

Example: a conflict event near a major producing region, a transport disruption reported by a transport-specific feed and a subsequent monthly nickel/copper benchmark movement can be presented as three separate observations. The price movement does not prove the conflict caused a shortage or that a specific company was affected.

## 11. Practical testing status

**Completed:** reviewed the current World Bank commodity landing page, latest dated Pink Sheet release, December 2026 PDF price tables (including the metals/minerals table), historical monthly/annual workbook links, Data Catalog metadata and summary dataset terms.

**Not completed:** the monthly XLSX workbook was not retrieved by the hosted research runtime, so its exact sheet structure, full series list, completeness, missing values and monthly history were not inspected. No API request test applies because no Pink Sheet REST API was identified.

For a later local workbook test, download the monthly XLSX and inspect:
- sheet names and row/column counts;
- first/last observation dates per commodity;
- commodity labels and units;
- blank, dash or other missing-value markers;
- whether monthly data are revised in later editions;
- whether the 1960–2030 catalog metadata matches the monthly series;
- whether the target critical minerals are present (do not assume they are).

## 12. Provisional assessment

**Provisional fit: useful optional commodity-market context, not a core operational disruption source.**

Reasons to keep:
- public monthly and annual downloads;
- globally relevant benchmark prices and multiple commodity categories;
- a monthly publication cadence;
- CC BY 4.0 metadata and generally permissive World Bank dataset terms;
- can complement trade statistics and transport/disaster/geopolitical evidence.

Reasons to limit its role:
- no documented live API;
- monthly rather than real-time;
- no supplier, shipment, stock or route information;
- the current metals table includes copper and nickel but not all battery-critical materials;
- workbook-level structure and series history still need inspection.

**Stage B disposition:** retain as a low-to-medium priority supporting dataset candidate for commodity price context and historical analysis. Do not include it in the minimum operational transport-source set by default. UN Comtrade and a price series answer different questions, so there is some complementarity, but the Pink Sheet is only useful if price context is a project requirement.

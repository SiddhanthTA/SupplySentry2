# Stage B1 Supplement: Historical Benchmarks, Trade Context and Map Reference

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Stage:** B1, quick feasibility screen of additional candidates not yet covered by a dedicated Stage B report  
**Decision type:** research disposition only; not integration approval.

## 1. US Bureau of Transportation Statistics (BTS): Airline On-Time Performance

**What it contains.** BTS publishes monthly airline on-time performance data for US domestic non-stop flights. The reporting-carrier data include scheduled and actual departure/arrival times, delays and delay causes, cancellations, diversions, taxi times and related fields. The reviewed dataset page reports a long historical period beginning in 1987 and data availability through October 2026.

**Strength.** This is a large, structured and reproducible historical benchmark. It could support tests of flight delay/cancellation classification, temporal analysis and baseline distributions.

**Limitations.** It is US domestic coverage, published with a lag, and describes reporting-carrier operations rather than the entire global aviation system. It does not identify cargo manifests or connect a public record to a fictional company's shipment. A benchmark based mainly on passenger airline reporting cannot be represented as freight-specific ground truth.

**Access and rights.** The public download is accessible through BTS TranStats. Confirm the dataset's current download conditions and cite the exact release used. Do not commit a large raw extract to the public GitHub repository unless the terms clearly permit it.

**B1 disposition: KEEP AS OPTIONAL HISTORICAL BENCHMARK.** Advance only if the evaluation includes a US air corridor and the paper needs historical flight-delay baselines. Do not add it as a live source connector.

**Official reference:** [BTS Airline On-Time Performance](https://transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D&gnoyr_VQ=FGJ).

## 2. Eurostat air transport statistics

**What it contains.** Eurostat publishes airport-level and country/partner air-transport statistics, including passengers, freight/mail tonnes and flight numbers. The catalogue contains monthly and other periodic series; the available geography and granularity depend on the dataset.

**Coverage and timeliness.** Coverage is European (EU, EFTA and selected candidate countries, depending on the series). Reference periods are released with a lag. Some datasets update twice monthly after release, but the publication deadline can extend months after the reference period. A frequent catalogue update must not be mistaken for real-time flight events.

**Strength and limitations.** Freight/mail and flight aggregates can support historical context and scenario calibration for European airports. They do not provide live aircraft tracks, current cancellations or a shipment manifest. Aggregate airport totals cannot prove that a particular aircraft or company's cargo was affected.

**Access and rights.** Eurostat's dissemination services provide API access and formats such as SDMX-ML, SDMX-CSV and JSON-stat. Select a named dataset and check its metadata, update timestamp, flags and terms before using it.

**B1 disposition: KEEP AS OPTIONAL BENCHMARK.** Useful if the synthetic network includes Europe or the experiment requires a public air-freight baseline. Otherwise defer to avoid adding an unrelated regional statistical layer.

**Official reference:** [Eurostat air transport statistics](https://ec.europa.eu/eurostat/web/transport/information-data/air-transport).

## 3. Eurostat trade and industrial statistics

**What it is.** Eurostat is a statistical portal with many separate datasets covering international trade, production, industry and transport. It is not one single trade API with one common update schedule or schema.

**Potential value.** A carefully selected dataset may help compare European imports/exports or industrial/material dependency over time, particularly where European countries are part of a fictional supply network.

**Limitations.** Monthly, quarterly and annual data are statistical aggregates with release delays. Reporter/partner/product detail depends on the selected table. These data do not identify supplier orders, cargo shipments or live transport disruption. The portal-level discovery result is not sufficient to nominate a specific dataset for integration.

**B1 disposition: DEFER UNTIL A EUROPEAN MATERIAL/TRADE QUESTION IS DEFINED.** Do not create a generic Eurostat connector. Select one dataset by material, country, period, update lag and exact schema only when that information is needed.

**Official reference:** [Eurostat data browser](https://ec.europa.eu/eurostat).

## 4. NOAA/National Hurricane Center historical cyclone archives (HURDAT2)

**What it contains.** The National Hurricane Center publishes historical best-track files for Atlantic and Northeast/North Central Pacific tropical cyclones. The reviewed archive describes Atlantic records from 1851 through 2025 and Northeast/North Central Pacific records from 1949 through 2025, with updates made in September 2026. Records include time-stepped track positions and intensity-related fields.

**Strength.** The long historical record is useful for repeatable cyclone scenarios, retrospective tests and route/asset proximity experiments within the covered basins.

**Geographic and semantic limits.** It is not a live warning feed and does not provide Indian Ocean cyclone coverage in the HURDAT2 files reviewed. It should not be used as a global cyclone dataset or as evidence that a particular port/road/airport was closed. Best-track records are retrospective analyses, not operational warning messages.

**B1 disposition: CONDITIONAL HISTORICAL BENCHMARK.** Retain only if a historical Atlantic/Pacific cyclone scenario is required. For India-focused live hazards, prefer the relevant official regional warning source plus global event-discovery candidates.

**Official reference:** [NHC data archive](https://www.nhc.noaa.gov/data/).

## 5. Natural Earth geographic datasets

**What it contains.** Natural Earth provides small-scale vector and raster geography such as country boundaries, coastlines and populated places at 1:10m, 1:50m and 1:110m scales.

**Licence.** Natural Earth describes its data as public domain and permits use without a required attribution or permission request. The project should still cite it as good research practice and retain the dataset version.

**Fit and limitations.** This is useful for overview maps, country outlines and low-detail contextual geography. It is not suitable for road, rail, port, runway or facility-level spatial matching. Its scale and generalisation are intentionally too coarse for operational exposure calculations.

**B1 disposition: DEFER / OPTIONAL MAP BASEMAP.** Use only for map presentation if PostGIS/OSM or the selected authoritative location reference does not already meet the visual need. Do not use it as the network geometry or as evidence of infrastructure location.

**Official references:** [Natural Earth data](https://www.naturalearthdata.com/); [Natural Earth FAQ](https://www.naturalearthdata.com/about/faq/).

## 6. World Bank and international statistical geographies

**What was discovered.** The Stage A entry points broadly to World Bank country indicators and international statistical geography. It is not a defined transport data product or one operational API.

**Potential role.** Country codes, country names, region groupings and macroeconomic indicators can be useful for display, aggregation or contextual analysis. They are not a substitute for port, airport, road, rail or facility reference data.

**Limitations.** The candidate is too broad to evaluate as one source. The relevant indicator and geography must be selected individually. Generic country-level indicators are unlikely to change an operational supply-chain exposure decision once the network's actual locations and material dependencies are modelled.

**B1 disposition: REJECT AS A DISTINCT OPERATIONAL SOURCE.** If a later research question requires a country-level indicator, select that named World Bank dataset separately and record its definition and release lag. Do not create a generic connector.

**Official reference:** [World Bank Data](https://data.worldbank.org/).

## 7. WTO trade datasets: umbrella catalogue

The Stage A entry labelled WTO trade datasets overlaps the already assessed WTO Trade Monitoring Database and Quantitative Restrictions Database. It is an umbrella catalogue, not an additional independent provider or data feed.

**B1 disposition: DUPLICATE / MAP TO EXISTING REPORTS.** Use the WTO TMDB and QR reports for those two named datasets. If another WTO dataset is later selected, assess it by its exact dataset identifier, fields, update process and licence rather than adding a catch-all connector.

**Existing deeper reports:** [WTO Trade Monitoring Database](../stage-b/wto-trade-monitoring-database-tmdb.md) and [WTO Quantitative Restrictions Database](../stage-b/wto-quantitative-restrictions-database-and-api.md).

**Official reference:** [WTO data portal](https://data.wto.org/).

## Summary decisions

| Candidate | B1 disposition | Best role |
|---|---|---|
| US BTS Airline On-Time Performance | KEEP AS OPTIONAL HISTORICAL BENCHMARK | Historical US domestic flight delay/cancellation analysis |
| Eurostat air transport | KEEP AS OPTIONAL BENCHMARK | European airport freight/flight aggregate baseline |
| Eurostat trade/industry portal | DEFER | Select a specific series only when a European material/trade question exists |
| NHC HURDAT2 | CONDITIONAL HISTORICAL BENCHMARK | Atlantic and Northeast/North Central Pacific cyclone replay |
| Natural Earth | DEFER / OPTIONAL MAP BASEMAP | Small-scale country/coastline map context |
| World Bank statistical geographies | REJECT AS DISTINCT OPERATIONAL SOURCE | Use a specific country indicator only if justified |
| WTO trade datasets umbrella entry | DUPLICATE | Already represented by the TMDB and QR reports |

**B1 outcome:** keep BTS and Eurostat air statistics as optional historical evaluation datasets, not live connectors. HURDAT2 is only relevant to the covered cyclone basins. Natural Earth and broad World Bank geography add little to network-level analysis already based on more suitable references.

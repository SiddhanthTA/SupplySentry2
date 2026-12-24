# Stage B1 Supplement: Maritime Activity, Marine Observations and Weather Distribution

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Stage:** B1, quick feasibility screen of candidates not yet given a dedicated Stage B report  
**Decision type:** research disposition only; not integration approval.

## 1. UNCTAD maritime transport statistics

**What it contains.** UNCTAD's maritime statistics catalogue links to country and global series covering merchant fleets, fleet ownership, ship recycling/building, seafarer supply, liner-shipping connectivity, bilateral connectivity, port throughput, port calls, port-call performance/time spent in ports and seaborne trade. The reviewed 2026 Review of Maritime Transport points readers to annual and semi-annual port-call and time-in-port datasets as well as wider maritime indicators.

**Coverage and usefulness.** These series are useful for global maritime structure, long-run trends, country/port comparisons and historical context. They can help justify synthetic scenario assumptions or compare a simulated port against public benchmarks.

**Timeliness and limitations.** Annual/semi-annual statistical series and report releases are not live port-state observations. A port-call count or port-time statistic cannot identify a particular vessel, cargo, company shipment, current queue or confirmed closure. Exact series definitions, download format, time coverage and release lag differ by dataset.

**Access and rights.** Data are published through UNCTAD's statistical/research pages. Before storing or redistributing any bulk file, review the terms attached to the specific series and cite the exact edition/download.

**B1 disposition: KEEP AS BENCHMARK.** Retain one or two relevant maritime series only if the B2 evaluation design needs port throughput, connectivity, port calls or time-in-port baselines. Do not add it as an Agent 1 live feed.

**Official references:** [UNCTAD Review of Maritime Transport 2026](https://unctad.org/publication/review-maritime-transport-2026); [UNCTAD maritime transport statistics](https://unctad.org/topic/transport-and-trade-logistics/review-of-maritime-transport).

## 2. World Bank Container Port Performance Index (CPPI)

**What it measures.** The 2025 edition is the sixth global container-port efficiency ranking. Its methodology uses vessel time-in-port information supplied by shipping lines and supported/validated with AIS-derived data. The methodology is intended to compare port efficiency across years.

**Coverage and complementarity.** It can complement IMF PortWatch: PortWatch offers daily activity indicators, while CPPI is an annual port-efficiency benchmark. CPPI is port-level and container-focused; it is not a terminal-level operational dashboard.

**Limitations.** A ranking/annual index is not a current congestion alert or evidence that one specific vessel or shipment is delayed. Port mix, vessel mix, methodology and year-to-year comparability must be acknowledged. Do not use a score as a measured transit time or current wait time.

**Access and rights.** The World Bank page makes the report and data materials available, but the exact licence for reusing the underlying dataset should be checked before copying its full contents into the public repository. Linking/citing the report is safer than committing a bulk dataset.

**B1 disposition: KEEP AS BENCHMARK.** High potential for historical port comparison if maritime scenarios remain in the project. No live connector is needed.

**Official references:** [World Bank CPPI 2025](https://www.worldbank.org/en/topic/transport/publication/cppi); [CPPI methodology note](https://thedocs.worldbank.org/en/doc/aac122f6df85534428d66a7b9af4b7f6-0400012026/original/CPPI-Methodology-Note.pdf).

## 3. Indian Ports Association (IPA): Daily Vessel Position and port statistics

**What was found.** The official IPA Major Port Statistics page lists downloadable resources including a Daily Vessel Position report and major-port traffic statistics. IPA is the association of India's major ports.

**Daily Vessel Position sample.** The PDF opened in this research was explicitly dated **4 May 2026, 11:00 hours**. It lists named major ports and aggregate vessel counts at berth and waiting at anchorage, with some free-text remarks. The sample showed totals by port, not individual vessel identities, AIS positions, manifests or shipment IDs. As of this report date (24 December 2026), that particular file is not current enough to be treated as a live feed.

**Monthly traffic link.** The item labelled Monthly Traffic at Major Ports opened to an April-March annual comparison of cargo handled, including commodity groups. The sample did not establish a continuously updated monthly or machine-readable operational API. Avoid relying on the link title alone to infer frequency.

**Complementarity.** A genuinely current Daily Vessel Position report could provide a useful India-specific aggregate port pressure signal, complementing global PortWatch activity metrics. It would still need a reliable publication date and a repeated, automatable download route. The annual cargo statistics overlap with Ministry of Ports statistical reporting.

**Access and rights.** These were publicly accessible PDF links in the reviewed page. Bulk scraping, retention and reuse rights should still be checked from the page/document terms. PDF extraction also creates an extra parsing and quality-control burden compared with a structured API.

**B1 disposition: CONDITIONAL.** Keep only the daily position report as a candidate if a current dated file appears consistently and its terms permit the intended storage/use. Treat the annual traffic report as a benchmark/duplicate of official ministry statistics, not another operational connector.

**Official references:** [IPA Major Port Statistics](https://www.ipa.nic.in/); [IPA official portal](https://www.ipa.nic.in/).

## 4. NOAA National Data Buoy Center (NDBC)

**What it offers.** NDBC publishes marine and meteorological observations from supported buoys and coastal stations, including wind, wave, pressure, air/water temperature and other station-specific products. Access commonly uses station files and documented HTTPS data paths rather than a single general-purpose query API.

**History and update.** The reviewed FAQ says real-time station data are generally retained for a limited recent window (45 days for NDBC stations; shorter for some non-NDBC stations). Individual station products and observation cadences vary.

**Geography.** Coverage is concentrated in US-supported coastal and offshore locations. It is not a global, uniformly sampled ocean sensor network. For routes or assets near an NDBC station, direct observations can be useful to validate a forecast; elsewhere it may contribute little.

**Limitations and overlap.** NDBC reports real measurements at station locations, which differs from Open-Meteo model forecasts. However, its geographic gaps and station-by-station retrieval make it unsuitable as the sole marine observation layer for broad worldwide routes.

**B1 disposition: CONDITIONAL / REGION-SPECIFIC.** Keep only if selected assets or routes are near NDBC stations, or if a US coastal validation case is required. Otherwise defer in favour of globally consistent marine products and India-specific IMD warnings.

**Official references:** [NDBC data](https://www.ndbc.noaa.gov/); [NDBC FAQ](https://www.ndbc.noaa.gov/faq/).

## 5. NOAA ICOADS

**What it contains.** ICOADS is a global archive of marine surface observations from ships, buoys and other platforms, with a long historical record and near-real-time data streams. Variables include sea/air temperature, wind, pressure, humidity, waves and cloud information. Products are offered in formats such as IMMA and NetCDF; gridded summaries and individual observations are different products.

**Timeliness and quality.** Near-real-time daily files are preliminary. They may be incomplete, quality-control flags and source platform types matter, and records can be revised or incorporated into later curated releases. The NOAA portal reviewed for this report also displayed a service notice about temporary delays/slow updates during a cloud migration. That notice is a service condition, not a permanent product guarantee.

**Complementarity.** ICOADS can supply observed ship/buoy measurements to compare with a marine forecast or reanalysis. But it is not a live port-closure feed, and its global coverage is heterogeneous rather than a regular grid of current sensor measurements.

**Complexity and rights.** IMMA/NetCDF parsing, provenance fields, platform type, QC flags and preliminary/final status must be retained. Confirm terms for the exact product before storing or redistributing records; do not assume that all related NOAA products have identical metadata/licence conditions.

**B1 disposition: CONDITIONAL KEEP.** A potential supporting observation dataset for later validation, not a first-wave mandatory feed. Advance to B2 only if the project needs observed marine conditions and can handle QC/provenance and format complexity.

**Official references:** [NOAA ICOADS](https://www.ncei.noaa.gov/products/international-comprehensive-ocean-atmosphere-data-set); [ICOADS documentation and data access](https://icoads.noaa.gov/).

## 6. WMO Information System 2.0 (WIS 2.0)

**What it is.** WIS 2.0 is meteorological data-discovery and distribution infrastructure. It includes a Global Discovery Catalogue, an MQTT notification broker and HTTP Global Cache. The WMO describes the operational phase beginning 1 January 2025. Core data are available through the Global Cache without access restrictions; recommended data may retain publisher-specific restrictions.

**Why it is not a direct source candidate.** WIS 2.0 can help discover and receive datasets from national meteorological services, but it is not one uniform weather API with one consistent schema, licence, geography or update schedule. Those properties depend on each publisher and dataset.

**B1 disposition: DEFER AS DISTRIBUTION INFRASTRUCTURE.** Do not add WIS 2.0 as a generic connector. Use it only if a specific national dataset is identified that fills a real project gap and its publisher's access/terms are clear.

**Official references:** [WMO WIS 2.0 overview](https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/wmo-information-system-wis/wis2-overview); [WIS 2.0 Global Services](https://community.wmo.int/en/activity-areas/wis2/GlobalServices).

## 7. US National Weather Service API

**What it offers.** The NWS API publishes US weather forecasts, alerts and observations in JSON-LD and related geospatial formats. Its API is designed for programmatic use with an identifying User-Agent and published rate-control guidance.

**Coverage and overlap.** The service is limited to the United States. It could provide authoritative US weather context, but it overlaps the wider weather layer already represented by AviationWeather.gov for aviation products and global or marine forecast providers. It does not cover India or other route regions.

**B1 disposition: DEFER / US-REGIONAL.** Revisit only if the chosen synthetic network or evaluation includes US land facilities and NWS-specific alert/forecast semantics add material value beyond other selected weather sources.

**Official reference:** [NWS API documentation](https://www.weather.gov/documentation/services-web-api).

## Summary decisions

| Candidate | B1 disposition | Best role |
|---|---|---|
| UNCTAD maritime statistics | KEEP AS BENCHMARK | Global structural/port-call/time-in-port context |
| World Bank CPPI 2025 | KEEP AS BENCHMARK | Annual container-port efficiency comparison |
| IPA Daily Vessel Position | CONDITIONAL | India port aggregate pressure, only if the file is current and repeatable |
| IPA annual port traffic report | DEFER / BENCHMARK | Annual cargo statistics; overlaps ministry dataset |
| NOAA NDBC | CONDITIONAL / REGION-SPECIFIC | Direct marine observations near US stations |
| NOAA ICOADS | CONDITIONAL KEEP | Global historical and preliminary near-real-time ship/buoy observations |
| WMO WIS 2.0 | DEFER AS INFRASTRUCTURE | Dataset discovery/distribution, not one source |
| US NWS API | DEFER / US-REGIONAL | US weather alerts/forecast/observations |

**B1 outcome:** UNCTAD and CPPI survive as optional maritime benchmarks. ICOADS survives conditionally as a possible observed-data complement. IPA daily position is conditional on a truly current and repeatable publication route. The remaining entries do not justify new first-wave source integrations.

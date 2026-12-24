# Stage B2 — Candidate-by-candidate reconciliation matrix

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Source universe reconciled:** all 46 B1 entries marked KEEP or CONDITIONAL  
**Decision level:** documentation-level disposition only  
**Stage C status:** NOT STARTED; awaiting user review and explicit approval

## 1. Purpose and interpretation

This matrix closes the gap between B1's 46 KEEP/CONDITIONAL entries and the earlier narrow five-source shortlist. Every qualifying B1 entry now has an individual report and an explicit B2 outcome.

The 46 entries are not 46 independent live APIs. They include operational feeds, warnings, observations, reference layers, benchmarks, routing components, regulatory datasets and marketplaces. Several entries describe the same underlying source family or a way to distribute another provider's data. They must not be counted as 46 integrations.

The working project scope comes from the MASTER PROJECT INSTRUCTIONS dated 2026-12-23: **maritime, road and air are mandatory; rail is not currently mandatory.** The working pilot remains Chennai–Ennore–Kamarajar, subject to a later local-data test.

## 2. Disposition vocabulary

- **ADVANCE — CORE STAGE C:** a source has a clear project role and enough documentation to justify a bounded practical test.
- **ADVANCE — REFERENCE STAGE C:** a location/network reference layer should be checked for local coverage and join quality; it is not an event feed.
- **ADVANCE — BENCHMARK STAGE C:** a historical/aggregate dataset merits a small sample or download check for evaluation/context, not live monitoring.
- **CONDITIONAL COMPARATOR:** retain as an alternative; test only if the primary candidate has a meaningful gap or a documented comparison is necessary.
- **HOLD — ACCESS / RIGHTS:** capability may be useful, but the access route or permissions are too uncertain to justify automated tests yet.
- **OPTIONAL — USE-CASE DEPENDENT:** potentially useful only if that risk category or analysis is explicitly included.
- **DEFER — OUT OF CURRENT SCOPE / LOW FIT:** preserve the report and reason, but do not spend first-wave Stage C effort.
- **MERGE / NOT A SEPARATE CONNECTOR:** catalogue or distribution entry is merged into its underlying data product.

These are B2 research decisions, not final Stage E approvals.

## 3. Candidate reconciliation

| B1 row | Candidate | B1 result | B2 role and finding | B2 disposition |
|---:|---|---|---|---|
| 5 | IMF PortWatch | KEEP | Daily/periodic aggregate port-activity context. Potentially useful for Chennai and Kamarajar separately, but not a vessel manifest, shipment status or closure notice. | **ADVANCE — CORE STAGE C**. Check exact port records, date freshness, fields/units and IMF automated-use permission. |
| 6 | UKMTO | CONDITIONAL | Strong historical project evidence: an earlier legacy endpoint returned 83 records/22 fields, but a later request returned HTTP 403. Current official site confirms security warnings/advisories and free email subscriptions subject to approval; no supported public API established. This is maritime security, NOT ocean-current data. | **CONDITIONAL — HIGH-VALUE SECURITY INPUT, ACCESS GATED**. Retain; before automated testing, confirm a supported machine-readable route and permitted use. Do not treat the old endpoint as reliable or bypass 403. |
| 7 | NGA Maritime Safety Information | CONDITIONAL | Navigational warnings are relevant, but the proper Indian Ocean warning area/coordinator and supported machine-readable access for the Chennai pilot are not established. | **HOLD — ACCESS / RIGHTS**. Seek the appropriate authority/product path before automated tests. |
| 8 | NGA World Port Index | KEEP | Global port identity and port-characteristic reference. Complements port-activity feeds; not live status. | **ADVANCE — REFERENCE STAGE C**. Check current export, Chennai/Kamarajar identities, IDs, coordinates and missing values. |
| 9 | UN/LOCODE | KEEP | Global multimodal location codes and attributes. Useful as a cross-source location key; official production and pre-release editions differ. | **ADVANCE — REFERENCE STAGE C**. Check codes/coordinates for the pilot and pin a reproducible edition. |
| 10 | Eurostat SeaRoute | KEEP | Open maritime route-computation component, not an observation or event provider. | **OPTIONAL — USE-CASE DEPENDENT**. Check only if a modeled sea route is actually needed for event-to-route matching; not an operational connector. |
| 11 | World Bank CPPI | KEEP (BENCHMARK) | Annual port-level performance benchmark. It cannot report today's congestion and may not distinguish terminals. | **OPTIONAL BENCHMARK**. Lower priority than Ministry monthly port statistics for an India pilot; use only for a defined historic port-performance question. |
| 12 | UNCTAD maritime statistics | KEEP (BENCHMARK) | Aggregate port throughput, calls, time-in-port and connectivity statistics with series-specific release lag. | **OPTIONAL BENCHMARK**. Select one named series only if it answers a question not already covered by Ministry statistics or PortWatch. |
| 13 | HERE Traffic API v7 | CONDITIONAL | Real-time traffic flow and incidents; India South is listed, but local port-road quality and current entitlement remain untested. | **CONDITIONAL COMPARATOR** to TomTom. Do not test/integrate both by default; compare only if TomTom fails a material coverage, schema, cost or rights check. |
| 14 | TomTom Orbis Maps Traffic API | KEEP (CONDITIONAL ACCESS) | Documented incident and flow APIs with India coverage and a no-payment-card Freemium pathway; needs an API key and bounded usage. | **ADVANCE — CORE STAGE C**. Test a small same-corridor sample only after the user confirms a free account/key is available; never upgrade or add paid balance. |
| 17 | OpenStreetMap | KEEP | Community-maintained transport and facility geometry. Essential reference context, not live traffic or closure data; ODbL obligations apply. | **ADVANCE — REFERENCE STAGE C**. Inspect local roads, entrances, access tags and geometry; design for ODbL attribution/share-alike requirements. |
| 19 | Geofabrik extracts | KEEP (DISTRIBUTION) | Practical regional extract distribution for OSM. It does not create an independent second map dataset. | **MERGE / NOT A SEPARATE CONNECTOR**. Use as the download route for the OSM reference layer if its extract fits the pilot. |
| 21 | IMD API catalogue | CONDITIONAL | Catalogue/gateway lists several actual weather and marine products; it is not a separate dataset from the IMD marine-products entry at B1 row 39. | **MERGE / NOT A SEPARATE CONNECTOR**. Stage C should test named IMD products, not a generic catalogue connector. |
| 25 | UK Rail Data Marketplace | CONDITIONAL | Marketplace contains product-specific Great Britain rail feeds and subscription/access steps. Current scope does not require rail; product may be passenger-oriented. | **DEFER — OUT OF CURRENT SCOPE**. Revisit only if rail is formally added and a freight-relevant product is identified. |
| 27 | AviationWeather.gov Data API | KEEP | Global METAR/TAF and related aviation weather. Useful airport-weather context, but not flight status, cancellation or NOTAM confirmation. | **ADVANCE — CORE STAGE C**. Check VOMM observations/forecasts, timestamps, result limits and missingness. |
| 28 | ICAO API Data Service | CONDITIONAL | Official aviation datasets/reference codes; free trial is limited and ongoing larger access may be licensed/paid. | **OPTIONAL — USE-CASE DEPENDENT**. Use only if an official ICAO reference/safety field is missing from simpler sources; do not buy a pack. |
| 30 | FlightAware AeroAPI / Firehose | CONDITIONAL | Global flight movement/status may fill an aviation-operational gap, but it is usage-priced and the Personal/academic terms restrict some uses. | **HOLD — ACCESS / RIGHTS**. Revisit only if flight status is essential and exact academic, storage, display and cost conditions are acceptable. |
| 31 | OurAirports data | KEEP | Low-friction public-domain airport/runway reference CSVs, but community-maintained and not operational status. | **ADVANCE — REFERENCE STAGE C**. Check VOMM and any additional pilot airport identifiers/coordinates; cross-check operationally important fields. |
| 32 | US BTS Airline On-Time data | KEEP (BENCHMARK) | Historical US domestic scheduled passenger performance, not India or global cargo. | **DEFER — OUT OF CURRENT SCOPE**. Only relevant to a US passenger-air benchmark, which is not the current pilot. |
| 33 | Eurostat air transport statistics | KEEP (BENCHMARK) | European aggregate passenger/freight statistics, released with lag; not India airport or flight status. | **OPTIONAL BENCHMARK**. Use only for an explicit European comparison, not the Chennai operational pipeline. |
| 35 | Open-Meteo Marine API | KEEP (CONDITIONAL LICENCE) | Official marine forecasts include numeric ocean-current velocity/direction, waves, swell and sea-surface temperature. User's earlier experiments fetched 2,112 measurements and investigated geographic coverage, missingness, route coverage and temporal consistency. Modelled data; coastal current accuracy is limited. | **ADVANCE — CORE STAGE C**. Prior project tests establish strong technical fit; revalidate representative route points, missingness, grid offsets and forecast consistency. Use as numeric route-condition context, not coastal navigation or closure proof. Free API is non-commercial with rate limits and CC BY attribution. |
| 36 | Copernicus Marine Service | CONDITIONAL | Large catalogue of global/regional ocean model, satellite and in-situ products; free access but product choice and NetCDF/Zarr processing add work. | **CONDITIONAL COMPARATOR**. Select one named product only if it adds a proven variable/resolution advantage over simpler Indian marine products. |
| 37 | NOAA National Data Buoy Center | CONDITIONAL | Direct buoy/station observations, but network focus is US coastal waters rather than India. | **DEFER — GEOGRAPHIC MISMATCH**. Retain for a future US-region pilot only. |
| 38 | NOAA ICOADS | CONDITIONAL | Global heterogeneous ship/buoy archive with long historical records and near-real-time files; complex formats and uneven local density. | **DEFER — LOW FIRST-WAVE FIT**. Use only for a defined scientific/historical marine-observation study. |
| 39 | India Meteorological Department marine products | CONDITIONAL | Official Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning products. India-specific and relevant to Chennai, but access/authentication/IP-whitelisting and reuse need confirmation. | **ADVANCE — CORE STAGE C, ACCESS-GATED**. First confirm permitted account/access route; then inspect named products, port IDs and validity/update fields. |
| 42 | WMO/NOAA cyclone archives including HURDAT2 | CONDITIONAL (BENCHMARK) | HURDAT2 covers Atlantic and Northeast/North Central Pacific historical tracks, not the North Indian Ocean. | **DEFER — GEOGRAPHIC MISMATCH**. Use Indian Ocean official archive/products or a global source if historical cyclone analysis is needed. |
| 43 | GDACS | KEEP | Global multi-hazard event discovery with documented structured feeds/GeoJSON. Alerts are not proof of local transport damage. | **ADVANCE — CORE STAGE C**. Check event identifiers, alert updates, geometry, issue times and source uncertainty. |
| 44 | USGS Earthquake Feeds | KEEP | Public global earthquake GeoJSON/catalog with detailed event fields. Complements GDACS for earthquake-specific information but may duplicate events. | **CONDITIONAL HAZARD COMPARATOR**. Run a small comparison against GDACS; retain only if detail, timing or coverage adds real value. |
| 45 | NASA FIRMS | CONDITIONAL | Satellite fire/thermal anomaly detections; free MAP_KEY required and instrument-specific latency/false positives apply. | **OPTIONAL — HAZARD DEPENDENT**. Promote only if fire is an explicit risk category and satellite resolution/latency fits. |
| 46 | Copernicus CEMS Rapid Mapping | CONDITIONAL | Event-specific satellite impact mapping, available only when an activation/product is published; not continuous monitoring. | **OPTIONAL — POST-EVENT ENRICHMENT**. Check public historical activations only if impact verification is a required capability. |
| 47 | Copernicus GloFAS | CONDITIONAL | Daily river-flood forecasts, not coastal or flash-flood observations. Local river-basin relevance to the Chennai pilot is not yet established. | **OPTIONAL — HAZARD DEPENDENT**. Map relevant river corridors and product resolution before testing. |
| 48 | Copernicus Global Flood Monitoring | CONDITIONAL | Satellite-observed flood extent, which complements GloFAS forecasts but arrives after satellite acquisition/processing. | **OPTIONAL — HAZARD DEPENDENT**. Consider only if the project needs satellite-confirmed inundation as a separate evidence stage. |
| 50 | ACLED API | CONDITIONAL | Weekly georeferenced political-violence/disorder events with researcher coding. Current terms restrict raw-data exposure and use to create competing/functional-substitute platforms. | **HOLD — ACCESS / RIGHTS**. Do not automate or expose raw ACLED records until ACLED confirms the exact academic prototype and publication use is permitted. |
| 51 | UCDP API and datasets | CONDITIONAL (BENCHMARK) | Free CC BY 4.0 downloadable research datasets; API is free but token-based and currently shows a maintenance notice. Historical definitions differ from ACLED. | **OPTIONAL BENCHMARK**. Use a pinned downloadable dataset only for a defined conflict-history evaluation; do not depend on the currently unavailable API. |
| 53 | OFAC Sanctions List Service | CONDITIONAL (REFERENCE) | Machine-readable US sanctions lists and delta files. Compliance reference data, not a disruption signal; automated search UI must not be used as a polling API. | **DEFER — OUT OF CURRENT USE CASE**. Reconsider only if counterparty/vessel sanctions screening is explicitly in scope. |
| 54 | UN Security Council Consolidated List | CONDITIONAL (REFERENCE) | Public XML/HTML/PDF sanctions list with regime-specific measures. Potential compliance context, not logistics disruption data. | **DEFER — OUT OF CURRENT USE CASE**. Reconsider only if sanctions screening is explicitly included, with human review of potential matches. |
| 55 | WTO Trade Monitoring Database | CONDITIONAL (POLICY CONTEXT) | Trade-policy measures from Member/Observer notifications and other official/public sources; API availability for individual TMDB records is not established. | **OPTIONAL — POLICY CONTEXT**. Include only if trade-policy measures on monitored products are an explicit risk type. |
| 56 | WTO Quantitative Restrictions Database | CONDITIONAL (POLICY CONTEXT) | Notification-based import/export prohibitions/restrictions and HS codes; cannot be assumed complete for all domestic measures. | **OPTIONAL — POLICY CONTEXT**. Consider alongside TMDB only when precise HS-code restriction matching is required. |
| 57 | India DGFT notifications | CONDITIONAL (POLICY CONTEXT) | Official India trade notices/public notices/notifications. Public documents exist, but a complete public API/RSS feed was not established. | **OPTIONAL — INDIA POLICY CONTEXT**. Use only with document provenance and human review of legal effect, HS codes and amendments. |
| 58 | UN Comtrade API | KEEP (BENCHMARK) | Global country/partner/product trade statistics. Free registered access supports bounded API use; paid Premium is not needed for a small sample. | **ADVANCE — BENCHMARK STAGE C**. Check free-tier access, latest India/material periods, HS code versions and units. |
| 59 | World Bank Commodity Markets / Pink Sheet | CONDITIONAL (BENCHMARK) | Monthly/annual price series. Many project materials may not have a directly matching benchmark; price is not physical supply availability. | **OPTIONAL BENCHMARK**. Select named matching series only and review any third-party terms. |
| 62 | USGS Mineral Commodity Summaries | KEEP (BENCHMARK) | Annual global mineral production/reserves/resources context; 2026 data release is CC0 and covers 90+ mineral commodities. | **ADVANCE — BENCHMARK STAGE C**. Check required material chapters, geographic granularity, units and revision/version metadata. |
| 73 | Ministry of Ports cargo traffic at major ports | KEEP (BENCHMARK) | Official monthly aggregate statistics, with Chennai and Kamarajar separately named; PDMP2.0 public API/export route not confirmed. | **ADVANCE — BENCHMARK STAGE C**. Check one report/dataset series, revisions, month lag, commodity categories and whether a machine-readable download exists. |
| 74 | Indian Ports Association vessel-position reports | CONDITIONAL | Public dated PDF snapshots with counts at berth/anchorage and remarks. Inspected 21 Dec 2026 report includes Chennai and Kamarajar separately, but provides aggregates rather than vessel IDs/tracks. | **ADVANCE — CONDITIONAL CORE STAGE C**. Test report continuity, parsing accuracy, publication lag and permitted automated download/storage. |
| 75 | Department of Commerce TRADESTAT | KEEP (BENCHMARK) | India commodity/country trade tables are available, but the page viewed 23 Dec 2026 still stated final data only through Mar 2024 and provisional through Jun 2024. | **DEFER — FRESHNESS WARNING**. Prefer current DGCI&S/official data if available; do not treat the page date as data freshness. |
| 78 | Indian Railways FOIS | CONDITIONAL / HIGH RELEVANCE | Real-time freight-train, wagon, rake and consignment capabilities are described, but public API/research access is not proven. Rail is not mandatory in the controlling brief. | **DEFER — OUT OF CURRENT SCOPE / ACCESS**. Strong future candidate only if rail is formally added and CRIS grants an approved access path. |


### Supplementary candidates reassessed after the 46-row reconciliation

These are additional user-proposed candidates. They do not change the original B1 denominator of 79 or the 46 KEEP/CONDITIONAL rows, and they are not yet approved for Stage C.

| Additional candidate | Evidence and project role | Supplementary B2 disposition |
|---|---|---|
| Google News RSS | Prior experiments found highly relevant targeted headlines and collected roughly 822 items across 11 queries in one run. Useful for broad material-specific disruption discovery, but headlines are leads rather than verified events. The feed's own notice restricts use to a personal, non-commercial feed reader; automated project collection, persistence and dashboard use are not established as permitted. | **HOLD — RIGHTS / AUTOMATED-USE CLARIFICATION**. Strong technical candidate, but do not add to automated Stage C until the intended academic project use is confirmed as permitted. |
| UKMTO | Reassessed above. Earlier successful 83-record/22-field snapshot followed by HTTP 403; official website now confirms warnings/advisories and free, approval-based email subscriptions, but not a supported public API. Security events only, not ocean currents. | **CONDITIONAL — HIGH-VALUE SECURITY INPUT, ACCESS GATED**. Keep in the candidate set; test only through a confirmed supported route and permitted access. |

The 13-item validation portfolio plus one USGS earthquake comparator below remains the proposed first-wave portfolio. Google News RSS and UKMTO are recorded as supplementary, permission/access-gated candidates, not silently added as approved tests or connectors.

## 4. Recommended Stage C test portfolio

The first Stage C portfolio should validate a **complementary set of different roles**, not try to test every B2 candidate equally. Open-Meteo Marine has been promoted to core after the user's prior 2,112-measurement experiment series. The following is the proposed practical portfolio for user review. It is not yet approved to execute.

### A. Core operational/context candidates

1. **IMF PortWatch** — aggregate maritime port activity.
2. **Open-Meteo Marine** — numeric model forecasts for ocean currents, waves and sea conditions; route-level context only, with coastal accuracy limitations.
3. **IMD marine products** — official Indian marine warnings, subject to an approved access route.
4. **TomTom Orbis v2** — road incidents and traffic flow, using the free plan only.
5. **AviationWeather.gov** — airport METAR/TAF weather for VOMM; not flight status.
6. **GDACS** — cross-mode multi-hazard discovery.
7. **IPA daily vessel-position report** — conditional local port snapshot; parse a small sequence of dated PDFs, not just one file.

### B. Reference layers to validate

7. **OSM via one Geofabrik regional extract** — road and facility geometry; count as one underlying dataset.
8. **UN/LOCODE** — multimodal place identifiers and cross-source location matching.
9. **NGA World Port Index** — port identities/attributes and crosswalk to PortWatch; keep only fields that add value beyond UN/LOCODE.
10. **OurAirports** — airport reference for VOMM and any further pilot airports.

### C. Benchmarks to sample for evaluation

11. **Ministry of Ports monthly cargo statistics** — official Chennai/Kamarajar port-level history and commodity categories.
12. **UN Comtrade** — import/export dependency baseline by selected material and partner country, within free quotas.
13. **USGS Mineral Commodity Summaries 2026** — annual supply/reserve/production baseline for selected minerals.

### D. Conditional comparison

14. **USGS Earthquake Feeds** — compare a small sample with GDACS; add it only if it supplies materially better event details or coverage.

This is a portfolio of **14 proposed validation items plus one conditional comparator**, not a promise that 14 connectors will be built. Some are datasets/reference layers and some are operational feeds. Stage D must remove redundancy, and Stage E must choose the smallest set that meets the brief.

### Alternatives that should not be tested in parallel by default

- HERE Traffic is the road alternative to TomTom.
- Copernicus Marine remains a conditional comparator if a specific product demonstrably adds resolution, observations or variables beyond Open-Meteo and official IMD/INCOIS products. Open-Meteo Marine is now a core validation candidate because prior project experiments were successful.
- FlightAware is a possible flight-status gap filler, subject to academic rights and usage costs.
- CWC, GloFAS and GFM need a defined inland-flood use case.
- NASA FIRMS and CEMS need an explicit fire/impact-mapping use case.
- UKMTO/NGA MSI need a documented machine-readable delivery path.
- Policy/sanctions/conflict sources remain optional context and should not silently become core event feeds.

## 5. Interpretation: what this does and does not mean

- **46 reports complete** means all 46 B1 KEEP/CONDITIONAL entries now have an individual documentation assessment and a row in this reconciliation.
- It does **not** mean 46 endpoints were called or 46 datasets were downloaded.
- The proposed Stage C portfolio is a reasoned test set. It may change if a permission gate fails or a source returns weak local coverage.
- A source can be retained as a benchmark/reference without being a live connector.
- A public webpage/PDF is not the same as a documented API.
- A free or open download does not automatically settle all storage, display and redistribution questions.
- A forecast, warning, event report, aggregate indicator and confirmed disruption are different evidence types.
- Rail candidates are preserved in the report set but excluded from mandatory-mode coverage until the brief changes.

## 6. Stage boundary and outstanding work

The candidate-by-candidate B2 documentation pass is complete. The next step is **user review of this reconciliation and the Stage C portfolio**.

Stage C is not started. No new endpoint checks, account creation, API-key request, paid plan, access application, PowerShell probe, project code, database change or connector implementation was performed during this reconciliation. Any Stage C work must start only after explicit user approval and must use bounded read-only tests, with credentials kept on the user's machine and out of chat/Git.

The lifecycle remains:

`CANDIDATE_ONLY` → `DOCUMENTATION_VERIFIED` → `ENDPOINT_TESTED` → `RESPONSE_PARSED` → `DATA_QUALITY_CHECKED` → `USAGE_TERMS_REVIEWED` → `APPROVED_FOR_INTEGRATION`

No source is approved for integration by this matrix.

## 7. Individual reports

See the [candidate report index](candidate-reports/README.md) for all 46 source-by-source assessments.

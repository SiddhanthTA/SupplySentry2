# D4 — Final Source Portfolio and Decision Record

**Project:** Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Branch:** phase-2/source-feasibility  
**Evidence cut-off:** 2026-12-27  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback:** Mumbai–JNPA / Navi Mumbai  
**Mandatory modes:** Maritime, Road and Air  
**Decision:** Final research portfolio selected; D5 deferred

## 1. Executive decision

The project should not try to build a large network of weakly justified live connectors. The evidence supports a compact, layered portfolio plus synthetic business/scenario data.

### Final portfolio in one view

| Layer | Selected source / dataset | Selected role | Readiness and condition |
|---|---|---|---|
| Maritime environment | Open-Meteo Marine | Hourly wave, swell and current forecast context | Technically tested in two bounded runs. Use the free API only for non-commercial academic/educational work, within published limits and with CC BY 4.0 attribution. Not an observation, port closure or navigation guarantee. |
| Maritime throughput | Ministry of Ports monthly cargo reports | Periodic port-level cargo baseline for Chennai and Kamarajar, separately | User-run November 2026 test passed configured quality gate. Use accurate first-party source tables with prominent acknowledgement; do not reproduce third-party material. Resolve the 13-label alternate-layout diagnostic before relying on that extraction mode. Do not call it real-time. |
| Maritime operations, conditional | IMF PortWatch | Daily AIS-derived estimated port activity and trade context | 9/9 requests and 2,909 rows per pilot port technically screened. Weekly updates and about seven-day sample lag. Written clarification for systematic retrieval, storage and derived/display use remains open. Not individual vessel/shipment status. |
| Maritime operations, conditional | IPA vessel-position reports | Dated berth/anchorage aggregate snapshots and remarks | Five PDFs parsed, Chennai and Kamarajar separately reconciled. Recurring automated retrieval/retention/display and third-party content permissions remain open. Not vessel tracking. |
| Maritime warnings, conditional | IMD Marine Products | Official Indian port warning, sea-area and coastal bulletin layer | Official current v1 routes are documented; no live request was made because authorization was not confirmed. Must not query until provider authorization for the exact endpoints and limited test/use is obtained. |
| Road network | OSM via Geofabrik | Static road-network geometry, road classes and mapped attributes | Large pilot extract parsed; all 2,388,052 way-node references resolved. ODbL attribution and potential share-alike obligations must be assessed for the actual database/product. Very sparse HGV tagging. |
| Road context, optional | Reclaim.city Traffic API | Observed MTC bus-speed context on mapped stop-to-stop bus roads | 8/8 user-run live requests succeeded; 524 Chennai and 14 Kamarajar features; 36/36 offline tests passed. Provider identifies its own bus-speed data as CC BY 4.0 with attribution. Bus speed is not truck speed; Kamarajar coverage is weak. |
| Airport reference | OurAirports | Airport identifiers, coordinates, country/region and landing-surface references | Four files hash-verified and parsed; six selected facilities reconciled. Data is public domain, updated nightly, but supplied without accuracy/fitness guarantee. |
| Aviation weather, conditional | AviationWeather.gov | METAR observations and TAF forecasts | 12/12 requests parsed across six airports. 100 requests/minute limit, most endpoints max 400 entries, up to 30 days. Use as weather only. Data-origin and intended persistence/derivative/display rights remain to be documented before recurring storage. |
| Hazard discovery, conditional | GDACS | Candidate multi-hazard event discovery | API documented free with requested attribution. 200 records audited, but both 100-record pages reached the cap and none were within the tested pilot proximity. Must paginate, preserve its model/uncertainty disclaimer and corroborate with national/local authorities. |
| Mineral baseline | USGS MCS 2026 CSV data release | Annual production/reserve statistics for lithium, nickel, cobalt, natural graphite, copper and rare-earth groups | CSV hash-verified and parsed; data release marked CC0 1.0, DOI 10.5066/P1WKQ63T. Annual benchmark only, not India import dependence or live disruption. |

The table contains selected roles and conditional extensions. It does not imply that every source is approved for automated production collection. The smallest first implementation can start with the unambiguous reference/benchmark layers and the non-commercial Open-Meteo use case while permission and access requests are resolved separately.

## 2. Portfolio design principles and decision method

D4 uses a gate-based comparison rather than a single weighted score. A single numeric score would conceal critical distinctions such as a useful endpoint with unresolved rights, a parser that passes against a live endpoint with weak local relevance, or a static reference layer that is valuable despite having no event feed.

The decision criteria were:

1. **Mandatory-mode coverage:** at least a meaningful reference/data path for Maritime, Road and Air.
2. **Signal directness:** what the source actually measures, rather than what its label suggests.
3. **Technical evidence:** real HTTP/file test, parsing, completeness, duplicates and timestamp checks.
4. **Pilot fit:** specific tested evidence around Chennai, Kamarajar and the selected airports.
5. **Temporal usefulness:** observation, forecast, publication cadence, lag and historic depth.
6. **Complementarity:** distinct additional signal, not duplicate provider coverage.
7. **Location/time joinability:** identifiers, geometry, granularity and clock semantics.
8. **Access and usage rights:** collection, persistence, derivative processing, dashboard display, redistribution and commercial use.
9. **Complexity and resilience:** request limits, authentication, parser burden, provider dependence and update stability.
10. **Synthetic replacement feasibility:** whether missing fields can be safely demonstrated with controlled sample data without falsely claiming real evidence.

Hard gates override good technical scores. A source is not cleared for recurring use simply because the API returned HTTP 200.

## 3. Selected core portfolio

### 3.1 Maritime

**Open-Meteo Marine — selected environmental context source**

Why selected:
- Two bounded v1.1.0 runs completed with four requests each.
- The two pilot locations returned distinct forecast grids.
- Each response contained 72 ordered, unique timestamps and eight structurally complete hourly variables.
- Immediate repeats had unchanged selected values over 72 common timestamps in each batch.
- The project previously retrieved 2,112 marine measurements in historical experiments.

Limits:
- Forecast data, not direct marine observations.
- Grid offsets measured about 8.876 km for Chennai and 4.590 km for Kamarajar.
- Model-run time was not exposed in the tested response.
- Cross-run forecast values for overlapping valid times were not compared, so refresh behaviour is not fully demonstrated.
- Free API is non-commercial only; limits are under 10,000 calls/day, 5,000/hour and 600/minute. Data is CC BY 4.0 and needs attribution, licence link and change indication.
- Do not infer a port closure, vessel delay or navigational safety status from wave/current forecasts.

Decision: use for the academic prototype under the current non-commercial terms, with conservative polling and attribution. A commercial deployment or buyer-operated service requires the appropriate Open-Meteo commercial licence or another permitted arrangement.

Official references:
- https://open-meteo.com/en/docs/marine-weather-api
- https://open-meteo.com/en/terms
- https://open-meteo.com/en/license
- https://open-meteo.com/en/pricing

**Ministry of Ports monthly cargo — selected periodic benchmark**

Why selected:
- Chennai and Kamarajar are separate rows and their November 2026 monthly totals were parsed.
- The user-run test retrieved three resources successfully, two 10-page PDFs, 42 port-detail rows and 21 Table 2 commodity rows; the configured quality gate passed.
- The source provides useful actual monthly cargo context and a consistent official series.

Limits:
- Monthly estimates/aggregates, not real-time port activity or a shipment manifest.
- Table 2 commodity totals cover all major ports, not a port-by-material cross-tab.
- The Stage C parser found 13 duplicate labels in an alternate-layout extraction. The effect on that extraction mode remains unresolved.
- The Ministry copyright policy permits accurate reproduction with prominent acknowledgement but excludes third-party copyrighted material. It does not itself guarantee an automated API or settle every recurring extraction/derived-display detail.

Decision: retain the validated source-owned tables as a monthly benchmark with provenance and acknowledgement. Do not claim commodity-specific cargo for Chennai or Kamarajar. Before production scheduling, reconcile the 13-label diagnostic and document the exact automated-use workflow and third-party exclusions.

Official references:
- https://shipmin.gov.in/en/monthly-cargo-traffic
- https://shipmin.gov.in/en/footer/copyrightpolicy

**IMF PortWatch — priority conditional source**

Why it remains a priority:
- 9/9 bounded requests returned HTTP 200 JSON.
- Chennai PortWatch ID is port235; Kamarajar is port534.
- 2,909 daily records were reported per port, oldest 2019-01-01; the latest sampled date was 2026-12-18.
- 200/200 sampled metric values were numeric and non-negative.
- The source offers a distinct daily estimated activity/trade signal complementary to IPA snapshots and Ministry monthly totals.

Why it is conditional:
- The methodology describes daily preliminary estimates across 2,071 ports, updated weekly on Tuesday 9 AM ET.
- The retrieved latest sample was about seven days old at retrieval. Data is AIS/satellite-derived estimates, not individual vessel or shipment telemetry.
- A systematic-download/reuse permission question remains. IMF general terms require written permission for systematic copying/downloading. It is not established that PortWatch is covered by a specific statistical-data exception for the intended extraction and product use.

Decision: do not configure recurring collection or persistent derived public display until the IMF confirms the rights for this exact PortWatch dataset and use. If cleared, ingest it as a weekly aggregate activity series, never as a live vessel tracking or individual shipment source.

Official references:
- https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology
- https://www.imf.org/en/About/copyright-and-terms

**IPA berth/anchorage reports — priority conditional source**

Why it remains a priority:
- The official index was parsed: 120 HTML rows and 65 dated daily-report links.
- Five selected reports passed PDF signature/date/header/13-row parsing checks.
- In all five, Chennai and Kamarajar appeared separately, count fields were numeric, and berth/anchorage sums reconciled with published totals.
- The tested sequence included 24, 23, 22, 21 and 18 December 2026, with observed listing delays from 0 to 4 days.

Limits:
- Daily publication is not guaranteed; the sample had missing dates.
- It contains berth/anchorage aggregate counts, not vessel names, identifiers, positions or tracks.
- Recurring automated retrieval, retention, agent use and display/republication permission must be documented; third-party items can be excluded from the general reproduction policy.

Decision: keep as a high-value operational snapshot candidate; do not schedule downloads or persist/re-publish content until the exact terms and recurring use are confirmed. Store both report “as on” date and listing/publication date if later cleared.

Official references:
- https://ipa.org.in/reports-statistics
- https://ipa.org.in/copyright-policy

**IMD Marine Products — not selected for initial integration; retain as access-gated future source**

Why valuable:
- Official documentation lists Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning products.
- It could supply an Indian official warning layer that is distinct from numerical model forecasts.

Why not in the initial selected implementation:
- The bounded probe made zero requests and stopped at the provider-authorization gate.
- 26/26 offline tests verify only the probe's guard and parser logic, not a provider response.
- Current v1 credentials, quota, pilot coverage, schema, freshness and reuse rights remain unverified.

Decision: obtain explicit provider confirmation for the exact current v1 endpoints and limited test volume before any live request. No anonymous probing or extrapolation from legacy PHP/IP-whitelisted services.

Official reference:
- https://api.imd.gov.in/public/api_reference.html

### 3.2 Road

**OSM via Geofabrik — selected static road-network reference**

Why selected:
- The Southern Zone PBF was hash-verified and parsed.
- 288,514 highway ways intersected the defined pilot bounding area.
- All 2,388,052 way-node references resolved.
- The result gives a broad static network layer for network topology, route geometry and candidate facility context.

Limits:
- It is not a live traffic or closure feed.
- HGV/access attributes are extremely sparse: only two ways carried an HGV tag in the tested extract. An absent tag means unknown, not unrestricted.
- Road proximity to a port does not establish a legal truck path or a real gate connection.
- ODbL obligations require attribution. If the database is adapted and distributed, share-alike obligations may apply. The exact product/database treatment needs a deliberate licence review.

Decision: use as the base mapped-road reference, not as proof of heavy-goods access or a port terminal/gate route. Keep raw OSM source attribution and snapshot provenance. Before distributing an adapted database, evaluate ODbL obligations for the actual data structure.

Official reference:
- https://www.openstreetmap.org/copyright

**Reclaim.city — selected optional contextual signal, not a freight source**

Why retained:
- Live run completed 8/8 HTTP 200; 263 distinct road IDs were parsed in the first result set.
- D2 follow-up found 524 Chennai line features and 14 Kamarajar line features.
- Final offline suite passed 36/36.
- Current provider docs say observed bus speeds are based on stop-to-stop bus movements and the provider's own bus-speed measurements are CC BY 4.0 with attribution.

Limits:
- These are MTC bus-derived speeds, not truck speeds, and include bus stops/signals/route behaviour.
- Chennai reached the 250-feature live sample cap in one run; 14 Kamarajar features were near the outer 5 km query radius and none fell within 1 km of the port reference.
- Do not use the provider's separate raw bus positions or police alerts under the bus-speed licence. They retain upstream owner rights.
- Provider says data can change or stop without notice.

Decision: optionally include in a “road context” view or comparison only, explicitly marked BUS_SPEED_CONTEXT. Do not use it to estimate freight truck travel time or HGV route legality. It is not required to demonstrate freight movement because the project will use separate synthetic freight records.

Official reference:
- https://api.reclaim.city/docs/

**Synthetic road freight is required**

Use the D3 synthetic plan for truck movement observations, HGV rules, road incidents, segment-to-port asset scenario links and test geometry. This fills a prototype data-contract gap only. It does not close the real freight-data gap.

### 3.3 Air

**OurAirports — selected static airport/runway reference**

Why selected:
- Four source CSV files were hash-verified and parsed.
- The airport file contained 86,601 rows; runway/surface file contained 49,959 rows; countries and regions reference files were parsed.
- Six target/fallback airports were matched, including VOMM, VABB, VOVZ, VOVI, VECC and VOCI.
- Current publisher terms state that data is public domain and updated nightly, without warranty of accuracy or fitness.

Limits:
- Static reference only, not airport operating status, runway availability, delay, cancellations or cargo throughput.
- Community-maintained. Verify operationally important details against the relevant airport authority before safety-critical interpretation.
- VOVZ (INS Dega) and VOVI (Bhogapuram) must remain distinct; do not merge by broad regional name.

Decision: use as the base airport/facility cross-reference and preserve snapshot/hash and source provenance.

Official references:
- https://ourairports.com/data/
- https://ourairports.com/help/data-dictionary.html

**AviationWeather.gov — conditional weather layer**

Why retained:
- 12/12 bounded METAR/TAF requests parsed successfully across six stations: VOMM, VABB, VOVZ, VOVI, VECC and VOCI.
- The official API supports worldwide METAR observations and TAF forecasts, previous 30 days, maximum 100 requests/minute and most endpoints up to 400 records.
- It provides a useful real weather layer that complements OurAirports.

Limits:
- Weather does not establish flight delay, cancellation, diversion, cargo handling failure, runway closure or airport operations.
- D2 tested weather only.
- Rights for persistence and derivative/display use of the mixed international observation dataset have not been explicitly cleared in the project record. Public-domain language applicable to US NWS webpages should not be assumed to automatically settle every foreign-origin report.

Decision: retain as a conditional source for weather context. Complete a source-origin/use-rights review before recurring storage or public display. If not cleared, keep weather out of persisted production records and use clearly synthetic flight/cargo scenarios for functional tests.

Official references:
- https://aviationweather.gov/data/api/
- https://www.weather.gov/disclaimer

**Synthetic air operations are required**

Create synthetic flights, arrival/departure status, delays, cancellations, diversions, airport operational events and cargo-handling records. They demonstrate how the application would handle operational data if a customer/provider later supplies it. All identifiers and event values must be synthetic; a real airport ICAO used to anchor a test does not make the synthetic flight real.

### 3.4 Cross-mode and minerals

**USGS MCS 2026 CSV — selected annual material benchmark**

Why selected:
- Local source file integrity hash matched the Stage C manifest.
- The export was parsed: 8,886 rows, 12 columns; 817 selected rows for the six target material groups; 320 rows in world production/reserves tables.
- Six materials are represented: lithium, nickel, cobalt, natural graphite, copper and rare earths.
- The dedicated data release is CC0 1.0, DOI 10.5066/P1WKQ63T.

Limits:
- Annual structural benchmark, not a live disruption alert.
- It does not give India's supplier-specific import dependence or material-specific cargo at Chennai/Kamarajar.
- Country/value sections, units and estimates differ. W, NA, dashes and blanks must not be changed into zero.
- Rare-earth results are group-level and cannot be treated as a complete country-by-country production table for Nd, Pr, Dy and Tb.
- Optional XML metadata returned HTTP 502 and was not retried. The verified CSV remains usable.

Decision: include as an annual context and vocabulary/reference layer for the selected materials. Do not calculate India import dependency from it alone. Use the persistent DOI/data-release URL and store the specific dataset version/hash.

Official references:
- https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release
- https://doi.org/10.5066/P1WKQ63T
- https://pubs.usgs.gov/publication/mcs2026

**GDACS — conditional hazard-discovery source**

Why retained:
- Official quick-start says its API is free and asks for attribution as “Global Disaster Awareness and Coordination System, GDACS”.
- Saved sample contains 200 unique, schema-valid Point events: 182 earthquakes, 15 floods and 3 tropical cyclones.
- API paging was technically verified with no overlap between the two pages.

Limits:
- Both pages contained the 100-record page maximum, so the full query was not complete.
- The tested sample had zero points inside the pilot box and zero within 250 km of either pilot port. The nearest saved event was about 1,692 km from Kamarajar.
- Timestamps were timezone-naive.
- GDACS terms explicitly warn that some notifications are automated/model-generated, may contain errors, require further validation, do not replace local/national authorities, and have no completeness/timeliness guarantee.
- A point proximity check is not a hazard footprint or proof of asset impact.

Decision: retain only as a hazard discovery lead, behind a coverage-aware query and authoritative corroboration step. Do not issue a confirmed disruption or exposure from GDACS alone. It is not required for the minimal first sprint.

Official references:
- https://www.gdacs.org/gdacsapi/swagger/index.html
- https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf
- https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf

**Synthetic mineral and cross-source datasets are required**

The D3 synthetic augmentation document defines India import flows, supplier dependency shares, material disruption events, asset registries, hazard scenarios, event-to-asset impact links, location crosswalk fixtures and disruption outcome labels. These are required for deterministic demonstrations of material exposure and verification; they are not real Indian trade statistics or real hazard impacts.

## 4. Priority conditional sources and permission gates

These sources add meaningful incremental value and should be revisited only through the exact documented gate. No blind retries or repeated exploratory requests.

| Source | Why it matters | Blocker | Action before any recurring integration |
|---|---|---|---|
| IMF PortWatch | Daily estimated port activity across the pilot ports | Systematic download and intended storage/derived/public-use permission scope | Obtain written IMF confirmation for this PortWatch product and workflow |
| IPA | Port-specific berth/anchorage snapshots with remarks | Recurring retrieval and third-party content rights | Obtain written clarification for automation, retention, derivation and display |
| IMD Marine | Official India marine warnings | Current v1 provider authorization, quota and test-use terms | Obtain provider approval before a limited three-route test |
| AviationWeather.gov | Real METAR/TAF supporting aviation weather context | Source-origin/reuse scope for stored and derived worldwide data | Document API and data-content provenance terms for the intended use |
| GDACS | Global multi-hazard event discovery | Bounded query completeness, timezone semantics and authority corroboration | Design a paginated query strategy and an event corroboration workflow before a live alert feature |

Open-Meteo is selected only within its free non-commercial educational-use scope. If the application is commercialised, sold, used for commercial promotion or hosted as a paid/subscription service, obtain the appropriate paid plan or written terms before continuing. This is especially important if a prospective purchaser deploys the product after the academic demonstration.

## 5. Deferred, excluded and not-promoted sources

| Source / family | Final D4 treatment | Reason |
|---|---|---|
| TomTom Orbis v2 | Deselect | Two HTTP 401 results; cause unknown; project decision was to stop pursuit. Do not activate Traffic Stats/Batch merely because documentation exists. |
| HERE Traffic | Deferred comparator | Not tested against target corridor; no demonstrated incremental advantage over current synthetic freight and existing context layers. |
| Mappls World Traffic | Deferred | Estimated traffic, no segment IDs or item timestamps, incident feed unavailable, no Cache-Control on tested flow/incident data, and rights unresolved. |
| ArcGIS Traffic Map Service | Deferred / permission-gated | Offline tests only, no live pilot sample; Esri written benchmark and analytical-use permission plus billing review not obtained. |
| NGA World Port Index | Deferred, not rejected | Three attempts did not retrieve data; no source-data quality or local-coverage conclusion possible. Revisit only if a specific missing port attribute justifies the effort. |
| UN/LOCODE | Not in initial portfolio | Area-level references are not terminal/gate coordinates; India coordinates incomplete; statuses/change rows need care; raw archive/derivative terms are ambiguous. |
| UN Comtrade | Not in initial portfolio | No live request was made because the reviewed licence requires prior written permission for automated browsing/download/reuse. Do not generate synthetic figures and label them as Comtrade. |
| USGS ComCat | Not promoted | Same-window 15-day Chennai/Kamarajar queries returned valid empty FeatureCollections; no incremental local events were found in that tested window. This is not proof of zero seismic risk. |
| UKMTO | Access-gated future security input | Historical endpoint response of 83 records followed by HTTP 403; no current supported public API established. Do not bypass access denial. |
| NGA Maritime Safety Information | Access-gated | Appropriate regional warning-area and machine-readable feed path not established. |
| FlightAware / Cirium | Deferred | Commercial/contract/entitlement and storage or derivative-use conditions are not justified for the first student prototype. |
| ICAO API | Deferred optional reference | No demonstrated critical gap requiring trial/licensed datasets. |
| Copernicus Marine | Conditional comparator only | Do not add NetCDF/Zarr/product complexity unless it demonstrably improves a named variable, resolution or observation need beyond Open-Meteo/IMD. |
| CPPI / UNCTAD / BTS / Eurostat benchmarks | Optional future benchmarks | Not needed for the initial Chennai pilot; add only for a clearly defined evaluation question not answered by selected sources. |
| TRADESTAT / TIA portal | Deferred | D2 review found historical data freshness lag / extraction friction; seek a current named source only if material trade dependency becomes a required real-data claim. |
| Google News RSS / GDELT | Not selected | Past experiments showed noisy relevance, time-window issues, duplication and poor event correlation; Google News RSS reuse rights are also unresolved. News can be revisited only after a documented rights and verification design. |
| FOIS / rail feeds / NTES | Out of current scope | Rail is optional, not a mandatory mode; FOIS access is not public-proven and NTES is passenger/station-board oriented. |

These decisions are not permanent claims that a provider is technically poor. “Deferred” means the present evidence, rights, geography or project scope does not justify integration now.

## 6. Required synthetic datasets and company model

### 6.1 One coherent fictional EV company

Create one internally consistent fictional EV manufacturing company and a connected network rather than unrelated generated rows. It must include:
- suppliers and supplier locations;
- target materials and product specifications;
- factories and warehouses;
- ports, airports and road locations;
- transport routes and their mode;
- shipments, quantities, units, costs and scheduled/expected transit times;
- material consumption rates and inventory balances;
- alternative suppliers and feasible alternative routes;
- capacities and business constraints.

Every relationship must be valid. A shipment must reference an existing supplier, material, destination and route. Inventory must be consistent with material consumption and expected replenishment. Alternative suppliers/routes must exist and be operationally plausible within the scenario assumptions.

### 6.2 Missing operational data

The existing [D3 synthetic-data augmentation plan](../d3/synthetic-data-augmentation-plan.md) defines the required Road, Air, Mineral and Cross-source fixtures. D4 adds a small **synthetic maritime operations** layer because the highest-value real port feeds are still rights-gated.

| Synthetic dataset | Purpose | Minimum fields |
|---|---|---|
| Synthetic port operations | Demonstrate berth/anchorage occupancy, queue and capacity scenarios | scenario ID, synthetic port asset ID, report time, berth count, anchorage count, queue estimate, capacity assumption, operational status scenario, generation metadata |
| Synthetic vessel/port call scenarios | Demonstrate event-to-port/shipment linkage without inventing a real vessel | synthetic vessel token, synthetic call ID, synthetic port ID, arrival/departure scenario times, cargo class, quantity, status, scenario ID |
| Synthetic freight observations | Demonstrate truck movement analysis | synthetic vehicle token, HGV class, road segment ref, time, speed, travel time, direction, load band |
| Synthetic HGV access rules | Demonstrate restriction-aware routing | road segment, vehicle class, restriction type, validity window, rule provenance, scenario origin |
| Synthetic air operations/cargo | Demonstrate flights and handling status | synthetic flight ID, airport reference, schedule/estimate/actual scenario times, status, delay, cargo category, handled/backlog quantity |
| Synthetic mineral trade dependencies | Demonstrate import partner and supplier-concentration calculations | synthetic material shipment, origin, destination, synthetic port, quantity/unit, period, supplier ID, dependency share |
| Synthetic hazard/asset impacts | Demonstrate spatial-temporal exposure matching | scenario event geometry, asset geometry/ref, intersection method, impact label, validity, confidence and assumptions |
| Synthetic disruption labels | Functional evaluation of known true/false exposure cases | expected event/asset relationship, outcome, label origin, scenario ID and review note |

### 6.3 Provenance labels

Use the MASTER PROJECT INSTRUCTIONS labels, and extend them where source semantics require it:

- REAL_OBSERVED
- REAL_FORECAST
- REAL_ALERT
- STATIC_REFERENCE
- HISTORICAL_BENCHMARK
- SYNTHETIC_ENTITY
- SYNTHETIC_SHIPMENT
- SYNTHETIC_SCENARIO
- USER_ASSUMPTION
- SIMULATED_OUTPUT
- MODEL_ESTIMATE

Do not label an Open-Meteo forecast as REAL_OBSERVED. Do not label PortWatch estimates as observed vessel tracking. A GDACS alert is a source alert/model result; an event-to-port impact is a separate inference. Every record also needs the source ID or dataset ID, source record ID if real, retrieval time, source time, valid time where relevant, version/hash, and generation/assumption version if synthetic.

A combined result should say whether its supporting lineage is real, synthetic or mixed. Synthetic rows must not inflate real source coverage, incident counts, freshness statistics or model performance metrics.

## 7. Four-agent architecture mapping

The D4 portfolio supports the approved four-specialist-agent structure in the MASTER PROJECT INSTRUCTIONS. It does not justify four autonomous LLMs.

| Agent | Primary responsibility | Data/services | Required discipline |
|---|---|---|---|
| Agent 1 — Monitoring and Discovery | Retrieve configured real sources, load reference data and scenario fixtures, preserve raw provenance, detect duplicates/updates | HTTP/file connectors for selected sources; static OSM/OurAirports/USGS/Ministry imports; synthetic fixture loader | Deterministic Python. Keep source-specific adapters small. Never fabricate live records. |
| Agent 2 — Event Intelligence and Classification | Convert source text/metadata into structured event candidates | Gemini API initially, with a strict structured schema | Missing fields stay unknown. Preserve quoted source evidence. No invented closure, duration, location or severity. |
| Agent 3 — Verification and Exposure Analysis | Validate evidence and compare events against the fictional company’s suppliers, shipments, routes and facilities | Python rules, PostGIS/geometry library, source cross-checks, synthetic company network | Can return no exposure, insufficient evidence, possible exposure or verified exposure. A location match alone is not proof of impact. |
| Agent 4 — Simulation and Decision Support | Calculate baseline/disruption/mitigation outcomes and explain trade-offs | SimPy, NetworkX, NumPy/Pandas; optional Gemini explanation | Simulation engine calculates all numeric results. LLM explains the computed result, never invents the result. |

LangGraph remains the planned orchestrator if the implementation audit confirms it is suitable. Routine collection and exposure rules do not need to be LLM-powered. The MASTER instructions explicitly caution against claiming four independent LLM agents when the agreed design is one LLM classification specialist plus deterministic and simulation agents.

## 8. Implementation order after the research handoff

This is an implementation sequence, not a claim that the code exists:

1. Inspect the active implementation branch, default branch, root README, backend/frontend structure, migrations, dependencies, tests and CI. Preserve the existing implementation until its salvage value is known.
2. Establish shared provenance/source metadata and common event schemas before writing connectors.
3. Build the coherent synthetic EV company network and validate relational constraints.
4. Implement the selected reference/benchmark imports first: OurAirports, USGS MCS, OSM/Geofabrik and the verified Ministry source subset. Each must retain source snapshot and licence metadata.
5. Add Open-Meteo Marine for the non-commercial academic use case with bounded polling, attribution, forecast timestamps and clear grid offsets.
6. Add optional Reclaim bus context only if the user wants it in the first working demonstration; keep it segregated from HGV records.
7. Resolve written access/rights gates for PortWatch, IPA, AviationWeather and IMD before scheduled persistent connectors are added.
8. Build Agent 1 and test source adapters individually.
9. Build Agent 2 with Gemini only after event schema and raw-source evidence are stable; track API cost/quotas separately from a Gemini subscription.
10. Build Agent 3 deterministic verification/exposure rules and labelled synthetic evaluation cases.
11. Build Agent 4 simulation using SimPy and NetworkX, with testable baseline and disruption assumptions.
12. Integrate the smallest frontend flow that shows source evidence, verification/exposure explanation and a simulation comparison.
13. Evaluate each component with real-source quality tests and synthetic functional tests separately. Use independent real outcomes for any real-world accuracy claims.

Do not build all dashboard pages before the backend workflow works. Do not start with complicated prediction ML, reinforcement learning, Kafka, Kubernetes, multiple local LLMs or paid feeds without a clear need.

## 9. Evaluation plan and claims allowed

The project can measure:
- source retrieval/parser success and freshness by source;
- event extraction precision/recall/F1 on a manually reviewed benchmark;
- unsupported claim rate and field hallucination rate;
- duplicate/update handling;
- verification decisions on labelled positive and negative cases;
- exposure matching precision/recall/F1 on synthetic network cases with known expected results;
- simulation invariants and correctness against hand-calculated test cases;
- delay, inventory, stockout, production-impact and cost differences across specified scenarios;
- ablation comparisons (keyword-only, LLM extraction-only, evidence-validated pipeline, and pipeline without selected checks).

Until real outcome labels and sufficient independent ground truth exist, do not claim real-world disruption prediction accuracy, causal weather-impact detection, actual freight delay prediction, supplier risk probability calibration or global real-time completeness. Synthetic results are functional scenario results only.

The project should not claim to be the first to combine AI event detection and simulation. A literature review and experimental comparison must establish the actual contribution after the working system exists.

## 10. Open risks and decisions that remain outside D4

| ID | Open item | Why it remains open | Safe treatment |
|---|---|---|---|
| D4-O1 | Stage C formal close-out (DOC-5) | No separate closure decision has been committed | Complete a Stage C closure decision before treating Stage C as closed |
| D4-O2 | Ministry alternate-layout 13-label diagnostic (DOC-1) | A report and retest summary exist, but raw local run artifacts are not committed and the alternate extraction mode's effect is unresolved | Use only the already reconciled validated table path; do not rely on the affected alternate layout |
| D4-O3 | PortWatch systematic-use permission | IMF terms scope for this exact PortWatch layer and recurring product use not resolved | Written confirmation before recurring extraction/persistence/derivative use |
| D4-O4 | IPA automated recurring use and third-party content | Five-report technical sample is not a full reuse permission | Clarify retrieval, persistence, derivation and public display rights |
| D4-O5 | IMD current API authorization | No live request was made | Provider authorization before test |
| D4-O6 | AviationWeather global data rights | Worldwide records may have mixed source provenance | Source-level use review before persistent derived/public use |
| D4-O7 | Terminal/gate/road connection truth | Static map/reference layers are insufficient for authoritative gate connectivity | Later acquire/verify authority geometry or keep scenario geometry explicitly synthetic |
| D4-O8 | Truck movement/HGV restrictions | No real pilot freight feed was validated | Synthetic road datasets for prototype; real provider remains future gap |
| D4-O9 | Flight and cargo operations | No real operational feed was tested | Synthetic flight/cargo scenarios |
| D4-O10 | India material trade dependency | USGS benchmark does not provide India's current importer/partner dependency; UN Comtrade live use was blocked | Synthetic dependency model; later obtain authorized trade data |
| D4-O11 | Ground truth | No independent outcome-labelled real disruptions/exposure dataset established | Synthetic labels for software tests; real external validation remains future research |
| D4-O12 | Wider regional parity | Evidence is concentrated on the pilot and six selected airports | Avoid a global coverage claim |

## 11. Final D4 decision

The final research portfolio deliberately combines a small number of real static, environmental and benchmark sources with synthetic operational datasets for missing Road, Air and material-dependency fields. High-value live operational sources are preserved as priority conditional additions rather than rejected, but their permission/access gates remain real blockers.

This is the smallest defensible way to begin the actual project without:
- overbuilding a large source catalogue;
- misrepresenting bus speeds as freight traffic;
- misrepresenting weather as airport operations;
- turning aggregate port statistics into shipment tracking;
- pretending annual mineral statistics are Indian import dependency;
- pretending an alert point is a verified asset impact;
- or treating synthetic scenario data as real observations.

**No source is granted production integration approval by D4.** Stage C remains formally open as a separate research-stage close-out. D5 is deferred.

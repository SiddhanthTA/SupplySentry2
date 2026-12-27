# SupplySentry2 — Comprehensive Research and Final Portfolio Report (Stage A–D4)

**Fixed project title:** Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** phase-2/source-feasibility  
**Evidence cut-off:** 27 December 2026  
**Working pilot region:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Fallback region:** Mumbai–JNPA / Navi Mumbai  
**Mandatory transport modes:** Maritime, Road and Air  
**Research endpoint:** Stage D4  
**D5:** Deferred  
**Purpose:** Final handoff from source discovery and feasibility research to actual project implementation

---

## 1. Executive summary

This report consolidates the source-selection journey from Stage A through Stage D4. It brings together the 79-entry discovery inventory, B1 screening, B2 investigation of the 46 qualifying candidates, Stage C practical experiments, D1 evidence reconciliation, D2 individual source evaluations, D3 source-combination and gap analysis, and the final D4 source portfolio decision.

### 1.1 Final decision

The project should start with a **small, layered data foundation**, not a large collection of live API integrations.

The initial selected foundation is:

- **Maritime:** Open-Meteo Marine for forecast sea-state context and Ministry of Ports monthly cargo statistics for periodic port throughput context. IMF PortWatch and IPA vessel-position reports remain high-value conditional sources pending permission for recurring reuse. IMD marine products remain access-gated until the provider authorizes current v1 access.
- **Road:** OSM/Geofabrik for static road geometry. Reclaim.city can optionally provide measured MTC bus-speed context, but it is not truck data. Freight-truck movement, HGV restrictions and freight incidents will be demonstrated through clearly labelled synthetic datasets.
- **Air:** OurAirports for static airport and landing-surface reference data. AviationWeather.gov is retained as a conditional METAR/TAF weather source. Flight operations, delays and air-cargo handling will use synthetic scenarios unless a suitable real operational feed is later authorized and tested.
- **Cross-mode / minerals:** USGS MCS 2026 for annual mineral production/reserve context. GDACS is retained as a conditional hazard-discovery source, with mandatory corroboration and no assumption that a nearby event affected an asset.
- **Synthetic business network:** one coherent fictional EV manufacturer with suppliers, materials, factories, warehouses, ports, airports, routes, shipments, inventory, material consumption, costs and alternative responses.
- **Synthetic scenarios:** synthetic port operations, freight-road movements, flight/cargo operations, India material import dependencies, hazard-to-asset impacts and outcome labels.

This choice preserves all three mandatory transport modes while avoiding unsupported claims about truck traffic, airport operations, Indian import dependence or local disaster impact.

### 1.2 What the research established

- 79 candidate entries were identified in Stage A.
- B1 screened all 79: 20 KEEP, 26 CONDITIONAL, 19 DEFER, 3 NOT A SOURCE, 10 DUPLICATE and 1 REJECT.
- B2 completed documentation-level investigation and reconciliation for all 46 KEEP/CONDITIONAL entries. This did not mean 46 live endpoints had been tested.
- Stage C approved 14 practical validation items plus one conditional earthquake comparator. It produced user-run live/file experiments, offline tests and source-specific reports.
- D1 reconciled source evidence and identified remaining synchronization/closure issues.
- D2 completed four evaluation batches: Maritime, Road, Air and Cross-mode.
- D3 assessed complementarity, overlap, join feasibility, rights dependencies and remaining data gaps. A separate synthetic-data plan was added for Road, Air, Minerals and Cross-source gaps.
- D4 selected the smallest defensible initial portfolio and classified additional providers by their unresolved permission/access gates.

### 1.3 What is not complete

- Stage C remains formally open. D4 does not silently close it.
- The Ministry alternate-layout 13-label diagnostic remains unresolved.
- Several providers still have specific permission, authorization or data-origin gates.
- No source has production integration approval from the research stages.
- No production connectors, database models, four agents, LangGraph workflow, simulation engine or complete UI were implemented as part of Stage A–D4.
- No real-world predictive accuracy has been established.

The research gives the project a defensible start point. It does not claim that the final software already exists or works.

---

## 2. Controlling project brief and non-negotiable constraints

The authoritative source is the user's **MASTER PROJECT INSTRUCTIONS dated 23 December 2026**. It supersedes older or conflicting project notes.

### 2.1 Project purpose

The product is an intelligent supply-chain risk monitoring and decision-support platform. It must:

1. Monitor real-world events that could disrupt supply chains.
2. Understand and classify those events.
3. Verify available information and preserve source evidence.
4. Identify whether a company's suppliers, shipments, materials, factories or transport routes may be affected.
5. Simulate possible consequences.
6. Compare feasible responses.
7. Present clear evidence and trade-offs to a supply-chain analyst or manager.

### 2.2 Mandatory transport modes

Maritime, Road and Air are mandatory. Rail is not mandatory in the current brief. Road and Air must not be removed because public real-time disruption feeds are hard to obtain.

The brief explicitly allows clearly labelled synthetic datasets and sample scenarios for unavailable Road and Air operational fields. Maritime is expected to have the strongest real-source coverage initially. The product must not claim complete global real-time coverage across all three modes.

### 2.3 Three evidence/data classes

The project must keep three different data classes distinct:

**Real-world source evidence**
- Real forecast, observation, warning, alert, aggregate or reference data from a named source.
- The original source, source record identifier, retrieval time, source time and native meaning must be retained.
- Missing fields remain unknown. A forecast is not an observation; an estimate is not a manifest; an alert is not a verified asset impact.

**Synthetic company and scenario data**
- Fictional suppliers, shipments, factories, warehouses, routes, inventory, costs, alternative suppliers and operational assumptions.
- Clearly labelled hypothetical events for Road, Air, Maritime and other missing operational fields.
- These are valid for application development, test cases and scenario demonstrations, but not proof that an event or transaction actually occurred.

**Simulated outputs**
- Calculated shipment delays, inventory depletion, stockout days, production interruption, alternative-route consequences and additional costs.
- These outputs must be calculated by the simulation engine using explicit assumptions.
- An LLM may explain calculations but must not invent the numbers.

### 2.4 Four-agent architecture required by the brief

| Agent | Main role | Expected implementation style |
|---|---|---|
| Agent 1 — Monitoring and Discovery | Collect source records, preserve provenance, parse, deduplicate and detect updates | Primarily deterministic Python |
| Agent 2 — Event Intelligence and Classification | Convert raw records/text into structured event candidates with evidence | Gemini API initially, strict schema and validation |
| Agent 3 — Verification and Exposure Analysis | Validate fields, compare evidence, assess geography and company-network exposure | Primarily deterministic Python, spatial database/geospatial tools where useful |
| Agent 4 — Simulation and Decision Support | Calculate baseline/disruption/alternative scenarios and explain trade-offs | SimPy, NetworkX, NumPy/Pandas; optional LLM explanation |

LangGraph is the planned orchestration layer if the implementation audit confirms that it remains suitable. The brief does **not** require four LLMs. It explicitly distinguishes one LLM-centric classification agent from deterministic collection/verification and simulation agents.

### 2.5 Research and implementation honesty

The previous project suffered from manually inserted or pre-generated results being shown as though they were automated outputs. The new project must not repeat that.

Synthetic test data is permitted, but:
- synthetic events must not be represented as real news or observed incidents;
- synthetic shipments must not be represented as actual customer transactions;
- simulation values must not be represented as observed losses;
- synthetic tests must not be used as proof of real-world predictive accuracy.

The system must be able to say “no exposure found” or “insufficient evidence”. It must not force every article into a risk event.

---

## 3. Research method and interpretation rules

The stages form a progression, but each stage has a different meaning.

| Stage | Question answered | What completion means |
|---|---|---|
| A — Discovery | What possible data sources or source families exist? | A broad candidate inventory was recorded |
| B1 — Screening | Which candidates deserve more investigation? | Every Stage A entry received a disposition |
| B2 — Detailed investigation | What do the qualifying sources actually offer, and what are their access/coverage limitations? | 46 KEEP/CONDITIONAL entries were researched and reconciled |
| C — Practical experiments | Can bounded real files/endpoints be retrieved, parsed and quality-checked? | User-run tests and reports exist for approved validation items; unresolved gates remain |
| D1 — Evidence consolidation | Are the evidence records, statuses and unresolved items synchronized? | A working evidence register was created |
| D2 — Individual evaluation | What does each tested source contribute by itself? | Four source-group evaluations were completed |
| D3 — Combination analysis | Do sources complement each other and can they be joined safely? | Combinations, overlap, dependencies and gaps were documented |
| D4 — Final portfolio | Which smallest useful source portfolio should the project adopt? | Final source roles and conditional/deferred decisions were recorded |
| D5 | Deferred | Not part of this report or the current authorization |

### 3.1 Evidence states must not be collapsed

- A documentation page is not an endpoint test.
- An HTTP 200 is not proof that the response contains useful local data.
- A parser passing its unit tests is not proof that the provider returned real data.
- An empty response is not the same as an access failure.
- An untested endpoint is not a failed endpoint.
- A technical pass is not permission to collect, store or redistribute the data.
- A source selected for a role is not automatically approved for production integration.
- A sample's geographic or temporal result is not a guarantee of complete coverage.

### 3.2 Native data semantics must be retained

The portfolio contains static references, forecasts, observations, estimates, periodic aggregates, official warnings, hazard alerts and annual benchmarks. These are not interchangeable.

Use separate timestamps for:
- retrieval time;
- source publication/issue time;
- event or observation time;
- forecast issue time;
- forecast valid time;
- statistical reporting period;
- data update/version time.

Do not equate:
- MTC bus speeds with truck speeds;
- PortWatch estimates with named vessel tracking;
- berth/anchorage counts with vessel manifests;
- monthly cargo totals with daily congestion;
- marine weather with port closure;
- airport weather with flight delay;
- an event point with a hazard footprint;
- annual world mineral production/reserves with India's import dependence;
- an area-level location code with a terminal, berth or gate coordinate.

---

## 4. Stage A — Broad source discovery

### 4.1 Result

Stage A identified **79 candidate entries** across maritime transport, road and land logistics, rail, aviation, marine environment/weather, natural hazards, geopolitical/conflict/policy context, commodity/trade information, benchmarks and geographic reference data.

The inventory was intentionally broad. It included public APIs, commercial products, downloadable datasets, standards, data marketplaces, routing libraries, discovery catalogues and reference layers. It did not imply that all 79 entries were APIs or suitable integrations.

### 4.2 Candidate families discovered

**Maritime**
- VesselFinder, MarineTraffic, Kpler, Oceanbolt, IMF PortWatch, UKMTO, NGA Maritime Safety Information, NGA World Port Index, UN/LOCODE, Eurostat SeaRoute, World Bank CPPI and UNCTAD maritime statistics.

**Road and land logistics**
- HERE Traffic, TomTom Orbis Traffic, INRIX, Uber Traffic, OpenStreetMap, Overpass, Geofabrik, India Open Government Data and IMD highway/weather products.

**Rail**
- NTES/IPIS, GTFS-Realtime, Entur, UK Rail Data Marketplace and OpenRailwayMap/OSM rail data.

**Airports and aviation**
- AviationWeather.gov, ICAO APIs, Cirium, FlightAware, OurAirports, US BTS on-time statistics, Eurostat aviation statistics and ICAO sample datasets.

**Marine environment and weather**
- Open-Meteo Marine, Copernicus Marine, NOAA NDBC, ICOADS, IMD, WMO WIS 2.0, NWS API and HURDAT2/cyclone archives.

**Natural hazards**
- GDACS, USGS earthquake feeds, NASA FIRMS, Copernicus Emergency Management Service Rapid Mapping, GloFAS, Global Flood Monitoring and NOAA/NHC archives.

**Geopolitical, conflict, sanctions and trade policy**
- ACLED, UCDP, GDELT, OFAC, UN Security Council consolidated list, WTO Trade Monitoring Database, WTO Quantitative Restrictions Database and India DGFT notifications.

**Trade, commodities and material context**
- UN Comtrade, World Bank Commodity Markets/Pink Sheet, EIA, London Metal Exchange, USGS Mineral Commodity Summaries, Eurostat trade statistics and India TRADESTAT/TIA portal.

**Other context and references**
- ReliefWeb, Natural Earth, World Bank geographic reference datasets, Ministry of Ports monthly cargo, Indian Ports Association vessel-position reports, OGD flight schedules, Indian Railways FOIS and related NTES/IPIS material.

### 4.3 Stage A source document

The full Stage A candidate descriptions, official URLs, candidate roles and discovery notes are retained in:
- [Stage A source discovery inventory](../source-discovery-inventory.md)

The following B1 table gives the exact triage outcome for every inventory row.

---

## 5. Stage B1 — Screening all 79 entries

### 5.1 Screening result

| B1 disposition | Entries | Meaning |
|---|---:|---|
| KEEP | 20 | Worth carrying into detailed investigation, usually with a specific role or condition |
| CONDITIONAL | 26 | Potentially relevant, but access, data, use case, geographic or rights uncertainty remains |
| DEFER | 19 | Not a first-wave priority, outside scope, too commercial, weak fit or dependent on another decision |
| NOT A SOURCE | 3 | Catalogue/specification/discovery infrastructure rather than an actual data source for the intended use |
| DUPLICATE | 10 | Repeated source families, data products or umbrella entries that should not become separate connectors |
| REJECT | 1 | Not sufficiently distinct/useful for the project |
| **Total** | **79** | All Stage A inventory entries screened |

### 5.2 Full B1 disposition inventory

This table preserves every Stage A inventory row's screening outcome. “KEEP” and “CONDITIONAL” do not mean approved for integration.

| # | Candidate | B1 result | B1 interpretation |
|---:|---|---|---|
| 1 | VesselFinder AIS API | DEFER | Commercial vessel data; defer until a concrete capability and affordable entitlement are justified |
| 2 | MarineTraffic AIS API | DEFER | Contract/paid access and product rights need a stronger business case |
| 3 | Kpler AIS API | DEFER | Commercial access and costs not justified for the first student prototype |
| 4 | Oceanbolt Data API | DEFER | Commercial bulk-shipping analytics; not required for the initial pilot |
| 5 | IMF PortWatch | KEEP | Strong candidate for aggregate port activity and trade estimates |
| 6 | UKMTO | CONDITIONAL | High-value maritime security information, but current supported machine-readable access is not established |
| 7 | NGA Maritime Safety Information | CONDITIONAL | Navigational warnings are relevant; pilot warning-area/product access unresolved |
| 8 | NGA World Port Index | KEEP | Static port reference attributes, subject to actual access testing |
| 9 | UN/LOCODE | KEEP | Standardized trade/transport location reference; exact data edition and reuse must be checked |
| 10 | Eurostat SeaRoute | KEEP | Routing component, not an operational feed; use-case dependent |
| 11 | World Bank CPPI | KEEP | Historical port performance benchmark, not live congestion |
| 12 | UNCTAD maritime statistics | KEEP | Historical/aggregate maritime benchmark |
| 13 | HERE Traffic API v7 | CONDITIONAL | Road traffic/incident alternative; local pilot value and entitlement need testing |
| 14 | TomTom Orbis Maps Traffic API | KEEP, conditional access | Candidate for bounded road-flow/incident test if free account access is available |
| 15 | INRIX Traffic APIs | DEFER | Commercial access and pricing not justified |
| 16 | Uber Traffic & Incidents APIs | DEFER | Private/scope-gated APIs; not suitable as an assumed public feed |
| 17 | OpenStreetMap | KEEP | Core static road/facility reference candidate |
| 18 | Overpass API | DEFER | Query mechanism for OSM, not a separate underlying dataset; shared-instance polling is not a first-wave plan |
| 19 | Geofabrik extracts | KEEP, distribution | Practical regional OSM extract distribution, not a second independent map database |
| 20 | India Open Government Data Platform | NOT A SOURCE | Discovery portal; must select individual datasets rather than integrate the portal as one source |
| 21 | IMD API catalogue | CONDITIONAL | Contains named products, but catalogue is not a separate operational dataset |
| 22 | Indian Railways NTES web services | DEFER, access-gated | Controlled integration access and passenger-oriented coverage; rail not mandatory |
| 23 | GTFS-Realtime | NOT A PROVIDER | Open specification; each agency must publish its own feed |
| 24 | Entur real-time feeds | DEFER | Norway-specific provider example, not India pilot coverage |
| 25 | UK Rail Data Marketplace | CONDITIONAL | Product-specific rail access; outside mandatory scope unless rail is added |
| 26 | OpenRailwayMap / OSM rail features | DUPLICATE | OSM-derived infrastructure reference, not an independent operational rail source |
| 27 | AviationWeather.gov Data API | KEEP | Real airport weather observations and forecasts, not flight status |
| 28 | ICAO API Data Service | CONDITIONAL | Official aviation reference products, but continuing entitlement may be limited/licensed |
| 29 | Cirium Sky API | DEFER | Commercial aviation data not justified for first build |
| 30 | FlightAware AeroAPI / Firehose | CONDITIONAL | Could fill flight movement/status gap, but cost/rights/academic use require review |
| 31 | OurAirports data | KEEP | Low-friction public-domain airport/runway reference candidate |
| 32 | US BTS Airline On-Time data | KEEP, benchmark | Historical US passenger on-time data, not Indian live cargo operations |
| 33 | Eurostat air transport statistics | KEEP, benchmark | Historical European aggregate air context |
| 34 | ICAO API Data Samples | DUPLICATE / reference | Samples, not a separate production data provider |
| 35 | Open-Meteo Marine API | KEEP, conditional licence | Strong technically tested model-forecast candidate; free API is non-commercial |
| 36 | Copernicus Marine Service | CONDITIONAL | Valuable products but more complex; comparator only if it adds a specific advantage |
| 37 | NOAA National Data Buoy Center | CONDITIONAL | In-situ observation value, but geographic focus is not India |
| 38 | NOAA ICOADS | CONDITIONAL | Complex global historical marine dataset; not first-wave operational fit |
| 39 | IMD India Marine Products | CONDITIONAL | Official Indian warnings, but current v1 access/authorization must be confirmed |
| 40 | WMO WIS 2.0 | NOT A SOURCE / defer | Meteorological data discovery/distribution infrastructure; not a direct substitute for named product sources |
| 41 | US National Weather Service API | DEFER | US geography does not fit the India pilot |
| 42 | WMO/NOAA cyclone archives including HURDAT2 | CONDITIONAL, benchmark | Historical archive geography does not directly cover the North Indian Ocean use case |
| 43 | GDACS | KEEP | Global multi-hazard event discovery and GeoJSON candidate |
| 44 | USGS Earthquake Feeds | KEEP | Public earthquake event feed, subject to value over GDACS |
| 45 | NASA FIRMS | CONDITIONAL | Fire-specific risk only, with key and product latency/false-positive considerations |
| 46 | Copernicus CEMS Rapid Mapping | CONDITIONAL | Post-event satellite impact products, not continuous coverage |
| 47 | Copernicus GloFAS | CONDITIONAL | River-flood forecasting; local basin relevance must be established |
| 48 | Copernicus Global Flood Monitoring | CONDITIONAL | Satellite flood extent observations; product coverage/latency must be assessed |
| 49 | NOAA/NHC archive | DUPLICATE | Overlaps the cyclone archive/HURDAT2 family |
| 50 | ACLED API | CONDITIONAL | Conflict/disorder context, but raw-data and platform-use restrictions matter |
| 51 | UCDP API and datasets | CONDITIONAL, benchmark | Research benchmark; API maintenance, release lag and definitions need attention |
| 52 | GDELT Project | DEFER | Earlier project experience showed noise, rate limits and weak signal quality |
| 53 | OFAC Sanctions List Service | CONDITIONAL, reference | Compliance reference, not a disruption feed |
| 54 | UN Security Council Consolidated List | CONDITIONAL, reference | Compliance reference, not a disruption feed |
| 55 | WTO Trade Monitoring Database | CONDITIONAL, policy | Policy context; product-level/API fit must be shown |
| 56 | WTO Quantitative Restrictions Database | CONDITIONAL, policy | HS-coded restriction context, notification/coverage limitations |
| 57 | India DGFT notifications | CONDITIONAL, policy | Useful India policy documents; complete API/RSS automation not established |
| 58 | UN Comtrade API | KEEP, benchmark | India trade statistics may help material dependency, but automated use requires licence review |
| 59 | World Bank Commodity Markets/Pink Sheet | CONDITIONAL, benchmark | Prices are not physical supply availability; select only named relevant series |
| 60 | EIA API | DEFER / conditional | Energy coverage may not directly map to the target material/India need |
| 61 | London Metal Exchange | DEFER | Paid/proprietary commodity-market data not justified for first scope |
| 62 | USGS Mineral Commodity Summaries | KEEP, benchmark | Annual material production/reserves context |
| 63 | Eurostat trade and industrial statistics | DEFER | Geographic mismatch for the initial India pilot |
| 64 | WTO trade datasets umbrella | DUPLICATE | Umbrella catalogue overlaps named datasets |
| 65 | ReliefWeb API | DEFER | Rights/reuse and overlap with hazard feeds require more justification |
| 66 | GDELT DOC API | DUPLICATE | Same source family as GDELT, not a second connector |
| 67 | UN/LOCODE repeated entry | DUPLICATE | Duplicate source family entry |
| 68 | NGA World Port Index repeated entry | DUPLICATE | Duplicate source family entry |
| 69 | OurAirports repeated entry | DUPLICATE | Duplicate source family entry |
| 70 | OpenStreetMap / Geofabrik bundled entry | DUPLICATE | Underlying OSM data is the same; Geofabrik is a distribution route |
| 71 | Natural Earth | DEFER, optional map | Generalized map background, not required for operational asset mapping |
| 72 | World Bank / international statistical geographies | REJECT | No distinct value justified beyond better-fit reference layers |
| 73 | Ministry of Ports cargo traffic at major ports | KEEP, benchmark | Official monthly port statistics, including Chennai and Kamarajar separately |
| 74 | Indian Ports Association vessel-position reports | CONDITIONAL | Dated berth/anchorage snapshots; automated retrieval and reuse need review |
| 75 | Department of Commerce TRADESTAT | KEEP, benchmark | India commodity/country trade tables, with data freshness warning |
| 76 | Trade Intelligence and Analytics Portal | DEFER, duplicate-like | Potentially overlapping trade portal; freshness/automation issues |
| 77 | OGD Flight Schedule | DEFER, reference | Half-yearly schedule reference, not flight status |
| 78 | Indian Railways FOIS | CONDITIONAL, high relevance | Freight operations capabilities appear valuable, but no public research API access proved; rail optional |
| 79 | NTES/IPIS repeated entry | DUPLICATE | Duplicate of the controlled passenger-service integration family |

### 5.3 Stage B1 meaning

B1 reduced the research workload. It did not establish that 20 KEEP candidates work, that 26 CONDITIONAL candidates are accessible, or that any source is legally/technically ready for production.

---

## 6. Stage B2 — Detailed investigation of 46 qualifying candidates

### 6.1 Scope and completion

B2 investigated all **46 entries marked KEEP or CONDITIONAL** in B1: 20 KEEP and 26 CONDITIONAL.

Each candidate received an individual report and a row in the reconciliation matrix. The candidates included feeds, observations, warnings, reference layers, historical benchmarks, routing components, compliance/policy data and marketplaces. They were not 46 interchangeable APIs.

B2 was documentation-led research, not a 46-endpoint live testing campaign. The exact row-level decisions and all 46 report links are in:
- [B2 candidate reconciliation matrix](../stage-b2/candidate-reconciliation-matrix.md)
- [B2 individual candidate reports index](../stage-b2/candidate-reports/README.md)
- [B2 access and usage-rights register](../stage-b2/access-and-usage-rights-register.md)

### 6.2 Important B2 outcomes

| Candidate / group | B2 finding and disposition |
|---|---|
| IMF PortWatch | Advance to Stage C as a core aggregate port-activity candidate; verify pilot port identities, row freshness, metrics and IMF systematic-use permission |
| UKMTO | Conditional high-value maritime-security input; a historic endpoint returned 83 records/22 fields but a later call returned 403; no current supported public API established |
| NGA Maritime Safety Information | Hold until the appropriate Indian Ocean warning-area and machine-readable access path is confirmed |
| NGA World Port Index | Advance as a static port-reference candidate; later Stage C retrieval attempts failed, so defer rather than reject |
| UN/LOCODE | Advance as a location reference; later tested archive is parseable but location granularity and licence remain problematic |
| Eurostat SeaRoute | Optional route-computation component, not an event feed |
| World Bank CPPI / UNCTAD statistics | Optional historic/aggregate benchmarks, not daily disruption monitoring |
| HERE Traffic | Conditional comparator to TomTom; do not build both without a material reason |
| TomTom Orbis v2 | Advance to bounded Stage C test with free-only constraints; later returned 401 twice and was deselected |
| OSM / Geofabrik | Advance as one static reference data layer; Geofabrik is a distribution route, not a separate source |
| IMD API catalogue | Merge into the actual named IMD product family; test specific marine products, not a generic catalogue connector |
| AviationWeather.gov | Advance for METAR/TAF weather context, not flight status |
| ICAO / FlightAware | Optional or access/rights-gated; not needed for first implementation |
| OurAirports | Advance as static airport/runway reference data |
| Open-Meteo Marine | Advance as core marine forecast context because prior project experiments retrieved 2,112 measurements |
| Copernicus Marine | Conditional comparator only if a named product materially improves coverage, resolution or observations |
| NOAA NDBC / ICOADS | Lower first-wave value due geography or data complexity |
| IMD Marine Products | Advance as a core candidate but explicitly access-gated |
| GDACS | Advance as a core hazard-discovery candidate, with alert/impact uncertainty preserved |
| USGS Earthquake Feeds | Conditional comparator against GDACS, to be kept only if it adds local coverage/detail |
| NASA FIRMS / CEMS / GloFAS / Global Flood Monitoring | Optional hazard-specific sources; only promote when the named risk and pilot coverage justify them |
| ACLED / UCDP / sanctions lists / WTO / DGFT | Optional context; access, raw-data rights and legal/policy semantics prevent automatic inclusion |
| UN Comtrade | Advance as a trade benchmark candidate, but live automation remains rights-gated by the reviewed licence |
| USGS MCS | Advance as annual minerals production/reserves benchmark |
| Ministry of Ports | Advance as monthly port-level cargo benchmark |
| IPA reports | Advance conditionally for dated berth/anchorage snapshots |
| TRADESTAT | Defer due data freshness warning |
| FOIS / NTES | Defer from mandatory first scope; freight access is not publicly proven and rail is optional |

### 6.3 Pilot-region decision

Five Indian logistics regions were compared:

1. Chennai–Ennore–Kamarajar.
2. Mumbai–JNPA / Navi Mumbai.
3. Visakhapatnam.
4. Kolkata–Haldia.
5. Cochin–Kochi.

Chennai–Ennore–Kamarajar became the working pilot because the region offers two separate major ports in a relatively compact cluster, identifiable port-access roads, Chennai International Airport (VOMM), and a practical basis for multi-mode testing. Mumbai–JNPA/Navi Mumbai remains the fallback.

Historical FY 2025–26 cargo context recorded in the pilot comparison:
- Chennai Port + Kamarajar Port: 107.00 MMT combined, but each port remains a separate operational identity.
- Mumbai Port + JNPA: 177.16 MMT combined, but each port remains separate.
- Visakhapatnam Port: 91.17 MMT.
- SMP Kolkata KDS + HDC: 70.872 MMT combined; dock systems are geographically distinct.
- Cochin Port: 38.06 MMT.

These throughput numbers helped compare the scale of the candidate logistics regions. They are **not a source-quality ranking** and must not be used to merge ports or their identifiers.

Full comparison:
- [B2.2 pilot-region comparison](../stage-b2/pilot-region-comparison.md)

### 6.4 B2 conclusion

B2 was completed as a documentation investigation. It narrowed the next experiment portfolio and clarified the source-level unknowns. It did not grant any integration approval.

---

## 7. Stage C — Practical source feasibility experiments

### 7.1 Approved portfolio

Stage C was explicitly approved on 24 December 2026. Its original plan was **14 validation items plus one conditional USGS earthquake comparator**:

**Operational/context candidates**
1. IMF PortWatch.
2. Open-Meteo Marine.
3. IMD Marine Products.
4. Road traffic alternatives, initially TomTom with alternatives.
5. AviationWeather.gov.
6. GDACS.
7. IPA vessel-position reports.

**Reference layers**
8. OSM/Geofabrik.
9. UN/LOCODE.
10. NGA World Port Index.
11. OurAirports.

**Benchmarks**
12. Ministry of Ports monthly cargo statistics.
13. UN Comtrade.
14. USGS Mineral Commodity Summaries 2026.

**Conditional comparator**
15. USGS Earthquake Feeds / ComCat compared with GDACS.

The Road validation slot expanded into separate evidence paths for Reclaim.city, Mappls, ArcGIS and the TomTom preflight/deselection. This explains why the progress matrix and report count can exceed the original 14+1 slot count. It does not create additional approved integrations.

### 7.2 Stage C source-by-source outcomes

#### Maritime

**IMF PortWatch**
- Nine bounded HTTP requests returned 200 JSON.
- Chennai is provider port235; Kamarajar is port534. Keep them distinct.
- 2,909 daily rows were reported for each port; the oldest row checked was 2019-01-01, and latest sampled date was 2026-12-18.
- Five latest rows per port were consecutive. All 200 sampled metric values were numeric and non-negative.
- One-unit trade-total reconciliation residuals were recorded.
- The latest sample was approximately seven days old at retrieval, consistent with weekly publication cadence, not a same-day feed.
- Chennai's PortWatch LOCODE was null. Kamarajar's IN ENR is an Ennore-area cross-reference, not a terminal-specific identity.
- Result: conditional technical pass for weekly aggregate/historical context; systematic-use rights remain open.

**Open-Meteo Marine**
- Historical project runs previously retrieved 2,112 marine measurements.
- Two Stage C v1.1.0 bounded batches were completed, on 24 and 26 December.
- Each batch used four requests, with both locations queried twice.
- All responses returned HTTP 200; each contained 72 ordered and unique timestamps; 71 were classified as future-hour values at retrieval.
- Eight hourly arrays were structurally complete and immediate repeated requests were unchanged across the 72 common timestamps.
- Returned model grid offsets were approximately 8.876 km for Chennai and 4.590 km for Kamarajar.
- Model-run time was not exposed in the tested response. Cross-day comparison of overlapping valid-time forecast values was not completed, so refresh behaviour is not fully proven.
- Result: technical sample pass, forecast context only. Use is subject to non-commercial free-tier terms and CC BY 4.0 attribution.

**IMD Marine Products**
- Official v1 reference lists Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning.
- Probe guard and offline tests passed 26/26.
- Plan mode made zero requests.
- The live authorization guard stopped the probe before network calls: 0/3 live requests.
- Result: access blocked/unverified, not a provider failure. No live payload, coverage or schema validation exists. Explicit provider authorization is required before any request.

**IPA vessel-position reports**
- The report index was parsed: 120 HTML rows, 65 dated report links, 64 distinct “as on” dates.
- Six of six bounded GETs returned HTTP 200 for the index and five selected PDFs.
- Five one-page PDFs passed signature/date/header/13-row parsing checks.
- Chennai and Kamarajar were separate rows in every selected report; berth and anchorage totals reconciled.
- Five “as on” dates were 24, 23, 22, 21 and 18 December 2026, with observed listing lag from 0 to 4 days and missing days in the sequence.
- Result: conditional technical pass for dated aggregate berth/anchorage context. No vessel IDs/tracks or continuous tracking. Recurring use rights remain open.

**Ministry of Ports monthly cargo**
- User-run November 2026 retest: 3/3 GETs HTTP 200; two 10-page PDFs passed integrity checks.
- 42 port detail rows and 21 Table 2 commodity rows were extracted; Chennai and Kamarajar totals reconciled separately.
- The configured quality gate passed, but one alternate-layout extraction surfaced 13 duplicate labels. That diagnostic remains unresolved.
- The monthly series is periodic aggregate context, not live port activity. Table 2 is a total across major ports; it does not provide port-by-target-mineral cross-tabulation.
- The Ministry copyright policy permits accurate reproduction with prominent acknowledgement, excluding third-party content. That does not settle every automation/derived-display workflow.
- Result: conditional technical pass for a monthly benchmark; use only the validated source-owned table path and preserve the alternate-layout warning.

#### Road

**OSM / Geofabrik**
- Southern Zone PBF, about 536.27 MiB, was downloaded, hash-verified and parsed.
- Parsed scale: about 78.4 million nodes, 11.7 million ways and 48.6 thousand relations.
- 288,514 pilot highway ways were identified.
- All 2,388,052 way-node references resolved.
- 274,961 analyzer-defined vehicle/road-class candidate rows were produced. This is not a count of truck-observed roads.
- HGV tags were extremely sparse: only two ways in the tested pilot set had an hgv tag. Other absent access tags are unknown, not unrestricted.
- Result: conditional technical pass as a static road reference. Not traffic, freight movement or proof of port-gate access. ODbL applies.

**Reclaim.city**
- Live v1.0.0 test returned 8/8 HTTP 200; 263 distinct MTC bus-speed road IDs were collected in the first result set.
- D2 follow-up returned 524 Chennai features and 14 Kamarajar features. Chennai reached the 250-feature response cap in one query. Kamarajar features were near the outer 5 km query edge, with none within 1 km of the reference point.
- The source reports bus speed on stop-to-stop roads based on buses observed in the last hour, with typical profiles. These are not truck speeds.
- Offline regression suite passed 36/36 in the user's Python 3.12 environment.
- Provider's current docs say its own bus-speed measurements are CC BY 4.0 with attribution. Raw positions and police alerts are separately owned and not included in that licence.
- Result: supporting contextual bus-speed candidate only; not a freight source.

**Mappls World Traffic**
- Offline tests passed 18/18.
- Replacement-key bounded live test returned 5/5 HTTP 200 and 25 estimated samples per port.
- The records were estimated/typical traffic, not demonstrably measured live traffic. No stable segment IDs or item-level timestamps were available; incident queries were unavailable.
- No Cache-Control header was present in tested flow/incident responses. Do not persist these records on the existing evidence.
- Result: deferred, not suitable as a current persistent traffic source.

**TomTom Orbis v2**
- Two independent attempts returned HTTP 401. The precise authentication/entitlement cause was not established.
- Historical Traffic Stats/Batch documentation was reviewed, but no traffic statistics were retrieved and no product evaluation was activated.
- The project deselected TomTom. Do not activate historical Batch or inventory/listing tools simply because the documentation exists.

**ArcGIS Traffic Map Service**
- Offline tests passed 14/14.
- No live request was made.
- Esri benchmark permission, resultant-output rights and billing review remain required.
- Result: permission-gated and not selected.

#### Air

**OurAirports**
- Four CSV snapshots were fetched and hash-verified.
- airports.csv: 86,601 rows; runways.csv: 49,959; countries.csv: 249; regions.csv: 3,989.
- India had 661 airport/facility records with valid coordinates; six target/fallback facilities were matched.
- 300 India landing-surface rows had airport references resolving.
- INS Dega (record ident VEVZ, ICAO/GPS VOVZ) and Bhogapuram (VOVI/VTZ) are separate airports and must remain distinct.
- Result: technically validated static airport/runway reference. Current publisher terms say public domain and updated nightly, but no accuracy/fitness guarantee.

**AviationWeather.gov**
- Initial VOMM METAR/TAF endpoint/structure screen passed.
- D2-C live run tested six airports: VOMM, VABB, VOVZ, VOVI, VECC and VOCI.
- 12/12 sequential requests returned HTTP 200 and one valid record for the expected station.
- METAR observation freshness was under one hour in the sample; TAF issue freshness was about one to three hours.
- Offline tests passed 36/36.
- Current official API documentation confirms worldwide METAR and TAF, prior 30 days, 100 requests/minute and most endpoints capped at 400 results.
- Result: conditional weather context only. No flight movements, cancellations, delays, runway closures or cargo status were tested. Rights for persisted use of international-origin data remain to document.

#### Cross-mode / minerals

**GDACS**
- Two pages returned 200 and 100 records each, with 200 unique IDs and no page overlap.
- All 200 records had valid Point geometries and parsable timestamp strings, but timestamps were timezone-naive.
- Event types: 182 earthquakes, 15 floods and 3 tropical cyclones.
- Alert levels: 199 green and 1 orange.
- Zero points were inside the pilot box or within 250 km of either port. The nearest point in the sample was about 1,692.368 km from Kamarajar.
- Both pages reached the 100-record cap, so full query completeness is unknown.
- Result: conditional hazard discovery. A point/proximity screen is not a hazard footprint. GDACS itself warns that automated/model alerts may be uncertain, require official validation and have no completeness/timeliness guarantee.

**USGS MCS 2026**
- The CSV hash matched the recorded Stage C manifest.
- File size 3,189,010 bytes; 8,886 rows; 12 columns; cp1252 encoding.
- 817 selected target-material rows across lithium, nickel, cobalt, natural graphite, copper and rare earths.
- 320 rows were in world production/reserves sections.
- No duplicate candidate target-row keys were found.
- Values have different units and estimate notes. W, NA, dash and blank must not be coerced to zero.
- Rare-earth figures are group-level, not country-specific production values for every individual magnet rare earth.
- Optional XML metadata returned HTTP 502 and was not retried; the CSV remains hash-verified.
- The dedicated data-release page marks the data release CC0 1.0, DOI 10.5066/P1WKQ63T. This licence statement applies to the data release, not automatically to every third-party item in a separate publication.
- Result: supporting annual benchmark, not current India import dependence.

**UN/LOCODE**
- The 13,257,712-byte archive hash matched and ZIP CRC passed.
- 116,476 global locations; 1,341 India rows and 1,339 distinct country/location keys.
- India had 918 coordinate strings; 911 parsed, 7 failed, and 423 were absent. Parsed coordinate share was 67.93%.
- Focused pilot rows showed INMAA (Chennai area), INENR (Ennore, missing coordinates), Kattupalli status RL records, duplicate/change-name INNSA records, Haldia and a Kochi entry marked X for next-issue removal with road/postal functions only.
- A location-area reference is not a port terminal, berth or gate geocoder.
- The site footer says UN/CEFACT standards are CC BY 4.0, but general terms restrict materials to personal, non-commercial use and disallow redistribution/derivative works unless more specific permission applies. Raw dataset permissions remain ambiguous.
- Result: technically parseable but not selected until exact rights and row-level location semantics are resolved.

**USGS ComCat comparator**
- Two bounded matched-window GETs returned valid HTTP 200 GeoJSON FeatureCollections with zero features.
- The window was 10–24 December 2026 UTC, with 250 km screens around Chennai and Kamarajar.
- 25/25 offline tests passed.
- No incremental local earthquake coverage versus the GDACS sample was found in that short matching window.
- Result: not promoted. An empty fixed-window query does not prove the region has no seismic risk.

**UN Comtrade**
- Probe and nine offline tests were prepared.
- Zero live API requests were made because the reviewed licence requires prior written permission for automated browsing/download/reuse.
- Result: not available for live automated use until permission is obtained. Do not label synthetic India import data as Comtrade.

### 7.3 Summary: what Stage C actually proved

Stage C established bounded technical behaviour and source-specific data quality for a number of real sources and files. It did **not** establish:
- recurring automated permission for all sources;
- full completeness of all historical records;
- production-grade service levels;
- complete local freight coverage;
- airport operations or cargo status;
- India mineral import dependency;
- terminal/gate geometry;
- real event-to-shipment impacts.

The source-by-source record remains in:
- [Stage C progress matrix](../stage-c/stage-c-progress-matrix.md)
- [Stage C workspace and report index](../stage-c/README.md)

---

## 8. Stage D1 — Evidence consolidation

D1 reconciled the Stage C evidence and report status into a working evidence register.

### 8.1 What D1 did

- Consolidated evidence provenance, source semantics, status labels, test outcomes and open questions.
- Resolved stale document states for AviationWeather, USGS and the Stage C Road summary.
- Partly reconciled the Ministry report and test summary.
- Kept the distinction between a live source test and offline tests for its probe/parser.
- Preserved unresolved rights, freshness, geometry and coverage items.
- Kept source approval separate from technical feasibility.

### 8.2 Outstanding items

- **DOC-1:** Ministry alternative-layout diagnostic, including 13 duplicate labels in one layout extraction; effect on the alternate extraction mode remains unresolved.
- **DOC-5:** Stage C has not received a separate formal closure decision.
- Source report synchronization and certain detailed local artifacts remain open.
- Rights/access questions carried into D2/D3 were not closed by D1.

D1 is complete as a working evidence register, but its completion does not imply Stage C closure.

Full report:
- [D1 evidence consolidation](d1-evidence-consolidation.md)

---

## 9. Stage D2 — Individual source evaluations

D2 used four batches only. D2-E was intentionally omitted.

### 9.1 D2-A — Maritime

| Source | D2 outcome | Final interpretation |
|---|---|---|
| Open-Meteo Marine | Conditional candidate | Strongly tested forecast context; free API non-commercial and coastal/model limitations remain |
| IMF PortWatch | Conditional candidate | Strong pilot historical/weekly activity signal; systematic-use permission unresolved |
| IPA | Supporting candidate, conditional reuse | Valuable dated berth/anchorage snapshots; recurring download/retention rights unresolved |
| Ministry of Ports | Supporting candidate, conditional reuse | Useful monthly port-level benchmark; use source-owned accurate tables with attribution and resolve layout/automation diagnostics |
| IMD Marine Products | Conditional, access-blocked | Official product documentation exists; no live payload tested |

### 9.2 D2-B — Road

| Source | D2 outcome | Final interpretation |
|---|---|---|
| OSM / Geofabrik | Core candidate for static road reference | Broad network, high geometry integrity, very sparse HGV restrictions, no real traffic feed |
| Reclaim.city | Supporting contextual candidate | Real bus-speed signal, not truck speed; weak Kamarajar coverage |
| Mappls World Traffic | Deferred | Estimated samples lack stable road segment/time identity and persistence basis |

Additional alternatives:
- TomTom Orbis v2 deselected after 401 responses.
- ArcGIS Traffic Map Service not live-tested due permission gate.
- HERE remained a conditional comparator, not promoted.

### 9.3 D2-C — Air

| Source | D2 outcome | Final interpretation |
|---|---|---|
| OurAirports | Strong static reference candidate | Hash-verified airport/runway datasets and six selected airport matches |
| AviationWeather.gov | Conditional supporting candidate | 12/12 live METAR/TAF requests parsed; weather only; rights/reuse review remains |

### 9.4 D2-D — Cross-mode/supporting

| Source | D2 outcome | Final interpretation |
|---|---|---|
| GDACS | Conditional candidate | Valid bounded sample and API access, but remote from the pilot; alert uncertainty, page cap and no footprint |
| USGS MCS 2026 | Supporting candidate | Hash-verified annual benchmark for the six material groups; not Indian import dependency |
| UN/LOCODE | Conditional supporting reference | Technical archive parsing passed; precision, statuses, coordinates and dataset-specific reuse terms limit its use |

### 9.5 D2 local test evidence

User-provided terminal results recorded in the D2 reports include:
- D2-A offline analyzer/test evidence, with 10 tests passed.
- D2-B road probe and analyzer suites, including 31 passes across an earlier Reclaim/analyst test grouping; Mappls 18/18 and ArcGIS 14/14 offline tests.
- D2-C 36/36 offline tests and the 12/12 live AviationWeather results.
- D2-D 13/13 offline tests; run 20261227T140535Z used zero network requests and zero database connections while reconciling saved GDACS, USGS and UN/LOCODE evidence.

These are user-run results reported to and reviewed by the research process. They are not represented as tests executed by this report-writing step.

Full D2 reports:
- [D2-A Maritime](d2/batch-a-evaluation.md)
- [D2-B Road](d2/batch-b-evaluation.md)
- [D2-C Air](d2/air-individual-source-evaluations.md)
- [D2-D Cross-mode](d2/cross-mode-individual-source-evaluations.md)
- [D2 progress matrix](d2/d2-progress-matrix.md)

---

## 10. Stage D3 — Combination, complementarity and gap analysis

D3 asked what each source adds when another source already exists, and whether the records can be joined without creating unsupported claims.

### 10.1 Main combination findings

**Maritime**
- PortWatch daily estimated activity + IPA dated berth/anchorage counts are distinct and potentially complementary.
- Open-Meteo forecast context can be compared with port activity/occupancy, but correlation is not proof that weather caused a port disruption.
- Ministry monthly throughput gives a slower historical context. Its tonnes cannot be merged directly with vessel counts or PortWatch estimates.
- IMD could add official warning context, but no current live payload was tested.

**Road**
- OSM static road geometry + Reclaim bus movement is a useful map/context pair, but a spatial road join was not fully proven and bus movement is not truck movement.
- Mappls lacks adequate segment/time identity for a persistent traffic feed.
- No tested source supplies freight-truck speeds, travel time, truck-specific incidents, HGV legality or authoritative port-gate connectivity.

**Air**
- OurAirports facility identity + AviationWeather METAR/TAF is the strongest tested reference-to-dynamic weather join.
- The pair provides airport reference and weather only. No flight movement, delay, cancellation, runway closure or air-cargo signal has been tested.

**Cross-mode / minerals**
- GDACS + verified asset geometry could support hazard screening, but the bounded sample had no local event and no validated impact footprint.
- USGS MCS + authorized India trade-dependency data would be conceptually useful, but the latter is not currently available.
- UN/LOCODE may help location normalization but is not terminal/gate geometry and its terms are unresolved.

### 10.2 Key D3 gaps

| ID | Priority | Gap | Current partial evidence | Implication |
|---|---|---|---|---|
| G-01 | Critical | Freight-specific road movement and disruption | OSM roads and MTC bus speeds | No claim of measured truck congestion or freight delay |
| G-02 | Critical | Port gate, terminal, berth and approach-road geometry | Port names/IDs, OSM and area-level location references | No precise gate/terminal route claims |
| G-03 | Critical | India-specific critical-material dependency | USGS annual benchmarks and aggregate cargo context | No actual Indian supplier/import-dependency claim |
| G-04 | Critical | Provider rights for recurring end-to-end use | Several favourable licences; several unresolved permissions | A technically useful source can still be excluded from recurring integration |
| G-05 | High | Airport operations and air-cargo status | Static airport reference and weather | No flight/cargo disruption claims |
| G-06 | High | Hazard impact footprints and local corroboration | GDACS event points and alerts | No impact claim from point proximity alone |
| G-07 | High | Location identity and coordinate quality | OSM/OurAirports and incomplete UN/LOCODE | Need verified asset crosswalks |
| G-08 | High | Freshness and temporal alignment | Source-specific timestamp/cadence evidence | Need signal-specific freshness thresholds |
| G-09 | High | Material-level cargo identity at Indian ports | Broad aggregate cargo and mineral benchmarks | No port-by-target-mineral flow claim |
| G-10 | High | Ground truth and predictive validation | Feasibility/parser tests only | No real predictive-accuracy claim |
| G-11 | Medium | Historical road movement depth | Limited bus typical profile | Limited road trend/seasonality analysis |
| G-12 | Medium | Wider geographic parity | Global references, regional traffic/weather tests | Do not infer broad India/global operational coverage |
| G-13 | Medium | Source-report synchronization | D1 identified open close-out items | Stage C cannot be silently closed |
| G-14 | Medium | Cross-source spatial join validation | Some geometry parsed, but no authoritative gate/impact validation | Preserve uncertainty and manual review |

### 10.3 Synthetic augmentation decision

The user's supervisor approved synthetic sample datasets where live data fields are unavailable. D3 formalized this into the [synthetic-data augmentation plan](../d3/synthetic-data-augmentation-plan.md).

It covers:
- synthetic road freight observations, HGV rules, road incidents and port-access assets;
- synthetic flight operations, airport events and air-cargo handling;
- synthetic India material flows, supplier dependencies and material disruptions;
- synthetic hazard scenarios, asset registers, event-to-asset impact links, location crosswalks and disruption labels.

Synthetic augmentation changes the prototype's ability to demonstrate a workflow. It does **not** erase a real-data gap or establish that a real provider supplies those fields.

The D4 report adds a synthetic maritime operational fixture for port occupancy/queue and hypothetical vessel/port-call scenarios, because recurring real port operational feeds remain permission-gated.

Full D3 documents:
- [D3 report](../d3/d3-combination-analysis.md)
- [D3 combination matrix](../d3/source-combination-matrix.md)
- [D3 gap/dependency register](../d3/gap-and-dependency-register.md)
- [D3 synthetic-data plan](../d3/synthetic-data-augmentation-plan.md)

---

## 11. Stage D4 — Final source portfolio selection

### 11.1 Decision logic

D4 used a gate-based comparison rather than a single numeric score. The relevant factors were mandatory-mode coverage, signal directness, actual endpoint/file evidence, pilot fit, temporal usefulness, complementarity, spatial/time join quality, rights, complexity and whether missing capabilities can be safely demonstrated with synthetic records.

The result is split into:
1. selected source roles for the project;
2. conditional high-value sources, not eligible for recurring use until their gates pass;
3. optional/contextual sources that may be included but must not be overstated;
4. deferred/excluded providers and source families;
5. synthetic datasets to cover missing operational fields.

### 11.2 Selected foundation by mode

**Maritime**
- Open-Meteo Marine: selected real forecast-context layer for the academic non-commercial prototype.
- Ministry monthly cargo: selected periodic benchmark using the validated first-party table path, attribution and source semantics.
- PortWatch: priority conditional for daily estimated port activity.
- IPA: priority conditional for dated berth/anchorage snapshots.
- IMD: future official-warning candidate, blocked until current v1 provider authorization.

**Road**
- OSM/Geofabrik: selected static mapped road network.
- Reclaim.city: optional real MTC bus-speed context with explicit bus label and CC BY 4.0 attribution; not a freight feed.
- Synthetic freight observations, HGV restrictions, incidents and asset connectivity fixtures: mandatory for the prototype freight workflow.

**Air**
- OurAirports: selected airport/runway static reference.
- AviationWeather.gov: conditional weather context, pending data-origin and intended persistent-use review.
- Synthetic flights, delays, cancellations, diversions, airport operational events and cargo-handling datasets: mandatory for the prototype operations workflow.

**Cross-mode / minerals**
- USGS MCS 2026: selected annual benchmark for six material groups.
- GDACS: conditional hazard discovery only, with pagination, attribution and authoritative corroboration.
- Synthetic material import dependency, supplier concentration, hazard footprints, asset impacts and labels: required for the prototype, not real trade/event evidence.

The selected portfolio is not ten independent operational feeds. It is a small set of reference, forecast, aggregate and benchmark layers, conditional additions for higher-value operational signals, and a governed synthetic network/scenario layer.

### 11.3 Deferred/not selected

- TomTom deselected after two 401 responses.
- HERE not tested and retained only as a future comparator.
- Mappls deferred due lack of reliable segment/time identity and persistence basis.
- ArcGIS permission-gated and not live-tested.
- NGA WPI deferred after three access failures; not rejected on data quality.
- UN/LOCODE not included until the raw dataset rights and location precision issues are resolved.
- UN Comtrade not used until prior written permission/clarification is obtained.
- USGS ComCat not promoted after the same-window comparison found no incremental local events.
- UKMTO and NGA MSI remain access-gated.
- FlightAware/Cirium deferred due commercial and entitlement complexity.
- Copernicus Marine remains a comparator only if a named product demonstrably improves a required variable/resolution/observation.
- Rail feeds remain out of current scope.
- Google News RSS/GDELT are not selected for the first pipeline due rights, noise and relevance/deduplication concerns.

### 11.4 D4 source decision report

The source-by-source D4 rationale, terms, evidence, limitations and gate actions are recorded in:
- [Final source portfolio and D4 decision](d4/final-source-portfolio-and-decision.md)
- [D4 workspace](d4/README.md)

---

## 12. Synthetic data plan for the actual project

### 12.1 Synthetic data is a designed data contract, not filler

The fictional company dataset must be internally coherent. It should contain:
- suppliers and their locations;
- raw materials and product/material definitions;
- factories and warehouses;
- ports, airports and road locations;
- routes and feasible transport modes;
- shipments with quantity, unit, schedule, expected transit time and cost;
- inventory balances and consumption rates;
- capacity constraints;
- alternative suppliers and routes.

A shipment must reference real entities within the synthetic company network. Inventory calculations must reconcile to material consumption and expected replenishment. Alternative suppliers and routes must exist and have plausible constraints.

### 12.2 Required provenance labels

The MASTER brief's proposed labels should be used, with semantic additions:

| Label | Meaning |
|---|---|
| REAL_OBSERVED | Actual observation from a named real provider |
| REAL_FORECAST | Forecast from a named provider, not an observed condition |
| REAL_ALERT | A named source alert/warning; not necessarily a confirmed operational impact |
| STATIC_REFERENCE | Airport/road/asset identifiers and reference geometry |
| HISTORICAL_BENCHMARK | Monthly/annual or otherwise delayed benchmark |
| SYNTHETIC_ENTITY | Fictional company, supplier, factory, warehouse or asset |
| SYNTHETIC_SHIPMENT | Fictional shipment/order/movement |
| SYNTHETIC_SCENARIO | Hypothetical event, restriction or operational condition |
| USER_ASSUMPTION | Explicit value/assumption supplied for a scenario |
| SIMULATED_OUTPUT | Result calculated by the simulation engine |
| MODEL_ESTIMATE | Model output that is not an observation or simulation ground truth |

Each record should include a dataset/source ID, scenario ID where relevant, record/source identifier, retrieval or generation timestamp, source/valid time if relevant, version/hash, parser/generator version and assumptions. A combined result must preserve both input lineages and show whether it is real, synthetic or mixed.

### 12.3 Do not use synthetic data to make these claims

- Actual truck speeds or HGV permissions.
- Actual flight delays or cancellations.
- Actual Indian mineral import/supplier shares.
- Actual port vessel occupancy or real vessel calls.
- Actual local disaster impacts.
- Real-world predictive accuracy or calibrated risk probability.

Synthetic records may be used for ingestion, schema validation, event-to-asset joins, exposure classification, scenario simulation, UI demonstrations and controlled functional testing. They must be excluded from real-source coverage metrics and real outcome evaluation.

---

## 13. Implementation handoff: what to build after this report

This report is the research handoff, not the implementation. The actual coding phase should begin with repository inspection and a single coherent end-to-end path.

### 13.1 Recommended order

1. Inspect the actual GitHub repository branches, current code, dependencies, migrations, APIs, frontend, tests and CI. Preserve old code until salvage value is known.
2. Define source/provenance and common event contracts.
3. Create the coherent synthetic EV company network and validate referential/business constraints.
4. Import selected reference/benchmark data: OurAirports, USGS MCS, OSM/Geofabrik and validated Ministry tables.
5. Add Open-Meteo Marine within non-commercial terms and with attribution.
6. Add Reclaim.city only if its bus-speed context is useful to the first demonstration.
7. Resolve rights before recurring use of PortWatch, IPA, AviationWeather and IMD.
8. Build and test Agent 1 deterministic connectors/ingestion.
9. Build Agent 2 structured Gemini event extraction with original-source evidence.
10. Build Agent 3 deterministic verification and company exposure matching.
11. Build Agent 4 SimPy/NetworkX simulation with testable assumptions.
12. Orchestrate using LangGraph once each agent has a stable tested contract.
13. Build only the smallest UI flow needed to show event evidence, verification, affected network and calculated scenario comparisons.
14. Add research evaluation: event extraction, verification, exposure matching, simulation invariants, ablations and error analysis.

### 13.2 Evaluation that can be conducted honestly

- Event extraction: type/location/date/mode precision, recall, F1 and unsupported-field rate.
- Verification: evidence sufficiency, duplicate/update detection, stale-event detection and unsupported event acceptance.
- Exposure: precision/recall/F1 on labelled known-positive and known-negative synthetic network cases.
- Simulation: baseline/disruption/alternative route/alternative supplier, inventory depletion, stockout, production impact and cost calculations checked against deterministic expected results.
- Ablation: compare keyword-only, LLM-only extraction and evidence-validated pipeline, and remove specific verification/spatial checks one at a time where meaningful.
- Source quality: retrieval success, freshness, completeness, geographic coverage, missingness and rights state per provider.

Synthetic metrics are software-functional test metrics. They do not demonstrate real-world accuracy. Real-world validation needs independent event/impact labels and a held-out real evaluation dataset.

### 13.3 Research contribution caution

Do not claim to be the first system to combine AI event detection with simulation. The MASTER instructions already identify related LARD-SC work, multi-agent supply-chain disruption research, multimodal synthetic supply-chain simulation and a 2026 ECMS paper connecting AI disruption detection with SimPy/Monte Carlo simulation.

A later literature review must determine what the implemented system contributes beyond existing work. A plausible evaluation focus is evidence-grounded verification plus company-specific multimodal exposure matching and transparent simulation with explicit real/synthetic provenance. Novelty remains to be demonstrated, not asserted here.

### 13.4 Developer environment and technology choices

The controlling preferred stack is:
- React + TypeScript + Vite, Tailwind, React Leaflet and Recharts;
- Python 3.12 + FastAPI + Pydantic;
- PostgreSQL + PostGIS + SQLAlchemy + Alembic;
- LangGraph;
- Gemini API;
- SimPy, NetworkX, NumPy, Pandas;
- Shapely, GeoPandas and PyProj as required;
- Pytest and Docker Compose.

This is a preference, not an instruction to install every library immediately. Inspect the existing repository and use the least complicated stack that satisfies the design. Avoid Kafka, Kubernetes, Neo4j at the beginning, multiple local LLMs, reinforcement learning, expensive paid APIs and unnecessary cloud infrastructure.

The user's previous environment notes indicate Windows 11, VS Code, Python 3.12, Node/npm, Git for Windows, Docker Desktop, WSL and PostgreSQL experience. Those are historical notes; verify the current machine and repo before relying on exact versions or services.

See:
- [Implementation handoff checklist](d4/implementation-handoff-checklist.md)

---

## 14. Open issues that carry forward

| ID | Item | Status | Action |
|---|---|---|---|
| O-01 | Stage C formal close-out | OPEN | Complete and commit a separate closure decision; do not silently infer closure from D2/D3/D4 |
| O-02 | Ministry alternate-layout 13-label diagnostic | OPEN | Inspect the duplicate-label extraction path and reconcile the effect before using that path |
| O-03 | PortWatch systematic-use permission | OPEN | Written clarification for exact PortWatch dataset, recurring extraction, storage, derivatives and display |
| O-04 | IPA recurring retrieval/use permission | OPEN | Clarify automation, retention, derived summaries, display and third-party material |
| O-05 | IMD API authorization | BLOCKED | Provider confirmation before any live request |
| O-06 | AviationWeather data-origin/use rights | OPEN | Document use for worldwide records and intended persistence/derivative/display |
| O-07 | OSM ODbL treatment | REVIEW REQUIRED | Decide attribution and potential share-alike treatment of adapted/distributed database |
| O-08 | Open-Meteo commercial use | CONDITIONAL | Free API only for non-commercial use; obtain commercial licence/plan for commercial deployment |
| O-09 | Port terminal/gate/approach geometry | OPEN | Obtain authority reference or keep demonstration geometry synthetic |
| O-10 | Freight-truck traffic/HGV restrictions | OPEN | Use synthetic data now; a real provider remains future work |
| O-11 | Flight/cargo operations | OPEN | Use synthetic data now; a real feed remains future work |
| O-12 | India-specific mineral trade dependency | OPEN | Use synthetic dependency for prototype; authorized trade statistics required for real claims |
| O-13 | Hazard impact footprint / authority confirmation | OPEN | GDACS is discovery only; use authoritative local products/geometry |
| O-14 | Ground truth for real predictive evaluation | OPEN | Design independent real-outcome dataset before accuracy claims |
| O-15 | Wider geographic parity | OPEN | Pilot evidence does not establish India/global uniform coverage |

---

## 15. Official source and terms references checked for D4

The following official pages were rechecked on or immediately before 27 December 2026. Use the current provider terms again at implementation time because they can change.

### Maritime and marine weather
- [Open-Meteo Marine API documentation](https://open-meteo.com/en/docs/marine-weather-api)
- [Open-Meteo terms](https://open-meteo.com/en/terms): free API limited to non-commercial use; current limits include 10,000 requests/day, 5,000/hour and 600/minute.
- [Open-Meteo data licence](https://open-meteo.com/en/license): API data under CC BY 4.0; attribution, licence link and change indication are required.
- [Open-Meteo pricing](https://open-meteo.com/en/pricing): commercial licence and dedicated customer endpoint are provided through paid plans.
- [IMF PortWatch methodology](https://portwatch-imf-dataviz.hub.arcgis.com/pages/data-and-methodology): daily port activity/trade estimates for 2,071 ports, updated weekly Tuesday 9 AM ET.
- [IMF copyright and usage](https://www.imf.org/en/About/copyright-and-terms): systematic downloading/copying and substantial reuse generally require written permission unless a more specific permitted term applies.
- [IMD API Reference](https://api.imd.gov.in/public/api_reference.html): named marine API products and sample field definitions.
- [Ministry of Ports copyright policy](https://shipmin.gov.in/en/footer/copyrightpolicy): accurate reproduction with prominent acknowledgement permitted; third-party copyright material excluded.
- [Indian Ports Association](https://ipa.org.in/): official report index and vessel-position report source family.

### Road and geospatial
- [OpenStreetMap copyright/licence](https://www.openstreetmap.org/copyright): ODbL, attribution and share-alike obligations.
- [Geofabrik downloads](https://download.geofabrik.de/): regional OSM extract distribution.
- [Reclaim.city Traffic API documentation and terms](https://api.reclaim.city/docs/): own bus-speed measurements are CC BY 4.0 with attribution; raw positions and police alerts retain separate upstream rights.

### Air
- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/): worldwide METAR/TAF, previous 30 days, 100 requests/minute, most endpoint result maximum 400, and 204 for valid no-data responses.
- [OurAirports data](https://ourairports.com/data/): public-domain CSV datasets updated nightly, with no accuracy/fitness guarantee.
- [OurAirports data dictionary](https://ourairports.com/help/data-dictionary.html)

### Cross-mode and minerals
- [GDACS API quick-start](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf): free APIs, pagination and requested attribution.
- [GDACS terms/disclaimer](https://www.gdacs.org/Documents/2025/GDACS_Terms_of_use_Mar_25.pdf): model-generated uncertainty, validation requirement, local authority primacy and no completeness/timeliness guarantee.
- [USGS MCS 2026 Data Release](https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release): CSV database, over 90 nonfuel commodities, CC0 1.0, DOI 10.5066/P1WKQ63T.
- [USGS MCS 2026 report](https://pubs.usgs.gov/publication/mcs2026): separate report publication, DOI 10.3133/mcs2026.
- [UN/LOCODE terms](https://unlocode.unece.org/terms/): general non-commercial download restriction and separate CC BY 4.0 statement for UN/CEFACT standards; dataset-specific scope must be clarified.
- [UN/LOCODE Recommendation 16](https://unlocode.unece.org/recommendation16/): code/status/function semantics and child codes.

---

## 16. Final conclusion

The research phase has achieved its decision purpose: the team has a traceable source universe, screened shortlist, documentation investigation, bounded technical evidence, individual source evaluations, combination analysis, explicit gaps and a final source portfolio decision.

The most important strategic conclusion is not that every mode now has a complete real-time provider. It does not. The conclusion is that the project can proceed without pretending that those missing feeds exist:

- use real data where the tested evidence and permission conditions support it;
- use static references and historical benchmarks for the roles they actually serve;
- retain high-value providers as conditional where a specific gate remains;
- use synthetic datasets for missing freight, flight, cargo, material-dependency and impact fields;
- calculate scenario outcomes in a deterministic simulation engine;
- preserve provenance so a reviewer can tell observed evidence from forecast, estimate, synthetic assumption and simulation output.

**D4 is complete as a research decision. Stage C remains formally open and no source is approved for production integration by this report.** The project can begin the actual implementation with the coherent company data model, provenance design, selected reference layers and synthetic scenario fixtures while the remaining provider permissions and Stage C close-out work are handled explicitly. D5 remains deferred.

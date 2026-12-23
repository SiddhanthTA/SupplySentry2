# Dataset Catalog — Evaluation and Benchmarking

**Research date:** 2026-12-23  
**Phase:** research design only. No evaluation dataset has been assembled yet.

## 1. Two distinct dataset purposes

SupplySentry2 needs both:
1. **Application inputs:** current warnings, weather forecasts, port activity, road incidents and aviation weather.
2. **Research evaluation:** labelled examples for testing event understanding, verification, exposure matching and simulation.

A source suitable for live monitoring is not automatically ground truth. Historical data must never be presented as live information.

## 2. Dataset A — Event understanding and classification

| Source | Information | Native format | Evaluation role | Main caveat |
|---|---|---|---|---|
| GDACS | Cyclones, floods, earthquakes, alert levels, dates and locations | JSON/GeoJSON | Global disaster event classification | Provider alert level is not transport impact |
| USGS | Earthquake magnitude, place, event/update time, status and point geometry | GeoJSON | Hazard category, time and coordinate extraction | Does not establish asset damage or closure |
| NOAA HURDAT2 | Historical cyclone track points, wind and pressure | Text best-track archive | Cyclone event and track extraction | Atlantic/Pacific basin coverage only |
| NOAA Storm Events | US severe-weather reports, event type, narrative, location and impacts | Annual CSV | Classification and location extraction | US-only, delayed, variable record detail |
| Copernicus EMS Mapping | Event activations and satellite-derived flood/fire/damage mapping products | JSON API, GeoJSON, shapefile, geodatabase, raster | Geospatial event extent and post-event evidence | Mapping products may be produced after the event |
| Copernicus GloFAS | Forecast river discharge/flood probability and seasonal outlook | Forecast datasets via Copernicus Early Warning Data Store and WMS-T | Forward-looking river flood scenario input; preserve forecast run and valid times | River-focused; not flash/coastal flood, not an inundation map or closure notice |
| Copernicus Global Flood Monitoring (GFM) | Sentinel-1 satellite-derived flood/water extent with quality information | Product-specific REST API, temporal WMS, notifications and geospatial products | Historical observed flood extent for retrospective exposure tests | Product acquisition/processing lag, classification uncertainty, satellite coverage gaps; not closure evidence |
| EM-DAT | Global disaster type, dates, country and impact statistics | Excel portal download | Historical event/impact reference | Registration and non-commercial/redistribution restrictions; often coarse geography |
| Google News RSS / GDELT | Publisher reports, titles, dates and links | RSS XML / JSON | Secondary narrative classification and noisy-report tests | Not ground truth; duplicates, weak geolocation and paywalls |

### Proposed labelled sample

Start with a modest, manually reviewed corpus rather than thousands of unlabelled headlines.

Preserve for each example:
- Local example ID and provider record ID.
- Provider, source URL and retrieval time.
- Original title and only the source text excerpt allowed by its licence.
- Publication/issue time, event time and validity time as separate fields.
- Provider's original event label and severity value.
- Human-assigned category and written rationale.
- Original location text and geometry.
- Location precision: exact point, facility, district/region, country, unknown.
- Transport relevance: maritime, road, air, cross-modal, none/unclear.
- Evidence type: official warning, authority update, satellite product, reputable report, secondary report, unverified claim.
- Reviewer confidence, conflicts and unresolved questions.

Use multi-label annotation when needed. Allow unknown and insufficient-evidence labels rather than forcing a classification.

Suggested project-specific labels:
- Event category: cyclone, flood, earthquake, wildfire, fire, storm, landslide, industrial accident, conflict/security, transport incident, infrastructure failure, other, unknown.
- Transport relevance: maritime, road, air, multi-modal, not established.
- Operational status: no confirmed restriction, warning only, restriction reported, restriction confirmed by authority, service disruption reported, unknown.
- Evidence sufficiency: sufficient, partial, conflicting, stale, insufficient.

These are proposed annotation labels, not claims about provider vocabularies.

## 3. Dataset B — Event verification and conflicting evidence

Construct cases from several records about the same incident.

| Case type | Construction | Expected judgement |
|---|---|---|
| Corroborated | Official alert plus independent report with compatible place/time | Event supported; state only what impact is established |
| Conflicting | Reports disagree on location, severity or closure | Preserve conflict; do not silently choose |
| Duplicate/syndicated | Same wire story copied across publishers or repeated provider ID | Cluster candidate; retain each source |
| Stale/superseded | Warning followed by cancellation, expiry or correction | Respect validity and latest authoritative update |
| Incomplete | Missing location, event time or attribution | Preserve unknowns; may be insufficient |
| Nearby but unrelated | Hazard near route but no evidence of route/asset impact | Do not claim confirmed exposure |
| Weather-only | Severe forecast but no operational restriction | Environmental risk, not confirmed closure |
| False positive | Keyword match unrelated to transport disruption | Reject relevance |
| Unverified | Single uncorroborated claim | Keep unverified, not confirmed |

### Ground-truth procedure

1. Select incidents with traceable records and stable source references.
2. Freeze an evidence bundle as of a stated cutoff time.
3. Have two reviewers independently label category, mode, location precision, status and evidence sufficiency.
4. Record disagreements and written resolutions.
5. Keep provider labels separate from human labels.
6. Split by event cluster and preferably by time, not randomly by article, to reduce leakage from repeated coverage of one incident.
7. Do not use later outcomes as information available at an earlier decision cutoff.

For an academic paper, report the annotation guide, reviewer count, agreement method, disagreement resolution, sample selection and licence.

## 4. Air operational-status evaluation examples

Flight-status providers can add a separate evaluation track for scheduled commercial flight operations:

| Candidate | Potential labels/fields | Access condition | Limitation |
|---|---|---|---|
| FlightAware AeroAPI | Scheduled, estimated and actual times; status; delay; cancellation/diversion; flight track and position | Personal/academic tier requires API key and is limited to academic/personal derivative use; limited monthly free query credit | Does not reveal cargo manifest or which fictional shipment was loaded |
| Cirium Sky Flight Status | Status, scheduled/estimated/actual times, delay/cancellation/diversion and update-feed records | Authenticated account; current evaluation quota and plan entitlements need confirmation | Current Sky trial terms are not the same as legacy FlightStats trial terms; no cargo manifest |

If access and terms allow, create labelled flight-status examples from a carefully bounded set of airports/routes. Record the flight identifier, provider, query timestamp, scheduled and actual timestamps, provider status code and later updates. Split examples by flight, not by repeated status update, to avoid leakage.

A flight being delayed or cancelled is useful operational evidence, but it does not identify a shipment. For the fictional company, a shipment-to-flight relationship must be an explicit synthetic scenario link. Never imply that a public flight-status record exposes cargo contents.

## 4. Dataset C — Fictional company exposure network

No public dataset identified so far provides a complete connected set of supplier identities, shipment manifests, inventory, factories, transport legs, alternative capacity and contractual costs. Public trade and AIS statistics do not provide those records.

### Recommendation: a reproducible synthetic network

Every generated row must be explicitly marked synthetic.

| Entity | Suggested fields | Purpose |
|---|---|---|
| Company | company ID, fictional name, scenario version | Parent network |
| Supplier | supplier ID, country, region, supplied materials, synthetic reliability profile | Material source |
| Material | material ID, category, unit, storage constraints | Production input |
| Facility | facility ID, type, country, location, geometry | Supplier site, factory, warehouse, port, airport |
| Shipment | shipment ID, status, planned departure/arrival, mode, origin/destination | Shipment lifecycle |
| Shipment line | shipment ID, material ID, quantity | Contents of fictional shipment |
| Route leg | ordered leg ID, mode, start/end facilities, geometry, planned times | Multi-leg route |
| Inventory | facility ID, material ID, on-hand quantity, safety stock, unit | Days-of-cover calculation |
| Bill of materials | product ID, material ID, quantity per unit | Material consumption |
| Alternative option | alternative supplier/route, capacity, lead time and cost assumptions | Mitigation choices |
| Production plan | facility, product, planned output by period | Consumption forecast |
| Disruption scenario | event reference, assumed duration/severity, scenario version | Retrospective simulation |

### Synthetic data safeguards

- Use fictional company, supplier and shipment names.
- Fix and record random seed and generator version.
- Set provenance to synthetic assumption, never external source.
- Keep generated quantities separate from publicly sourced event measurements.
- Use explicit units and currencies.
- Maintain referential integrity between suppliers, materials, plants, inventory, shipments and route legs.
- Include normal operations, supplier failure, port disruption, road restriction, airport/airspace restriction, severe weather and multi-event scenarios.
- Use uncertainty ranges instead of fake precision.

## 5. Public datasets for context, not shipment manifests

| Dataset | Measures | Appropriate use | Cannot support |
|---|---|---|---|
| IMF PortWatch | AIS-derived daily port activity and vessel-call/trade-flow indicators | Relative port activity and historical anomaly context | Named container, cargo contents, supplier or confirmed shipment delay |
| World Bank CPPI | Container port performance based on vessel time in port | Historical port comparison | Live congestion or shipment delay |
| Eurostat maritime transport | European port cargo weight, vessel counts/tonnage, TEU and passengers | Historical port throughput context | Live global activity or named shipment |
| UN Comtrade | Bilateral country trade by commodity code and period | Country/commodity dependency context | Named firm, shipment, route or delivery date |
| World Bank LPI | National logistics-performance dimensions | Country-level scenario context | Live network condition or route-specific delay |
| NOAA Marine Cadastre AIS | Historical vessel positions and attributes from U.S. Coast Guard AIS receivers | U.S. vessel movement and route-density benchmark, including vessel categories and position history | Global live coverage, cargo manifest or proof of shipment contents |
| Global Fishing Watch | Apparent fishing activity, vessel identity and encounters | Fishing vessel research / ocean activity context | Representative commercial freight fleet or general cargo-vessel tracking |
| OpenSky Network | Aircraft state-vector activity | Aircraft movement research | Cargo manifest, cargo status or delay cause |
| OpenStreetMap | Road network features | Road geometry and network attributes | Live traffic or closure |

Do not use national trade totals to invent shipment cargo or actual transit times.

## 6. Dataset D — Simulation inputs

Each parameter must be marked as a measured observation, provider estimate, benchmark, synthetic assumption or scenario override.

| Parameter | Potential source | Treatment |
|---|---|---|
| Port activity | IMF PortWatch, Eurostat, CPPI | Aggregate baseline, not per-shipment fact |
| Country trade dependency | UN Comtrade | Country/commodity context only |
| Road distance/geometry | OSM plus OSRM or GraphHopper | Route-engine estimate, not measured delivery |
| Road travel time | Routing estimate or licensed traffic service | Store profile, traffic state and retrieval time |
| Aviation weather | AviationWeather.gov | Weather context, not cargo flight cancellation evidence |
| Marine conditions | Open-Meteo Marine, IMD marine bulletins in India | Forecast/analysis, not proof of navigability or closure |
| Inventory/consumption | Synthetic company model | Explicit values, units and assumptions |
| Supplier replacement capacity | Synthetic company model | Assumption unless backed by actual capacity data |
| Alternative route cost | Transparent synthetic cost model | Not an observed market quote |
| Disruption duration | Official validity/start/end if explicit; otherwise scenario input | Never fabricate a source-provided duration |

Suggested parameter fields: parameter name, value, unit, low/high range, parameter type, source reference, rationale, region, mode, effective period, version and creation time.

Do not quote one global average transit time or rerouting cost without a defensible mode- and route-specific dataset.

## 7. Dataset E — Reproducible historical scenarios

Potential scenario families:
1. Cyclone: select a traceable NOAA HURDAT2 or GDACS event and reconstruct its track over time.
2. Earthquake: select a USGS event; the feed establishes earthquake properties, not asset damage.
3. Flood: select a GDACS event or Copernicus EMS mapped flood extent where a released product exists.
4. Port activity: identify a PortWatch daily anomaly and compare with official reports; do not label it a closure without operational evidence.
5. Airspace/airport: use a dated NOTAM or airport authority notice after access and terms are verified.
6. Road closure: use an official dated road-authority record with validity and geometry if provided.

### Historical replay protocol

For each case:
- Record selected event, source IDs and selection reason.
- Keep event time, publication time, warning time, retrieval time and later update time distinct.
- Freeze evidence available by a stated decision cutoff.
- Version the fictional company network and all synthetic assumptions.
- Run the same exposure method across cases.
- Label results as retrospective simulation.
- Do not claim prediction or real shipment impact.
- Publish event selection and assumptions for reproducibility.

## 8. Initial priorities

1. Build a small classification set from GDACS, USGS, NOAA and selected official notices.
2. Create verification cases covering duplicates, stale/conflicting/incomplete reports and weather-only warnings.
3. Generate a small fictional network spanning maritime, road and air.
4. Select two or three historical scenarios only after endpoint access and evidence are confirmed.
5. Use aggregate trade/port datasets as context, never as shipment ground truth.

No evaluation dataset has yet been assembled or labelled. This is a design and source inventory only.

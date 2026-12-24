# Research Update — 2026-12-24

**Project:** SupplySentry2  
**Working branch:** `phase-2/source-feasibility`  
**Base branch:** `main`  
**Research date:** 2026-12-24 (UTC timestamps are recorded where an endpoint supplies them)  
**Status:** research addendum; no source is approved for integration by this note.

## 1. Why this update exists

The Phase 2 branch already contains an initial source catalogue, feasibility matrix, endpoint report, data-quality framework, dataset catalogue, normalisation proposal, licensing review, integration recommendations and a 14-request read-only PowerShell probe.

This update adds a dated evidence pass and records several distinctions that matter before selecting Phase 3 sources. It does not replace the earlier documents. In particular, the existing PowerShell probes remain the required way to test source access from the developer's Windows environment.

## 2. Repository and Phase 1 status

- The public repository is `SiddhanthTA/SupplySentry2`; the default branch is `main`.
- The branch `phase-2/source-feasibility` already exists and is ahead of, not behind, `main`. The tree comparison reports the Phase 2 documentation and probe files as additions; no existing Phase 1 file appears in the comparison's changed-file list. The 2026-12-24 research updates were committed to this branch; `main` was not modified.
- The inspected `main` README and Compose file describe React/Vite, FastAPI, PostgreSQL/PostGIS, SQLAlchemy, Alembic and the local services at ports 5173, 8000 and 5433.
- GitHub Actions run [51324149362](https://github.com/SiddhanthTA/SupplySentry2/actions/runs/51324149362) completed successfully for the inspected `main` commit `03b8ff50b94e3acca0397ce38b60d16d70a41d07`. The checked workflow runs backend Ruff, backend pytest and the frontend production build. This is not evidence that the local Docker stack or PostGIS connection is healthy, and it is not a CI result for later Phase 2 branch commits.
- Local backend/database health, tests, lint and frontend build are still to be confirmed on the developer's machine.

Repository comparison and individual file inspection are not a complete recursive audit of every repository path.

## 3. Endpoint evidence obtained in the hosted research environment

### 3.1 USGS past-day earthquake GeoJSON

**Endpoint:** [USGS all earthquakes, past day](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson)

A response was retrieved and parsed on 2026-12-24 through the hosted research retrieval path. The feed's own metadata reported:

- `status`: `200`
- `count`: `241`
- `generated`: `2026-12-24T03:36:18Z`
- Root type: GeoJSON `FeatureCollection`
- Feature geometry: `Point`, with coordinates ordered as longitude, latitude, depth in kilometres.

The inspected feature properties included a feature ID and fields such as `mag`, `place`, `time`, `updated`, `url`, and optional `alert`, `status` and `tsunami` values. Optional fields may be absent or null. Do not fill them artificially.

**What this establishes:** the hosted retrieval path obtained a real, parseable response with useful event identifiers, timestamps, point geometry and magnitude/location properties.

**What it does not establish:** this does not prove that any road, port, airport, supplier site or shipment was affected. It does not complete duplicate, completeness, positional-accuracy or licensing checks. The PowerShell probe is still required to confirm access from Windows. The USGS summary-feed documentation describes the past-hour/day/7-day/30-day GeoJSON products and their refresh behaviour: [USGS GeoJSON feeds](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php).

**Readiness:** `ENDPOINT_TESTED` and `RESPONSE_PARSED` via hosted retrieval only; local retest and full `DATA_QUALITY_CHECKED` remain pending.

### 3.2 IMF PortWatch ArcGIS service metadata

**Service:** [IMF PortWatch Daily Ports Data FeatureServer](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0?f=pjson)

The hosted environment could retrieve the layer metadata. It identifies layer 0 as an ArcGIS **Table**, not a spatial feature layer, and exposes fields for dates, port identifiers/names/country codes and port-call/activity measures.

**Important consequence:** do not expect this daily table itself to supply a port point or route geometry. A separately sourced port reference such as the NGA World Port Index may be needed, after checking that the identifiers can be matched safely.

The actual row query in the existing PowerShell script has not yet been executed by the user. Therefore, record-level freshness, field nulls, latest available date, pagination and ID joinability are still pending. PortWatch activity indicators must not be described as a named vessel's cargo manifest, a company's shipment record, or proof of a port closure. See the [IMF PortWatch platform](https://portwatch.imf.org/) and its [AIS-based methodology paper](https://www.imf.org/en/Publications/WP/Issues/2024/03/15/PortWatch-Using-AIS-Data-to-Monitor-Maritime-Trade-Activity-545925).

### 3.3 Other source endpoints

Direct retrieval of several candidate data endpoints was not possible from the hosted research environment. This is a limitation of that environment and is **not** evidence that the provider is offline or that the API returns an error. These include the live GDACS search, Open-Meteo Marine data, PortWatch record query, AviationWeather METAR, Copernicus activation data and the legacy UKMTO endpoint. Use the local PowerShell probe results to decide whether each endpoint is reachable from the developer's network.

## 4. Documentation findings that affect source selection

### 4.1 GDACS — cross-modal disaster discovery

The official [GDACS API Swagger documentation](https://www.gdacs.org/gdacsapi/swagger/index.html) and [API quick-start guide](https://www.gdacs.org/Documents/GDACS_API_quickstart_guide.pdf) describe disaster event search for hazards such as earthquakes, tropical cyclones and floods, including GeoJSON-style event information and date/alert filters. The quick-start material describes pagination (up to 100 records per response) and asks users to acknowledge GDACS as the source.

**Use:** primary evidence of a GDACS disaster alert, with event date and location where supplied.  
**Do not infer:** a port closure, road closure, runway closure or shipment delay solely from a nearby disaster alert.  
**Next test:** one small recent-event search; check geometry type, event/update times, IDs, pagination and attribution.

### 4.2 Open-Meteo Marine — environmental forecasts and reanalysis

The [Marine API documentation](https://open-meteo.com/en/docs/marine-weather-api) describes marine forecast variables and model-based forecast grids. Forecast resolution and horizon are model-dependent; a requested latitude/longitude should not be mistaken for a point sensor measurement at that exact location. Historical reanalysis is a different product from live observations.

The [terms](https://open-meteo.com/en/terms) state free API use is intended for non-commercial purposes and publish request thresholds; the underlying data are provided under CC BY 4.0 with attribution. The [pricing page](https://open-meteo.com/en/pricing) describes paid options for commercial usage.

**Use:** forecast or reanalysis context for wave and swell conditions along a route or near an asset.  
**Do not infer:** a confirmed port closure or real-time observed sea state from a forecast/reanalysis value.  
**Next test:** inspect returned model/grid coordinates, timestamps, units, nulls and forecast run; keep forecast and reanalysis records separately labelled.

### 4.3 India Meteorological Department — marine and highway weather information

The official [IMD API reference](https://api.imd.gov.in/public/api_reference.html) lists marine endpoints including Port Warning, Sea Area Bulletin and Coastal Bulletin. Its documented coastal bulletin includes a Port Signal field. The catalogue also lists NHAI highway nowcast and five-day highway warning products.

**Use:** India-specific official meteorological warnings and bulletins, especially where the issuing office, observed/issue time and validity window are supplied.  
**Do not infer:** that a weather bulletin is an official road or port closure order. A port-signal field must be interpreted using its documented values and issuing authority. The exact NHAI endpoint/schema and current API authentication requirements remain unresolved.  
**Next test:** the three public marine endpoint paths already included in the PowerShell probe; record whether the response is JSON, an authentication error, or another result. Do not share tokens.

### 4.4 Road network: OpenStreetMap

[OpenStreetMap](https://www.openstreetmap.org/) is useful for road geometry, road classes, access attributes and network connectivity. It is not a live-traffic or general road-closure feed. The public Overpass services are shared query infrastructure, not a guaranteed production API. For repeated or larger extracts, prefer regional downloads or a self-managed service after checking the data snapshot and update plan.

OSM data are under the [Open Database License (ODbL)](https://www.openstreetmap.org/copyright), with attribution and possible share-alike obligations for derived databases. The [OSMF API usage policy](https://operations.osmfoundation.org/policies/api/) distinguishes map-data licensing from the operational policies of public services.

**Use:** the static/semi-current road-network layer for matching fictional facilities and calculating candidate routes.  
**Do not infer:** current traffic flow, a road closure or an incident from an OSM road line alone.

### 4.5 Road traffic: TomTom Orbis v2 compared with HERE

TomTom's current [Orbis Maps v2 Traffic API documentation](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/introduction) describes traffic incident and flow services, requires an account/API key, and has a freemium plan. Its [market coverage page](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/market-coverage) lists India for both Traffic Incidents and Traffic Flow. Its [pricing page](https://docs.tomtom.com/pricing) separates monthly allowances by API product.

**Quota warning:** the currently documented Orbis traffic products list 2,500 monthly requests for Traffic Incidents API Details and 200,000 monthly requests for Traffic Flow & Incidents vector tiles (with a separate raster-tile allowance). A 20,000 monthly Traffic Flow Segment Data allowance appears under a separate TomTom Maps product listing. Do not apply that 20,000 figure to Orbis v2 unless the exact product and entitlement are confirmed in the developer account. Quotas and pricing can change.

HERE's [Traffic API v7 incident endpoint](https://docs.here.com/traffic-api/reference/traffic-api-v7-getincidents) requires a spatial filter and supports incident/flow products. Its [coverage table](https://docs.here.com/traffic-api/docs/coverage) lists India Central, North and South coverage for incidents and flow.

**Provisional decision:** test TomTom Orbis v2 first because the current documentation gives a clearer freemium allowance and India coverage. Keep HERE as the comparison/fallback. Do not create an account, use a key or start paid usage without the user's approval. Neither provider's coverage table guarantees equal density on every road.

Traffic incidents can indicate reported road conditions, but a provider incident category is not necessarily a legal closure order. Inspect incident type, criticality, validity, geometry and update fields before using it as evidence.

### 4.6 Air weather: AviationWeather.gov

The [AviationWeather API documentation](https://aviationweather.gov/data/api/) describes global METAR, TAF and SIGMET products, with formats varying by endpoint. It describes up to 30 days of query history, a 100-request-per-minute limit and a maximum of 400 records for most endpoints. Current product/cache refresh and individual observation issue times are not the same thing.

**Use:** aviation weather conditions, warnings and forecast context near airports or flight paths.  
**Do not infer:** that a cargo flight was delayed, cancelled, diverted or carrying a specific shipment. Use a flight-status or official operational source for those claims.

### 4.7 Air historical benchmark: US BTS on-time performance

The US Bureau of Transportation Statistics [Airline On-Time Performance data](https://transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D&gnoyr_VQ=FGJ) provide historical US domestic flight performance records, including scheduled and actual departure/arrival, cancellations, diversions and delay-related fields. The dataset is suitable for a bounded historical evaluation of flight-status classification and delay features, subject to checking the exact monthly release and schema.

**Limits:** US domestic coverage, monthly publication lag, and no cargo manifest or shipment-to-flight relationship. Do not present it as a live global flight feed.

Eurostat also publishes monthly air transport statistics, including freight/mail and flight indicators, but release lags make them a benchmark/context dataset rather than a live operations source: [Eurostat air transport](https://ec.europa.eu/eurostat/web/transport/information-data/air-transport).

### 4.8 Disaster mapping and flood information: Copernicus

The [Copernicus Emergency Management Service (CEMS) Rapid Mapping](https://mapping.emergency.copernicus.eu/) exposes activation information and may publish mapped products such as affected-area geometries. It can support retrospective event-footprint checks, but mapping is not necessarily immediate and product availability varies by activation.

Keep these products separate:
- **GloFAS:** river-flood forecasts and hydrological outlooks.
- **Global Flood Monitoring (GFM):** satellite-derived flood/water extent observations/products.
- **CEMS Rapid Mapping:** event-specific mapping products/activation information.

A forecast, a satellite-observed water extent and a mapped damage product have different time semantics and uncertainty. None alone proves an operational transport closure.

### 4.9 Historical port benchmark: World Bank CPPI

The [World Bank Container Port Performance Index 2025](https://www.worldbank.org/en/topic/transport/publication/cppi) provides port-level performance benchmarking, including time-in-port measures and downloadable material. It is useful for historical comparison and scenario calibration, not live congestion monitoring or shipment-level performance. Check the exact dataset edition, methodology and terms before including it in an experimental dataset.

### 4.10 Historical cyclone benchmark update — NOAA HURDAT2

The NOAA National Hurricane Center archive currently publishes Atlantic HURDAT2 for 1851–2025 and Northeast/North Central Pacific HURDAT2 for 1949–2025. The archive page reports September 2026 revisions to the historical records. The text files contain six-hourly track positions and intensity fields, making them useful for reproducible historical cyclone scenarios. They are not live warnings, and the two basins do not represent global cyclone coverage. See the [NHC data archive](https://www.nhc.noaa.gov/data/).

### 4.11 Airspace notices — Cirium NOTAM API and ICAO API samples

Cirium's [Sky NOTAM API documentation](https://developer.studios.cirium.io/apis/cirium-sky-api/notam) describes current NOTAM alerts with worldwide coverage and a 60-second response cache. The same documentation states that NOTAM APIs require a contract. A free trial mentioned elsewhere on the developer portal must not be assumed to grant access to every NOTAM API or redistribution rights.

ICAO's [API data samples catalogue](https://www.icao.int/api-data-samples) lists sample data for Realtime NOTAMs and Stored NOTAMs, among other aeronautical reference and safety datasets. This establishes that sample data fields are discoverable, not that an anonymous production API or a free research entitlement is available.

**Provisional decision:** add Cirium NOTAM as an access-gated global airspace-notice candidate, not as a Phase 3 dependency. Investigate current subscription eligibility and licence only if the earlier official/weather sources leave an important gap. Do not create an account, start a trial or request a paid quote without approval.

## 5. Revised provisional shortlist

These are research priorities, **not** integration approvals.

| Mode / layer | First candidates to test | Supporting / benchmark candidates | Important gap |
|---|---|---|---|
| Maritime hazards and weather | GDACS; IMD marine bulletins for India; Open-Meteo Marine | USGS; CEMS; GloFAS/GFM | Weather/hazard does not equal closure |
| Maritime activity and reference | IMF PortWatch + NGA World Port Index | World Bank CPPI; Eurostat maritime statistics; NOAA Marine Cadastre historical AIS | Port-level activity is not named cargo/shipment tracking |
| Road network and routing | OSM network extract; one routing engine later | OSRM or GraphHopper, after reproducibility/licence tests | Network graph is not live traffic |
| Road incidents and flow | TomTom Orbis v2 first; HERE as comparison | Official local authority advisories where machine-readable access is permitted | No single confirmed open national India road-closure feed identified in this pass |
| Air weather | AviationWeather.gov | Historical METAR/TAF/SIGMET query where useful | Weather does not prove flight cancellation |
| Air operations | Investigate AAI/NOTAM access for India; FlightAware only as a bounded academic trial if terms allow | FAA SWIM/FNS-NDS or EUROCONTROL EAD if access is granted | Operational data are access-gated; no cargo manifest |
| Air historical evaluation | US BTS on-time data | Eurostat air transport statistics | US/EU coverage and release lag; no shipment links |
| Cross-modal hazards | USGS; GDACS; CEMS | NASA FIRMS after key/access review | Hazard observations are not operational restrictions |
| Secondary discovery | Google News RSS, then GDELT if it proves reliable | Official press releases/authority notices | Requires corroboration; news metadata is not ground truth |

### Smallest practical Phase 3 candidate set

After endpoint, quality and terms checks, the likely first integration set should be kept small:

1. GDACS for multi-hazard event discovery.
2. USGS for an independently sourced earthquake feed.
3. Open-Meteo Marine for explicitly labelled marine forecasts/reanalysis.
4. IMD marine bulletins for India, if access and terms permit.
5. OSM-derived road network data for geospatial network context.
6. One road incident/flow provider, likely TomTom Orbis v2, only if a no-cost tier and its permitted use meet the project requirements.
7. AviationWeather.gov for aviation weather.
8. PortWatch only if daily data query, freshness, ID matching and reuse terms pass.

Do not implement all of these at once. Some are alternative providers or supporting datasets, not required live connectors. Historical benchmark downloads (BTS, CPPI, NOAA, Eurostat) should be managed as versioned evaluation datasets, not polled as live feeds.

## 6. Research and evaluation dataset strategy

- **Event understanding:** build a manually labelled sample from permitted official records (USGS, GDACS, CEMS products and official notices). Store the provider, source URL, timestamps, location precision, event category and evidence type. Permit labels such as `unknown` and `insufficient evidence`.
- **Event verification:** deliberately sample duplicate reports, revised events, contradictory reports, stale records, hazard-only cases and events without any demonstrated transport impact. Freeze evidence at a stated cutoff time before review.
- **Company exposure:** use a reproducible synthetic network of suppliers, facilities, materials, routes, shipments, inventory and alternative suppliers. Clearly mark every generated value as synthetic.
- **Simulation:** keep transit time, cost, capacity, inventory consumption and disruption duration as either sourced benchmark values or explicit scenario assumptions. Never imply public traffic/flight/port records expose the fictional company's shipment.
- **Historical replay:** use dated event/hazard evidence and a frozen synthetic network. Report it as retrospective exposure testing, not proof of prediction or real shipment impact.

## 7. Outstanding tests and decisions

1. Run the existing 14-request PowerShell probe once and preserve the sanitized output with its UTC timestamps.
2. Confirm local API and database health, backend tests/lint and frontend production build.
3. Inspect actual payloads for GDACS, Open-Meteo Marine, PortWatch, IMD, NGA WPI, AviationWeather, CEMS, GloFAS, Google News and GDELT.
4. For PortWatch, identify latest date, pagination behaviour, missing fields and whether `portid` joins unambiguously to a port reference.
5. For IMD, determine current anonymous/token/IP access from response and official account documentation. Do not paste credentials.
6. Test an appropriately small OSM Overpass query only after checking the current instance policy; use a regional extract for repeatable network experiments.
7. Compare TomTom Orbis and HERE only after deciding the exact traffic products, account terms and sample roads. No account/key has been created in this research pass.
8. Investigate AAI, NOTAM and any other gated aviation source only after checking student/research eligibility and use rights.
9. Verify redistribution, retention, attribution and commercial/academic rights before storing response bodies or shipping sample data in the public repository.

## 8. Current decision

**No source is yet `APPROVED_FOR_INTEGRATION`.**

USGS is the only data endpoint in this pass with a hosted response retrieved and parsed. PortWatch metadata were retrieved, but its row query remains untested. All other listed API data probes need local PowerShell results or a separately documented access process. The shortlist above is provisional and intentionally preserves the differences between hazard events, environmental forecasts, activity indicators, network reference data, operational restrictions and historical benchmarks.

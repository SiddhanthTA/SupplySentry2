# Integration Recommendations — Phase 2 Provisional Outcome

**Research date:** 2026-12-23  
**Decision status:** provisional shortlist only. No source is yet APPROVED_FOR_INTEGRATION because most endpoint tests, full data-quality checks and rights reviews are pending.

## 1. What “primary” and “secondary” mean here

- **Primary evidence source:** maintained by an authority or data provider that directly publishes a defined hazard, observation, official notice, activity metric or network record. It is primary only for the information it actually measures or reports.
- **Secondary discovery source:** helps find a potentially relevant event or report, but needs corroboration before the system treats the report as verified.
- **Reference/routing source:** describes a network or calculates possible paths. It is not a source of current disruption.
- **Benchmark source:** historical or aggregate data used for evaluation/context, not a live application feed.

A source can be primary for weather and still not be primary evidence of a transport closure. For example, AviationWeather is authoritative for METAR observations, but it does not confirm a cargo flight cancellation.

## 2. Provisional source shortlist by transport mode

### Maritime

| Priority | Candidate | Intended role | Why it is shortlisted | Gate before integration |
|---|---|---|---|---|
| 1 | IMF PortWatch | Daily port activity indicator | Port-level daily call and trade-flow indicator families; potentially useful for detecting activity changes | Local query; verify actual latest data date, port IDs, nulls, missing days, metric meanings and reuse terms |
| 1 | NGA World Port Index | Port reference and coordinates | Global port identifiers/locations can support matching activity/event records to the network | Local query; validate CRS, duplicate port names, ID compatibility with PortWatch and terms |
| 1 | Open-Meteo Marine | Marine environmental forecast/reanalysis | Accessible structured wave/swell variables across ocean areas | Local query; inspect returned grid points, units, nulls, forecast run and service licence |
| 1 (India) | IMD Port Warning / Coastal Bulletin (Port Signal) / Sea Area Bulletin / Cyclone Track and geometry | India-focused marine warnings and cyclone evidence | Official port-warning and coastal bulletins include port-signal information; cyclone track and warning geometry are documented | Current v1 auth/IP behaviour and real response schema; verify issuing office, validity, meaning of port signal and terms |
| 1 | GDACS | Cross-modal disaster event discovery | Structured global cyclone/flood/earthquake event records | Local query; inspect event updates, geometry and alert semantics |
| 2 | Copernicus EMS Mapping | Mapped flood/fire/disaster evidence | Published event activation and satellite-mapped affected areas | Test activation API, product availability/time lag and permitted product retention |
| 2 (historical benchmark) | NOAA Marine Cadastre / AccessAIS | Historical vessel positions and vessel attributes | One-minute filtered AIS broadcast points and derived vessel tracks, with annual historical products; useful for vessel route-density and port-approach studies in U.S. coverage | Download a small area/time sample; confirm intended dataset terms because AccessAIS CC0 statement and InPort use constraint need reconciliation |
| 2 (conditional) | Global Fishing Watch | Fishing activity and vessel identity | Global fishing-vessel activity, encounters and possible dark-vessel indicators | Not a general freight fleet feed; token and non-commercial-only terms. Defer unless fishing-specific risk case exists |
| 2 | UKMTO | Maritime security incident reports | Official maritime security incident/warning role | Do not use legacy endpoint as supported API until UKMTO ownership, stability and reuse terms are confirmed |
| 2 | NGA MSI/NAVAREA notices | Navigational hazards | Authoritative navigational-warning ecosystem | Identify appropriate region's supported machine-readable source and reception method |
| Separate | SeaRoute | Calculate possible maritime route geometry | Reproducible network-based routes and passage alternatives | Compare local library outputs and network data vintage; not an event feed |

**Maritime conclusion:** PortWatch + WPI can add an activity/reference layer; Open-Meteo and IMD add environment/warning context; GDACS/CEMS add event evidence. They do not provide actual named shipments, cargo content, carrier delay or confirmed closure for every route. Do not promise live maritime congestion or shipment tracking from this set.

### Road
| Priority | Candidate | Intended role | Why it is shortlisted | Gate before integration |
|---|---|---|---|---|
| 1 | OpenStreetMap | Road network reference | Worldwide mapped road geometry, road classification and access attributes | Use a regional extract or carefully controlled Overpass query; decide ODbL compliance and update strategy |
| 1 | OSRM or GraphHopper (choose one) | Baseline route calculation | Self-hostable route geometry and estimated distance/duration; alternative paths/profile restrictions | Compare local route results, mode profiles, OSM snapshot, turn/access restrictions and operational limits |
| 1 (commercial candidate) | TomTom Traffic | Road incidents and traffic flow | Current official market-coverage docs list India for both incidents and flow; published freemium quota is 2,500 incident and 20,000 flow-segment requests/month | Create key only after approval; test target roads, response fields, current Orbis v2 version, quota accounting and terms |
| 1 (commercial alternative) | HERE Traffic | Road incidents and flow | Official coverage table lists India Central, North and South for both flow and incidents; provider describes frequent updates | Compare against TomTom; confirm exact road-level density, free quota, cache and commercial terms |
| 2 (India) | IMD NHAI Highway Warning category | Highway weather warning context | Current IMD catalogue lists NHAI nowcast and five-day highway warning APIs | Exact supported endpoint, schema, IP/auth, geography and whether it is a weather warning rather than closure |
| 2 (country-specific) | UK National Highways | Road closure/restriction notices | Structured planned/unplanned closure services in England | Registration/key, current API version, licence and non-UK scope |

**Road conclusion:** OSM supplies the map; OSRM/GraphHopper calculates candidate routes; a traffic/official road feed supplies dynamic conditions. Do not describe OSM as real-time traffic. Do not claim one provider covers all Indian or global roads. Prefer a single traffic provider, not HERE and TomTom simultaneously, unless test evidence shows complementary coverage.

### Air
| Priority | Candidate | Intended role | Why it is shortlisted | Gate before integration |
|---|---|---|---|---|
| 1 | AviationWeather.gov | Worldwide aviation weather observations, forecasts and warnings | Documented machine-readable METAR/TAF/SIGMET endpoints and 30-day query history | Local query for target airport(s); inspect no-data responses, station/time fields, update cycle and intended use |
| 1 (India, access-gated) | AAI Central Aeronautical Data Access Portal | Indian NOTAM, pre-flight and aeronautical information | Official AAI portal supports NOTAM/MET retrieval and flight-planning services | Registration plus administrator approval; request confirmation of research eligibility and machine-readable access; no scraping |
| 1 (academic evaluation candidate) | FlightAware AeroAPI Personal | Global flight status and tracking | Flight delay, cancellation/diversion/actual times and track information; current tier has no monthly minimum and up to US$5/month query credit | Requires API key; Personal terms are academic/personal only, 10 result sets/min, no SLA; verify whether our academic prototype is eligible before creating an account |
| 2 (evaluation alternative) | Cirium Sky API Flight Status | Flight status and delay/cancellation | Current Sky API offers flight status, historical records and an update feed; its documentation describes worldwide commercial flight records | Confirm current Sky API trial/quota and endpoint entitlements. The 30-day/20,000-transaction offer is documented only on a legacy FlightStats page, so do not assume it applies to Sky |
| 1 (US, access-gated) | FAA SWIM SFDPS | En-route flight and airspace data | Official real-time flight/airspace message publication and archive query in XML/FIXM/AIXM | Authorized-consumer onboarding, US NAS scope and parsing requirements |
| 1 (where agreement permits) | FAA FNS-NDS NOTAM | US airspace operational notices | Official US NOTAM distribution service; digital AIXM support | Registration, agreement, scope and parsing requirements |
| 2 (where agreement permits) | EUROCONTROL EAD/MyEAD | Worldwide NOTAM and European aeronautical data | Broad aeronautical information coverage | Data-user agreement, fees, operational-use distinction and actual interface eligibility |
| 2 | OpenSky Network | Aircraft position/activity research | Real aircraft state-vector data | Written permission is required for operational REST API integration; commercial usage requires licence; defer until access is granted |

**Air conclusion:** AviationWeather covers the weather layer. AAI, FAA SFDPS and NOTAM services may provide official operational information where access is approved. FlightAware and Cirium can supply actual flight status/delay/cancellation data, which closes part of the flight-activity gap for research. None of these sources identifies the cargo manifest or proves that a specific supply-chain shipment was loaded onto that flight. A fictional shipment must be linked to a flight ID through an explicit synthetic scenario assumption.

## 3. Cross-modal shortlist
| Candidate | Main role | Recommendation |
|---|---|---|
| USGS earthquake GeoJSON | Global hazard event discovery | Retain as an early candidate; endpoint was reached and parsed once in hosted retrieval, but local and full quality tests are pending |
| GDACS | Multi-hazard global alerts | Prioritise for event discovery |
| Copernicus EMS Mapping | Satellite-mapped event impact/extent | Prioritise for geospatial corroboration where products exist |
| GloFAS | River-flood forecast, daily medium-range up to 15 days | Useful for forward-looking river-corridor risk, but river-only; data-store access and valid-time metadata must be tested |
| Global Flood Monitoring (GFM) | Satellite-observed flood extent from Sentinel-1 | Useful for retrospective or near-real-time geospatial exposure when a suitable product exists; verify acquisition/processing lag, quality flags and geometry |
| NASA FIRMS | Active fire detections | Optional later source after free key, product latency and confidence fields are reviewed |
| IMD | India weather/disaster warnings | Important regional source for India; do not generalise beyond national/adjacent coverage |
| Google News RSS / GDELT | Secondary narrative discovery | Optional, never primary verification; keep rate-controlled and evaluate relevance/duplicates |

## 4. Real-time vs forecast vs historical

| Data class | Candidates | Correct interpretation |
|---|---|---|
| Frequent current event feeds | USGS, GDACS (provider-specific alert/update behaviour) | Event/alert reports, not confirmed transport impact |
| Current weather observations | AviationWeather METAR; selected IMD observations/bulletins | Conditions observed/issued by the provider at stated times |
| Forecasts | Open-Meteo Marine, AviationWeather TAF/SIGMET, IMD cyclone/sea bulletins, GloFAS | Predicted river discharge/flood conditions valid at future times; not actual closures |
| Activity indicators | PortWatch daily port indicators; OpenSky aircraft state vectors; traffic provider flow | Observed/estimated activity within source coverage; not shipments |
| Operational restrictions | Official NOTAM, NAVAREA/MSI, road-authority closure bulletins | Restriction only within published scope and validity |
| Network/reference | OSM, NGA WPI | Physical network/location baseline; not live operating state |
| Historical benchmark | NOAA HURDAT2/Storm Events, EM-DAT, CPPI, Eurostat, Comtrade, World Bank LPI | Retrospective or aggregated data with dataset-specific release lags |
| Secondary reports | News RSS, GDELT | Discovery and corroboration candidates |

## 5. Smallest practical Phase 3 set

Do not integrate every shortlisted provider at once. First create a controlled set of source connectors for the following, **only after Phase 2 endpoint tests and terms checks pass**:

1. **USGS Earthquake Feeds** — already parsed successfully once; useful global event feed.
2. **GDACS** — complementary multi-hazard event discovery.
3. **Open-Meteo Marine** — structured marine forecast layer if the free API is permitted for the project's intended use.
4. **A geography/reference set:** OSM for road network and NGA WPI for port reference; add only the parts that the selected company network needs.
5. **One maritime activity indicator:** IMF PortWatch if its query, daily record freshness, metric semantics and licence pass.
6. **One authoritative local/regional notice source per available region/mode:** IMD for India where accessible; AviationWeather for air-weather. Add road closure/NOTAM feeds only when their access and scope are confirmed.
7. **CEMS Mapping** as a later optional evidence layer if published AOI products prove useful and their storage/licence conditions are clear.

For road traffic, run a short TomTom vs HERE evaluation and choose one, or choose neither if target geography/rights are inadequate. Do not start subscriptions for both.

This is a *candidate integration order*, not a completed approval list. All sources still need endpoint/quality/usage review except the limited USGS first response test.

## 6. Sources to reject or postpone for now

| Source/use | Decision | Reason |
|---|---|---|
| UKMTO legacy API as a stable production connector | Postpone | Previously returned JSON in an earlier experiment, but no official public API support/stability/terms established yet |
| GDELT as sole event source | Reject as sole primary source | Secondary news index, relevance/duplication/rate-limit risk; earlier project experiments saw 429 and noisy candidate records |
| Global Fishing Watch as general commercial-vessel tracking | Reject for general freight tracking | Fishing-focused activity is not a representative container/bulk freight feed, and API use is non-commercial only |
| Google News RSS as verified event truth | Reject for verification | Publisher headlines and RSS metadata cannot establish operational status |
| OpenSky in a live operational product | Postpone | Written permission required for operational REST API use; commercial use requires a licence |
| Both HERE and TomTom | Do not integrate both initially | Overlapping paid/commercial traffic products; compare one trial provider first |
| OSM as real-time traffic/closure feed | Reject this interpretation | OSM is a network database, not a dynamic closure feed |
| Weather alert as confirmed transport closure | Reject this interpretation | Meteorological conditions do not by themselves establish operational restriction |
| EM-DAT as live event feed | Reject this interpretation | Historical/periodic dataset, registration and non-commercial/redistribution limits |
| PortWatch/Comtrade as shipment manifest | Reject this interpretation | Aggregated activity/trade data cannot identify named cargo shipments |
| Static route engine as live route availability | Reject this interpretation | Route engine computes path over its map/network; it lacks live incident/restriction information unless that is separately overlaid |

## 7. Phase 3 data model and Agent 1 implications

When implementation begins, Agent 1 should not emit generic “disruptions” from every connector. It should create source observations with:
- Provider, provider ID, URL, query and retrieved time.
- Native payload/field provenance.
- Data kind (event alert, weather observation, forecast, operational notice, activity metric, network feature, news report, etc.).
- Event/observation/issue/forecast-valid timestamps separately.
- Coordinates/geometry and CRS only when supplied or explicitly derived.
- Source severity/category preserved unchanged.
- Licence/retention metadata.

The later classification and verification agents can build event candidates and corroborated facts from those observations. The simulation agent must use explicit synthetic assumptions for fictional company operations.

## 8. Conference-paper limitations to disclose

Unless further evidence changes these findings, the paper should disclose:
- Uneven geographic and mode coverage across providers.
- Many sources expose hazards or weather rather than confirmed transport restrictions.
- PortWatch/traffic/aircraft data are activity indicators, not named shipment tracking.
- Some event data have delayed publication or updates; historical datasets are not live.
- Weather forecast resolution and uncertainty, especially near coasts and local infrastructure.
- Some official operational data sources require agreements, registration or paid/limited access.
- OSM map data and other source-specific licences constrain storage and redistribution.
- Public news feeds are secondary reports with duplicates, bias and missing location.
- The fictional company's suppliers, inventory, shipments, capacity and cost assumptions are synthetic.
- Historical replay is retrospective simulation, not proof of prediction or actual shipment impact.
- Source endpoint checks and selected record samples do not establish global completeness or a production SLA.

## 9. Phase 2 gates still open

- Run the local PowerShell probe script and inspect real endpoint payloads.
- Confirm the local Docker/PostgreSQL/PostGIS health endpoint and frontend build.
- Check current dataset terms and attribution before raw data retention.
- Test PortWatch date freshness, WPI joinability and IMD current API authentication.
- Establish official or agreement-based machine-readable sources for road closures and aviation NOTAM in target countries.
- Review CEMS, GloFAS and GFM access; select one forecast product and one satellite-observed flood extent product only if their geometry, timing, quality and terms pass.
- Finalise evaluation sample and synthetic-network design only after source data shape is observed.

**Current final decision:** no source has yet reached APPROVED_FOR_INTEGRATION. USGS is the strongest first technical candidate because one actual feed response was parsed; the rest remain conditional until their local tests and usage checks are complete.

# Source Feasibility Matrix — Initial Pass

**Checked:** 2026-12-23  
**Scope:** documentation and known capability assessment. This matrix does not mark any source as endpoint-tested unless a test record is added below.

## Rating meaning

- **High:** evidence supports a strong fit for the stated purpose.
- **Medium:** useful but narrow, incomplete or conditional.
- **Low:** poor fit for the stated purpose.
- **Unknown:** not enough evidence to rate.
- **Pending:** a required validation has not been performed.

## Candidate matrix
| Source | Main data role | Relevance | Provider authority | API / documentation | Endpoint result | Geographic precision | Timeliness / history | Access / cost status | Initial decision |
|---|---|---:|---:|---:|---|---:|---|---|---|
| GDACS | Global disaster events | High | High | High | Pending local probe | High (event geometry varies) | Recent + historical search | Public API docs; exact current quota/terms to verify | Prioritise |
| Open-Meteo Marine | Marine forecast/reanalysis | High | Medium/High | High | Pending local probe | Medium (model grid; inspect returned grid point) | Forecast + ERA5-Ocean history | Free tier non-commercial; CC BY 4.0 data attribution | Prioritise |
| IMF PortWatch | Port activity indicators | High | High | High (ArcGIS REST metadata) | Pending data query | Low from daily table alone; join to port reference | Daily data, historical from 2019 described | Query appears public; dataset reuse terms to review | Prioritise |
| IMD marine / cyclone | India marine warnings and forecasts | High for India | High | High | Pending local probe | Medium/High for cyclone track/polygons; port warning has port ID | Forecast/briefing and issue/update times | Current auth/IP-whitelist details unresolved | Prioritise India case |
| IMD NHAI highway warning | India highway weather warnings | Medium/High | High | Medium (listed in API catalogue; endpoint schema not confirmed) | Pending | Unknown | Nowcast + five-day category listed | Access/schema unknown | Investigate |
| NGA WPI | Global port reference | High | High | High (ArcGIS FeatureServer described) | Pending query | High (point geometry expected) | Static/reference updates | Public service visible; redistribution terms pending | Prioritise reference |
| NGA MSI/NAVAREA web products | Navigation warnings | High | High | Medium for web products; machine API unknown | Not yet testable | Variable, often area text/coordinates | Warnings/notice products | Access by regional source; use restrictions to check | Investigate region by region |
| UKMTO legacy endpoint | Maritime security incident data | High | High provider, uncertain endpoint | Low | Pending; URL is unverified | Unknown until payload reviewed | Unknown | Ownership/support/terms unknown | Hold |
| SeaRoute | Maritime route geometry | Medium | Medium/High | High (library docs) | Not applicable as feed; local library test later | Route line | Static network-based calculation | Code/data licence audit pending | Separate routing component |
| OpenStreetMap | Road/network reference | High | High community source | High | No probe in first script | High geometry | Continuously updated map; not traffic | ODbL; Overpass public servers restricted | Prioritise network |
| HERE Traffic API | Road flow/incidents | High | High | High | Pending; key required | High area/incident geometry in API product | Flow ~1 min, incidents ~2 min | Coverage explicitly lists India Central/North/South; quota/pricing and terms pending | Compare |
| TomTom Traffic | Road flow/incidents | High | High | High | Pending; key required | High, depending endpoint | Real-time traffic | India explicitly listed for incidents/flow; 2.5K incident and 20K segment free monthly requests; key needed | Compare |
| UK National Highways | Road closures/traffic management | Medium (UK only) | High | High | Pending; registration/key | Event-specific | Planned + unplanned closure products | Registered subscription key; terms pending | Optional regional source |
| AviationWeather.gov | Global aviation weather | High | High | High | Pending local probe | High for GeoJSON products; station point for METAR | Current products + 30-day historical query | Public API; 100 req/min; max 400 common | Prioritise |
| AAI Central Aeronautical Data Access Portal | India NOTAM/pre-flight/flight-plan and MET information | High for Indian air operations | High | Medium (official web portal; no public API contract verified) | Not tested; account/admin approval required | NOTAM/airspace geometry depends on product | Current operational information; product-specific validity | Registration and administrator approval; redistribution rights unknown | Investigate access eligibility |
| FAA SWIM SFDPS | US en-route flight and airspace operations | High | High | High (official SWIM/XML interface docs) | Not tested; authorized consumer access | FIXM/AIXM airspace/flight data | Real-time publication + archive query | Authorized consumer onboarding/security requirements | Conditional |
| FlightAware AeroAPI | Global current flight status, tracks and historical flight data | High for flight-status evaluation | High commercial provider | High (REST docs, 60+ endpoints) | Not tested; API key required | Flight/track positions; airport locations | Current + historical from 2011 (tier-dependent) | Personal: up to $5 monthly query credit, no minimum, academic-only derivative rights; Standard $100/mo min, Premium $1,000/mo min | Strongest bounded academic flight-status candidate; key/account approval needed |
| Cirium Sky API Flight Status | Worldwide commercial flight status, delays, cancellations/diversions, feed updates and historical data | High for flight-status evaluation | High commercial provider | High (current Sky REST/OpenAPI docs) | Not tested; authenticated account required | Flight/airport location and track where endpoint provides it | Current feed updates on average ~6 seconds; historical records from 2006 in documented API | Current evaluation quota/price unverified; 20K/30-day is only stated on a legacy portal page and must not be assumed for Sky | Compare only if current trial terms are confirmed |
| FAA FNS-NDS NOTAM | US airspace restrictions | High | High | High | Not tested; access-gated | AIXM geometry/areas, format parsing needed | Current NOTAM messages | Registration and data-service signup | Conditional |
| EUROCONTROL EAD/MyEAD | Worldwide NOTAM + ECAC aeronautical data | High | High | High | Not tested; agreement-gated | High for aeronautical data products | EAD Pro operational; Basic limited/non-operational | Agreement; fees may apply | Conditional |
| OpenSky Network | Aircraft positions/activity | Medium | Medium/High research network | High | Not tested; credentials likely | High for state vector positions | Live + limited historical | OAuth/API account; commercial permission required | Secondary/defer |
| USGS Earthquakes | Global hazard events | High | High | High | **Passed via hosted retrieval:** HTTP 200, GeoJSON parsed, 225 features in feed metadata; local PowerShell probe pending | High point geometry | Feed metadata generated 2026-12-23T12:14:59Z; summary feeds update every minute | Public GeoJSON feed; terms review pending | Prioritise |
| NASA FIRMS | Active fire detections | Medium/High | High | High | Not tested; MAP_KEY required | High hotspot point, pixel uncertainty | Near-real-time; product latency varies | Free MAP_KEY; 5,000 transactions / 10 minutes | Conditional |
| NOAA HURDAT2 | Historical cyclone tracks | High for evaluation | High | High | Download/parse pending | High track points | 1851/1949 through 2025 in reviewed archive | Public data; check attribution | Prioritise historical |
| NOAA Storm Events | Historical US weather events | High for evaluation | High | High | Download/parse pending | Variable; county/location fields | 1950+, monthly with possible 120-day delay | Public CSV download; cite dataset | Prioritise historical |
| EM-DAT | Global disaster impacts | High for evaluation | High | High | Portal download not tested | Country/event level, not route-level | Weekly updates; archive available | Free non-commercial after registration; redistribution limits | Research-only |
| Eurostat maritime transport | European port activity benchmarks | Medium | High | High | Download/API test pending | Port/country/regional | Quarterly/annual, up to 10/16-month release lag | Public statistical data; terms/attribution to check | Historical benchmark |
| UN Comtrade | Trade statistics by commodity/country | Medium | High | High | Public preview test pending | Country/partner only | Historical trade periods; reporting lag | Public preview no key 500 rows; free registered API up to 500 calls/day | Context benchmark |
| World Bank LPI | National logistics performance | Medium | High | High | Download pending | Country-level | Periodic survey index, not live | Public DataBank download | Context benchmark |
| Google News RSS | Secondary news discovery | Medium | High publisher mix; Google RSS interface | Low (not formal documented API) | Pending local probe | Usually missing/indirect | Recent articles; feed/redirect behaviour to test | No key observed pattern; terms/contract not established | Secondary only |
| GDELT DOC 2.0 | Secondary news discovery | Medium | Medium | Medium/High | Pending local probe | Usually article metadata; often no geometry | Query time window / monitored coverage | Public API docs; current rate/usage details to verify | Secondary only |
| Copernicus EMS Rapid Mapping | Cross-modal mapped disaster extents/products | High | High | High (public activation API + OpenAPI description) | Pending local/API query | High when vector/raster AOI product exists | Activation/update timestamps; mapping may lag event | Products generally free/open; security/third-party exceptions | Prioritise |
| Copernicus GloFAS | Global river-flood forecast | High | High | High (Copernicus Early Warning Data Store, WMS-T; registered access may apply) | Pending dataset access/download test | Medium/High, river-network/grid based; inspect product | Daily medium-range up to 15 days; seasonal outlook up to 7 months; historical hindcasts | Generally free/open, some registration/restrictions; attribution | Investigate after access test |
| Copernicus Global Flood Monitoring (GFM) | Satellite-observed flood extent | High | High | High (temporal WMS, notifications, product REST APIs) | Pending historic product test | High raster detail; 20 m pixel sampling described, not guaranteed accuracy | Near-real-time, approx. 8 h after Sentinel-1 acquisition; archive from 2015 described | Generally free/open, product restrictions and attribution | Prioritise one historic product test |
| OSRM | Road route calculation | Medium/High | High (open-source project) | High | Local/self-hosted test pending | High route geometry | Based on OSM extract snapshot, not real-time | Software open source; OSM ODbL data requirements | Compare |
| GraphHopper | Road route calculation and profile-aware alternatives | Medium/High | High (open-source project/vendor) | High | Local test pending | High route geometry | Depends on OSM snapshot/profile; hosted traffic services are separate | Self-hosted engine Apache 2.0; OSM ODbL; hosted API terms separate | Compare |
| NOAA Marine Cadastre / AccessAIS | Historical AIS vessel positions and attributes | High for U.S. maritime research | High | High (data portal, bulk files and metadata) | Download sample pending | High point positions; approx. one-minute filtered broadcasts | Historical from 2009; 2026 metadata through Sep; quarterly additions | AccessAIS describes CC0, but InPort metadata has coastal/ocean-planning use constraint; reconcile | Prioritise historical U.S. maritime benchmark |
| Global Fishing Watch | Fishing-vessel activity and identity | Low/Medium for freight scope | High | High | Not tested; token/account required | High vessel tracks / activity layers | Historical/current product-specific | Non-commercial API only; token and terms acceptance | Defer unless fishing risk use case |

## Readiness status

The formal lifecycle is:

1. `CANDIDATE_ONLY`
2. `DOCUMENTATION_VERIFIED`
3. `ENDPOINT_TESTED`
4. `RESPONSE_PARSED`
5. `DATA_QUALITY_CHECKED`
6. `USAGE_TERMS_REVIEWED`
7. `APPROVED_FOR_INTEGRATION`

### Current observed status

- **Documentation verified:** official docs or official provider data metadata inspected for most priority rows above.
- **Endpoint tested:** no source endpoint has yet passed the local PowerShell probe. Separately, USGS past-day GeoJSON was retrieved through hosted web access on 2026-12-23.
- **Response parsed:** USGS response structure was parsed through hosted retrieval; no local PowerShell sample has yet been parsed.
- **Data quality checked:** pending actual records.
- **Usage terms reviewed:** partial; licensing and pricing are being reviewed source by source.
- **Approved for integration:** none at this stage.

Do not convert a provisional recommendation into `APPROVED_FOR_INTEGRATION` until endpoint testing, parsing, quality and usage rights have all passed.

## Highest-value tests in the first local round

1. GDACS seven-day SEARCH feed.
2. Open-Meteo Marine at Chennai coordinates.
3. IMF PortWatch daily port table.
4. IMD port warning, sea-area bulletin and coastal bulletin (Port Signal).
5. NGA World Port Index query.
6. AviationWeather METAR for Chennai (VOMM).
7. USGS past-day GeoJSON (already parsed once through hosted retrieval; local check still useful).
8. Copernicus EMS activations and GloFAS product index.
9. GDELT and Google News RSS as secondary discovery tests.
10. UKMTO legacy endpoint only as an unverified endpoint check.

See [the API testing report](api-testing-report.md) and the [PowerShell probe instructions](../../experiments/source-probes/README.md).

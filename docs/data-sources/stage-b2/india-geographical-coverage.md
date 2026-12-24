# Stage B2.1 — India Geographical Coverage Investigation

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Assessment type:** Documentation and geography screen, not endpoint validation  
**Status:** `DOCUMENTATION_REVIEWED`; exact local data availability remains unverified for several sources.

## 1. Scope that this coverage screen must serve

The controlling **MASTER PROJECT INSTRUCTIONS dated 2026-12-23** require SupplySentry2 to support:

- Maritime transport
- Road transport
- Air transport

They explicitly say not to remove road or air merely because public live data is harder to find. Maritime is expected to have the strongest real-data coverage initially; road and air may use real data where practical and clearly labelled synthetic scenarios where live information is insufficient.

Railway records remain in the earlier discovery inventory, but rail is not a required transport mode in the controlling brief. It is therefore treated as optional/future research, not a required coverage row in the pilot decision.

The objective is **not** to find one API that covers everything. It is to assemble a small set of complementary layers:

- operational disruption evidence;
- transport activity or warning indicators;
- weather and natural-hazard context;
- network/location reference data;
- limited news/context discovery where permitted.

## 2. PortWatch service-metadata freshness check (24 December 2026)

The public ArcGIS layer metadata was re-opened during the final B2 documentation pass:

- [Daily_Ports_Data table metadata](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Ports_Data/FeatureServer/0?f=pjson) reports `dataLastEditDate = 2026-12-22T14:11:47.141Z`.
- [PortWatch port-reference layer metadata](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/PortWatch_ports_database/FeatureServer/0?f=pjson) reports `dataLastEditDate = 2026-11-21T00:37:17.073Z`.
- The daily table is an ArcGIS **Table**, has a DateOnly `date` field, a string `portid`, category fields such as `portcalls_container`, `portcalls_dry_bulk`, `portcalls_general_cargo`, and import/export category fields. Its current metadata advertises `maxRecordCount=1000` and pagination support.
- The reference point layer exposes identifiers including `portid`, `portname`, country, ISO3, latitude, longitude and LOCODE.

These are useful signs that the service metadata and daily data table were edited recently. They are **not** a row-level check of any Indian candidate port. The ArcGIS query endpoint was not retrievable through the hosted browser during this pass, so the local PowerShell query remains required. The metadata itself also does not define the units/semantics of every aggregate field; confirm those before interpreting or storing them.

## 2. What the evidence says about India-wide coverage

| Candidate | Information it can provide | Documented geographic coverage | What it does not prove | B2.1 view |
|---|---|---|---|---|
| IMF PortWatch | Daily port calls/activity and estimated maritime trade indicators | Global port/chokepoint platform; current site claims 2,099 ports/chokepoints and 99% maritime-trade coverage | Not vessel-by-vessel tracking, a shipment manifest, or confirmed port closure; Indian port rows and latest date still need checking | Strong global maritime activity/context candidate |
| IMD marine APIs | Port warnings, sea-area bulletins, coastal bulletins and related marine warnings | India-specific | Documentation does not expose a complete port-ID mapping; example bulletin layers are not proof of a warning for every named port; access and reuse conditions unresolved | High-value India-specific candidate |
| IMD NHAI APIs | Highway nowcast warnings and five-day highway warnings | India / NHAI product family | Exact highway geometry, road-segment IDs, endpoint access and response fields still need testing | Potentially useful national road-hazard source |
| TomTom Orbis Traffic API v2 | Structured traffic incidents and traffic-flow context | Official market table lists India for both Traffic Incidents and Traffic Flow | Country-level coverage does not prove equal coverage or quality on a specific Chennai or Mumbai road | Strong road candidate; local sample required |
| HERE Traffic API v7 | Traffic incidents and traffic flow | Official table lists India - South, India - Central and India - North; the South region is explicitly listed for both products | The coverage table does not establish density for every road; starred flow entry refers to Deep Coverage 2.0 support, not a guarantee of all-road coverage | Alternative road candidate; compare against TomTom, do not assume both are needed |
| AviationWeather.gov | METAR observations, TAF forecasts and SIGMET warnings | Provider lists these products as worldwide; station and airport reference data are also worldwide | Not flight position, cargo-flight identity, delay/cancellation status or airport closure | Strong shared aviation-weather candidate |
| AAI aeronautical information | Official airport reference and aeronautical information; eAIP lists Indian aerodromes and identifiers | India | Public eAIP reference access is not proof of an open, supported live NOTAM API for automated use | Important official aviation reference; live operational access unresolved |
| GDACS | Global natural-hazard event discovery, alert information and event geometry | Global; hazard/product coverage varies | Not a local authority's complete emergency feed or confirmed closure record | Strong cross-mode hazard candidate |
| USGS Earthquake Feeds | Earthquake event information and GeoJSON | Global earthquake feed | Earthquake occurrence alone does not establish damage or transport disruption | Useful focused hazard source |
| Open-Meteo Weather/Marine | Weather and marine forecasts/reanalysis | Global model coverage, with resolution/model differences by region | Not a closure feed or direct observation at every requested coordinate; returned model grid can differ from requested point | Shared environmental context, conditional on terms and demonstrated extra value |
| OpenStreetMap / Geofabrik | Road/network geography and mapped infrastructure | India extracts and smaller regional extracts are available | Not a live traffic, closure or condition feed | Useful reference layer only |
| NGA WPI / UN/LOCODE | Port/location identity and reference information | International reference datasets | Does not report current port operations or disruption | Use only if needed to reconcile provider IDs |
| Google News RSS / GDELT | Broad article discovery | Searchable across countries/topics; results depend on query and publisher coverage | Search results are not an authoritative event feed; legal/use terms, noise and duplication remain concerns | Keep as discovery experiments, not a confirmed local operations source |
| UKMTO / NGA navigational warnings | Maritime security and navigation-warning evidence | International or regional products, depending on feed | Current supported automated feed/access and full coverage are not established | Specialist maritime candidates; not a general Indian port/road/air feed |

### Official coverage references

- [TomTom Orbis v2 market coverage](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/market-coverage) lists India for both traffic incidents and traffic flow. It was last edited 15 September 2026.
- [HERE Traffic API v7 coverage](https://docs.here.com/traffic-api/docs/traffic-here-traffic-api-v7-coverage-information) lists India - South, India - Central and India - North. The page explains that the asterisk on flow coverage means Deep Coverage 2.0 support.
- [IMD API reference](https://api.imd.gov.in/public/api_reference.html) lists Marine APIs (Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning), Cyclone APIs and NHAI Highway Nowcast / Highway Warning - 5 Days.
- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/) lists worldwide coverage for METAR, TAF and SIGMET, and worldwide station/airport reference data. It documents a 100 requests/minute limit, a 400-result maximum for most endpoints and a 30-day database query window.
- [GDACS API quickstart](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf) says its data are free through its APIs and supports GeoJSON, XML and KML; terms and completeness caveats still apply.
- [IMF PortWatch](https://portwatch.imf.org/) advertises global coverage. The current service directory and per-layer fields are recorded in the existing [PortWatch source assessment](../stage-b/imf-portwatch-api-and-datasets.md).
- [Geofabrik India extracts](https://download.geofabrik.de/asia/india/index.html) provide an India OSM PBF and regional extracts. OSM is reference geography, not live traffic.

## 3. Locality evidence for the five pilot candidates

### Candidate A — Chennai–Ennore–Kamarajar

**Maritime facilities**
- Chennai Port and Kamarajar Port are two distinct port facilities in the same wider northern Chennai logistics cluster.
- The latest FY 2025-26 official performance update reports Chennai Port at 57.90 MMT and Kamarajar at 49.08 MMT, 107 MMT combined. This is a throughput context figure, not a proxy for API quality. [PIB release, 22 May 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2264357&lang=2&reg=48). The like-for-like three-region comparison is in the [pilot-region report](pilot-region-comparison.md).
- Kamarajar's official road page describes approximately 21 km of internal roads and links to NH4, NH5, NH45, the Port Access Road, TPP Road, Inner Ring Road, Chennai Bypass and Outer Ring Road. Some additional northern access infrastructure is still described as a project expected by 2027, so it must not be represented as already operational. [Kamarajar Port road connectivity](https://www.kamarajarport.in/port-operations/roads).
- Chennai Port Authority's published report describes the 30.1 km Chennai-Ennore Port Road Connectivity Project as completed and in use; the Chennai-Port-to-Maduravoyal elevated road was described separately as in progress in that report. [Chennai Port Authority report](https://chennaiport.gov.in/api/static/default/inner_content/mp2022.pdf).

**Road**
- TomTom lists India nationally for both incidents and flow.
- HERE explicitly lists India - South for incident and flow products.
- Kamarajar's official port-road page gives a practical corridor set for a local sample. Actual API coverage and event density on those roads are not yet tested.

**Air**
- AAI's current eAIP identifies Chennai International Airport as VOMM. [AAI eAIP — VOMM](https://aim-india.aai.aero.in/eaip/eaip-v2-01-2026/eAIP/IN-AD%202.1VOMM-en-GB.html).
- AviationWeather.gov lists METAR, TAF and SIGMET as worldwide products, so a VOMM station query is a sensible test.
- A public, supported live AAI NOTAM feed for automated collection remains unresolved.

**IMD / hazards**
- IMD's API reference includes Port Warning and coastal/sea-area bulletins. Its published example shows a coastal bulletin issued by ACWC Chennai for the **South Tamilnadu coast**, with a Port Signal field. That example is from 2023 and is documentation, not a current Chennai-port warning. It must not be misread as proof of north-Chennai port coverage. [IMD API reference](https://api.imd.gov.in/public/api_reference.html).
- GDACS and USGS provide wider hazard context; Open-Meteo Marine can provide forecast context if it adds value and the usage terms fit.

**Coverage view:** a compact multi-port, road-connected and airport-served pilot candidate. Its 107 MMT FY 2025-26 combined port throughput is meaningful context, but local PortWatch and IMD Port Warning mapping must be verified before selection.

### Candidate B — Mumbai–JNPA / Navi Mumbai

**Maritime facilities**
- JNPA and Mumbai Port are separate ports and must not be merged into one provider record or one port identifier.
- The latest FY 2025-26 official performance records show JNPA handled 102.01 MMT total cargo and 8.17 million TEUs; Mumbai Port handled 75.15 MMT total cargo. They remain separate ports with different cargo mixes. See the [pilot-region comparison](pilot-region-comparison.md) for the three-region like-for-like summary and source links.
- JNPA's official road page identifies NH4B, NH4, NH17, NH3/NH8 and SH54 as key links. It notes that NH4B carries container traffic to and from the port. [JNPA road connectivity](https://www.jnport.gov.in/page/road-access/b3lZcGREdXhwNVZKWlE2aHQzR3dMZz09).

**Road**
- TomTom documents India market coverage for incidents and flow.
- HERE's India Central/North/South market entries are available, but the exact Mumbai road-corridor product coverage still requires a sample.
- JNPA road links provide strong candidate corridors for a fair comparison against Chennai.

**Air**
- AAI eAIP identifies Mumbai airport as VABB. [AAI eAIP — VABB](https://aim-india.aai.aero.in/eaip/eaip-v2-09-2026/eAIP/IN-AD%202.1VABB-en-GB.html).
- AviationWeather.gov's worldwide METAR/TAF/SIGMET products are applicable as a documentation-level candidate.

**IMD / hazards**
- IMD's national API family is relevant, but this research pass did not find a Mumbai-specific sample in the reviewed API reference.
- GDACS and Open-Meteo provide global context.

**Coverage view:** JNPA is the strongest container gateway among the candidates by reported TEUs, and Mumbai + JNPA have the largest combined total cargo throughput of the three regional clusters. The road and airport reference evidence is useful, but IMD local-warning and endpoint samples remain outstanding.

### Candidate C — Kolkata–Haldia

**Maritime facilities**
- Syama Prasad Mookerjee Port has two distinct dock systems: Kolkata Dock System and Haldia Dock Complex.
- The latest FY 2025-26 port performance report records 70.872 MMT combined throughput (KDS 19.017 MMT; HDC 51.855 MMT). Haldia is approximately 104 km downstream of Kolkata Dock System, so this is a more geographically spread pilot than a single urban cluster. See the [pilot-region comparison](pilot-region-comparison.md) for its source link and container-traffic figures.
- Haldia's access page describes NH116 and railway connectivity, but rail remains optional under the current project brief. [Haldia Dock Complex — Access](https://smportkolkata.shipping.gov.in/smpk/hld/en/access/).

**Road**
- TomTom lists India nationally.
- HERE lists India - North; exact coverage on Haldia/Kolkata corridors is pending local checks.

**Air**
- AAI eAIP identifies Kolkata's Netaji Subhash Chandra Bose International Airport as VECC. [AAI eAIP — VECC](https://aim-india.aai.aero.in/eaip/eaip-v2-10-2026/eAIP/IN-AD%202.1VECC-en-GB.html).
- AviationWeather.gov's worldwide METAR/TAF/SIGMET products are applicable as a documentation-level candidate.

**IMD / hazards**
- IMD's published Sea Area Bulletin example is issued by ACWC Kolkata for the South West Bay. It establishes a regional bulletin example, not a live Haldia/Kolkata port warning. [IMD API reference](https://api.imd.gov.in/public/api_reference.html).
- GDACS and Open-Meteo provide global context.

**Coverage view:** credible eastern-region alternative with official port, road and airport references, but the two-dock geography makes a single compact local pilot less straightforward. Use the FY 2025-26 performance figures in the [pilot-region comparison](pilot-region-comparison.md); the older FY 2024-25 figure is not the current comparison basis.

### Candidate D — Visakhapatnam

**Maritime facilities**
- Visakhapatnam Port Authority recorded 91.17 MMT cargo throughput in FY 2025-26. [Akashvani / public broadcaster report](https://newsonair.gov.in/visakhapatnam-port-authority-records-highest-ever-cargo-throughput-of-91-17-mmts-in-fy-2025-26/).
- Visakhapatnam Port's official road-network page says the city is on the Golden Quadrilateral and the port is connected to NH-16 by a 12 km, four-lane Port Connectivity Road. [Visakhapatnam Port Authority — Road Network](https://vizagport.com/Template/navigateTemplate/gnt/Um9hZCBOZXR3b3Jr).

**Road**
- TomTom lists India nationally for both incidents and flow.
- HERE lists India - South and India - Central for traffic products. Exact coverage on NH-16 and the port connector still needs a local sample.
- The port authority identifies a specific 12 km access road, making a repeatable corridor comparison possible.

**Air**
- AAI identifies Visakhapatnam Airport as VOVZ (IATA VTZ); AAI airport material describes it as a civil enclave serving the city. [AAI airport information](https://aai.aero/en/airports/visakhapatnam); [AAI airport technical brochure](https://www.aai.aero/sites/default/files/airport_brochures/vizag%20brochure%20pdf_0.pdf).
- AviationWeather.gov's worldwide METAR/TAF products are applicable as a documentation-level candidate; test VOVZ.

**IMD / hazards**
- IMD's national marine and cyclone products may be relevant to this Bay of Bengal coast, but no current Visakhapatnam-specific Port Warning or Coastal Bulletin payload was verified in this pass.
- GDACS and USGS provide wider hazard context; Open-Meteo may add forecast context if justified.

**Coverage view:** strong east-coast single-port candidate with substantial cargo throughput, an identified airport and a documented road connector. Local PortWatch, IMD, traffic and airport-weather responses remain pending.

### Candidate E — Cochin–Kochi

**Maritime facilities**
- Cochin Port Authority reports a record 38.06 MMT cargo throughput for FY 2025-26. [Cochin Port Authority — Chairman's message / performance update](https://cochinport.gov.in/chairmansmessage/ZW4~ZIp34I8-).
- The Port Authority says Cochin is connected to Kerala, South Tamil Nadu and South Karnataka through NH47, NH49 and NH17, and that an international airport is in proximity. [Cochin Port Authority — Overview and connectivity](https://cochinport.gov.in/Overview/ZW4~ZIp34I8-).

**Road**
- TomTom lists India nationally and HERE lists India - South for incidents and flow.
- NH47, NH49 and NH17 are documented port hinterland links. Actual provider data density on these roads is unknown.

**Air**
- Cochin International Airport's official FY 2025-26 statistics report 73,134 aircraft movements, 11,442,583 passengers and 72,178 tonnes of cargo. [CIAL traffic and revenue](https://www.cial.aero/Corporate/Financial-Report).
- AAI aeronautical information identifies Cochin International Airport as VOCI. [AAI NOTAM summary referring to VOCI](https://aim-india.aai.aero/sites/default/files/notam_files/Chennai_A_2023_01.pdf).
- AviationWeather.gov's worldwide METAR/TAF products are applicable as a documentation-level candidate; test VOCI.

**IMD / hazards**
- IMD's national API family is potentially relevant to Kerala coastal, heavy-rainfall and cyclone warnings, but the local warning layer/port mapping and current response have not yet been validated.
- GDACS can supply wider flood/cyclone context. A local flood or cyclone alert must not be represented as confirmed port/airport/road closure.

**Coverage view:** useful southwest-coast port/airport corridor and a strong geographic contrast to east-coast candidates. It has lower port throughput than the other candidate clusters in this comparison, but throughput is not a source-readiness score. Local API samples remain pending.

## 4. What "coverage" means in this project

A national or global checkmark must not be treated as proof of local operational quality.

For a pilot location we need to verify, at minimum:

- the source returns a usable record for the actual port, airport, coastal zone or road corridor;
- the record carries a meaningful location or identifier;
- its event/observation time and retrieval time can be separated;
- the response is structured and can be parsed;
- missing data is distinguishable from "no incident";
- update behaviour is understood;
- storage, display and derivative-use terms fit the project.

In particular:
- PortWatch's global coverage claim does not establish that the two Chennai ports are both present in its daily table.
- IMD's coastal bulletin sample does not prove that north-Chennai ports are covered by that layer.
- TomTom/HERE national market coverage does not establish traffic density on every selected road.
- AviationWeather's worldwide products do not guarantee a report for every airport/time.
- GDACS and weather products provide hazard or environmental evidence, not transport closure confirmation.

## 5. B2.1 conclusion

Documentation shows enough India-wide source coverage to compare five pilot-region candidates. It does **not** prove complete live coverage in any candidate city.

The strongest available source families for an initial Indian maritime-road-air pilot remain:

1. **Maritime activity:** IMF PortWatch, subject to exact port-row and licence checks.
2. **Indian marine/coastal/road warnings:** IMD, subject to access and local mapping checks.
3. **Road incidents/flow:** one of TomTom Orbis v2 or HERE v7, subject to local corridor tests and usage review.
4. **Aviation weather:** AviationWeather.gov, subject to a local airport query.
5. **Cross-mode hazards:** GDACS, supplemented by USGS for earthquakes if it adds distinct value.
6. **Reference geography:** OSM/Geofabrik and only the port/airport identifier datasets needed to reconcile source records.

AAI NOTAM access is a separate operational-data gap. Google News RSS/GDELT remain discovery candidates rather than authoritative operational sources.

## 6. Items still needing user-side evidence

The existing [general public-source PowerShell probe](../../../experiments/source-probes/probe_public_sources.ps1) includes broad one-request samples but does not compare candidate port records. The focused [multi-region pilot probe](../../../experiments/source-probes/probe_pilot_region.ps1) is now the intended local test. It checks PortWatch candidate port IDs and daily records, IMD marine response samples, and AviationWeather METAR/TAF for VOMM, VABB, VOVZ, VECC and VOCI. It has not yet been run or validated locally. Do not run both scripts in the same test session and do not paste API keys or other credentials.

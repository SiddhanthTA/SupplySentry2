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

## 3. Locality evidence for the three pilot candidates

### Candidate A — Chennai–Ennore–Kamarajar

**Maritime facilities**
- Chennai Port and Kamarajar Port are two distinct port facilities in the same wider northern Chennai logistics cluster.
- Chennai Port Authority reports 54.96 million tonnes of total cargo in FY 2024-25 and 1,818,114 TEUs of container traffic. [Chennai Port Authority annual-report page](https://www.chennaiport.gov.in/annual-report); [Chennai Port FY 2024-25 summary](https://www.chennaiport.gov.in/api/static/default/tendor/Tender%20Document-Revenue%20Audit%202023-2025.pdf).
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

**Coverage view:** strongest current documentation convergence for a compact multi-port, road-connected and airport-served pilot, but local PortWatch and IMD Port Warning mapping must be verified.

### Candidate B — Mumbai–JNPA / Navi Mumbai

**Maritime facilities**
- JNPA and Mumbai Port are separate ports and must not be merged into one provider record or one port identifier.
- The Ministry of Ports' FY 2024-25 provisional container table reports JNPA at 7.30 million TEUs. Mumbai Port's row in that container-specific table is negligible; this does not mean Mumbai Port has negligible total cargo, because its cargo mix differs. [Ministry of Ports, Update on the Indian Ports Sector to 31 March 2025, Table 5](https://www.shipmin.gov.in/sites/default/files/Update%20on%20Indian%20Ports%20Sector%20upto%2031.03.2025_0.pdf).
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

**Coverage view:** strongest container-port activity candidate of the three, with good road and airport reference evidence. It is a serious alternative. However, the reviewed material does not yet provide the same Chennai-specific IMD coastal-bulletin example, and local endpoint samples remain outstanding.

### Candidate C — Kolkata–Haldia

**Maritime facilities**
- Syama Prasad Mookerjee Port has two distinct dock systems: Kolkata Dock System and Haldia Dock Complex.
- Its 2024-25 administrative material reports combined throughput around 63.94 million tonnes. Haldia is approximately 104 km downstream of Kolkata Dock System, so this is a more geographically spread pilot than a single urban cluster. [SMPK 2024-25 project / administrative material](https://smportkolkata.shipping.gov.in/smpk/hld/wp-content/uploads/sites/3/2026/02/RFQ-Cum-RFP_OT-and-11.pdf).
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

**Coverage view:** credible eastern-region alternative with official port, road and airport references, but the two-dock geography makes a single compact local pilot less straightforward.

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

Documentation shows enough India-wide source coverage to proceed with a focused pilot-region comparison. It does **not** prove complete live coverage in any candidate city.

The strongest available source families for an initial Indian maritime-road-air pilot are:

1. **Maritime activity:** IMF PortWatch, subject to exact port-row and licence checks.
2. **Indian marine/coastal/road warnings:** IMD, subject to access and local mapping checks.
3. **Road incidents/flow:** one of TomTom Orbis v2 or HERE v7, subject to local corridor tests and usage review.
4. **Aviation weather:** AviationWeather.gov, subject to a local airport query.
5. **Cross-mode hazards:** GDACS, supplemented by USGS for earthquakes if it adds distinct value.
6. **Reference geography:** OSM/Geofabrik and only the port/airport identifier datasets needed to reconcile source records.

AAI NOTAM access is a separate operational-data gap. Google News RSS/GDELT remain discovery candidates rather than authoritative operational sources.

## 6. Items still needing user-side evidence

The existing [public-source PowerShell probe](../../../experiments/source-probes/probe_public_sources.ps1) already includes basic one-request samples for GDACS, Open-Meteo Marine, PortWatch, IMD, AviationWeather VOMM and several other public candidates. It has not been run in the current local environment as part of this B2.1 research pass.

For Stage C/B2.3, improve the generic PortWatch query so it searches specifically for Chennai Port and Kamarajar/Ennore, then obtains their `portid` values and retrieves a small date sample. Also run the existing VOMM METAR query and capture response status, field names, timestamps and null/missing behaviour. Do not paste API keys or other credentials.

# Stage B2 — Source Access, Cost and Usage-Rights Register

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Purpose:** Record what provider documentation establishes before Stage C experiments. This is a research register, not legal advice or integration approval.

## 1. How to read this register

Three separate questions matter:

1. Can we reach the source? Public page, documented API, account/key, approval or contract.
2. Can we technically use it? Documented endpoint/schema, geography, update behaviour and practical limits.
3. May we use the returned data in our project? Automated retrieval, persistence, display, transformation, model processing and redistribution can have different conditions.

A public web page or anonymous metadata response does not automatically grant permission for automated collection or long-term storage. This Stage B register records documentation only. No Stage C endpoint test was run for this register.

## 2. Operational and contextual candidates

| Candidate | Documented access and cost | Coverage and product facts | Usage-rights position from reviewed material | Stage B disposition |
|---|---|---|---|---|
| **IMF PortWatch** | Public PortWatch site and public ArcGIS layer metadata are discoverable without a documented API key in the reviewed material. | Global daily port activity and port-reference layers. Repository research previously recorded a daily-table metadata edit timestamp of 2026-12-22 and a port-reference timestamp of 2026-11-21. These do not prove every candidate Indian port has recent rows. | **Rights gate.** IMF general terms say systematic downloading of IMF Content requires written permission. Separate reuse terms apply to qualifying IMF statistical data, but the reviewed material does not unambiguously classify PortWatch ArcGIS layers under that exception or settle underlying third-party/AIS rights. Obtain written confirmation before recurring automated ingestion, persistence, derived products or redistribution. | **High-value conditional; written rights clarification required.** |
| **IMD current API platform and marine APIs** | Current Official Data Access Portal supports account registration/login and API exploration. Current reference documents v1 endpoints for Port Warning, Sea Area Bulletin and Coastal Bulletin. No account was created and no request was made. | India-specific official marine warnings. Port Warning documents port ID, port name, issuing office, issue date and warning text. Sea/coastal bulletins document layer, issue/validity/update fields and weather/sea-state detail. | **Access and reuse unresolved.** The current reference does not clearly state whether v1 endpoints require credentials, token/session, IP allow-listing or product entitlement, nor quota and automated storage/display conditions. An older 2023 manual mentions IP allow-listing for older PHP endpoints; do not assume it applies to current v1 routes. | **High-priority conditional; access and terms clarification.** |
| **IMD district warning, district nowcast and basin QPF** | Listed in the same current API reference with endpoint names and fields. | India-wide weather-risk context. River Basin QPF is a five-day basin rainfall forecast, not a river water-level forecast or observed flood. | Same current-platform authentication, quota, automated retrieval and reuse uncertainty as the marine products. | **Conditional; test only after access is clear.** |
| **IMD NHAI Highway Nowcast / Highway Warning - 5 Days** | Current API index lists both product names, but the reviewed public reference does not provide endpoint URLs, schemas or access procedure. | Potential weather-related highway warnings, not general traffic incidents or road-speed data. | Cannot yet be called a usable API. Request official endpoint specification, authentication, coverage, update schedule and reuse terms. Do not guess hidden URLs. | **Access/schema clarification only.** |
| **TomTom Orbis Traffic API** | Current TomTom pricing page lists a free monthly allowance of 2,500 requests for Traffic Incidents API Details, 20,000 for Traffic Flow API Segment Data and 200,000 for traffic vector/raster tiles. The Freemium plan requires no payment card; when an API allowance is exhausted, further requests are blocked until renewal. An API key is required. | TomTom's Orbis coverage table lists India for incidents and flow. Products provide current incident/road-impact and speed/flow information. Country coverage does not prove quality on a particular port-access road. | Account/product terms still need review for caching, persistence, display, derivative analytics and public demonstration. No key was created and no paid usage was started. | **Preferred road test candidate; free-tier and terms gate.** |
| **HERE Traffic API v7** | Documented API with account access. Public static material reviewed did not establish a comparable free monthly threshold or exact overage units/pricing for required products. | Official coverage table lists India - South, India - Central and India - North for incident and flow. Local coverage density is not guaranteed. | Account-level terms and pricing need checking before requests. No account was created. | **Alternative comparator; not a parallel integration.** |
| **AviationWeather.gov Data API** | Official machine-to-machine API documentation. No API key or paid subscription requirement is stated in the reviewed documentation. Rate limit is 100 requests/minute; most endpoints return at most 400 entries; historical database access is limited to the previous 30 days. | METAR, TAF, SIGMET and airport/station reference information are documented as worldwide. | The reviewed pages establish technical restrictions but do not settle every third-party data reuse/redistribution question. Retain source attribution and review applicable terms before public redistribution. | **High-priority aviation-weather candidate.** |
| **AAI aeronautical data / NOTAM / METEO portal** | AAI's Central Aeronautical Data Access Portal requires registration and administrator verification/approval. It offers pre-flight briefing, flight-plan and NOTAM/METEO retrieval. A separate ATS Terminal is restricted to scheduled operators and internal AAI users. | Official India-specific aeronautical information and a possible path to operational restrictions. | No open public developer API or academic-project entitlement was confirmed. Do not create an account, request access or assume automation/storage permission without a separate decision. | **Aviation operations gap; access clarification only.** |
| **GDACS** | Official API quickstart says data are free through the API and provides GeoJSON search endpoints and XML alternatives. | Global multi-hazard event discovery and modelled impact alerts; can be spatially compared with ports, roads and airports. | The terms request acknowledgement of GDACS as source. The March 2025 terms warn that some alerts are algorithmic and unreviewed, may be uncertain, are not substitutes for local/national authority alerts, and have no completeness/timeliness guarantee. Attribute and preserve these limitations. | **High-priority shared hazard candidate.** |
| **USGS Earthquake Feeds** | Public GeoJSON and FDSN service documentation. USGS-authored/produced data are considered U.S. public domain; USGS requests source acknowledgement. | Global earthquake event information. | Public-domain statement applies to USGS-produced data, not necessarily third-party images or every item hosted on USGS sites. Credit USGS. Earthquake occurrence does not establish transport damage. | **Optional comparator; avoid duplicating GDACS without evidence.** |
| **INCOIS Ocean State Forecast / RSMC wave products** | Official OSF forecast pages and an RSMC download page are publicly discoverable. RSMC describes a WAVEWATCH III forecast at 8 km resolution and 3-hour steps; OSF material describes ocean-state forecast layers and a 5–10 day horizon. A linked NetCDF archive is visible, but the browser view and search-indexed file names showed inconsistent dates. | Potential Indian Ocean wave, swell, wind-sea and other ocean-state context. | The RSMC download page links to Terms & Conditions, but the target was inaccessible during this pass; its footer says all rights reserved. ERDDAP availability does not prove the operational RSMC forecast is exposed there. Verify dataset identity, freshness and use terms before automated download. | **Conditional supplement; freshness and terms gate.** |
| **CWC Advisory Flood Forecast (AFF)** | Public beta portal is readable and displays a last-model-run timestamp. The reviewed portal does not document a stable public machine-readable API or account/usage model. | CWC's 2024 performance report describes a 7-day advisory forecast over 20 major basins, covering 200 water-level and 138 reservoir-inflow forecast stations, with a 3-hour update cycle. | Public page availability is not a data licence. Portal disclaimer warns about forecast uncertainty and omissions. Automated extraction, station data access and storage/display rights remain unresolved. | **Conditional discovery only; no documented API confirmed.** |
| **Open-Meteo Marine** | Free API requires no key for qualifying non-commercial use. Current terms state limits below 10,000 calls/day, 5,000/hour and 600/minute. | Coordinate-based forecasts/reanalysis; returned grid/model location may differ from requested coordinates. | Data are CC BY 4.0 with attribution. The free API service is restricted to non-commercial use; terms list public research at public institutions and educational content as examples. This does not settle future commercial deployment or every private-project circumstance. | **Optional comparator only if non-commercial use fits.** |
| **Google News RSS / GDELT** | RSS-style discovery was used in prior project experiments. This review did not establish provider-level permission for automated long-term retention of publisher content. | Search-driven discovery with uneven relevance, syndicated copies and place-name noise. Earlier project tests found duplicate candidates and false positives. | An RSS link is not permission to store or redistribute article text. Keep headline/link metadata only if applicable terms permit it; verify against primary sources. | **Discovery only; not a verified incident feed.** |

## 3. Reference datasets and licence implications

| Reference | Intended role | Rights/access note | Recommendation |
|---|---|---|---|
| **OpenStreetMap / Geofabrik** | Road graph, port/airport surroundings and infrastructure matching. Not live road status. | OSM data are licensed under ODbL. Attribution is required; if a derived database is distributed, share-alike obligations may apply. A rendered map/produced work and a database are not necessarily treated the same way. | Use one regional extract only after reviewing how the project will distribute its database and public maps. |
| **UN/LOCODE** | Port/place code reconciliation where provider identifiers need mapping. | Check current UNECE distribution terms and version before bundling; do not assume all records are unrestricted because a file is downloadable. | Use only if the port-ID crosswalk needs it. |
| **NGA World Port Index** | Optional port characteristics/reference. | Check current distribution terms and version. | Do not add automatically if PortWatch/UN/LOCODE already provide enough identity fields. |
| **OurAirports / AAI eAIP** | Optional airport identifier/reference reconciliation. | Community data and official aeronautical publications have different provenance and reuse conditions. | Avoid a second airport reference connector until an actual identifier gap is found. |

## 4. Explicit access and usage gates before integration

No account or paid plan has been created for this research. No API key, password, token or personal account detail has been requested or stored.

Before a source can move beyond documentation review, Stage C/D must establish:
- a documented access path that does not bypass login, allow-listing or rate limits;
- a small, successful response for the selected pilot geography;
- true fields, identifiers, issue times, validity times and update semantics;
- null/no-data behaviour and geographic completeness;
- request allowance and a safe collection schedule;
- permission for automated access, persistent storage, derived analytics, dashboard display and any redistribution;
- attribution/disclaimer handling and whether third-party content is embedded.

## 5. Official documentation reviewed

- [IMD Official Data Access Portal](https://api.imd.gov.in/public/)
- [IMD current API reference](https://api.imd.gov.in/public/api_reference.html)
- [IMF Copyright and Usage](https://www.imf.org/en/About/copyright-and-terms)
- [TomTom Orbis Traffic API introduction](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/introduction)
- [TomTom Orbis traffic market coverage](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v1/product-information/market-coverage)
- [TomTom pricing](https://docs.tomtom.com/pricing)
- [TomTom Freemium plan behaviour](https://docs.tomtom.com/platform/documentation/my-tomtom/plans-balance-and-top-ups)
- [HERE Traffic API v7 coverage](https://docs.here.com/traffic-api/docs/traffic-here-traffic-api-v7-coverage-information)
- [AviationWeather.gov Data API](https://aviationweather.gov/data/api/)
- [AAI Central Aeronautical Data Access Portal](https://amhs.aai.aero/cadas-ats/webportal.html)
- [GDACS API quickstart](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf)
- [GDACS terms of use](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf)
- [USGS copyright and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
- [INCOIS RSMC wave forecast](https://www.incois.gov.in/oceanservices/osf_w_rsmc.jsp)
- [INCOIS OSF forecast portal](https://incois.gov.in/oceanservices/osfforecast.jsp)
- [INCOIS RSMC download page](https://incois.gov.in/oceanservices/rsmc_download.jsp)
- [INCOIS ERDDAP catalogue](https://erddap.incois.gov.in/erddap/index.html)
- [CWC AFF portal](https://aff.india-water.gov.in/home.php)
- [CWC Flood Forecasting and Warning Network Performance Appraisal Report 2024](https://cwc.gov.in/sites/default/files/appraisal-report-2024-publicationcompressed.pdf)
- [Open-Meteo terms](https://open-meteo.com/en/terms)
- [Open-Meteo licence](https://open-meteo.com/en/license)
- [OpenStreetMap copyright and licence](https://www.openstreetmap.org/copyright)

## 6. Status

This register completes the documentation-level access and terms screen for the priority candidates. It does not claim that provider terms are legally cleared for every possible project use. Where official terms are ambiguous or approval is needed, the source remains conditional and the question is carried into Stage C/D.

# Stage B2.3 — Detailed Source Investigation and Candidate Decisions

**Research date:** 2026-12-24  
**Pilot comparison:** Chennai–Ennore–Kamarajar; Mumbai–JNPA / Navi Mumbai; Visakhapatnam; Kolkata–Haldia; Cochin–Kochi  
**Status:** Documentation review completed for the core candidate families; local access, response quality and final licence review remain open.

## 1. B2.3 method

B2.3 is not another broad scan of every item in the 79-entry Stage A inventory. It examines the candidate providers that could contribute distinct evidence to the pilot and the wider three-mode project.

For each provider, keep separate what it actually reports, whether a machine-readable product is documented, geographic footprint, freshness/history, access and cost, storage/display/redistribution conditions, local sample evidence, and the role it could play in the final system.

## 2. Detailed candidate review

### 2.1 IMF PortWatch — maritime activity indicator

**What it adds:** Daily port calls and activity indicators, plus trade and chokepoint context derived from AIS-related data. It is not vessel-by-vessel tracking and does not identify a specific shipment.

**Technical evidence already checked (24 December 2026):**
- Public ArcGIS REST metadata for the daily table and port reference point layer were retrieved directly.
- Daily table metadata reports `date` as a DateOnly field, `portid` as a string, `portname`, `country`, `ISO3`, integer `portcalls_*` fields and integer import/export category fields. The exact meaning and units of each aggregate field still need to be confirmed from PortWatch documentation; do not interpret them as tonnes or shipment counts without a definition.
- The reference layer contains `portid`, `portname`, country/ISO3, latitude, longitude, LOCODE, vessel-category reference attributes and point geometry.
- The daily table supports pagination and advertises `maxRecordCount=1000`; its metadata also advertises `standardMaxRecordCount=32000`. The focused probe requests only five rows per matched port.
- The daily table's metadata `dataLastEditDate` is **2026-12-22 14:11:47 UTC**; the port-reference layer's metadata `dataLastEditDate` is **2026-11-21 00:37:17 UTC**. These are service-level edit timestamps, not proof that every port has a row for those dates.
- The service-level metadata was accessible, but a city/port-specific row query has not yet been validated here. The focused local probe is still required.

**Access/cost:** The service directory and layer metadata were anonymously readable; no API key or subscription was documented for those public ArcGIS read endpoints. This is not a licence approval.

**Important risk:** The exact licence/retention/derivative-use status of each PortWatch ArcGIS layer is not unambiguously stated in the reviewed metadata. Before recurring collection, dashboard display or redistribution, seek written confirmation from IMF/PortWatch.

**Pilot-specific unknown:** No successful row-level query has yet verified the candidate-region port records. This is the first targeted local test.

**B2 disposition:** **HIGH_PRIORITY_CONDITIONAL**. Keep as a daily maritime activity/proxy source, subject to local row and usage-rights checks. Do not describe its records as individual vessel or shipment delays.

Existing report: [IMF PortWatch API and datasets](../stage-b/imf-portwatch-api-and-datasets.md).

### 2.2 IMD — India-specific official warnings and weather

**What it adds:** The current IMD API reference lists Port Warning, Sea Area Bulletin, Coastal Bulletin and Fishermen Warning products. It also lists cyclone track/wind/cone products, district and subdivision warnings, rainfall/river-basin products, and two NHAI highway warning products.

**Technical evidence already checked:**
- Port Warning is documented as a list with port ID, port name, issuing office, date of issue and warning text.
- Sea Area Bulletin and Coastal Bulletin examples contain named layers, issuing office, observation/validity/update times, wind, weather, visibility and sea condition.
- The published Coastal Bulletin example contains a Port Signal field and is issued by ACWC Chennai for the South Tamilnadu coast. It is an old documentation example, not a current record for Chennai Port or Kamarajar Port.
- Cyclone warning products may include geographic polygons.
- The API reference documents River Basin QPF at `/api/v1/basinqpf`; fields include basin/sub-basin, forecast issue date, flood meteorological office, basin area and Day1 through Day5 rainfall forecasts.
- The API index lists Highway Nowcast Warning and Highway Warning - 5 Days, but the exact endpoint details/fields for these two products were not established from the material reviewed.

**Access/cost:** A current API registration/login portal exists. The public documentation does not clearly state whether the v1 endpoints require a key, token, session, IP allow-list or product entitlement. The older 2023 PHP API documentation mentions IP whitelisting; do not assume that same rule applies to the newer v1 URLs. No fee/quota or reuse permission was confirmed.

**Pilot-specific unknown:** Need current responses for portwarning, seabulletin and coastalbulletin; identify candidate port IDs and the actual layer labels across all five regional candidates. Also ask IMD for the proper access path and terms if unauthenticated requests are denied.

**River-basin rainfall product:** The current API reference documents `/api/v1/basinqpf` (also with an `id` filter) and fields including basin/sub-basin, issue date, Flood Meteorological Office, basin area, Day1-Day5 rainfall forecast and average areal precipitation (AAP). It is a rainfall forecast by basin, not a river water-level forecast or confirmed flood warning. CWC AFF may complement it with forecast river levels and reservoir inflows; compare actual time and spatial coverage before keeping both.

**Road-related IMD products:** The current API index also lists two NHAI products: **Highway Nowcast Warning** and **Highway Warning - 5 Days**. The index establishes that these product names exist, but the material reviewed does not expose their endpoint URLs, response fields, geography, update timing or access rules. Do not invent an endpoint or treat the index entry as a usable feed. Request the exact API reference and access procedure from IMD. If a machine-readable response is made available, it could complement traffic incidents/flow by providing official weather-related highway warnings; it would not replace a traffic-incident source.

**B2 disposition:** **HIGH_PRIORITY_CONDITIONAL** for the documented marine products. The NHAI highway products are a separate **ACCESS_AND_SCHEMA_CLARIFICATION** candidate. Neither is approved until access, payload and reuse are clear.

Existing report: [IMD India marine weather and port warning APIs](../stage-b/imd-india-marine-weather-and-port-warning-apis.md). Official reference: [IMD API reference](https://api.imd.gov.in/public/api_reference.html).

### 2.3 IMD district-wise warning and nowcast APIs — cross-mode hazard context

**What they add:** IMD documents a district-wise warning API and a district-wise nowcast API. These can provide local weather-risk context for the selected districts around ports, roads and airports.

**Technical evidence already checked:**
- The documented district-wise warning endpoint is `/api/v1/districtwarning`.
- Fields include district object ID, issue date/time, district name, Day_1 through Day_5 warning codes and daily severity colour fields.
- Warning codes include heavy rain, very heavy rain, thunderstorms/lightning, strong surface winds, fog and other hazards.
- The documented district-wise nowcast endpoint is `/api/v1/districtnowcast`.
- Its fields include station, date, weather-category codes, consolidated message, time of issue and validity-until time.
- These are district/station-level warning products. They do not identify a specific road, bridge, port berth, runway or confirmed closure.

**Access/cost:** The current public reference exposes endpoint names and examples, but the current v1 authentication, quota, automated retrieval, retention and reuse conditions remain unverified. Do not infer unrestricted use from a public API index.

**Pilot-specific unknown:** Need one current response for each endpoint and a reliable mapping between the districts/stations returned and the five candidate logistics regions. A district may not map one-to-one to a whole logistics corridor.

**B2 disposition:** `HIGH_PRIORITY_CONDITIONAL` as an India-specific weather-hazard layer. Test alongside, not as a replacement for, PortWatch/IMD marine and road traffic evidence.

Official documentation: [IMD API reference](https://api.imd.gov.in/public/api_reference.html).

### 2.4 TomTom Orbis Traffic API v2 — road incidents and flow

**What it adds:** Structured traffic incidents with geometry, plus a separate traffic-flow product. It can provide a current road-impact signal that complements IMD weather/hazard warnings.

**Technical evidence already checked:**
- Official Orbis v2 market table lists India for both Traffic Incidents and Traffic Flow.
- Incident Details supports a bounding box in EPSG:4326 and requires an API key.
- GET bounding boxes are limited to 10,000 km²; the response fields are selected through request headers.
- The current pricing material lists a 2,500-request/month freemium allowance for Traffic Incidents API Details where Orbis Maps is included. Freemium plan documentation says the allowance is blocked when exhausted; do not assume overage is free.
- The general Traffic QPS page gives a 10 QPS default but warns endpoint-specific limits may differ.

**Important risk:** India market coverage does not guarantee equal density on port access roads, rural segments or every road class. The traffic report does not establish the legal status of an official road closure or prove a shipment is delayed.

**Pilot-specific unknown:** No local incident sample has been retrieved for Chennai port-access corridors. No key has been created and no API account has been opened as part of this research.

**B2 disposition:** **PREFERRED_ROAD_TEST_CANDIDATE**, conditional on user-approved developer access, same-corridor results and usage review. TomTom is the first provider to test because its public monthly incident allowance is more explicit than HERE's currently exposed static pricing information. This is a test priority, not a final vendor selection.

Existing report: [TomTom Orbis Traffic API v2](../stage-b/tomtom-orbis-traffic-api-v2.md).

### 2.5 HERE Traffic API v7 — alternative road provider

**What it adds:** Separate incidents and flow JSON endpoints with bounding-box, circle and corridor queries, and multiple location-reference formats.

**Technical evidence already checked:**
- The official coverage page lists India - South, India - Central and India - North for incidents and flow.
- The flow marker with an asterisk means Deep Coverage 2.0 support.
- The API supports structured JSON with incident location/details and flow information.
- The Base Plan is now the entry model; the retired Limited Plan must not be used as a current assumption.
- Public static documentation did not establish the exact free monthly thresholds, usage units and overage price for Traffic API v7 incidents/flow.

**Important risk:** One request may not equal one billable transaction. Actual quotas/pricing are account/service-specific and must be inspected before use.

**Pilot-specific unknown:** No authenticated Chennai corridor response has been run.

**B2 disposition:** **ALTERNATIVE_COMPARATOR**. Compare with TomTom on the same corridor only if access and pricing are understood. Do not integrate both simply to increase source count.

Existing report: [HERE Traffic API v7](../stage-b/here-traffic-api-v7.md).

### 2.6 AviationWeather.gov — aviation weather, not flight operations

**What it adds:** Worldwide METAR observations, TAF forecasts and SIGMET warnings. These provide aviation-weather conditions and warnings around an airport or region.

**Technical evidence already checked:**
- Official documentation lists METAR, TAF and SIGMET as worldwide products, and station/airport reference data as worldwide.
- The database query window is up to 30 days.
- Most METARs update about hourly; the provider's cache files refresh separately.
- The documented limit is 100 requests/minute; most endpoints return at most 400 entries.
- The public instructions do not state an API key requirement or an API subscription charge.

**Important risk:** It does not provide commercial cargo flight identity, flight delay/cancellation status or confirmed airport closure. A METAR is a point observation, a TAF is a forecast and a SIGMET is a warning. Global third-party observation reuse terms may vary.

**Pilot-specific unknown:** A local request for METAR and TAF at Chennai airport identifier VOMM has not yet returned a parsed payload in this work. The hosted retrieval environment failed to obtain the sample; that is not evidence the provider is down.

**B2 disposition:** **HIGH_PRIORITY_CONDITIONAL**. It is a low-friction aviation-weather context source, not a complete aviation-disruption source.

Existing report: [AviationWeather.gov Data API](../stage-b/aviationweather-gov-data-api.md). Official docs: [Data API](https://aviationweather.gov/data/api/).

### 2.7 AAI aeronautical information / NOTAM access — aviation operational gap

**What it could add:** Official Indian aeronautical information and, if an accessible machine-readable product is available, airport/runway/airspace restrictions.

**What is established:** AAI's eAIP identifies the candidate airport identifiers and publishes aeronautical information. In addition, AAI operates a [Central Aeronautical Data Access Portal / Online Pilot Portal](https://amhs.aai.aero/cadas-ats/webportal.html). AAI says the portal supports flight-plan and ATS-message filing/retrieval, including NOTAM and METEO message access, through a registered account. Registration is subject to administrator verification/approval, and the portal describes intended user groups as casual/general-aviation users, scheduled Indian operators and Indian military agencies.

**What is not established:** This is a restricted portal, not a verified open public developer API. The reviewed page does not establish that a student academic project qualifies for access, whether automated retrieval is permitted, or what may be stored/displayed. No machine-readable endpoint or data agreement has been approved.

**B2 disposition:** **ACCESS_CLARIFICATION_REQUIRED**. Ask AAI/AIS whether a research/academic account and permitted machine access are available. If not, keep AviationWeather.gov for weather context and use explicitly labelled synthetic airport/airspace restriction scenarios for evaluation; do not label synthetic events as actual events.

### 2.8 GDACS — shared global hazard discovery

**What it adds:** Global earthquake, tropical cyclone, flood and other hazard event discovery, with GeoJSON event geometry and event identifiers/episodes.

**Technical evidence already checked:**
- Official quickstart says data are free through the APIs.
- The documented search endpoint returns GeoJSON; XML feeds and KML resources are also available.
- The quickstart limits each event-list response to 100 records and documents pagination.
- Alerts are described as near-real-time, but the terms disclaim completeness and timeliness guarantees.

**Important risk:** It is an alert and impact-estimation system, not a local authority's definitive closure feed. Not every event has precise geometry or every sub-resource.

**Pilot-specific unknown:** A live local query and geometry parsing have not been completed from the local Windows environment.

**B2 disposition:** **HIGH_PRIORITY_CONDITIONAL**. Likely one of the best shared sources because the same hazard can be compared with port, road and airport assets.

Existing report: [GDACS multi-hazard API](../stage-b/gdacs-multi-hazard-api.md).

### 2.9 Open-Meteo Marine / Weather — conditional environmental context

**What it adds:** Global weather and marine model outputs, including wind/waves and weather variables at requested coordinates, useful along sea routes and near port assets.

**Technical evidence already checked:**
- Free API needs no key for qualifying non-commercial use.
- The provider publishes usage limits and the data under CC BY 4.0, but the free service itself is restricted to non-commercial use and upstream products can have their own conditions.
- Returned coordinates can represent a selected model grid point rather than the exact requested coordinate.
- Marine forecast/reanalysis is not proof of an observed closure or port restriction.

**Complementarity question:** IMD may supply official India-specific warnings; Open-Meteo supplies model forecast/reanalysis context and broader coordinate-based coverage. It is worth retaining only if that extra forecast layer measurably helps the project and the intended academic demonstration/deployment qualifies under the free service terms.

**B2 disposition:** **CONDITIONAL_COMPARATOR**, not an automatic integration.

Existing report: [Open-Meteo Weather and Marine APIs](../stage-b/open-meteo-weather-and-marine-apis.md).

### 2.10 OpenStreetMap / Geofabrik — network reference, not disruption source

**What it adds:** Road geometry and network connections needed to place incidents, define pilot corridors and later perform spatial matching.

**Technical evidence already checked:** Geofabrik publishes an India OSM PBF and regional extracts. A Tamil Nadu regional extract can avoid downloading the whole country for the first pilot.

**Important risk:** It is not a live traffic or closure feed. OSM's ODbL and attribution/share-alike obligations must be handled for derived database use and public outputs.

**B2 disposition:** **REFERENCE_LAYER_CANDIDATE**. Use one well-defined regional extract; do not use multiple overlapping OSM mirrors without a reason.

Existing B1 screening: [OSM and Geofabrik entries](../source-screening-stage-b1.md).

## 3. Supplementary India-specific hazard candidates discovered after B1

These sources were not part of the original 79-entry B1 inventory. Their screening is recorded separately in the [India hazard-source addendum](india-hazard-source-addendum.md), so the B1 totals remain unchanged.

### 3.1 Central Water Commission (CWC) — Advisory Flood Forecast

**What it adds:** Seven-day forecasts of river water levels and reservoir inflows across major Indian river basins. This can provide a distinct inland-flood forecast signal relevant to road corridors and logistics assets near rivers/reservoirs. It is not a road closure feed.

**Documentation and current portal evidence:**
- CWC's 2024 appraisal material describes forecasts for 20 major basins, with 200 water-level forecast stations and 138 reservoir-inflow forecast stations.
- The stated update cycle is every three hours.
- The live [CWC AFF portal](https://aff.india-water.gov.in/home.php) displayed `Last model run: 2026-12-24 15:45` when inspected on 2026-12-24.
- The portal is labelled Beta and warns that forecasts are uncertain due to rainfall forecasts, reservoir releases, drainage congestion and other factors.

**Access gap:** The portal HTML and last-run timestamp are publicly viewable, but no stable public machine-readable forecast endpoint, response schema or bulk retrieval procedure has yet been verified. The focused probe captures the last-run timestamp and script references to help identify the portal's data-loading mechanism. The portal displayed **Last model run: 2026-12-24 15:45** during the live browser check on 24 December 2026 and states that forecasts are updated every three hours. This proves the portal page exposed a fresh run time at that check; it does not prove station-level data were accessible to the probe.

**B2 disposition:** `CONDITIONAL — HIGH VALUE TO INVESTIGATE`. Continue only if the actual station-level forecast data are accessible, fresh, spatially useful and permitted for academic storage/display.

### 3.2 INCOIS — operational wave forecasts and ERDDAP

**What it adds:** Gridded ocean-state forecast variables that may complement IMD marine bulletins and Open-Meteo Marine, especially significant wave height, swell and wind-sea state.

**Documentation evidence:**
- INCOIS's RSMC wave page documents a WAVEWATCH III operational model at 8 km × 8 km horizontal resolution and three-hourly temporal resolution.
- Listed variables include significant wave height, swell wave height, wind-sea height and several wave-period measures.
- Published spatial domain is 20°E–140°E and 80°S–30°N.
- INCOIS runs an ERDDAP service that supports standardised programmatic gridded and tabular data subsets in common formats.

**Access gap:** The existence of ERDDAP does not prove the operational RSMC wave forecast is exposed as a current dataset. A matching dataset ID, time coverage, regional bounds, variables, update cycle, access format and reuse rights must be verified. The focused probe uses ERDDAP's documented advanced dataset-search endpoint with the term `wave`; it does not download a forecast grid. Public ERDDAP documentation confirms that griddap supports programmatic subset requests after a suitable dataset is identified.

**B2 disposition:** `CONDITIONAL — HIGH VALUE TO INVESTIGATE`. Keep only if a current, accessible wave/ocean dataset can be queried for candidate port locations and adds useful information beyond IMD and Open-Meteo.

### 3.3 MOSDAC / ISRO — GSMaP_ISRO Rain

**What it adds:** Gauge-adjusted satellite rainfall estimates, documented at 0.1° spatial and hourly temporal resolution from March 2000 onward.

**Limitations:**
- Current product page identifies Version 1.0 as Beta.
- The page says science products are downloaded through MOSDAC Single Sign-On, while metadata lists Open Access.
- It says further data will be added intermittently, so hourly grid resolution does not establish near-real-time freshness.

**B2 disposition:** `DEFER — ACCESS/FRESHNESS CLARIFICATION REQUIRED`. Reconsider only if a rainfall observation/history gap remains after IMD, CWC and existing hazard sources are evaluated.

## 4. Candidates not promoted at this point

| Candidate | Why it is not in the first pilot set |
|---|---|
| FlightAware / Cirium | May add flight operations status, but account/plan/derivative-use conditions and paid access must be checked; do not start a paid plan |
| OpenSky | Aircraft position is not commercial cargo flight identity or confirmed airline delay/cancellation; access/use conditions need separate review |
| GDELT | Prior pipeline experiments showed noise, duplicate candidates and service/rate issues; retain as a secondary article-discovery comparator only |
| Google News RSS | Useful discovery experiment, but not an authoritative feed; persistence, publisher content and terms require a rights review |
| ReliefWeb | Useful global relief context, but publisher-level rights and automated persistence need review |
| UKMTO legacy endpoint | Historical response was observed in earlier project work, but a supported current API contract, stability and reuse terms are not established |
| USGS earthquake feed | Public structured earthquake data may be useful, but GDACS already provides multi-hazard earthquake discovery; include USGS only if testing shows a clear quality/history/field advantage |
| Copernicus Marine/CEMS/GloFAS/GFM | Potentially useful specialist layers, but product complexity, account/download workflow and incremental value should be assessed only if the first source set leaves a material gap |

## 5. B2.3 conclusion

The highest-priority practical candidates are:

1. **PortWatch** — daily port activity; the service metadata has a recent 22 December data-edit timestamp, but candidate-port rows and definitions still need local validation.
2. **IMD** — official marine, district-warning/nowcast and basin-rainfall forecasts. Confirm local records, current v1 access and reuse conditions. NHAI highway product endpoint details remain unresolved.
3. **TomTom Orbis v2** — first road API test; HERE is a same-corridor comparator if account pricing is clear.
4. **AviationWeather.gov** — METAR/TAF/SIGMET sample for the five candidate airports; treat as weather context only.
5. **GDACS** — shared global hazard discovery and event geometry.
6. **OSM/Geofabrik** — only the reference geography needed for the selected pilot.

Supplementary conditional candidates: **CWC AFF** (river/reservoir level forecasts; public portal timestamp is fresh but machine data access is unverified) and **INCOIS wave forecast/ERDDAP** (potential India-focused wave/swell layer; current operational forecast dataset ID still unknown). **Open-Meteo Marine** remains a comparator only if it adds distinct value and its free non-commercial terms fit. **MOSDAC GSMaP_ISRO** remains deferred pending access/freshness clarification. AAI NOTAM access is an unresolved aviation operational gap. Google News RSS is discovery evidence, not a verified event feed.

No source is approved for integration at the end of B2.3.


## 6. Documentation update — access, terms and version checks (24 December 2026)

This dated update supersedes any earlier wording that treated a public endpoint or developer page as enough to establish permission.

### IMF PortWatch — keep conditional until written clarification

The IMF's current general Copyright and Usage terms say that systematic downloading of IMF Content requires written permission. The same page contains a separate reuse regime for qualifying published IMF statistical data. The reviewed terms do not clearly establish that the PortWatch ArcGIS layers and every underlying element in them fall within that exception. Some PortWatch indicators are AIS-derived and the rights chain may include third-party data.

**Decision:** retain PortWatch because its daily port-activity indicator is distinct and useful, but do not schedule recurring automated retrieval or assume that persistence, public display, derived use or redistribution is permitted. Obtain written confirmation identifying the exact PortWatch layer/product and intended use. Public layer metadata visibility is not a licence conclusion.

Official policy: [IMF Copyright and Usage](https://www.imf.org/en/About/copyright-and-terms).

### IMD — current portal is visible, access entitlement is not fully specified

The current IMD API reference documents the v1 marine products:
- /api/v1/portwarning and an optional port ID filter;
- /api/v1/seabulletin;
- /api/v1/coastalbulletin.

It also lists district warning, district nowcast, River Basin QPF and two NHAI highway warning products. The API index exposes the current Data Access Portal and a registration/login route. It documents product names, endpoint paths and sample fields, but the public pages reviewed do not clearly state the exact authentication/entitlement process, request quota, automated retrieval conditions or storage/display terms for the current v1 products. An older manual mentioning IP whitelisting covers an earlier API generation; do not transfer that requirement to v1 without confirmation.

The South Tamilnadu coast sample attributed to ACWC Chennai is a historical documentation example. It is **not** proof that a current North Chennai / Kamarajar port layer or warning exists.

**Decision:** keep marine products high priority but conditional. For NHAI highway products, request official endpoint/schema details first; do not construct undocumented URLs. Treat river-basin QPF as forecast rainfall, not river level or flood observation.

Official references: [IMD API reference](https://api.imd.gov.in/public/api_reference.html) and [IMD Data Access Portal](https://api.imd.gov.in/public/).

### TomTom Orbis — version and allowance details

The current TomTom Orbis Traffic API v2 market-coverage page marks India as supported for both Traffic Incidents and Traffic Flow. The current pricing page lists free monthly allowances for relevant products: 2,500 requests for Traffic Incidents API Details and 20,000 for Traffic Flow Segment Data. TomTom's Freemium plan documentation says that once a product's free allowance is exhausted, further requests for that API are blocked until allowance renewal; the Freemium plan does not require a credit card.

A product-page/version distinction must be preserved: the market-coverage result used in this review is explicitly **Service version 2**; older repository notes referenced a version 1 market-coverage URL. Stage C must check the correct Orbis v2 product and its own coverage/parameters. A country-level market tick is not proof of dense incident coverage on a specific Chennai road.

**Decision:** preferred first road test candidate, conditional on a legitimate API key, the exact free quota, account terms and a bounded same-corridor response sample. No key/account was created, and no paid usage began.

Official references: [TomTom Orbis v2 market coverage](https://docs.tomtom.com/traffic-api/documentation/tomtom-orbis-maps/v2/product-information/market-coverage), [TomTom pricing](https://docs.tomtom.com/pricing) and [Freemium plan rules](https://docs.tomtom.com/platform/documentation/my-tomtom/plans-balance-and-top-ups).

### HERE Traffic v7 — alternate, not an additional core source

HERE's current coverage table explicitly lists India - South, India - Central and India - North for incident and flow products. The API describes flow as speed/congestion on covered road segments and incidents as events affecting traffic. The static public pages reviewed did not establish a comparable, exact free monthly allowance and overage price for our intended API usage.

**Decision:** comparator only. Do not include HERE in the source set alongside TomTom unless a same-corridor test shows material complementary coverage or access/pricing makes it clearly preferable.

Official references: [HERE Traffic coverage](https://docs.here.com/traffic-api/docs/traffic-here-traffic-api-v7-coverage-information) and [HERE real-time traffic concepts](https://docs.here.com/traffic-api/docs/real-time-traffic-here-traffic-api-v7-concepts).

### AviationWeather.gov and AAI — distinguish weather from operational restrictions

AviationWeather.gov's current machine API documentation lists worldwide METAR and TAF, worldwide SIGMET, JSON/GeoJSON and other output formats, a 30-day historical query window, a 100-request-per-minute limit and a maximum of 400 results for most endpoints. It documents HTTP 204 as a valid no-data response. Most METARs update roughly hourly. These records are airport/aviation weather observations, forecasts and warnings; they are not cargo-flight identities, delay/cancellation status or confirmed airport closures.

AAI's Central Aeronautical Data Access Portal says users must register and that account activation follows administrator verification/approval. It describes NOTAM and METEO message retrieval for aviation stakeholders. The reviewed page does not establish that a student project is eligible for an account, that a public developer API exists, or that unattended automated retrieval and downstream display/storage are allowed.

**Decision:** AviationWeather is the first aviation-weather candidate; AAI is an access inquiry only. Preserve the air operational-data gap until a permitted NOTAM/flight-status feed is established or synthetic events are used explicitly as synthetic.

Official references: [AviationWeather.gov Data API](https://aviationweather.gov/data/api/) and [AAI Central Aeronautical Data Access Portal](https://amhs.aai.aero/cadas-ats/webportal.html).

### GDACS — shared hazard discovery, not authority confirmation

GDACS documents free API access and GeoJSON search resources. Its terms explain that some earthquake, tsunami and cyclone alerts are generated automatically and are not necessarily reviewed by experts before publication; they may be uncertain or erroneous. GDACS says its products do not substitute for official local/national alerts, may not be complete or timely, and should be independently validated.

**Decision:** keep as a high-priority shared hazard-discovery candidate. Store alert level, event/episode IDs, source timestamps and geometry, and preserve uncertainty/provenance. Require corroboration from competent official sources before treating an alert as a confirmed transport disruption.

Official references: [GDACS API quickstart](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf) and [GDACS terms of use](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf).

### INCOIS and CWC — useful specialist candidates, but not yet usable feed approvals

INCOIS describes an operational WAVEWATCH III wave forecast at 8 km horizontal resolution and 3-hour temporal resolution, with significant wave, swell, wind-sea and wave-period variables over a broad Indian Ocean domain. The RSMC download page exposes NetCDF resources, but the current freshness of the downloadable file set was not consistently established in the reviewed page representation; its linked Terms & Conditions page could not be inspected in this pass. The existence of the INCOIS ERDDAP server does not prove that the operational RSMC forecast is exposed there as a current dataset.

CWC's public Advisory Flood Forecast portal displayed a model-run timestamp and update-cycle description during prior documentation review. Its 2024 performance report describes 7-day forecasts over 20 basins with 200 water-level and 138 reservoir-inflow forecast stations. The public portal's timestamp and report do not establish an open, stable machine-readable endpoint for station forecasts.

**Decision:** retain INCOIS and CWC as conditional supplements. Stage C should identify the exact dataset or data-loading interface first. Do not scrape undocumented page internals or guess hidden endpoints. Do not treat a CWC or INCOIS forecast as an observed closure or actual road condition.

Official references: [INCOIS RSMC wave forecast](https://www.incois.gov.in/oceanservices/osf_w_rsmc.jsp), [INCOIS RSMC downloads](https://incois.gov.in/oceanservices/rsmc_download.jsp), [INCOIS ERDDAP](https://erddap.incois.gov.in/erddap/index.html), [CWC AFF portal](https://aff.india-water.gov.in/home.php) and [CWC 2024 performance appraisal report](https://cwc.gov.in/sites/default/files/appraisal-report-2024-publicationcompressed.pdf).

### Open-Meteo, USGS and OSM — licence boundaries

- **Open-Meteo:** Free API terms permit non-commercial use below 10,000 calls/day, 5,000/hour and 600/minute, with data under CC BY 4.0 and attribution. The free API service itself is not licensed for commercial use. Public research at public institutions and educational content are examples in the terms; that does not automatically settle future commercial deployment. Use only if the intended use remains within the free service terms, or obtain a suitable paid plan with explicit user approval. Official: [terms](https://open-meteo.com/en/terms), [licence](https://open-meteo.com/en/license).
- **USGS:** USGS-authored/produced data are U.S. public domain and USGS requests source credit; third-party photographs, graphics and other material can have separate rights. Official: [USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits).
- **OpenStreetMap:** OSM data are ODbL. Credit OSM and contributors; if an adapted/derived database is distributed, share-alike obligations may apply. Distinguish a produced work/map from distribution of a derivative database. Official: [OSM copyright and licence](https://www.openstreetmap.org/copyright).

### B2.3 conclusion

The documentation review identifies a small number of distinct candidates but **does not clear provider permissions**. The access/usage-rights register is the source of truth for each outstanding gate. Stage C should test only permitted access paths, with no paid requests or account creation without the user's approval.

> **Current-status notice (24 December 2026):** This document contains the earlier B2.4 shortlist and detailed test-design notes. It is superseded as the authoritative source-selection decision by the [candidate-by-candidate reconciliation of all 46 KEEP/CONDITIONAL entries](candidate-reconciliation-matrix.md). The current proposed portfolio is **13 validation items plus one conditional USGS earthquake comparator**, grouped as core operational/context candidates, reference layers and benchmarks. The older five-region PowerShell probe remains a draft and is **not approved to run as-is**. Stage C has not started and requires explicit user approval after review of the reconciliation matrix. Use the [current Stage B handoff](stage-b-completion-decision.md) as the approval document.

---

# Stage B2.4 — Provisional Source Shortlist and Stage C Test Plan

**Research date:** 2026-12-24  
**Pilot candidates:** Chennai–Ennore–Kamarajar; Mumbai–JNPA / Navi Mumbai; Visakhapatnam; Kolkata–Haldia; Cochin–Kochi  
**Decision state:** Provisional. No source is approved for integration.

## 1. Why the shortlist is deliberately small

The system does not need one source for every topic or every transport type. It needs evidence that works together.

A source is only shortlisted if it fills a distinct role. A second provider that returns essentially the same type of road data is a comparator, not an automatic addition.

## 2. Provisional shortlist by role

| Priority | Candidate | Intended role | Keep / compare / gap | Approval blocker |
|---|---|---|---|---|
| 1 | IMF PortWatch | Daily port activity signal for candidate ports in Chennai/Kamarajar, Mumbai/JNPA, Visakhapatnam, Kolkata/Haldia and Cochin | Keep | Local port IDs/rows and data-use terms |
| 2 | IMD marine APIs | Indian port warnings and coastal/sea-area bulletins | Keep | Actual v1 access, local port IDs/layers, payload and reuse rights |
| 3 | IMD district warnings / nowcasts / basin QPF | District and basin-level weather-risk context, including five-day rainfall forecasts | High-priority conditional | Current payload, district/basin mapping, forecast validity and reuse terms |
| 4 | CWC Advisory Flood Forecast | Seven-day river water-level and reservoir-inflow forecasts | Conditional supplementary candidate | Portal timestamp is visible, but machine-readable station forecast access and data terms remain unverified |
| 5 | INCOIS wave forecast / ERDDAP | Gridded wave height, swell and wind-sea forecasts | Conditional supplementary candidate | Exact current RSMC dataset ID, data access, time coverage and use terms remain unverified |
| 6 | MOSDAC GSMaP_ISRO Rain | Hourly gauge-adjusted satellite rainfall estimate | Defer | Version 1.0 Beta, SSO download flow and intermittent updates need clarification |
| 7 | IMD NHAI Highway Nowcast / Highway Warning - 5 Days | Possible official weather-related highway warnings | Access/schema investigation only | API index lists the products, but the reviewed reference does not expose endpoint URLs, fields or access rules |
| 8 | TomTom Orbis v2 | Road incidents and traffic-flow evidence | First road candidate | API key, same-corridor sample, data density and terms |
| 9 | HERE Traffic v7 | Road incidents/flow alternative | Comparator only | Account-level usage units, allowance, overage pricing and same-corridor sample |
| 10 | AviationWeather.gov | Airport weather observations/forecasts and SIGMET warnings | Keep | VOMM, VABB, VOVZ, VECC and VOCI samples and third-party data-reuse review |
| 11 | GDACS | Global multi-hazard event discovery and geometry | Keep | Local/event sample, parsing, update semantics and terms |
| 12 | OSM/Geofabrik | Road and infrastructure reference geography | Keep one regional extract | ODbL attribution/derivative handling and extract validation |
| 13 | Open-Meteo Marine | Coordinate-based marine forecast context | Conditional comparator | Show it adds information beyond IMD; confirm free non-commercial terms fit |
| 14 | AAI Central Aeronautical Data Access Portal / AIS | Airport/airspace/runway restrictions and NOTAM/METEO messages | Restricted-access investigation only | Registration and administrator approval required; academic eligibility and automated-use permission unknown |

### Separate news/context track

Google News RSS and GDELT remain candidate discovery methods, not approved facts feeds. If included later, store article URL, publisher, published time, query/retrieval time and source provenance; deduplicate and require an independent source before treating a report as verified. Rights for article text storage/display must be checked before persisting full content.

### Do not add by default

- Do not integrate both TomTom and HERE unless the comparison shows material complementary value.
- Do not add USGS merely because it is available if GDACS already provides adequate earthquake evidence; compare quality/history first.
- Do not add multiple Copernicus products until a specific unresolved hazard gap justifies their complexity.
- Do not add a commercial flight-status API without a clear permitted, affordable academic route.
- Do not make rail a required mode unless the controlling brief is formally changed.

## 3. Stage C experiments: exact questions

### Test 1 — PortWatch candidate-region port reference and daily rows

**Question:** Does PortWatch expose distinct reference records and recent daily data for the candidate ports in Chennai/Kamarajar, Mumbai/JNPA, Visakhapatnam, Kolkata/Haldia and Cochin?

Check:
- port ID, port name, country/ISO3, LOCODE and coordinates;
- whether the relevant ports/dock systems appear as separate entries or under provider-specific aliases;
- newest available date for each port;
- 5 most recent daily rows per port;
- null values, duplicate dates, missing days and field units;
- whether the daily measures are port-call/activity counts or a separately defined trade-volume measure.

Do not assume the table values are tonnes. Confirm field definitions.

### Test 2 — IMD port and coastal warnings

**Question:** Can we access the current v1 marine data, and does it expose useful port or coastal records for all five candidate regions: Chennai/Kamarajar, Mumbai/JNPA, Visakhapatnam, Kolkata/Haldia and Cochin/Kochi?

Check:
- HTTP status and content type;
- whether an API key/session/registration/IP whitelist is required;
- port IDs and exact port names returned;
- current date, issue date, validity and update fields;
- issuing office, coastal/sea-area layer, warning text and Port Signal;
- whether the API returns no warnings, no data or an access error as distinct states.

Do not convert a generic marine forecast or severe-weather warning into a port closure.

### Test 3 — IMD district warning, nowcast and river-basin QPF

The focused probe requests:
- `/api/v1/districtwarning`
- `/api/v1/districtnowcast`
- `/api/v1/basinqpf`

Inspect:
- district/station/basin names and IDs;
- warning issue date/time and validity fields;
- Day_1 through Day_5 district warning codes and severity colours;
- nowcast categories, consolidated message and valid-until time;
- river basin/sub-basin and Day1 through Day5 rainfall forecast values;
- whether returned districts/basins actually correspond to the five candidate regions;
- whether missing rows mean no warning, no forecast, inaccessible data or an unrepresented district/basin.

District warnings and nowcasts provide weather-risk context; basin QPF provides forecast rainfall. Neither is a road closure, river level observation or confirmed flood impact. The local geography and forecast validity must be checked separately.

### Test 4 — AviationWeather VOMM, VABB, VOVZ, VECC and VOCI

**Question:** Does the public API return usable current METAR and TAF observations/forecasts for Chennai, Mumbai, Visakhapatnam, Kolkata and Cochin airports?

Check:
- HTTP status (204 is documented as a valid no-data response);
- JSON structure, station ID, observation/issue time and raw report text;
- whether the record is current or stale;
- null/missing behaviour.

Do not treat METAR/TAF as flight delay or airport closure data. Compare missing/stale reports across stations rather than assuming all five have equal reporting density.

### Test 5 — AAI NOTAM / ATS-message access clarification

AAI's [Central Aeronautical Data Access Portal](https://amhs.aai.aero/cadas-ats/webportal.html) states that registered aviation stakeholders can retrieve flight plans and ATS messages, including NOTAM and METEO information. Account registration requires administrator verification/approval, and the listed user groups are aviation-operational categories.

Do not attempt to bypass login or scrape authenticated pages. Ask AAI/AIS:
- whether a student-led academic research project is eligible for an account or supervised access;
- whether NOTAM/METEO messages for the five selected airports can be retrieved through a documented interface;
- whether automated requests are permitted;
- what storage, derived-use, display, attribution and retention restrictions apply;
- whether the access is free for an approved academic use case.

If access is not available, record the aviation operational-data gap. Do not silently substitute an unverified third-party NOTAM feed.

### Test 6 — IMD NHAI highway-warning access clarification

The current [IMD API index](https://api.imd.gov.in/public/api_reference.html) lists **Highway Nowcast Warning** and **Highway Warning - 5 Days** under NHAI APIs, but the reviewed public reference does not provide their endpoint URLs, field schema or access procedure. Do not guess a URL or attempt undocumented endpoints. Ask IMD for the current endpoint specification, authentication procedure, sample response, geographic coverage, update schedule and permitted academic storage/display. If IMD supplies a documented public URL and access is permitted, add a separate one-request probe. These products would be weather-related highway warnings, not a full incident/traffic-flow feed.

### Test 7 — Road API comparison

Run this only after a legitimate developer key has been obtained and the account terms/pricing are understood. Do not paste keys into chat or commit them.

After the public-source tests are reviewed, choose the two or three best-supported candidate regions for the road API comparison. Use comparable small bounding boxes/corridors around each port's documented access roads; do not label any city a finalist before seeing the local records. Ask for:
- incidents;
- geometry/location reference;
- category/severity/description;
- start/end/last-updated times;
- flow/speed information on the same corridor;
- request count, response size and account usage impact.

Use one or two read-only requests per endpoint, not continuous polling. If no key is available, leave this test pending rather than signing up for a paid plan.

### Test 8 — GDACS hazard discovery and local spatial check

The focused PowerShell probe obtains one recent global event sample to inspect the response structure and geometry. That sample is **not** a local-impact test. After receiving the output, run a bounded query for recent events or use the event geometries returned by the source, then compare their actual footprints with the selected pilot assets/corridors in GIS. Inspect:
- event ID and episode ID;
- event type, alert level and event/update time;
- geometry type and coordinate order;
- whether the event footprint intersects the pilot assets or corridors;
- whether a blank geometry is distinguishable from an event with no local impact.

### Test 9 — Open-Meteo Marine forecast comparison

The focused probe requests one forecast sample for each candidate where a matching PortWatch port coordinate is available. Inspect:
- requested coordinate versus returned model/grid coordinate;
- forecast issue/run or model time where supplied, hourly validity times and retrieval time;
- wave height, wave direction and wave period units/nulls;
- whether the forecast adds useful information beyond IMD warnings rather than merely repeating a warning in model form;
- whether the chosen free service and data terms fit the intended academic use, storage and display.

A forecast is not an observed sea condition, port closure or confirmed shipment disruption. If the model-grid point is materially distant from the port, record that limitation.

### Test 10 — CWC Advisory Flood Forecast and INCOIS ERDDAP

**CWC AFF portal**
- Verify HTTP status/content type and capture the displayed Last model run timestamp.
- Record page script references and any visible data-loading paths surfaced by the script output.
- Compare the model run time against retrieval time; do not treat the three-hour published update schedule as proof every station is current.
- If a documented machine-readable data endpoint is identified, inspect only a tiny read-only station sample, with endpoint/schema evidence. Do not guess hidden endpoints or bypass access controls.
- Record station name/ID, basin, forecast horizon, value units, forecast validity and update timestamp if values become accessible.
- Forecast uncertainty and reservoir/rainfall dependencies must be retained in any interpretation.

**INCOIS ERDDAP**
- Inspect the returned dataset IDs, titles, summaries and service types.
- Identify whether an operational wave forecast dataset actually exists in the accessible catalog; do not assume that the RSMC web page and ERDDAP catalog are the same product.
- For promising datasets, inspect metadata for variables, units, time coverage, latitude/longitude bounds, resolution, update period and access restrictions.
- Only after identifying an appropriate dataset, request a tiny subset for one candidate port coordinate and one recent time point. Do not download a full grid.
- Compare the returned time and grid coordinate with the requested location and retrieval time.
- Confirm permitted academic use, storage, display and attribution.

The probe only checks portal freshness/script references for CWC and the INCOIS catalog. It does not yet retrieve station forecast values or an INCOIS wave grid subset. Those are follow-up experiments only if a documented, useful endpoint/dataset is identified.

**MOSDAC GSMaP_ISRO** is not included in the first probe because its current product page describes SSO downloads and Version 1.0 Beta. Keep it deferred unless a rainfall data gap remains.

### Test 11 — Google News RSS local discovery comparison

The five-region probe runs one 30-day, location-focused Google News RSS search per candidate region. It prints only the headline, publisher, published time and link.

Compare:
- number of returned items for each region;
- whether titles are genuinely about the named port/city/airport/road area;
- coverage across port/maritime, road/highway, airport/aviation and natural-hazard topics;
- publisher diversity and repeated/syndicated headlines;
- publication time versus retrieval time;
- obvious false positives caused by place-name collisions or broad national stories.

This is a discovery-quality comparison, not proof that a disruption occurred. Open the linked primary source where possible and require independent evidence before treating a news report as a verified event. Do not persist full article text or redistribute publisher content until rights and terms are reviewed. A headline, link and source timestamp may still have separate terms; record the rights decision rather than assuming RSS implies unrestricted reuse.

GDELT remains a secondary comparator only. Do not add it automatically because the earlier experiment showed noise and duplicate candidates.

### Test 12 — OSM reference extraction

Download only the regional extract for the selected pilot (not the entire India PBF) if a local GIS sample is needed. Inspect:
- port boundaries or mapped port features;
- airport point/polygon;
- road class and connectivity for selected access corridors;
- geometry validity and OSM object identifiers.

OSM mapping is not evidence of a live closure.

## 4. Existing public probe versus the missing targeted probe

The existing [generic public-source probe](../../../experiments/source-probes/probe_public_sources.ps1) already includes broad requests for GDACS, Open-Meteo Marine, generic PortWatch rows, IMD marine endpoints and AviationWeather METAR for VOMM. It does not compare the candidate ports or airport stations.

The [five-region pilot probe](../../../experiments/source-probes/probe_pilot_region.ps1) locates candidate port IDs for all five regional clusters, retrieves up to five latest daily rows per matched port, queries current IMD marine, district warning/nowcast and river-basin QPF endpoints and requests AviationWeather METAR/TAF for VOMM, VABB, VOVZ, VECC and VOCI. It also requests one Open-Meteo Marine forecast sample per region using a returned PortWatch port coordinate, one CWC AFF portal freshness/script-reference check, one INCOIS ERDDAP catalog search, one recent **global** GDACS sample to inspect event properties/geometry, and one 30-day location-focused Google News RSS query per region that returns only headline metadata. The CWC check does not retrieve river forecast values, and the INCOIS check does not download a wave subset. The GDACS sample does not perform a local spatial-intersection test. RSS search results do not verify incidents. The probe is read-only and does not require credentials. Run it instead of the generic probe for this comparative round.

## 5. What to share after running the probe

Share:
- PowerShell version and whether the script completed;
- the complete output for each source section;
- HTTP status, content type and error text;
- sample record fields and timestamps;
- any warning about authentication or rate limiting.

Do **not** share API keys, passwords, tokens or cookies. Do not share full personal contact details. Sanitise personal information but retain source URLs, field names, IDs, dates, status codes and non-sensitive sample data.

## 6. Stage C pass/fail rules

| Result | Interpretation | Next action |
|---|---|---|
| HTTP 200 + valid records | Endpoint responded | Parse and validate data; not approved yet |
| HTTP 200 + empty collection | Endpoint may be working but no matching data in query window | Check query/region/time and distinguish no event from no coverage |
| HTTP 204 | Provider-specific valid no-data response where documented | Record as no data, not API failure |
| HTTP 401/403 | Authentication or permission restriction likely | Check official access procedure; do not bypass |
| HTTP 404 | URL/product may be wrong or retired | Recheck official docs and endpoint version |
| HTTP 429 | Rate limit reached | Stop; do not rerun to probe the limit |
| DNS/TLS/timeout | Network or connectivity problem | Retry once later or use provider's official support; do not label provider unavailable from one failure |
| Malformed/inconsistent payload | Data-quality or schema issue | Preserve raw response and assess whether it is usable |

## 7. Stage C outputs required before Stage D

- Timestamped sanitized request logs.
- Sample JSON/XML responses or compact schema summaries.
- Field and identifier notes.
- Location/time quality findings.
- Missing-data and duplicate findings.
- Update/freshness observations.
- Access/quota evidence.
- Usage-rights and attribution review status.
- Explicit blockers and reasons.

Stage D should compare the sources and combinations only after these results exist. Stage E should approve only the smallest combination that passes the required tests and terms review.


## 8. Final Stage B shortlist and controlled Stage C plan (24 December 2026)

This section is the current Stage B handoff and supersedes the earlier broad five-region test sequence above. The existing five-region PowerShell script is retained as a research artifact, but it is **not approved to run as-is** and must not be treated as the next user action.

### 8.1 Small preliminary source set

| Order | Candidate | Intended distinct role | Stage B status | Must pass in Stage C/D |
|---|---|---|---|---|
| 1 | **IMF PortWatch** | Daily aggregate port activity context for Chennai Port and Kamarajar, separately | High-value conditional | Separate port identities and recent rows; field meanings/units; written permission for systematic downloading and intended storage/display/derived use |
| 2 | **IMD marine APIs** | India-specific port warnings and coastal/sea-area bulletins | High-priority conditional | Current documented access route; useful Chennai-area port/layer mapping; valid issue/expiry/update fields; permitted automated collection and storage/display |
| 3 | **TomTom Orbis Traffic v2** | Road incidents and traffic flow on documented port-access corridors | Preferred road test candidate | Correct v2 endpoints/coverage; legitimate API key; free allowance; usable local incidents/flow; account terms for caching/display/derived analysis |
| 4 | **AviationWeather.gov** | Airport weather observations, terminal forecasts and aviation weather warnings at VOMM | High-priority aviation-weather candidate | Current METAR/TAF/SIGMET response, station/time semantics, no-data handling and permitted reuse/attribution |
| 5 | **GDACS** | Shared global hazard discovery and geometry for exposure matching across modes | High-priority hazard-discovery candidate | Event/episode IDs, geometry, update semantics, local intersection and independent validation; retain its uncertainty/disclaimer |

**Reference data (not additional operational feeds):** one OSM/Geofabrik regional extract for road/network geometry, subject to ODbL. Add NGA WPI, UN/LOCODE or OurAirports only if the pilot requires a specific identifier crosswalk that the primary sources do not provide.

This is not five approvals. PortWatch, IMD and TomTom have important rights/access gates; the five candidates remain conditional on the listed evidence. AviationWeather gives weather, not flight operations. The current project therefore still has a real-air-operational-data gap unless an accessible, permitted NOTAM/flight-status provider is found or the evaluation uses clearly labelled synthetic airport restrictions.

### 8.2 Deliberately not in the initial core set

- **HERE Traffic v7:** alternative road comparator only; do not duplicate TomTom without evidence of a material coverage advantage or a more practical entitlement.
- **INCOIS wave forecast:** conditional supplement if an exact, current NetCDF/ERDDAP product and terms can be verified and adds wave/swell information beyond IMD.
- **CWC Advisory Flood Forecast:** conditional supplement only if a documented, stable station-forecast data path is found. A visible portal timestamp is not sufficient.
- **Open-Meteo Marine:** optional comparator only if non-commercial free-service terms match the intended academic use and the model forecast adds distinct information.
- **USGS Earthquake Feeds:** comparator only if the earthquake layer adds something material beyond GDACS.
- **AAI NOTAM/METEO:** restricted access inquiry; no public student API/automation entitlement proven.
- **Google News RSS / GDELT:** discovery only. No full-article persistence or incident verification by headline.
- **MOSDAC GSMaP_ISRO:** defer due Beta state, SSO download route and intermittent update note.
- **Commercial flight/vessel feeds, trade and commodity benchmarks:** defer unless a concrete feature or evaluation requirement justifies the cost, licensing and integration burden.
- **Rail feeds:** optional/future, because rail is not required by the current controlling brief.

### 8.3 Controlled Stage C sequence — prepared, not executed

Stage C begins only after the user reviews this Stage B handoff and explicitly approves. No request below has been run in this Stage B completion step.

**Preflight A — access and rights**
1. Confirm the precise PortWatch permission position for the intended systematic request and persistence.
2. Confirm IMD API credentials/entitlement, quota and permitted automation/reuse.
3. Confirm the exact TomTom Orbis v2 Freemium product and terms before using a key. Do not create an account, generate a key or spend money without the user's approval.
4. Confirm AviationWeather response/attribution conditions and GDACS attribution/disclaimer requirements.

If a source's documented access is blocked or terms are unsuitable, do not bypass the restriction. Record the gap and skip that endpoint.

**Pilot check B — maritime**
- Query PortWatch port reference and a small recent-date window for Chennai Port and Kamarajar separately.
- Inspect ID, name, country/LOCODE if present, date coverage, missing dates, duplicate rows and exact field definitions.
- Do not convert aggregate port activity into shipment-level delay or cargo tonnage unless the provider explicitly defines the unit.

**Pilot check C — IMD**
- Use only documented v1 marine API URLs after access entitlement is clear.
- Inspect Port Warning, Sea Area Bulletin and Coastal Bulletin for Chennai-area geographic match.
- Distinguish no active warning, empty response, unrepresented area, access denial and technical failure.
- Preserve issue, valid-from, validity duration and update times.

**Pilot check D — road**
- One or two small read-only queries per selected TomTom v2 product for documented Kamarajar access roads, subject to free-tier usage and account terms.
- Inspect geometry, road name, incident category/severity, start/end/update time, flow speed/jam indicator, coverage gaps and request units.
- Compare HERE only if TomTom is inaccessible, sparse or clearly less suitable. Use equivalent corridors and known product quotas.

**Pilot check E — aviation weather**
- Retrieve a bounded VOMM METAR and TAF sample (and SIGMET only with a clearly defined relevant query).
- Inspect station identifier, observation/issue/validity timestamps, units, null/no-data state and whether the record is current enough for the intended analysis.
- Do not treat a weather observation/forecast as a flight delay, cancellation, runway closure or cargo flight status.

**Pilot check F — shared hazard**
- Retrieve a small recent GDACS result set and inspect event and episode IDs, event time, update time, alert level, hazard type and geometry.
- Spatially compare only actual event footprints with pilot assets/corridors. A global result sample is not a local-impact test.
- Require official/independent corroboration before promoting an alert to a verified disruption.

**Optional supplement G**
- Inspect INCOIS only if its actual current wave dataset and terms are established.
- Inspect CWC only if a documented station-value endpoint is identified.
- Compare Open-Meteo only if free non-commercial conditions fit and it adds a distinct forecast layer.
- No MOSDAC/FlightAware/HERE sign-up or paid plan without separate user approval.

**Stage C outputs:** sanitized request logs, exact test timestamp, schema/sample, source IDs, source and retrieval times, local coverage, null/no-data behaviour, freshness, duplicate/update semantics, quota/access evidence, usage-rights status, and a pass/conditional/defer/reject explanation for each source.

### 8.4 Pass rules and safety boundaries

- HTTP 200 means response received, not source approved.
- Empty/204 can be a valid no-data result.
- 401/403: stop and follow provider access instructions; no bypass.
- 429: stop and respect the rate limit.
- One timeout or browser error does not establish provider outage.
- Forecasts remain forecasts; news remains discovery; hazard alerts require verification; aggregate activity is not individual shipment status.
- All synthetic incidents and shipment effects must remain explicitly labelled SYNTHETIC in data, UI, evaluation and publication.

### 8.5 Stage B exit condition

Stage B is complete at the **documentation/research-design level**. Endpoint access, parsed responses, local data quality, complete permissions and source integration approval are deliberately outside the Stage B exit condition and belong to Stages C–E.

**Handoff:** STAGE_B_DOCUMENTATION_COMPLETE — AWAITING_USER_REVIEW. Do not run the existing probe or start any Stage C test until the user explicitly approves.

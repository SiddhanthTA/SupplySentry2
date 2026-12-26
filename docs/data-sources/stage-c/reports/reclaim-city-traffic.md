# Stage C — Reclaim.city Chennai Traffic Feasibility Report

**Research date:** 2026-12-26  
**Research branch:** \`phase-2/source-feasibility\`  
**Portfolio item:** 4 of 15 — road traffic alternatives  
**Candidate:** Reclaim.city Traffic API  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu  
**Status:** Official documentation and current city catalogue reviewed; probe v1.0.0 user-run retrieval completed (8/8 HTTP 200); v1.0.1 test/docstring correction committed; offline test rerun pending

## 1. Decision question

Test whether Reclaim.city supplies useful, sufficiently fresh and geographically relevant **MTC bus-speed observations** and **Greater Chennai Traffic Police alerts** around each pilot port reference point.

Reclaim.city is the first road-traffic alternative after TomTom was deselected. It is not yet a Stage C endpoint/data-quality pass. The experiment must establish whether the service actually returns useful road segments around both pilot points and whether alert-history records are placeable, recent and structurally usable.

The experiment is source feasibility only. It does not build a production connector, traffic agent, database table, dashboard, truck ETA model or route simulation.

## 2. Official documentation and endpoint verification

Official API documentation:

- Traffic API guide: https://api.reclaim.city/docs/#traffic
- OpenAPI document: https://api.reclaim.city/traffic/v1/openapi.json
- API root: https://api.reclaim.city/traffic/v1
- Terms for live transit data and bus speeds: https://api.reclaim.city/docs/#terms-for-live-transit-data-and-bus-speeds

The current official city catalogue endpoint is:

\`GET https://api.reclaim.city/traffic/v1/cities\`

The catalogue currently lists Chennai (\`chennai\`) with:
- Police alerts: enabled.
- Observed bus speeds: enabled.
- Official congestion places: not available.
- Traffic cameras: not available.

The published Chennai catalogue bounding box is \`[79.95, 12.75, 80.35, 13.35]\`. The Kamarajar Port project reference longitude (\`80.35\`) lies exactly on its eastern edge. Its 5 km search circle extends beyond the published catalogue extent. This must remain visible in the result: zero records at Kamarajar cannot be interpreted as proof that no roads or alerts exist outside the source's mapped extent.

The API documentation says all responses are JSON or GeoJSON and provide a \`freshness\` block. Its \`source_updated\` value is when underlying data last changed; \`ok: false\` means the last source refresh failed and the response may be the last good copy.

### Why the probe uses the individual endpoints

The API also offers \`/near\`, which bundles alerts and road speeds around a point. This experiment instead uses the individual \`/speeds\`, \`/alerts\` and \`/alerts/history\` routes so the speed query can enforce \`min_buses=3\`, and the active and historical alert samples can be evaluated separately.

### Exact endpoints used

| Purpose | Endpoint | Bounded query |
|---|---|---|
| Dataset discovery | \`GET /cities\` | Read once; locate Chennai and its dataset flags/bbox |
| City aggregate/freshness context | \`GET /chennai\` | Read once |
| MTC bus speeds | \`GET /chennai/speeds\` | Once around each port; \`when=now\`, \`min_buses=3\`, \`profile=1\`, \`radius=5000\`, \`limit=250\` |
| Active traffic-police alerts | \`GET /chennai/alerts\` | Once around each port; \`state=active\`, \`radius=5000\`, \`limit=100\` |
| Recent placed alert history | \`GET /chennai/alerts/history\` | Once around each port; 30 inclusive IST calendar dates, \`offset=0\`, \`limit=100\`, \`radius=5000\` |

Official parameter semantics are documented in the Traffic API guide. The speeds endpoint returns one GeoJSON LineString per stop-to-stop road. Its current speed is the median speed of buses that crossed the road in the last hour; it also supplies the typical speed at the selected hour, based on the recent seven-day window, and a free-flow reference where enough hourly observations exist. \`profile=1\` adds a 24-value typical-speed profile. The provider recommends \`min_buses=3\` or higher for a firmer observation.

The alert endpoint returns GeoJSON features whose geometry can be a Point or a GeometryCollection containing the point and the road stretch. The history endpoint supports \`since\` and \`until\` dates interpreted in IST, with the \`until\` date inclusive, and returns paging metadata. The probe reads only the first page per port.

## 3. Pilot geography and query window

The same project reference points used by the other Stage C port comparisons are retained:

| Pilot location | Latitude | Longitude | Query radius |
|---|---:|---:|---:|
| Chennai Port | 13.1012056 | 80.2967783 | 5,000 m |
| Kamarajar Port | 13.2583333 | 80.3500000 | 5,000 m |

The points are separate and are not merged. They are **project reference points, not verified truck gates, terminal entrances or road-network nodes**. A returned road LineString within 5 km is evidence of nearby MTC-observed road geometry only. It is not proof that the road connects to a port gate or carries freight traffic.

The history query calculates its date window at run time using the computer's fixed IST offset:
- \`since\`: 29 calendar days before the run date.
- \`until\`: the run date, inclusive.
- Total: 30 inclusive calendar dates.

The current documentation says Chennai traffic-police history begins in July 2026. The run's exact date window is recorded in \`summary.json\`.

## 4. Request budget and safeguards

Maximum **eight sequential GET requests**:

1. City catalogue.
2. Chennai city summary.
3–4. Current MTC bus-speed samples, one per port.
5–6. Active police-alert samples, one per port.
7–8. Recent police-alert history, one page per port.

If the live city catalogue does not advertise alerts or speeds, the corresponding requests are skipped. The actual request count may therefore be lower than eight.

Safeguards:
- Python 3.12 standard library only; no package installation.
- No API key, login, signup, account, paid access or billing.
- Descriptive User-Agent identifying the project.
- HTTPS-only redirect handling restricted to \`api.reclaim.city\`.
- JSON/GeoJSON content-type validation.
- 35-second timeout and 8 MiB response cap.
- 0.25-second pause between requests.
- No automatic retries, pagination, bulk download, repeated polling or database changes.
- Stop remaining requests on HTTP 401, 403, 413, 429 or 503.
- Respect response cache headers; this is a one-time bounded sample, not a polling loop.
- All generated outputs remain local and are excluded from Git.

The official documentation lists 120 traffic API requests per minute per IP. Traffic answers are cached for 30 seconds and history for five minutes; the documentation also instructs clients to honour cache headers and contact the operator before bulk extracts or sustained high-volume use. This experiment is far below the published request rate and does not repeat calls to test refresh behaviour.

## 5. Bus-speed validation

For each port query the probe checks:

### Retrieval and response integrity
- HTTP status, JSON media type, final URL host, response bytes, duration, cache headers and response-size cap.
- GeoJSON FeatureCollection root, feature array and top-level count consistency.
- City identifier and requested \`when=now\` semantics.
- Provider freshness metadata and whether the latest source refresh succeeded.

### Road geometry and geography
- GeoJSON Feature type and LineString geometry.
- Coordinate count, longitude/latitude ranges and invalid coordinates.
- Stable road IDs and duplicates within each port response.
- Nearest distance from each returned LineString to the port reference point, computed with a local projection.
- Roads more than 5 km plus a 100 m tolerance from the query point are flagged.
- Duplicate road IDs between port circles are deduplicated in the CSV while preserving which port query returned them.

### Measurement fields and completeness
- From-stop and to-stop labels.
- Segment length in metres.
- Current MTC bus median speed in km/h.
- Typical speed in km/h and its selected IST hour.
- Free-flow speed and provider congestion ratio.
- Number of buses observed in the last hour; verify the requested three-bus minimum.
- 24-value typical speed profile, including the count of populated hours.
- Missingness, invalid numeric values, negative speeds, non-positive free-flow values and the 250-feature cap.

The probe flags source freshness older than 30 minutes as a review warning. This is a conservative project QA threshold based on the provider's description that speed data are refreshed every few minutes; it is not a provider-guaranteed service-level agreement.

The raw speed GeoJSON is saved separately for each port, with byte size and SHA-256. A compact \`bus_speeds.csv\` contains the measured fields, distance to the port reference point and query membership.

## 6. Police-alert validation and data minimisation

Two independent alert samples are taken for each port:
- Active alerts now.
- Placed alert history over the preceding 30 inclusive IST calendar dates.

The parser checks:
- FeatureCollection shape, reported count, Feature objects and Point/GeometryCollection geometry.
- Geometry coordinate validity and distance to the port reference point.
- Alert type, kind, status and severity range (0–1).
- Start/end timestamps and time ordering.
- Presence/missingness of agency, ID, location/place, text, source-post URL and route references.
- Alert-type/kind/status counts, geometry types and whether a history page has a next offset.
- Provider freshness and last-refresh success for active alerts.

**The probe does not save raw police alert response bodies, alert IDs, alert text, or source-post URLs.** Alert fields are processed in memory, then discarded. Only aggregate counts, geometry/data-quality metrics, time ranges and pagination state are retained in \`summary.json\`.

This is deliberate. Reclaim.city states that its own bus-speed measurements are CC BY 4.0, but raw bus positions and police alerts belong to the transit operators and police and are not licensed by Reclaim.city on their behalf. Permission or clarification is needed before storing, republishing or selling those source-owner records. The bus-speed licence does not grant rights to police-alert content.

## 7. Rights, cost and source limitations

The provider documentation states:
- Public read endpoints require no API key or signup.
- The service's own bus-speed measurements are CC BY 4.0 and may be saved/republished with credit.
- Credit should name the operator and Reclaim.city and link to the source.
- Raw vehicle positions and police alerts are owned by the operators/police and are not licensed by Reclaim.city on their behalf.
- The service gives no guarantee that a feed will continue unchanged.

Required attribution for bus-speed data is recorded in the probe summary and raw-file metadata:
\`Bus-speed measurements: Reclaim.city, derived from MTC public vehicle data; licensed CC BY 4.0.\`

Unresolved rights questions for any future integration:
- Whether storing/displaying derived police-alert summaries requires additional permission.
- Whether persistent collection or public display of specific alert fields/source links is allowed.
- Whether more frequent collection than this one-off feasibility test needs prior contact with the operator.

Operational limitations:
- MTC bus speeds are not private-car or truck speeds.
- Speeds include stop dwell and signal waiting.
- A road with three bus observations is still a bus sample, not a freight-vehicle sample.
- Alerts are derived from police publications and mapped by Reclaim.city. The provider warns that vague places may be mapped incorrectly and alerts without a clear place may be omitted.
- No official congestion-hotspot or camera dataset is listed for Chennai.
- Empty results mean no matching records in the tested query, not that no traffic problem exists.

## 8. Offline tests and user commands

Probe:
\`experiments/source-probes/stage-c/probe_reclaim_city_traffic.py\`

Offline tests:
\`experiments/source-probes/stage-c/test_reclaim_city_traffic.py\`

The offline suite contains **36 tests** and makes no network requests. The first user run executed all 36: 35 passed and one test errored because it looked for `maximum_requests` at the top level of the plan, while the implementation correctly stores it under `request_policy.maximum_requests`. The test was corrected to assert the nested field. The probe's Windows-path module docstring was also made raw to remove a non-fatal `SyntaxWarning`. These two corrections are committed as package v1.0.1. The live run used v1.0.0; the live probe does not need to be repeated for these test/docstring-only changes. Rerun only the offline test command to verify the corrected suite.

From the repository root in Windows PowerShell:

\`\`\`powershell
py -3.12 .\experiments\source-probes\stage-c\test_reclaim_city_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py --show-plan
py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py
\`\`\`

Expected output directory:
\`data/source-experiments/stage-c/reclaim-city-traffic/run_<UTC timestamp>/\`

Expected files:
- \`summary.json\`
- \`city_catalogue_chennai.json\`
- \`city_summary.json\`
- \`raw_speed_chennai.geojson\` and \`raw_speed_kamarajar.geojson\`, only when valid speed payloads are returned
- \`bus_speeds.csv\`, when speed rows are returned

No raw police-alert payload is written. Do not commit any generated run folder. Share the complete terminal output, \`summary.json\`, and \`bus_speeds.csv\` if generated for review. Raw speed files can be supplied later if an independent geometry/field audit is needed.

## 9. Decision criteria

A **useful technical screen** requires:
- The city catalogue confirms Chennai alerts and speeds are available.
- Both port queries return valid speed GeoJSON, with road geometry and enough observations to interpret.
- Road segments are geographically relevant to the port reference circles and the returned speed, typical, free-flow and bus-count fields are usable.
- Source freshness is visible and not reporting a stale last-good copy.
- The active/history alert endpoints return valid schemas and usable place/time/type information, or valid empty results that are correctly interpreted as empty samples.
- Any cap, missing fields, source-refresh failure or city-bbox edge limitation remains visible.

Even a technical pass does **not** approve production integration. The next decision depends on whether MTC road segments actually cover the road approaches we need, whether bus speeds add meaningful road-risk context, and whether police-alert reuse is permitted. Static OSM/GCC geometry may later be used to check network connectivity, but that is a separate comparison; proximity to a port coordinate alone is not enough.

## 10. Current state

**Current state:** \`DOCUMENTATION_VERIFIED; USER_RUN_V1.0.0_COMPLETE; TECHNICAL_SCREEN_PASS; CONDITIONAL_COVERAGE_AND_DATA_QUALITY; V1.0.1_OFFLINE_RETEST_PENDING\`.

The user-run live sample completed 2026-12-26 in run \`20261226T074158Z\`: all eight requests returned HTTP 200 and parsed as JSON. Both port queries returned valid MTC bus-speed LineStrings. Chennai reached its 250-feature cap; Kamarajar returned 13 features. Active-alert queries returned zero near both ports; 30-day history returned one Chennai Port record and zero Kamarajar records. See Section 11. Reclaim.city remains a conditional candidate, not an approved integration source.

The assistant reviewed the official traffic documentation, OpenAPI endpoint definitions and current Chennai city catalogue while preparing this test. No bus-speed, active-alert or historical-alert endpoint was queried as part of the Stage C probe preparation. The user-run retrieval is pending. Reclaim.city remains a candidate, not an approved integration source.

## 11. User-run results — 2026-12-26

**Run ID:** `20261226T074158Z`  
**Probe version used:** 1.0.0  
**Python:** 3.12.10  
**History window:** 2026-11-27 through 2026-12-26 IST, inclusive  
**Requests:** 8/8; all returned HTTP 200, JSON content type, and `JSON_PARSED`. No request errors, retries or cap violations. The user supplied the terminal log, parsed summary, both raw speed GeoJSON files and the merged CSV.

### Retrieval and bus-speed coverage

| Measure | Chennai Port query | Kamarajar Port query |
|---|---:|---:|
| Features returned | 250 | 13 |
| Valid LineString features | 250 | 13 |
| Duplicate road IDs within query | 0 | 0 |
| Outside-radius geometry flags | 0 | 0 |
| Below requested 3-bus threshold | 0 | 0 |
| Missing `from_stop` labels | 4 | 0 |
| Missing `to_stop` labels | 7 | 0 |
| Feature cap reached | **Yes (250)** | No |
| Query result completeness known | No | Yes, for this request |

The merged `bus_speeds.csv` contains **263 rows and 263 distinct road IDs**: 250 from the Chennai Port query and 13 from the Kamarajar query. No cross-query duplicate road ID was found.

All 263 features have valid LineString geometries and populated current speed, typical speed, free-flow speed, congestion and last-hour bus-count fields. All meet `min_buses=3`. Each feature has a 24-position `typical_kmph_by_hour` array. The arrays contain missing hours: Chennai has 1,309 null profile cells out of 6,000 (21.8%); Kamarajar has 83 out of 312 (26.6%). This is expected to be represented as missing data, not imputed.

The current-speed medians across returned road features are 16.75 km/h for the Chennai query and 19.5 km/h for the Kamarajar query. These are unweighted descriptive medians of one snapshot's road features; do not treat them as truck travel speeds or comparable port-wide traffic indices.

### Geographic relevance

- Chennai Port query road features are 245–4,994 m from the project reference point (median 3,210 m).
- Kamarajar query road features are 4,250–4,906 m away (median 4,514 m), all near the outside edge of the 5 km circle.
- The 13 Kamarajar features form a connected stop-name graph in the returned sample, but the queried sample does not establish connection to a port gate or that freight vehicles use those roads.
- Kamarajar's reference longitude is on the eastern edge of the published Chennai catalogue bbox. Its query circle extends outside the published city extent, so the 13-feature result is bounded by both the query radius and the provider's city coverage geometry.

**Interpretation:** Reclaim.city demonstrates some MTC bus-road coverage near both port reference points, but the evidence is materially stronger for broad nearby Chennai coverage than for Kamarajar port-approach coverage. Chennai's result is truncated by the feature cap. Neither sample establishes truck-route coverage.

### Freshness

Both bus-speed responses reported the underlying source update at `2026-12-26T07:32:12Z`, while the response was fetched at approximately `07:42:00Z`. This is about **9 minutes 48 seconds old**. The probe's 30-minute warning threshold did not fire, but the provider documentation describes bus-speed updates as occurring every few minutes. Treat this as evidence of some lag in this snapshot, not proof of a guaranteed refresh interval.

Active-alert source freshness was approximately 3 minutes old. The alert-history source timestamp was approximately 12 hours 21 minutes old. Those freshness timestamps are different from the event start/end times.

### Police-alert results

| Alert query | Records |
|---|---:|
| Active alerts near Chennai Port | 0 |
| Active alerts near Kamarajar Port | 0 |
| 30-day history near Chennai Port | 1 |
| 30-day history near Kamarajar Port | 0 |

The one Chennai Port history record was classified as a scheduled diversion, with event start `2026-12-12T07:30:00Z` and end `2026-12-12T13:00:00Z`. Its mapped geometry was **4,799.9 m** from the Chennai Port reference point, only 0.1 m inside the requested radius. Treat this as a marginal spatial match, not a confirmed port-approach disruption. The history response reported no next page. Raw alert text, ID and source URL were not saved, as intended.

The current active-alert result is a valid empty sample for the two queried circles; it does not mean Chennai has no traffic alerts. The 30-day history provides only one spatially marginal record for Chennai and none for Kamarajar, so this sample does not establish a dependable port-alert signal.

### City summary endpoint parsing gap

The `/chennai` summary request returned HTTP 200 and 829 response bytes. However, the probe's compact parser did not recognize any of its expected aggregate fields or freshness fields. The supplied `city_summary.json` is the parser's diagnostic output, **not the original 829-byte API response**. Therefore the city-wide summary schema remains unverified from this run. This is a parser/data-capture gap, not an HTTP failure, and should not be silently described as a valid summary.

### Overall result and disposition

- **Retrieval:** PASS — 8/8 successful HTTP 200 JSON responses.
- **Bus-speed parsing:** PASS for all 263 returned features; no invalid geometries or duplicate road IDs.
- **Coverage:** CONDITIONAL — both port circles returned bus speeds, but Chennai hit the 250-feature cap and Kamarajar's 13 roads are all close to the outer radius.
- **Alert evidence:** WEAK / CONDITIONAL — no active alerts, one borderline historical Chennai match, no Kamarajar history record.
- **City summary:** CONDITIONAL — endpoint responded, but summary fields were not captured by the parser.
- **Usage rights:** bus-speed measurements may be retained under the provider's stated CC BY 4.0 terms with attribution; police-alert reuse remains separately rights-gated.

**Stage C decision:** retain Reclaim.city as a promising source for an MTC bus-speed *contextual proxy* during the road-source comparison, but do not approve it for integration yet. Do not use it as truck-speed data. Before promotion, obtain more complete Chennai query coverage (the 250-record cap must be addressed without an unbounded scrape), verify whether any Kamarajar observations correspond to actual freight/port approaches, and clarify whether police-alert-derived summaries may be stored or displayed. A second, time-separated speed snapshot may be justified later to assess refresh behaviour, but no immediate repeat of the eight-request probe is needed.

**Next user action:** pull the v1.0.1 test/docstring correction and rerun only the 36-test offline suite. The live data run is complete and should not be repeated for this correction.

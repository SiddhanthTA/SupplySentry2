# Stage C — Reclaim.city Chennai Traffic Feasibility Report

**Research date:** 2026-12-26  
**Research branch:** \`phase-2/source-feasibility\`  
**Portfolio item:** 4 of 15 — road traffic alternatives  
**Candidate:** Reclaim.city Traffic API  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu  
**Status:** Documentation and city catalogue reviewed; user-run v1.0.0 live retrieval completed (8/8 HTTP 200); v1.0.1 parser-test assertion and docstring correction completed; user-run v1.0.1 offline retest passed **36/36**. The bounded Stage C screen is complete, with Reclaim.city retained as a **conditional MTC bus-speed proxy**; coverage, city-summary parsing and police-alert rights limitations remain documented.

## 1. Decision question

Test whether Reclaim.city supplies useful, sufficiently fresh and geographically relevant **MTC bus-speed observations** and **Greater Chennai Traffic Police alerts** around each pilot port reference point.

Reclaim.city was the first road-traffic alternative tested after TomTom was deselected. The bounded retrieval and corrected offline test package are now complete. The results establish a usable MTC bus-speed sample near both pilot reference points, but not a general-vehicle or freight-truck traffic feed. Coverage completeness, the city-summary parser gap, alert utility and police-alert reuse rights remain conditional.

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

The offline suite contains **36 tests** and makes no network requests. The first user run executed all 36 tests: 35 passed and one test errored because it looked for `maximum_requests` at the top level of the plan, while the implementation correctly stores it under `request_policy.maximum_requests`. The assertion was corrected to check the nested field. The Windows-path module docstring was also made raw to remove a non-fatal `SyntaxWarning`. These changes were committed as package v1.0.1.

After pulling v1.0.1, the user reran the offline suite and confirmed **36/36 tests passed**. This closes the one-test failure: it was a test assertion-path defect, not a production probe failure. The live run used v1.0.0, but the changes were limited to the test assertion and docstring, so the eight-request live experiment does not need to be repeated.


## 9. Decision criteria

A useful Stage C screen for this source requires valid catalogue and city metadata; independently queried speed coverage around both port reference points; valid road geometries and measurement fields; interpretable source freshness; correctly distinguished empty and unavailable alert results; and explicit treatment of caps, missing fields and catalogue boundaries.

A technical pass does not establish that the returned roads connect to a port gate or carry freight traffic. It also does not approve integration. The results must retain the distinction between MTC bus-speed measurements, police-alert records and static road geometry. The bus-speed licence and police-alert source-owner rights are separate.

## 10. Final state

**Current state:** `DOCUMENTATION_VERIFIED; USER_RUN_V1.0.0_RETRIEVAL_COMPLETE_8_OF_8_HTTP_200; V1.0.1_OFFLINE_RETEST_PASS_36_OF_36; CONDITIONAL_MTC_BUS_SPEED_PROXY; COVERAGE_AND_ALERT_LIMITATIONS_RECORDED`.

The live retrieval and final offline retest are complete. The first offline run had 35 passes and one test assertion error; the corrected v1.0.1 suite subsequently passed 36/36. No further live retrieval or offline rerun is required for this bounded screen. The source remains conditional rather than integration-approved.

## 11. User-run results — 2026-12-26

**Run ID:** `20261226T074158Z`  
**Probe version:** 1.0.0  
**Python:** 3.12.10  
**History window:** 2026-11-27 through 2026-12-26 IST, inclusive  
**Requests:** 8/8; all returned HTTP 200 JSON. No retries, request errors or request-cap violations.

### Bus-speed retrieval and data quality

| Measure | Chennai Port query | Kamarajar Port query |
|---|---:|---:|
| Features returned | 250 | 13 |
| Valid LineString features | 250 | 13 |
| Duplicate road IDs within query | 0 | 0 |
| Outside-radius geometry flags | 0 | 0 |
| Below requested three-bus threshold | 0 | 0 |
| Missing from-stop labels | 4 | 0 |
| Missing to-stop labels | 7 | 0 |
| 250-feature cap reached | Yes | No |
| Completeness known for this query | No | Yes |

The merged bus-speed CSV contained **263 rows and 263 distinct road IDs**: 250 from the Chennai query and 13 from the Kamarajar query. No cross-query duplicate road ID was found. All 263 features had valid LineString geometry and populated current speed, typical speed, free-flow speed, congestion and last-hour bus-count fields. All met the requested minimum of three buses.

Each feature also carried a 24-hour typical-speed profile. Chennai had 1,309 null profile cells out of 6,000 (21.8%); Kamarajar had 83 out of 312 (26.6%). Missing profile values must remain missing and must not be imputed as zero.

The unweighted median of the returned current-speed features was 16.75 km/h for Chennai and 19.5 km/h for Kamarajar. These describe one snapshot's returned road features only. They are not truck speeds, route travel times or comparable port-wide traffic indices.

### Geography and coverage

- Chennai features were 245–4,994 m from the project reference point, with a median distance of 3,210 m.
- Kamarajar features were 4,250–4,906 m away, with a median distance of 4,514 m. All 13 were near the outside edge of the 5 km query radius.
- The 13 Kamarajar features formed a connected stop-name graph in the returned sample, but this does not prove connection to a port gate or freight use.
- Chennai reached the 250-feature cap, so the full result may be truncated.
- The Kamarajar reference longitude is on the eastern edge of the published Chennai city catalogue bbox, and its query circle extends beyond that extent.

**Interpretation:** The sample demonstrates MTC bus-road coverage near both project reference points. Evidence is stronger for broad nearby Chennai coverage than for Kamarajar port-approach coverage. Neither query establishes truck-route coverage.

### Freshness

Both speed responses reported the underlying source update at `2026-12-26T07:32:12Z`; retrieval was approximately `07:42:00Z`, a lag of about **9 minutes 48 seconds**. This is one snapshot, not a guaranteed refresh interval or service-level commitment.

Active-alert source freshness was approximately three minutes; alert-history source freshness was approximately 12 hours 21 minutes. These source-refresh timestamps are distinct from event start/end times.

### Police-alert results

| Alert query | Records |
|---|---:|
| Active alerts near Chennai Port | 0 |
| Active alerts near Kamarajar Port | 0 |
| 30-day history near Chennai Port | 1 |
| 30-day history near Kamarajar Port | 0 |

The one Chennai history record was a scheduled diversion with event start `2026-12-12T07:30:00Z` and end `2026-12-12T13:00:00Z`. Its mapped geometry was **4,799.9 m** from the Chennai reference point, only 0.1 m inside the 5 km radius. Treat it as a marginal spatial match, not a confirmed port-approach disruption. The response reported no next page. Raw alert text, IDs and source URLs were not saved.

The active-alert results are valid empty samples for the queried circles, not proof that Chennai has no traffic alerts. The 30-day sample does not establish a dependable port-alert signal.

### City-summary parser gap

The `/chennai` summary request returned HTTP 200 and 829 response bytes, but the probe's compact parser did not recognize the expected aggregate or freshness fields. The supplied `city_summary.json` is diagnostic parser output, not the original API response. The city-wide summary schema therefore remains unverified. This is a parser/data-capture gap, not an HTTP failure.

### Overall result and disposition

- **Retrieval:** PASS — 8/8 successful HTTP 200 JSON responses.
- **Bus-speed parsing:** PASS for all 263 returned features; no invalid LineString geometries or duplicate road IDs.
- **Coverage:** CONDITIONAL — Chennai reached the 250-feature cap; Kamarajar returned only 13 features near the outer radius and sits on the published catalogue boundary.
- **Freshness:** One observed sample was about 9 minutes 48 seconds old at retrieval; no refresh guarantee established.
- **Police alerts:** WEAK / CONDITIONAL — no active alerts, one marginally located historical Chennai record, and no Kamarajar history record.
- **City summary:** CONDITIONAL — HTTP 200, but expected summary fields were not captured by the parser.
- **Rights:** The service's own bus-speed measurements are stated to be CC BY 4.0 with attribution. Police-alert content remains separately rights-gated because it belongs to the source owners, not Reclaim.city.

**Final Stage C decision:** Retain Reclaim.city as a conditional source for MTC bus-speed context during comparative evaluation. Do not present it as private-car or truck traffic, and do not infer freight disruption from proximity alone. The eight-request live screen and 36/36 offline retest are complete. No repeat of either test is needed for this result; integration still depends on coverage suitability and the separate police-alert rights decision.

**Final test disposition:** v1.0.1 offline retest completed successfully: **36/36 passed**. The original single failure was an assertion-path defect in the test, not a production probe failure. The live retrieval used v1.0.0 and does not need to be repeated for the test/docstring-only correction.

# Stage C — Reclaim.city Chennai Traffic Feasibility Report

**Research date:** 2026-12-26  
**Research branch:** \`phase-2/source-feasibility\`  
**Portfolio item:** 4 of 15 — road traffic alternatives  
**Candidate:** Reclaim.city Traffic API  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu  
**Status:** Official documentation and current city catalogue reviewed; bounded probe v1.0.0 and 36 offline regression tests prepared; user-run retrieval pending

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

The offline suite contains **36 tests** and makes no network requests. It covers query parameters, separate port coordinates, the 30-day IST window, the eight-request plan, catalogue and bbox handling, JSON content types, freshness extraction, geometry distance calculations, bus-speed schema/quality/cap/missingness, expected road-ID deduplication, alert aggregation without raw-content retention, history pagination and CSV output.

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

**Current state:** \`DOCUMENTATION_VERIFIED; PROBE_V1.0.0_AND_36_OFFLINE_TESTS_PREPARED; USER_RUN_PENDING\`.

The assistant reviewed the official traffic documentation, OpenAPI endpoint definitions and current Chennai city catalogue while preparing this test. No bus-speed, active-alert or historical-alert endpoint was queried as part of the Stage C probe preparation. The user-run retrieval is pending. Reclaim.city remains a candidate, not an approved integration source.

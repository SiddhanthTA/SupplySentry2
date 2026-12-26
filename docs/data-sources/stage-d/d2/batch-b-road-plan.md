# D2-B — Road Source Batch Plan and Runbook

**Research branch:** `phase-2/source-feasibility`  
**Pilot:** Chennai Port and Kamarajar Port, evaluated separately.  
**Sources:** OpenStreetMap/Geofabrik, Reclaim.city Traffic API, Mappls World Traffic.  
**D2-B status:** Prepared for user-run validation. No source evaluation or D2 outcome is declared complete by this plan.

## 1. Objective and boundary

D2-B asks whether each road-related source adds a useful, practically obtainable signal to the project, with its real limitations made explicit. The three sources are not interchangeable:

- OSM/Geofabrik: static mapped road topology, road classes, tags and candidate port/facility features.
- Reclaim.city: observed movement of Chennai MTC buses on stop-to-stop roads, including bus stop and signal time. This is a traffic-context proxy, not freight-truck travel time.
- Mappls World: the prior tested responses returned estimated flow rather than measured road-segment traffic, and the incident endpoint had no provisioned feed in the tested areas.

This is individual-source evaluation only. Do not select the final road source set here. D3 will compare complementarity and overlap; D4 will make the final portfolio decision. No production connector, database table, agent, UI or dashboard is created.

## 2. Evidence already available and why the batch is bounded

| Source | Confirmed Stage C evidence entering D2-B | D2-B work |
|---|---|---|
| OSM/Geofabrik | Southern Zone PBF downloaded and integrity-verified; 288,514 highway ways touched the pilot bbox; 2,388,052/2,388,052 way-node references resolved; 274,961 vehicle-road-class candidates; HGV/access tags sparse | Reuse local Stage C summary and CSV files. Do not download or scan the PBF again. Analyze road attributes, asset candidates, road-class distribution and reference-point proximity. |
| Reclaim.city | Eight Stage C requests returned HTTP 200; 263 distinct road IDs (250 Chennai, 13 Kamarajar); Chennai's project-side 250-feature cap was reached; 36 Stage C offline tests passed; city summary parser did not retain the expected aggregate/freshness fields | Reuse the existing summary and `bus_speeds.csv`. Make one carefully bounded two-request follow-up at the documented default query limit to determine whether the earlier Chennai sample was truncated by the project's own 250-row cap. |
| Mappls World Traffic | Five Stage C requests returned HTTP 200; both areas returned 25 valid speed/location samples marked estimated; no road segment IDs or item timestamps; incident feed unavailable (`no_data`); Cache-Control absent on flow and incident responses; no response records saved | No repeat requests. Preserve the user-run terminal evidence as a clearly labelled evidence note and evaluate its incremental value and retention constraint. |

The only planned new provider activity is **two Reclaim.city bus-speed GETs**, one around each project reference point. OSM and Mappls are not re-probed because doing so would not resolve a material evidence gap. The Reclaim follow-up is justified by the prior local 250-feature cap and the provider's documented `limit` default of 5,000. The 5,000 value is not described as a provider maximum or a completeness guarantee. If a response contains exactly 5,000 features, completeness remains unknown because this probe does not paginate.

## 3. Official source documentation reviewed

### 3.1 OSM / Geofabrik

The existing Stage C extraction uses Geofabrik's public Southern Zone PBF, with a published extent file and MD5 sidecar. Geofabrik's public extracts omit contributor usernames, user IDs and changeset IDs, and the Southern Zone PBF is updated regularly. D2-B must use the locally retained, already-verified PBF-derived outputs; a new download would be redundant. [Geofabrik Southern Zone extract](https://download.geofabrik.de/asia/india/southern-zone/)

OpenStreetMap data is licensed under ODbL 1.0. Attribution to OpenStreetMap and its contributors is required. OSM states that adapted data may have share-alike obligations when distributed. The precise implications depend on what is built and distributed, so D2-B records the obligation for later project-output review rather than giving a legal conclusion. [OSM copyright and license](https://www.openstreetmap.org/copyright) · [OSM Foundation attribution guidance](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)

### 3.2 Reclaim.city

The confirmed REST resource is `GET https://api.reclaim.city/traffic/v1/chennai/speeds`. The official documentation describes one GeoJSON line per stop-to-stop road; last-hour speed is calculated from buses that crossed the road in the last hour, typical speed is based on historical hourly medians over the prior seven days, and free-flow speed is a 90th-percentile measure when enough hours are available. Bus stop and traffic signal delays are included. The documentation recommends `min_buses` of 3 or more for a firmer estimate, describes `profile=1` as providing a 24-value hourly profile, sets the radius limit at 5,000 m, and gives `limit` a default of 5,000. [Official Traffic API documentation](https://api.reclaim.city/docs/#traffic) · [Traffic OpenAPI](https://api.reclaim.city/traffic/v1/openapi.json)

The existing Stage C city-catalogue result places the Kamarajar reference longitude at the eastern edge of the advertised Chennai bbox; the 5 km query circle extends beyond that bbox. This is carried forward as a coverage caveat, not assumed to be a hard query cutoff. The returned local feature count must be interpreted with that geographic uncertainty visible.

The provider states that its own bus-speed measurements are CC BY 4.0 and may be saved/republished with attribution to the operator and Reclaim.city. Raw positions and police alerts are separate owner material. Therefore this follow-up requests only bus-speed observations; it does not call alert routes, request raw vehicle positions or persist police content. [Reclaim.city terms and fair-use section](https://api.reclaim.city/docs/)

The documentation describes traffic responses as cached for 30 seconds in the endpoint section and also includes a general read-cache note of 5 minutes. This discrepancy is not resolved here. The planned activity is a one-time two-request snapshot, not a polling loop; the script records the actual response cache header for each request.

### 3.3 Mappls World Traffic

The prior probe was for **Mappls World Platform**, not the separate Mappls India Maps SDK. Current API documentation says `/v1/live/traffic/flow` can return measured road speeds with Mappls road IDs when a measured feed is ingested, or `status=estimated` with `estimated=true` when only modelled typical-traffic samples are available. The incident endpoint distinguishes an unavailable/no-data feed from a live feed with an empty list. [Traffic flow API reference](https://developers.mappls.world/reference/op/get-live-traffic-flow) · [Traffic incidents API reference](https://developers.mappls.world/reference/op/get-live-incidents) · [Data availability](https://developers.mappls.world/reference/data-availability)

Mappls acceptable-use terms permit retaining an answer only for the duration of its `Cache-Control` header and prohibit storage beyond that period, redistribution of data, and using the data to build or improve another map, search or routing product. [Mappls acceptable-use terms](https://developers.mappls.world/docs/acceptable-use)

The existing Stage C test found no Cache-Control header on the flow/incident responses, so the existing data was not saved. The follow-up does not repeat these requests. The evidence will remain provisional and source-specific, and not a claim that the provider could never offer another permitted access arrangement.

## 4. D2-B collection plan: Reclaim.city only

The new script is `experiments/source-probes/stage-d/probe_reclaim_city_d2b.py`.

| Parameter | Chennai Port query | Kamarajar Port query |
|---|---|---|
| Endpoint | `GET /traffic/v1/chennai/speeds` | Same endpoint |
| Point | Existing Stage C project reference coordinate | Existing Stage C project reference coordinate |
| `when` | `now` | `now` |
| `radius` | 5,000 m | 5,000 m |
| `min_buses` | 3 | 3 |
| `profile` | 1 (hourly typical profile) | 1 (hourly typical profile) |
| `limit` | 5,000 (documented default) | 5,000 (documented default) |
| Requests | One GET | One GET |

Safety policy: sequential requests, 35-second timeout, 24 MiB response cap, 0.5-second pause, no automatic retries, no pagination, no database connection, no alert endpoint, no raw-position request. A 401, 403 or 429 stops the remaining request and is not bypassed. Plan mode makes zero requests. The live operation requires the explicit `--confirm-reclaim-bus-speed-terms` switch after reviewing the published terms.

The script validates the GeoJSON root and city, Feature/properties shape, LineString coordinates, road IDs, duplicate IDs, numeric attributes, 24-value hourly profiles, feature count and freshness metadata. A zero-feature response is labelled conditional because no road-speed coverage was demonstrated for that point/time. The script records the provider response headers and saves only bus-speed GeoJSON under the stated CC BY 4.0 terms, together with a compact run summary and file hash. All generated outputs remain under the ignored local `data/source-experiments/stage-d/` directory.

## 5. Offline analysis plan

The analyzer is `experiments/source-probes/stage-d/analyze_d2b_road.py`. It makes zero network requests, opens no database and does not read or rescan the PBF. It consumes the output products already created by Stage C and, when available, the new two-query Reclaim result.

### 5.1 OSM / Geofabrik checks

- Reconcile Stage C summary counts with the local road and asset CSV row counts.
- Count distinct OSM way IDs, duplicate IDs and vehicle-road-class candidates.
- Report highway class distribution and coverage of `name`, `ref`, `surface`, `smoothness`, `maxspeed`, `lanes`, `oneway`, `access`, `motor_vehicle`, `motorcar`, `hgv`, `bridge`, `tunnel` and `junction` tags.
- Report actual HGV tag values and missingness. Missing tags mean unknown, never unrestricted truck access.
- Summarize nearest recorded way-vertex distances and counts within 1/5/25 km of each project reference point. These are proximity screens, not port-gate connectivity.
- Count tagged facility candidates and target-name matches without treating those tags as authoritative port boundaries.

### 5.2 Reclaim.city Stage C and follow-up checks

- Retain per-port Stage C result counts, feature-cap indicators and available freshness/status metadata.
- Analyze the Stage C `bus_speeds.csv`: road IDs, overlap between the two query circles, port membership, distance to project reference points and distributions of current/typical/free-flow speed, congestion, bus observation count and road length.
- Analyze follow-up GeoJSON separately by port: feature and unique road-ID counts, valid line geometry, minimum line distance to project reference point, features within 1/5 km, median current bus speed and bus count, and whether the query limit was reached.
- Preserve alert status/count-only summaries from the already completed Stage C run. Police-alert text, IDs and source URLs are not copied into D2 output.
- Explicitly retain the distinction between observed MTC bus movement and freight-truck movement. A bus speed is not a freight speed, and a line within 5 km of a port point is not proof of gate access.
- Carry forward the Stage C catalogue bbox caveat: Kamarajar's reference longitude lies at the advertised Chennai bbox eastern edge, and its 5 km query circle extends beyond it. Do not claim complete geographic coverage of the whole circle.

### 5.3 Mappls World

The analyzer includes the existing Stage C terminal evidence as a labelled, manually supplied snapshot because no Mappls payload was saved. It retains the reported five HTTP 200 results, estimated flow sample counts, absent road IDs/item timestamps, unavailable incident feed, missing Cache-Control on flow/incident, and the interpretation `NO_MEASURED_TRAFFIC_IN_TESTED_PORT_AREAS`. It states that `unavailable`/`no_data` is not evidence of zero real-world incidents. The note preserves its provenance and is not represented as a newly revalidated response.

### 5.4 Output files

The analyzer writes to `data/source-experiments/stage-d/d2-b-road/run_<UTC timestamp>/`:

- `summary.json` — input paths, source-specific evidence/statuses, Mappls provenance, limitations and decision boundary.
- `source_evidence.csv` — compact source-level evidence status.
- `osm_road_classes.csv` — highway class counts.
- `osm_road_tag_coverage.csv` — populated/missing counts for each road tag.
- `reclaim_bus_speed_metrics.csv` — summary metrics from Stage C bus-speed CSV.
- `reclaim_alert_summary.csv` — count/status only; no alert text/IDs/URLs.
- `reclaim_expanded_speed_metrics.csv` — per-port results from the optional expanded follow-up.

Missing Stage C files are reported. The analyzer will not re-run probes or download data automatically. All run outputs are ignored by Git.

## 6. Offline tests

Two new test files are provided:

- `test_probe_reclaim_city_d2b.py` — request-plan count and scope, distinct pilot coordinates, query parameters, documented-limit semantics, malformed GeoJSON, city mismatch, missing/empty features, duplicate IDs, invalid coordinates/numeric values, 24-hour profile shape, cap marker, plan-mode zero requests and explicit live-use confirmation.
- `test_analyze_d2b_road.py` — numeric validation, OSM road-ID/tag/asset summary, proximity interpretation, Reclaim per-port/overlap/statistics, line geometry distances, expanded-query cap semantics, Mappls no-data semantics and end-to-end creation of offline output files without network/database use.

Fixtures in the tests are synthetic test fixtures only. They are not added to the project's real-world evidence and do not demonstrate real-world accuracy.

## 7. Commands (Windows PowerShell, repository root)

First pull the branch:

```powershell
git pull origin phase-2/source-feasibility
```

Run both offline test suites:

```powershell
py -3.12 .\experiments\source-probes\stage-d\test_probe_reclaim_city_d2b.py
py -3.12 .\experiments\source-probes\stage-d\test_analyze_d2b_road.py
```

Inspect the exact two-request plan without contacting Reclaim.city:

```powershell
py -3.12 .\experiments\source-probes\stage-d\probe_reclaim_city_d2b.py --show-plan
```

After reviewing the current provider terms and plan, run the bounded two-request follow-up:

```powershell
py -3.12 .\experiments\source-probes\stage-d\probe_reclaim_city_d2b.py --run-live --confirm-reclaim-bus-speed-terms
```

Inspect the offline analyzer input plan. It expects the existing Stage C OSM and Reclaim outputs; the expanded Reclaim files are optional until the preceding follow-up succeeds:

```powershell
py -3.12 .\experiments\source-probes\stage-d\analyze_d2b_road.py --show-plan
```

Then generate the D2-B offline analysis:

```powershell
py -3.12 .\experiments\source-probes\stage-d\analyze_d2b_road.py
```

If the Stage C artifacts are on another drive or in a manually moved directory, pass exact paths using `--osm-summary`, `--osm-roads`, `--osm-assets`, `--reclaim-summary` and `--reclaim-speeds`. The optional follow-up paths are `--reclaim-followup-summary`, `--chennai-followup-geojson` and `--kamarajar-followup-geojson`. Do not copy raw provider data into tracked source folders.

## 8. What to send back

Send:
1. Output of both offline test commands.
2. The Reclaim `--show-plan` output (or confirm no unexpected request/parameter differences).
3. The Reclaim live run's final terminal summary and its `summary.json` contents. The GeoJSON files may remain local; the analyzer reads them automatically from the run folder.
4. The analyzer `--show-plan` output and the final terminal summary. Include `summary.json` from the D2-B output folder. No need to paste every CSV unless a specific discrepancy appears.

A failed, blocked or partial request is still useful evidence. Do not rerun on 401/403/429, and do not infer empty traffic/incident conditions from an unavailable or incomplete response.

## 9. Decision boundary

D2-B is not finished when these scripts pass. The user-run evidence must be reviewed; then each of OSM, Reclaim.city and Mappls World receives an individual practical evaluation and a batch conclusion. Any source may remain conditional or be deferred if evidence/rights do not support a stronger outcome. D3 and D4 remain the only stages for selecting the final portfolio.
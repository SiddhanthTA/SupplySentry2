# D2-B — Road Source Individual Practical Evaluations

**Project:** SupplySentry2 — Multi-Agent Supply Chain Risk Monitoring and Decision Support System  
**Research branch:** `phase-2/source-feasibility`  
**Batch:** D2-B — Road  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu, assessed separately  
**Evidence run:** `20261226T150808Z` (offline analysis)  
**Reclaim.city follow-up:** `20261226T150749Z`  
**Evaluation status:** Completed from user-supplied Stage C/D2-B evidence and artifacts  
**Decision boundary:** Individual-source D2 outcomes only. D3/D4 portfolio selection is not made here.

## 1. Executive result

| Source | D2-B outcome | What it contributes | Main limitation |
|---|---|---|---|
| OpenStreetMap / Geofabrik | **Core candidate — static road reference** | Broad pilot-area road geometry, classes, tags and candidate facilities; reusable as the mapped road-network layer | Sparse vehicle/HGV restrictions; proximity is not port-gate connectivity; not traffic or freight movement |
| Reclaim.city Traffic API | **Supporting candidate — conditional contextual signal** | Observed MTC bus speeds on stop-to-stop road lines, with typical profiles and freshness metadata | Bus movement is not freight-truck movement; Kamarajar has only 14 features, all near the outer edge of the 5 km query circle |
| Mappls World Traffic | **Deferred — retain as a future conditional option** | Estimated speed/location samples were returned in the prior Stage C test | No measured segment-level feed shown, no segment IDs or item timestamps, incident feed unavailable, and no Cache-Control on tested flow/incident responses |

The most defensible D2-B road evidence set is therefore **OSM as the static network reference, with Reclaim.city as an optional observed-bus-traffic context layer**. Mappls is not promoted for the current prototype. This is not the final project-wide source portfolio; D3 must still test cross-source complementarity and D4 must select the final set.

## 2. Evidence and validation record

### 2.1 User-run tests and execution

The user ran the following commands with Python 3.12:

- `test_probe_reclaim_city_d2b.py`: **19 tests passed**.
- `test_analyze_d2b_road.py`: **12 tests passed**.
- Total: **31/31 tests passed**.

The terminal output shows the analyzer completed with:
- Network requests: **0**
- Database connections: **0**
- OSM road rows: **288,514**
- OSM vehicle-road-class candidate rows: **274,961**
- Reclaim Stage C bus-speed rows: **263**, with **263 unique road IDs**
- Reclaim expanded follow-up: **ANALYZED**
- Missing required input groups: **0**

The Reclaim follow-up made exactly two sequential GET requests and received HTTP 200 for both. The plan-mode output made zero network requests. No Mappls or OSM repeat requests were made.

### 2.2 Reclaim.city follow-up integrity

Run ID: `20261226T150749Z`

| Field | Chennai Port | Kamarajar Port |
|---|---:|---:|
| HTTP status | 200 | 200 |
| GeoJSON features | 524 | 14 |
| Unique road IDs | 524 | 14 |
| Invalid/missing LineStrings | 0 | 0 |
| Duplicate road IDs | 0 | 0 |
| 5,000 query limit reached | No | No |
| Features within 1 km of project reference | 34 | 0 |
| Features within 5 km of project reference | 524 | 14 |
| Nearest LineString distance to reference | 245.36 m | 4,250.05 m |
| Median LineString distance to reference | 3,163.81 m | 4,513.57 m |
| Median current bus speed | 15.70 km/h | 26.75 km/h |
| Median buses observed in last hour | 9 | 5 |

Both responses reported 524 and 14 features respectively, matching the parsed Feature counts. Every feature had a valid LineString, a unique road ID, and valid numeric fields; every hourly typical-speed profile contained 24 values. Neither response reached the configured query limit. The provider's documented `limit=5000` is a default, not a known hard maximum or completeness guarantee.

Both responses included `Cache-Control: public, max-age=30`. The reported `source_updated` timestamp was 467 seconds (7 minutes 47 seconds) before the `fetched` timestamp. Treat this as the freshness of this particular retrieval, not as a permanent service-level guarantee.

The GeoJSON files were independently inspected. They contain 524 Chennai and 14 Kamarajar LineStrings with road IDs and stop names. The geometry is road-level bus movement context, not truck-route geometry or a port access certification.

### 2.3 Reclaim.city source semantics

The provider documentation describes:
- One GeoJSON LineString per stop-to-stop road.
- `speed_kmph_now` based on buses that crossed the road in the last hour.
- `speed_kmph_typical` based on historical hourly medians over the previous seven days.
- `free_flow_kmph` as a 90th-percentile hourly-median measure when enough hourly data exists.
- Bus stops and traffic signals are included in the measured bus time.
- `min_buses=3` is recommended for a firmer estimate.
- `profile=1` adds the 24-hour typical profile.
- The Traffic API documents a radius up to 5,000 m and a default limit of 5,000.

Source: [Reclaim.city Traffic API documentation](https://api.reclaim.city/docs/#traffic) and [Traffic OpenAPI](https://api.reclaim.city/traffic/v1/openapi.json).

The provider states that its own bus-speed measurements are CC BY 4.0 and may be saved/republished with credit. Raw vehicle positions and police alerts are separate owner material and were not requested or persisted in this follow-up. Attribution and the exact terms must be carried into any future use. Source: [Reclaim.city terms and fair-use section](https://api.reclaim.city/docs/).

## 3. Individual source evaluation

## 3.1 OpenStreetMap / Geofabrik

**Outcome: Core candidate — static road reference.**

### Evidence

The already-downloaded Southern Zone PBF was 562,319,715 bytes (536.27 MiB). The PBF and its MD5 sidecar were retrieved successfully in Stage C. The extract's published extent included both pilot port reference points. The Stage C run parsed a pilot bounding box of longitude 79–82 and latitude 12–14.

| Measure | Result |
|---|---:|
| Highway ways touching pilot bbox | 288,514 |
| Unique OSM way IDs in road CSV | 288,514 |
| Duplicate OSM way IDs | 0 |
| Way-node references in local ways | 2,388,052 |
| References with valid node locations | 2,388,052 |
| Missing node locations | 0 |
| Analyzer-defined vehicle-road-class candidate rows | 274,961 |
| Asset CSV rows | 2,089 |
| Asset-tag candidates | 88 |

The largest road classes were residential (185,026 ways), service (33,266), unclassified (28,613), tertiary (10,237), primary (4,301), secondary (3,924), living_street (3,755), and trunk (2,985). The inventory is broad and useful, but it includes many road types that should not automatically be treated as suitable for heavy vehicles.

### Attribute coverage and HGV limitation

| Tag | Non-empty ways | Share of 288,514 |
|---|---:|---:|
| `name` | 28,139 | 9.75% |
| `maxspeed` | 2,596 | 0.90% |
| `access` | 24,032 | 8.33% |
| `motor_vehicle` | 912 | 0.32% |
| `motorcar` | 135 | 0.05% |
| `hgv` | 2 | 0.0007% |

The only recorded HGV values in the analyzed set were `hgv=no` on two ways. There is effectively no positive HGV-access coverage in this sample. Missing `hgv`, `access`, or `motor_vehicle` tags mean **unknown**, not unrestricted access. The 274,961 candidate count is a screening output, not a count of verified freight-legal roads.

### Port proximity

The Stage C screen measured distance to the nearest recorded way vertex, not distance to a verified port gate:

- Chennai Port: nearest recorded way vertex 0.025 km; 6,612 ways had a vertex within 5 km.
- Kamarajar Port: nearest recorded way vertex 0.646 km; 604 ways had a vertex within 5 km.

These values demonstrate mapped-road presence near the project reference points. They do not establish gate connectivity, road legality, truck access, or that a road serves port freight. The node-degree screen is based on OSM way membership and is not a complete routable graph or proof of at-grade junction connectivity.

### Usefulness and practical assessment

OSM/Geofabrik is the strongest road-network foundation in this batch:
- It supplies static road geometry and road classifications across the pilot region.
- It has no per-query traffic API dependency once the extract is acquired.
- It can support road-network context, geographic matching candidates, asset discovery and later routing feasibility work.
- It can provide the static spatial frame against which separate dynamic signals may eventually be located.

It does **not** provide current congestion, travel times, actual truck movements, port-gate access, or historical traffic. It must not be described as a complete freight-vehicle graph without additional restrictions, gate data and topology validation.

### Freshness and licensing

The PBF response's HTTP Last-Modified header was 24 December 2026. The recorded provider-page metadata did not expose an exact OSM data cutoff or extract timestamp, so the Last-Modified header must not be treated as an exact observation time for every mapped feature. OSM is a changing community-maintained map snapshot, not a historical time series.

OSM data is licensed under ODbL 1.0. Attribution is required, and distributing an adapted/derived database may trigger share-alike obligations. The precise implications depend on the actual use and distribution model; this evaluation does not give a legal interpretation. Preserve attribution and review the licence before distributing derived data. Sources: [OSM copyright and licence](https://www.openstreetmap.org/copyright) and [OSM attribution guidance](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines).

### D2 conclusion

**Keep as a Core candidate for the static road-reference layer.** Its geographic coverage and resolved geometry make it useful despite sparse HGV/access attributes. Its role must remain static network context; heavy-vehicle eligibility and port-gate connectivity are unresolved data gaps.

## 3.2 Reclaim.city Traffic API

**Outcome: Supporting candidate — conditional contextual signal.**

### Evidence and quality

The original Stage C run returned 263 unique road IDs: 250 in the Chennai query and 13 in the Kamarajar query. The Chennai result had reached the project's own 250-feature cap, so its completeness was unknown. The D2-B follow-up removed that project-side cap as a concern for this retrieval: it returned 524 Chennai features and 14 Kamarajar features, and neither reached the configured 5,000 limit.

All 538 follow-up features had valid LineString geometry and unique road IDs. Numeric attributes were present and valid, and all hourly profiles had 24 values. The response included source-updated and fetched timestamps, with an observed source age of 7 minutes 47 seconds at fetch time.

### Geography: Chennai and Kamarajar must not be conflated

**Chennai:** 524 features were returned within the 5 km query radius. Thirty-four feature lines were within 1 km of the project reference point, while all 524 were within 5 km. The nearest line was approximately 245 m from the reference point. This is useful local bus-road coverage around the Chennai reference point, but it does not prove the lines connect to the port gate or carry freight.

**Kamarajar:** Only 14 features were returned. None was within 1 km of the reference point. The nearest line was approximately 4.25 km away, and the median line distance was approximately 4.51 km. All 14 were within the 5 km query radius, so the result is concentrated near the outer edge of that radius. The Stage C city catalogue bbox ended at or near the Kamarajar reference longitude, and the 5 km query circle extends beyond the advertised bbox. Therefore the result is weak evidence of local coverage and cannot establish complete coverage around Kamarajar.

The 524 Chennai features and 14 Kamarajar features must not be pooled into one coverage statistic or treated as comparable samples.

### Signal meaning and project usefulness

The API measures MTC bus speeds on stop-to-stop road lines. Its current speed is based on buses that crossed each road in the last hour; its typical profile is based on historical hourly medians. These are observations of bus movement, not freight-truck or car speeds. They include time at bus stops and signals.

The data can contribute:
- A contextual indicator of observed urban road movement.
- A rough view of whether bus-served roads are moving more slowly than their typical baseline.
- A geographic layer for selected Chennai-area roads, subject to the weak Kamarajar sample.
- A possible external context signal to compare with independently labelled synthetic freight scenarios.

It cannot establish:
- Truck speed, truck travel time or freight delay.
- Port-gate queue length or access.
- Road conditions on routes not served by MTC buses.
- A reliable Kamarajar-wide traffic picture from only 14 features.
- A historical time series from this single follow-up snapshot.

Do not convert bus speeds into truck speeds or use them as a numerical truck-speed proxy without a separate validation study. Synthetic freight scenarios may be used to test agent workflows, but must be labelled synthetic and must not be presented as real traffic evidence.

### Access, usage and retention

The current provider documentation states that the provider's own bus-speed measurements are CC BY 4.0 and may be saved and republished with attribution. This is materially more practical for a prototype than the separate police-alert or raw-position materials, which were not requested in D2-B. The actual responses carried `Cache-Control: public, max-age=30`; the observed source-updated time was 7 minutes 47 seconds before fetch. Respect the provider's terms, attribution and fair-use guidance; do not turn the prototype into a high-frequency polling service. The provider documents a 120 requests/minute traffic limit and advises against polling faster than its cache interval.

### D2 conclusion

**Keep as a Supporting candidate, with a strict contextual-only role.** Chennai has a useful sample of observed MTC bus-road movement. Kamarajar coverage is thin and near the outer edge of the query circle. The source can complement OSM's static map with a dynamic bus-observation layer, but a spatial join to OSM road ways has not been demonstrated and no freight-specific traffic signal is available.

## 3.3 Mappls World Traffic

**Outcome: Deferred — retain as a future conditional option.**

### Evidence

This evaluation uses the user's prior Stage C terminal evidence from 26 December 2026, not a new D2-B request and not a payload independently replayed by the D2-B analyzer.

- Five Stage C requests returned HTTP 200.
- Coverage catalogue reported `traffic.speeds` status `estimated`; `updatedAt` and bounds were absent in the captured response.
- Chennai flow returned 25 valid speed/location samples, provider status `estimated`.
- Kamarajar flow returned 25 valid speed/location samples, provider status `estimated`.
- No road-segment IDs or item timestamps were present in either sample.
- Incident provider status was `unavailable`, reason `no_data`, with zero returned items. This is **NO_INCIDENT_FEED**, not proof that no real incidents existed.
- Cache-Control was absent on both flow and incident responses. No response or derived records were saved.

### Usefulness and limitations

Estimated speed/location samples may have some contextual value, but this test did not demonstrate measured, timestamped, segment-identifiable traffic for either pilot area. Without road-segment identifiers, matching and deduplication are uncertain. Without item timestamps or a reliable update marker, the age and temporal meaning of individual samples are unclear. The incident response was unavailable and contributes no incident evidence.

The official flow endpoint reference states that `estimated=true` with `status=estimated` means the samples come from the typical-traffic model, not a measurement; it also states that the route sets no `Cache-Control` header and should be treated as not cacheable. The acceptable-use terms permit keeping an answer only for the period specified by its `Cache-Control` header and prohibit storing answers beyond that period. The tested responses also had no such header. Therefore the sample may be useful only as a clearly labelled, transient estimate if the provider terms permit that display, not as a persisted or historical signal. Do not save or persist Mappls payloads based on this test. A different written access arrangement or an explicitly cacheable response could change the assessment. Sources: [Mappls traffic flow API reference](https://developers.mappls.world/reference/op/get-live-traffic-flow) and [Mappls acceptable-use terms](https://developers.mappls.world/docs/acceptable-use).

Sources already recorded in the D2-B plan: [Mappls traffic flow API](https://developers.mappls.world/reference/op/get-live-traffic-flow), [Mappls traffic incidents API](https://developers.mappls.world/reference/op/get-live-incidents), [Mappls data availability](https://developers.mappls.world/reference/data-availability), and [Mappls acceptable-use terms](https://developers.mappls.world/docs/acceptable-use).

### D2 conclusion

**Defer for the current prototype.** Do not discard the provider permanently: revisit only if Mappls clarifies permitted retention/access and supplies a useful timestamped, road-identifiable signal or an explicit licence for the intended use. No new requests are justified by the present evidence.

## 4. Batch-level assessment and gaps

### Complementary roles

- **OSM/Geofabrik** supplies the static mapped road-network frame.
- **Reclaim.city** supplies a limited, dynamic observation of MTC bus movement on selected stop-to-stop roads.
- **Mappls** did not demonstrate a sufficiently identifiable and retainable traffic signal in the tested areas.

OSM and Reclaim.city are potentially complementary, but a successful data join has not been proven. Reclaim's road IDs are provider-specific; they are not OSM way IDs. A future spatial matching experiment would need to test geometry overlap, direction, segmentation differences and ambiguity before claiming that a Reclaim speed is attached to a particular OSM way.

### Remaining road-mode gaps

1. **Freight-specific movement:** No source in this batch supplies verified truck speeds, truck travel times or freight vehicle trajectories.
2. **Port-gate access:** Neither road proximity nor bus-road geometry proves legal or operational access to a port gate.
3. **HGV restrictions:** OSM's HGV tag coverage is extremely sparse; missing tags are unknown.
4. **Kamarajar traffic coverage:** Reclaim returned only 14 bus-road features, none within 1 km of the project reference point.
5. **Dynamic road incidents:** Mappls did not provide an available incident feed in the tested areas. Reclaim alert evidence remains source-owner-dependent and is not promoted here as a freely reusable incident dataset.
6. **Cross-source matching:** No validated Reclaim-to-OSM road-segment linkage exists.
7. **Historical road traffic:** Reclaim's seven-day typical profile is a baseline, not a long historical archive. OSM is a map snapshot, not traffic history.

### Synthetic augmentation

Synthetic freight events, truck movements and road-delay scenarios are appropriate for testing agent logic where real freight-specific observations are unavailable. They must:
- Be marked synthetic at record and dataset level.
- Preserve scenario assumptions and generation provenance.
- Never be mixed into real-source counts or reported as observed evidence.
- Avoid presenting bus-speed observations as measured truck speeds.
- Be used to test workflow behaviour, not to claim real-world predictive accuracy.

## 5. D2-B final disposition

| Source | Disposition | Permitted role in the research baseline | Revisit condition |
|---|---|---|---|
| OSM / Geofabrik | **Core candidate** | Static mapped road reference, classes, geometry and candidate asset context | Validate gate connectivity, graph topology and truck restrictions before freight-routing claims |
| Reclaim.city | **Supporting candidate** | Observed MTC bus-speed context, separately labelled by port and with freshness/coverage metadata | Improve Kamarajar coverage; validate road matching; preserve bus-versus-truck distinction |
| Mappls World Traffic | **Deferred** | Evidence note only; no persisted traffic data from this test | Written retention/access clarification and useful timestamped, road-identifiable responses |

## 6. Stage and decision boundaries

- D2-B is complete as an **individual practical evaluation batch**.
- D2-B does not select the final road-source combination.
- D2-C (Air) and D2-D (Cross-mode/supporting) remain to be evaluated.
- D3 must assess source overlap, complementarity and combined gaps across all evaluated modes.
- D4 must select the final portfolio.
- D5 remains deferred.
- Stage C is not formally closed by this D2-B completion.
- No production connectors, database tables, agents, frontend features or routing engine are authorized by this evaluation.

## 7. Evidence files reviewed

User-supplied evidence reviewed for this evaluation:
- D2-B terminal output containing both test suites, Reclaim plan/live summary, analyzer plan and analyzer completion.
- Reclaim follow-up `summary.json`.
- D2-B offline analyzer `summary.json`.
- Chennai and Kamarajar Reclaim follow-up GeoJSON files.
- `osm_road_classes.csv`.
- `osm_road_tag_coverage.csv`.
- `reclaim_bus_speed_metrics.csv`.
- `reclaim_alert_summary.csv`.
- `reclaim_expanded_speed_metrics.csv`.
- `source_evidence.csv`.

The Mappls portion remains explicitly based on the earlier user-supplied Stage C terminal evidence, as recorded in the analyzer summary. No missing payloads or unperformed requests are represented as newly tested.

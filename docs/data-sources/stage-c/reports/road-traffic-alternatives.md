# Road Traffic Data Alternatives — Stage C Research Report

**Research date:** 2026-12-26  
**Branch:** `phase-2/source-feasibility`  
**Pilot:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Decision:** **TomTom deselected. Reclaim.city remains a conditional MTC bus-speed proxy after its completed bounded screen. Mappls World is a conditional estimated-traffic context candidate, not a measured-live source; its bounded test is complete but data-use rights remain open. ArcGIS is permission-gated. Retain OSM/GCC as road-network references and Chennai trajectories for offline research only.**  
**Stage status:** Reclaim.city bounded live probe completed 8/8 HTTP 200 and v1.0.1 offline retest passed 36/36; it remains a conditional MTC bus-speed proxy. Mappls World offline tests passed 18/18 and the replacement-key live probe completed 5/5 HTTP 200; estimated flow was returned for both port areas, incidents were unavailable, and rights for flow/incident processing and retention remain unresolved. ArcGIS offline tests passed 14/14; no live request was made because written permission and analytical-use rights remain unresolved.

---

## 1. Executive decision

TomTom should no longer be pursued for this project. The real-time Orbis v2 Incident Details request returned HTTP 401 in two independent clients. That establishes rejection of the tested request, but not the exact cause. The separate Traffic Stats API and Traffic Stats Batch products have documented evaluation pathways, but neither was accessed by this project. On 2026-12-26 the user successfully ran all 13 Batch inventory offline tests and displayed the no-network plan, but no Batch inventory request, file download or Avro parse was performed.

The decision to stop is broader than the 401: TomTom would add further account/product troubleshooting, evaluation conditions, uncertain Chennai corridor coverage and unresolved downstream rights. The project does not need to continue down that path when there are public-interest alternatives worth testing. This is a project-fit decision; it is **not** a claim that every TomTom product is paid-only.

The alternative research identifies a more useful combination than another single commercial traffic API:

1. **Reclaim.city Traffic API — first alternative to validate.** Its documentation explicitly lists Chennai traffic-police alerts and MTC bus-derived road speeds. It is keyless and described as free. Bus-speed aggregates are licensed CC BY 4.0 by the service; raw bus positions and police alerts remain subject to the operator/police terms. The bus speed is a road proxy, not a measurement of every vehicle or freight truck.
2. **Chennai road geometry — use the existing OSM/Geofabrik reference layer and compare the GCC road-centerline KML.** These are network/reference data, not traffic measurements.
3. **Chennai vehicle-trajectory datasets — use for offline model development and validation only.** The SPT drone dataset and the earlier Chennai mixed-traffic trajectory dataset provide locally relevant heterogeneous-traffic evidence, but neither represents current traffic on the port approaches.
4. **IHMCL ATCC survey — keep as a targeted access enquiry.** Its official programme describes seven-day class-based traffic counts at thousands of National Highway locations, twice annually. Public documentation does not expose a downloadable dataset or establish that relevant Chennai port-approach locations are included.
5. **PeMS datasets — optional external benchmark only.** These provide well-known five-minute traffic-speed series, but their sensors are in California and cannot establish Chennai conditions.

Do not fill the gap by copying arbitrary Kaggle/GitHub uploads into the application. Use original/public-authority or research-publisher sources with identifiable methodology, citation and licence. A dataset being downloadable is not sufficient evidence of permission to redistribute or operate it.

## 2. TomTom final evidence and decision

### 2.1 Real-time Traffic API

- The Orbis v2 Incident Details request returned HTTP 401 in the bounded probe.
- An independent one-request Python `requests` diagnostic returned HTTP 401 with the same authentication message.
- The environment variable was confirmed loaded by the user. The exact entitlement/configuration cause was not established.
- The original probe stopped after the incident request. Neither of the two planned Maps v4 Flow Segment Data requests was made.
- The project must not describe the test as proof that Chennai data is absent, that the key is invalid, or that all TomTom APIs require payment.

**Decision: DESELECT.** No further real-time calls, key rotation, billing changes or account troubleshooting are planned.

### 2.2 Historical Traffic Stats API and Batch

Official documentation describes historical route/area statistics and a separate Batch product. India appears in the published Traffic Stats market list from 2015, but the country page warns that coverage may be limited to selected cities. Chennai, Chennai Port and Kamarajar/Ennore approach-road segment coverage was not established.

The Traffic Stats API documentation describes a 30-day evaluation. Batch documentation describes a 60-day evaluation with sample data, and says that its product-specific evaluation does not require an evaluation agreement or manual provisioning. Those statements do not establish every account's payment-card flow or downstream rights for academic publication, public demos, derived data, long-term storage or redistribution.

Project evidence on 2026-12-26:
- User-run offline Batch suite: **13/13 tests passed**.
- `--show-plan`: produced an inventory-only plan capped at two sequential Azure List Blobs requests, one for `segmentsV6/` and one for `all/`.
- Plan mode made **zero network requests**.
- No account activation, inventory request, sample download, Avro parsing or Chennai geography check occurred.

The passing tests validate the local probe's input validation, Azure XML parser, classification/matching logic and request cap. They do not validate TomTom service availability, access rights, delivered data or coverage.

**Decision: DESELECT.** Do not activate the Batch evaluation or run the prepared inventory probe. Keep the script and tests only as an audit trail; they are not a next action.

### 2.3 What remains useful from the TomTom research

The documentation review established that historical segment-speed statistics can be analytically useful in principle. It also identified good data-quality practices that remain applicable to other providers:
- distinguish observed speed from free-flow or typical speed;
- preserve hour, timezone, map version and road-segment identity;
- do not convert a missing segment-hour into zero speed or a closure;
- validate actual geometry instead of interpreting storage tile IDs as locations;
- require coverage evidence for Chennai Port and Kamarajar separately;
- distinguish historical baseline from current disruption.

The detailed product/field notes remain in [TomTom Traffic Stage C report](tomtom-traffic.md).

---

## 3. Alternative A — Reclaim.city Traffic API

**Assessment:** Highest-priority alternative for a Chennai road-condition feed. Documentation candidate only; no Stage C API request has yet been made.

Official API documentation: [Reclaim.city public APIs](https://api.reclaim.city/docs/) — traffic section and [usage/terms](https://api.reclaim.city/docs/#limits-and-fair-use).

### 3.1 Chennai coverage described by the provider

The documentation lists the following for Chennai:
- **Police alerts:** Greater Chennai Traffic Police, including its `@ChennaiTraffic` posts.
- **Observed bus speeds:** MTC buses.
- **Official congestion places:** none listed for Chennai in the current city table.

The alert-history section says Chennai history begins in **July 2026**. The API documents active alerts, history, nearby events and stop-to-stop road speeds. The service describes the alert source as police publications and its own place-matching process.

This is more geographically relevant than a California benchmark, but the existence of a city-level feed does not prove that an MTC bus traverses the specific approaches to Chennai Port and Kamarajar Port. Each port corridor must be checked separately.

### 3.2 Bus-speed semantics

The documented `/{city}/speeds` response is GeoJSON with one line per stop-to-stop road. It provides:
- median speed from buses that crossed the road in the last hour;
- typical speed for the chosen hour, based on the recent seven-day window;
- a free-flow reference defined as the 90th percentile of hourly medians, when at least six hours are known;
- a congestion ratio defined by the service as `1 - speed / free_flow`;
- the number of buses observed in the last hour.

The endpoint allows a `min_buses` filter; the documentation recommends three or more buses for a firmer number. A single bus observation is explicitly possible and is weak evidence. The measurements include dwell time at stops and waiting at signals, so they are not equivalent to private-car or freight-truck speed.

The service documents the city-wide speed summary as the median of buses and describes a road with one bus in an hour as one observation. The report must preserve that denominator and not label bus-speed observations as general vehicle speed or truck travel time.

### 3.3 Alert semantics and uncertainty

The alert feed includes events such as breakdowns, crashes, diversions, closures, waterlogging, events and processions. Alert history is paginated and supports date, type, route and geographic filters.

Important limitation: the service reads what the police publish and then places alerts on a map through its own matching. The documentation warns that a place can be wrong when a post is vague and alerts without a clear place are omitted. This is an enriched/derived representation of a police communication, not a verified sensor report or authoritative road-closure feed. Preserve the original post/source reference and mark geocoding confidence/uncertainty.

### 3.4 Cost, limits and terms

The provider documentation says:
- no API key or sign-up is required for public reads;
- the Traffic group is limited to 120 requests/minute/IP;
- answers are cached for 30 seconds, and place/history responses for five minutes;
- this is a small public-interest service running on one server; bulk extracts or sustained high volume should be discussed with the operator instead of scraped;
- use of the service's live bus-speed data is free, including in commercial apps;
- the service's own bus-speed measurements are under **CC BY 4.0**, and may be saved and republished with credit;
- raw bus positions and police alerts belong to the transit operators and police, and are **not licensed by Reclaim.city on their behalf**. Permission should be sought before storing, republishing or selling those raw/source-owned data.

The bus-speed licence is promising for the project's use. It does not grant rights to the underlying raw AVL positions or police content. Confirm exact attribution and permitted retention/display for each signal before implementation. Respect cache headers and do not poll in a tight loop; contact the operator before higher-volume use.

### 3.5 Bounded Stage C validation package prepared

The current user-run package is committed on `phase-2/source-feasibility`:

- Probe: `experiments/source-probes/stage-c/probe_reclaim_city_traffic.py`
- Offline tests: `experiments/source-probes/stage-c/test_reclaim_city_traffic.py` (36 tests)
- Detailed experiment report: [Reclaim.city Stage C report](reports/reclaim-city-traffic.md)

The probe makes at most eight sequential GET requests:
1. Read the city catalogue once and verify Chennai dataset flags and published bbox.
2. Read the Chennai summary once for aggregate counts and source freshness.
3–4. Read current bus-speed GeoJSON separately within 5 km of Chennai Port and Kamarajar Port using `when=now`, `min_buses=3` and `profile=1`.
5–6. Read active police alerts separately within each port circle.
7–8. Read the first page of the preceding 30 inclusive IST calendar dates of placed police alerts separately for each port.

It checks response status/content type/size/cache metadata, JSON/GeoJSON schema, road LineString geometry, IDs, stop endpoints, units, current/typical/free-flow speeds, bus count, 24-hour typical profile, freshness, missingness, duplicates, radius and feature cap. Alert data are checked for feature geometry, type/kind/status, severity, start/end ordering, place/source presence, freshness and history pagination.

The probe saves bus-speed GeoJSON with the required CC BY 4.0 attribution. Police alerts are analysed in memory only: raw alert bodies, IDs, text and source-post URLs are not saved. It does not query official congestion hotspots or cameras because Chennai's city catalogue marks those datasets unavailable.

**Geography caveat:** The published Chennai bbox is `[79.95, 12.75, 80.35, 13.35]`. The Kamarajar Port project reference longitude is exactly `80.35`, on the eastern bbox edge; the 5 km circle extends beyond the published catalogue extent. The probe flags this explicitly. An empty Kamarajar result must be interpreted in light of this boundary.

Run the tests, plan and live probe from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\test_reclaim_city_traffic.py
py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py --show-plan
py -3.12 .\experiments\source-probes\stage-c\probe_reclaim_city_traffic.py
~~~

The offline tests and plan mode make no network requests. The live run uses no API key/account, retries, pagination, paid access or database changes. It stops on access/rate-limit responses. Keep generated output local under `data/source-experiments/stage-c/reclaim-city-traffic/`; do not commit it. Share the complete terminal output, `summary.json` and `bus_speeds.csv` if produced for review.

The package was user-run as `20261226T074158Z`. All eight requests returned HTTP 200. The speed queries returned 250 Chennai Port and 13 Kamarajar Port valid LineStrings (263 unique road IDs); Chennai reached the 250-feature cap. Both active-alert queries were empty; the 30-day history returned one Chennai scheduled diversion with geometry 4,799.9 m from the Chennai Port reference point and no Kamarajar record. The `/chennai` summary endpoint returned 200 but its fields were not recognized by the compact parser. The retrieval/parser screen therefore passes for the returned sample, while completeness, currentness and port-corridor usefulness remain conditional. The first offline test run produced 35 passes and one assertion error caused by an incorrect test reference to the plan dictionary; v1.0.1 fixes it and removes a non-fatal docstring warning. Rerun only the offline suite; do not repeat live retrieval. A city-wide median is not a substitute for corridor coverage.

---

## 4. Alternative B — Chennai SPT drone-based trajectory dataset

**Assessment:** High-value local research dataset for offline modelling; not a corridor monitoring source.

Sources:
- [SPT project site](https://www.chennaitrafficdata.com/)
- [Dataset description and variables](https://www.chennaitrafficdata.com/about-our-data)
- [Researcher dataset page](https://shashankrajput-iitk.github.io/datasets/)
- [SPT paper, Transportation Research Part C, volume 182, article 105431](https://doi.org/10.1016/j.trc.2025.105431)

The research describes a drone-based trajectory dataset for heterogeneous/disordered traffic in Chennai. The project site says six UAVs collected traffic video over a 560-metre road section at an altitude of 65 metres. Vehicle trajectories were extracted using georegistration, video stabilisation/stitching, YOLOv5 detection/classification and tracking, followed by smoothing. The researcher page describes approximately **59 hours** of drone recordings and spatial vehicle trajectories.

The public data description identifies fields including:
- timestamp per vehicle;
- vehicle identifier and class (two-wheeler, car, three-wheeler, light commercial vehicle and heavy commercial vehicle);
- vehicle length and width;
- longitudinal/lateral position;
- longitudinal/lateral speed and acceleration.

This is unusually relevant to Indian heterogeneous traffic, and it is much more informative for vehicle behaviour than generic traffic-speed benchmark arrays.

**Limitations and gates:**
- The 560-metre collection section is not shown to be a Chennai Port or Kamarajar approach road.
- It is a finite research capture, not a continuously updated traffic feed.
- The published landing page describes the data fields and access route, but the access page uses an embedded/custom element; a full file manifest, sampling interval, collection dates, geographic coordinates and machine-readable licence were not confirmed in this review.
- The paper's data-availability statement points to the project website and the project asks users to cite the paper. A citation request is not by itself a licence grant.

**Recommended use:** inspect the dataset for offline model development, heterogeneous vehicle classification/trajectory features and traffic-flow calibration after confirming direct download, data dictionary, exact collection metadata and reuse terms. Do not use it to claim current traffic conditions, port-corridor coverage or real-time disruption detection.

---

## 5. Alternative C — Earlier Chennai mixed-traffic trajectory data

**Assessment:** Useful, small local reference sample with a clearer direct download path; too short for a production historical baseline.

Sources:
- [Technion mixed-traffic trajectory data page](https://toledo.net.technion.ac.il/mixed-traffic-trajectory-data/)
- [Original 2015 paper](https://doi.org/10.3141/2491-01)
- [Reconstructed Chennai trajectory dataset, Zenodo DOI 10.5281/zenodo.18341896](https://doi.org/10.5281/zenodo.18341896)

The original Technion page says the data were collected in Chennai and are split into two CSV files plus a data-description file:
- Part 1: 2:45–3:00 PM.
- Part 2: 3:00–3:15 PM.

The 2015 paper describes a six-lane divided urban arterial midblock section at Maraimalai Adigalar Bridge, Saidapet, Chennai. The trajectories were extracted from video and processed to obtain continuous position, speed and acceleration functions. It is a real Chennai mixed-traffic sample, but only covers a short time window and one local road section.

A reconstructed version was deposited in Zenodo in January 2026. The indexed dataset-catalog record describes a multi-step filtering process to reduce measurement error in speed, acceleration and inter-vehicle spacing, and lists a **CC BY 4.0** rights statement for that reconstructed deposit. Treat the licence as applying to that deposited version, not automatically to every copy of the original Technion files. Verify the actual Zenodo files and metadata before use.

**Recommended use:** a small, locally relevant sanity-check dataset for trajectory parsing, vehicle-class features and microscopic traffic modelling. It is not enough to train a general congestion model, infer a port-road baseline, or claim current conditions.

---

## 6. Alternative D — Caltrans PeMS and standard traffic benchmarks

**Assessment:** Strong external benchmark for validating time-series processing; not a Chennai data source.

Official source: [Caltrans PeMS data source](https://dot.ca.gov/programs/traffic-operations/mpr/pems-source) and [PeMS downloads](https://pems.dot.ca.gov/).

Caltrans describes PeMS as covering nearly 40,000 freeway detectors across California and providing more than ten years of archived data. The documented source families include detector data, incidents, lane closures, toll-tag information, census traffic counts, vehicle classification, weight-in-motion and roadway inventory. Access requires an account; Caltrans says registration is free and typically approved within one to two business days.

Common research derivatives include:

| Dataset | Documented research scope | Appropriate use |
|---|---|---|
| METR-LA | 207 Los Angeles loop-detector sensors; five-minute speed series; approximately March–June 2012 | Test time-series parsing, missingness handling and forecasting workflows |
| PEMS-BAY | 325 San Francisco Bay Area sensors; five-minute speed data; January–June 2017 | Test multivariate road-network forecasting and sensor-graph workflows |

The commonly used PEMS-BAY derivative is available in Parquet form on Hugging Face, with roughly 16.9 million records across train/validation/test splits. The dataset card identifies the original DCRNN benchmark as its source. The page's MIT label is metadata for that hosted dataset repository; do not assume that it overrides the terms governing underlying Caltrans source data. Prefer the original Caltrans access path for any new extraction and preserve source/citation/licence provenance.

**Recommended use:** optional offline regression/benchmark data for generic traffic algorithms only. Its sensors are in California, so it cannot establish Indian traffic behaviour, MTC bus speeds, Chennai port-approach coverage or local model accuracy. Do not present a model score on PeMS as validation on Chennai.

---

## 7. Alternative E — IHMCL / MoRTH Automatic Traffic Counter and Classifier (ATCC) survey

**Assessment:** Potentially the most useful official Indian freight-traffic count source if location-level data can be obtained lawfully; current public access is not established.

Official programme page: [IHMCL Traffic Survey](https://ihmcl.co.in/traffic-survey-page/).

The current public page describes:
- more than **4,700 National Highway survey locations** (subject to programme requirements);
- seven-day surveys at each location, conducted twice annually;
- portable Automatic Traffic Counter and Classifier systems, including non-intrusive technologies;
- vehicle-class counts and freight movement relevance;
- Tamil Nadu Phase 1 Zone 2 assigned **252 locations** in the programme table.

This is potentially valuable for heavy-vehicle exposure and baseline freight volumes. It measures classified traffic counts, not necessarily continuous speed or live congestion.

**Access and geography are unresolved:**
- The inspected public programme page describes the system and participating zones but does not expose an obvious open bulk data download or data API.
- The 252 Tamil Nadu locations do not prove that Chennai Port, Kamarajar Port or their connecting roads are represented.
- Exact fields, survey dates, location coordinates, missingness, repeatability, licence and academic/public reuse terms need confirmation.

**Recommended next step:** if the road-risk analysis needs vehicle-class counts, ask IHMCL whether a small historical sample and station metadata can be provided for the relevant Tamil Nadu/National Highway locations, under what cost and licence, and whether the approaches to both ports are covered. Do not plan an integration until actual location-level data and rights are confirmed.

---

## 8. Alternative F — India Urban Data Exchange (IUDX)

**Assessment:** Worth checking for city-authorized transport feeds; not an open-data guarantee.

Sources:
- [IUDX cities](https://iudx.org.in/cities/)
- [Chennai Smart City page](https://iudx.org.in/chennai-smart-city/)
- [IUDX platform and access model](https://iudx.org.in/platform/)

Chennai is listed as an IUDX city. The Chennai project page currently describes a flood-monitoring/prediction use case and links to the Chennai catalogue. IUDX's wider data model includes urban datasets and use cases such as adaptive traffic control and bus transit.

However, IUDX explicitly distinguishes data sharing from open data. The catalogue provides resource metadata; providers control access through consent/authorization policies. The existence of a Chennai catalogue does not prove that traffic feeds are currently onboarded or available to an external student project.

**Recommended next step:** inspect the Chennai catalogue for road traffic, adaptive signal, junction density, bus AVL or incident resources. For any promising resource, record the owner, sample fields, history/freshness and consent requirements. Do not treat catalogue visibility as reuse permission.

---

## 9. Road-network references — GCC centerline and OpenStreetMap

These sources solve a different problem from traffic feeds. They describe where roads are, not how fast vehicles are travelling.

### 9.1 Greater Chennai Corporation road-centerline KML

Source: [Chennai Road Centerline Map on OpenCity](https://data.opencity.in/dataset/chennai-road-centerline-map).

The OpenCity catalogue identifies the Greater Chennai Corporation as the source and describes a KML centerline map of Chennai roads. The resource metadata records:
- KML format;
- 33.6 MiB file size;
- data last updated 25 November 2025;
- metadata updated 27 November 2025;
- catalogue licence marked **Other (Public Domain)**.

This is a promising local comparison layer because it is Chennai-specific and attributed to GCC. The public-domain label is catalogue metadata and should be checked against the source file's own terms/notices before redistribution.

Before relying on it, inspect the KML itself for feature count, geometry validity, road names/IDs, duplicate and multipart features, network connectivity, projection/coordinate order and coverage of the approaches to Chennai Port and Kamarajar Port. Do not assume the centreline map has routable topology or rich road attributes.

### 9.2 OpenStreetMap via Geofabrik

Sources:
- [OpenStreetMap copyright and ODbL](https://www.openstreetmap.org/copyright)
- [Geofabrik India extract](https://download.geofabrik.de/asia/india/index.html)
- [Geofabrik download information](https://www.geofabrik.de/en/data/download.html)

Geofabrik provides free OSM PBF extracts, normally updated daily. The India extract observed during this research was approximately **1.6 GB**. The project already completed a Stage C Southern Zone OSM/Geofabrik retrieval and data-quality screen; the matrix records a conditional technical pass, including successful node/way/relation parsing and resolved way-node references. Do not repeat that completed import just to revisit TomTom.

OSM can supply road geometry and tags such as road class, one-way, access restrictions, bridge/tunnel and speed limits where contributors have mapped them. Tag coverage is uneven. It is not a traffic sensor dataset and does not provide actual historical speed, vehicle count, congestion or verified closure status.

OSM is licensed under the Open Database License (ODbL). Attribution is required; derived databases and works based on OSM may trigger share-alike obligations. Review the ODbL for the actual storage, database and display design before publishing a derived database. Geofabrik's public extracts omit personal contributor metadata.

### 9.3 Recommended geometry approach

Use the already-tested OSM/Geofabrik layer as the baseline road graph. Compare the GCC KML for Chennai-specific completeness and naming. Keep source lineage on every road feature and do not merge attributes from one source into another without recording provenance.

For the project, the geometry validation must:
- preserve Chennai Port and Kamarajar Port as separate terminals;
- test each terminal's connecting roads independently;
- identify the relevant public-road approaches without assuming a port road is accessible to all vehicles;
- validate graph connectivity and directionality before deriving routes;
- keep static infrastructure attributes distinct from live/historical speed observations.

---

## 10. Supplementary Chennai datasets — useful context, not traffic speed

### 10.1 Chennai road-crash records

[Chennai Road Crashes Data, OpenCity](https://data.opencity.in/dataset/chennai-road-crashes-data) lists Chennai crash records from **1998 to 2025** as PDF and CSV resources, with the catalogue marking the licence as Other (Public Domain) and identifying TNSTA as the source. The catalogue entry was updated in February 2026.

This may support historical safety-risk context or identify areas for later road-network review. It is not a continuous traffic-flow/speed dataset. The CSV schema, location granularity, geocoding accuracy and official reuse conditions still need inspection before it is used. Do not turn an annual crash count into a current disruption signal.

### 10.2 Chennai SPT camera/trajectory datasets versus image-only records

A separate Chennai Traffic Dataset deposited by IIT Madras on Zenodo in July 2026 is described as synchronized camera data from straight-road, curved-road and intersection scenarios with image annotations. Its record lists a 679.7 MB training archive and a small labels archive. It is primarily a computer-vision image dataset, not a documented road-segment speed/time-series feed. It is not a priority for the current road-risk pipeline unless a specific vehicle-detection component is later approved.

### 10.3 Mapunity Chennai traffic grids

The [Chennai Traffic and Transport page](https://chennai.mapunity.com/transport/traffic) describes indicative speed grids derived from fleet data, averaged by time/day. This is conceptually relevant to historical typical-speed maps. The inspected public page did not establish a documented open bulk download, stable API, data licence or current export mechanism for this project. Treat it as a contact/verification lead, not a selected public dataset.

---

## 11. Candidate comparison and recommendation

| Candidate | Data type | Chennai relevance | Access / rights position | Stage C recommendation |
|---|---|---|---|---|
| Reclaim.city Traffic API | Recent bus-derived road speeds; police alerts | Explicit Chennai city listing; exact port-road overlap unverified | No key/sign-up; bus-speed aggregates CC BY 4.0; raw bus positions/police alerts retain source-owner terms | **Test first** |
| SPT drone trajectories | High-resolution mixed-traffic vehicle trajectories | Chennai research data; one surveyed road section, not shown to be a port road | Public data-availability statement; confirm actual download, metadata and licence | **Offline research candidate** |
| 2015 Chennai trajectories / 2026 reconstructed Zenodo copy | Vehicle positions, speed, acceleration, spacing | Chennai Saidapet arterial, not a port approach | Original files downloadable from Technion; reconstructed deposit indexed as CC BY 4.0; keep versions and terms distinct | **Small offline validation sample** |
| IHMCL ATCC | Vehicle-class counts / ADT / PCU | National Highway programme; 252 Tamil Nadu Phase 1 locations, specific port proximity unknown | No open downloadable data identified; contact for sample and rights | **Request sample if freight counts are needed** |
| IUDX Chennai catalogue | Potential city traffic/sensor/transit resources | Chennai is a listed city; current public page highlights flood use case | Resource-owner consent and authorization may be required | **Catalogue discovery only** |
| GCC centerline KML | Static road centerlines | Chennai-specific | OpenCity metadata says public domain; verify source notice | **Compare with OSM** |
| OSM / Geofabrik | Static road graph and infrastructure tags | Broad coverage; already Stage C tested | ODbL attribution/share-alike obligations | **Retain as reference layer** |
| PeMS / METR-LA / PEMS-BAY | Five-minute sensor speed benchmarks | Not Chennai or India | Caltrans account; third-party mirrors may have separate provenance/licence issues | **Optional external benchmark** |
| Chennai crash records | Historical crashes | Chennai and state context | OpenCity catalogue labels Public Domain; verify source and fields | **Supplementary safety context** |
| Mapunity traffic grids | Fleet-derived typical speeds | Chennai page available | Public API/download/licence not established | **Do not use until access and rights are clarified** |

### Recommended source stack for road context

The smallest defensible stack to test is:

1. **Reclaim.city** for a recent road-condition signal on roads that MTC buses actually traverse, plus a separate police-alert context signal. Keep the two signals and their rights distinct.
2. **OSM/Geofabrik + GCC centerline** for static road-network geometry and local coverage validation.
3. **SPT and/or the reconstructed Chennai trajectory dataset** for offline model development and Indian mixed-traffic behaviour. They are not live feeds.
4. **IHMCL ATCC** only if the project needs heavy-vehicle counts and a relevant location-level sample can be obtained with acceptable rights.

PeMS is a fallback benchmark if the team needs a conventional detector time-series benchmark. It is not a substitute for Chennai data.

## 12. Data semantics and system-design rules

Do not collapse all signals into a generic `traffic_status` field. Keep at least these categories separate:

| Signal | Meaning | Unsafe interpretation |
|---|---|---|
| `observed_bus_speed` | Median of MTC bus observations on a stop-to-stop road during the stated window | All-vehicle or truck speed |
| `typical_bus_speed` | Recent baseline for a road and hour, computed from the service's stated seven-day window | Long-term seasonal baseline |
| `bus_observation_count` | Number of bus observations supporting that road/hour | Number of all vehicles |
| `police_traffic_alert` | Published traffic-police communication, geolocated by the service | Independently confirmed closure or verified incident location |
| `road_centerline` | Static map geometry and tags | Current congestion or passability |
| `historical_vehicle_trajectory` | Finite research observation of individual vehicle movement | Continuous regional history or current traffic |
| `classified_traffic_count` | Survey count by vehicle class at a specified station/window | Vehicle speed or live queue |

Every observation should preserve:
- provider and source record ID;
- raw source timestamp, timezone and retrieval timestamp separately;
- geographic coordinates/geometry and the method used to locate it;
- road/route identity and map-source/version;
- aggregation interval and exact metric definition;
- bus observation count or survey sample size where exposed;
- quality/confidence and missingness;
- licence/attribution and any restrictions on retention or display.

A low speed is a road-condition signal, not automatically a supply-chain disruption. A police alert may be vague or mislocated. A bus route may not traverse the truck route to the port. An annual crash count is not a live incident. Require a spatial relationship to the actual road-to-port route and corroboration before raising a logistics-risk event.

## 13. Proposed next Stage C work

Stage C remains open. Deselecting TomTom does not complete the road-traffic source evaluation or Stage C overall.

Recommended order, subject to the existing Stage C authorization and source-specific rights:

1. **Reclaim.city bounded validation:** inspect Chennai catalogue/summary, sample both port areas separately, test bus-road coverage with `min_buses >= 3`, inspect recent alert history, timestamps, freshness, missingness and exact GeoJSON geometry. Keep the request count low and respect caching.
2. **GCC KML comparison:** inspect the already-listed public resource and compare road feature coverage/connectivity against the existing OSM extract. Do not repeat the completed OSM download/import.
3. **Chennai trajectory dataset access review:** inspect the SPT dataset manifest and the Zenodo reconstructed files; record size, row/field schema, time span, location, missingness, duplicate IDs and licence. Keep downloaded research files local and uncommitted.
4. **IHMCL access enquiry:** only if class-based heavy-vehicle volumes would add decision value. Require actual Tamil Nadu/Chennai station coordinates, survey dates, data dictionary, sample, price and permitted use before preparing a probe.
5. **IUDX catalogue review:** only if the catalogue exposes a relevant Chennai resource and an attainable consent path.

Do not start all five simultaneously. The next practical pair is Reclaim.city and the GCC/OSM geometry comparison. Historical trajectory files can be reviewed after the traffic API coverage decision. Do not add downloaded third-party datasets to the production system by default.

### Exit criteria for a road-traffic candidate

A candidate may be promoted only after:
- actual data has been retrieved and parsed;
- both port approach areas have been checked separately;
- the record timestamps and data freshness are understood;
- geometry-to-road-network matching is defensible;
- sample size, missingness, duplicates and units are checked;
- source ownership, attribution, retention, public display and redistribution rights are understood;
- the signal is labelled accurately (bus proxy, police alert, vehicle count, or research trajectory).

If no candidate passes these gates, retain road geometry and source-backed alerts as context, document that continuous general-vehicle road speed is unavailable, and do not invent it.

---

## 14. References

### TomTom — previous source assessment
- [TomTom Traffic Stats overview](https://docs.tomtom.com/traffic-stats/documentation/product-information/introduction)
- [Traffic Stats market coverage](https://docs.tomtom.com/traffic-stats/documentation/product-information/market-coverage)
- [Traffic Stats Batch introduction](https://docs.tomtom.com/traffic-stats/documentation/batch/introduction)
- [Traffic Stats Batch getting started](https://docs.tomtom.com/traffic-stats/documentation/batch/getting-started)
- [TomTom pricing](https://docs.tomtom.com/pricing)

### Chennai road traffic and vehicle trajectories
- [Reclaim.city API documentation](https://api.reclaim.city/docs/)
- [Reclaim.city fair-use limits and live-data terms](https://api.reclaim.city/docs/#limits-and-fair-use)
- [SPT project site](https://www.chennaitrafficdata.com/)
- [SPT dataset variables and citation](https://www.chennaitrafficdata.com/about-our-data)
- [SPT researcher dataset page](https://shashankrajput-iitk.github.io/datasets/)
- [SPT paper, DOI 10.1016/j.trc.2025.105431](https://doi.org/10.1016/j.trc.2025.105431)
- [Technion Chennai mixed-traffic trajectory files](https://toledo.net.technion.ac.il/mixed-traffic-trajectory-data/)
- [Original Chennai mixed-traffic trajectory paper, DOI 10.3141/2491-01](https://doi.org/10.3141/2491-01)
- [Reconstructed Chennai trajectory dataset, Zenodo DOI 10.5281/zenodo.18341896](https://doi.org/10.5281/zenodo.18341896)

### Government, urban data and road geometry
- [IHMCL Traffic Survey programme](https://ihmcl.co.in/traffic-survey-page/)
- [IUDX cities](https://iudx.org.in/cities/)
- [IUDX Chennai Smart City page](https://iudx.org.in/chennai-smart-city/)
- [IUDX platform and access model](https://iudx.org.in/platform/)
- [GCC Chennai Road Centerline Map catalogue entry](https://data.opencity.in/dataset/chennai-road-centerline-map)
- [Chennai Road Crashes Data catalogue entry](https://data.opencity.in/dataset/chennai-road-crashes-data)
- [OpenStreetMap copyright and ODbL](https://www.openstreetmap.org/copyright)
- [Geofabrik India OSM extract](https://download.geofabrik.de/asia/india/index.html)
- [Geofabrik download and licence information](https://www.geofabrik.de/en/data/download.html)

### External benchmark datasets
- [Caltrans PeMS data source](https://dot.ca.gov/programs/traffic-operations/mpr/pems-source)
- [Caltrans PeMS download portal](https://pems.dot.ca.gov/)
- [PEMS-BAY hosted dataset card](https://huggingface.co/datasets/witgaw/PEMS-BAY)
- [DCRNN research paper](https://arxiv.org/abs/1707.01926)

---

**Evidence accounting:** This report includes documentation research and the user-run Reclaim.city Stage C sample described in Section 3.5. The eight API requests were executed by the user; no further requests were made during the report update. The uploaded bus-speed GeoJSON and CSV were inspected; police alert content was not retained. SPT, IHMCL, IUDX, GCC KML and supplementary crash data remain to be tested or rights-checked as stated above.

## 15. Mappls World and ArcGIS Traffic Map Service — 2026-12-26 follow-up

The first Reclaim.city test package is not the final road-source decision. Two targeted external candidates have now been assessed from their current official documentation and separate offline probe/test packages have been prepared.

### 15.1 Mappls World Platform — candidate, subject to data-use terms

Mappls World exposes `GET /v1/live/traffic/flow`, `GET /v1/live/incidents` and `GET /v1/coverage` on `https://api.mappls.world`. This is distinct from the legacy Mappls India Maps SDK/route ETA product. The flow API's shared status vocabulary distinguishes live, stale, estimated, scheduled and unavailable. Only `status=live` with `estimated=false` is treated as a measured-live candidate; modelled typical traffic is not accepted as observed speed. The current public documentation illustrates `traffic.speeds` as `estimated`, but that example does not establish Chennai availability.

The prepared test is capped at five sequential requests: coverage once, flow and incident checks separately for each port. It writes no response or derived record to disk. This is necessary because the current flow and incident endpoint references say they send no Cache-Control header, and the acceptable-use terms do not permit retaining answers beyond the response cache period. The broader terms also restrict redistribution and using API data to make/improve another map/search/routing product. Written clarification for SupplySentry's intended persistent risk-analysis use is required before integration. The current free plan documents 50,000 requests/month per project and 60 requests/minute/key; this small test would be far below those limits, but quota availability is not licence permission.

The documentation-stage preparation used no key and made no API request. The later user-run replacement-key result is recorded in Section 16 and the [Mappls World Stage C report](mappls-traffic.md).

### 15.2 Esri ArcGIS Traffic Map Service — conditional and permission-gated

The official Traffic Map Service is a dynamic map service for traffic speeds and incidents, refreshed on a five-minute cadence according to Esri's documentation. For India, the region-specific query should use Asia Pacific layers 42 (Live Traffic), 43 (Traffic), 48 (Traffic Incidents Detailed) and 63 (Road Closures Detailed); Esri says not to use India duplicate IDs 34/35. The identify operation requires Query capability and returns geometry and attributes, so the test is not a map-image-only rendering.

The prepared offline-first test is bounded to three requests: MapServer metadata and one identify call around each port. However, the ArcGIS Location Platform Agreement revised 21 November 2025 requires prior written permission for benchmark tests and limits Resultant Output to visualization within Customer Applications, with extraction/cache/storage restrictions. This is a material fit concern for a backend that would analyse structured traffic attributes. A valid token does not waive contract conditions. The probe therefore blocks live mode unless the operator confirms written Esri benchmark permission, the applicable analytical-use right and billing review. Do not run it live until Esri has confirmed those points in writing or a different signed agreement expressly permits them.

See [ArcGIS Traffic Map Service Stage C report](arcgis-traffic-service.md). No token was used and no API request was made during probe preparation.

### 15.3 Test sequence and decision

The bounded Reclaim.city and Mappls user-run tests are complete. Reclaim.city's corrected offline suite passed 36/36; its eight-request live retrieval does not need to be repeated. Mappls' offline suite passed 18/18 and its five-request live probe is complete; do not repeat the same queries to seek a different status. ArcGIS's 14 offline tests and no-network plan are complete, but live requests remain blocked pending written permission and rights for structured analytical use.

The comparison is not "which provider has traffic data somewhere". It is whether a legally usable source provides sufficiently relevant data for the pilot areas. Reclaim.city supplies MTC bus-speed observations; Mappls supplies estimated typical-traffic context. Neither has been validated as a freight-truck traffic feed. Preserve that gap explicitly rather than stretching either proxy into a truck-traffic claim.


## 16. User-run result — Mappls and ArcGIS (2026-12-26)

All offline test suites passed: Reclaim.city v1.0.1 **36/36**, Mappls World **18/18**, and ArcGIS Traffic Map Service **14/14**. The Mappls and ArcGIS plan modes made zero network requests and respected their five- and three-request caps.

**Mappls World final live result:** The first credential attempt returned HTTP 401 at coverage and was stopped after one request. That credential was revoked and replaced. With the replacement secret key, the user-run live probe completed all five sequential requests and all returned HTTP 200. Coverage listed `traffic.speeds` as `estimated`. Chennai Port flow returned 25 valid estimated samples; Kamarajar Port flow returned 25 valid estimated samples. All 50 samples had valid speed/coordinate fields and fell within their respective requested boxes, but no road-segment IDs or per-item timestamps were present. Both incident queries returned `unavailable`, which means no feed was available for those queries, not zero incidents. The overall result remains `NO_MEASURED_TRAFFIC_IN_TESTED_PORT_AREAS`.

Estimated typical traffic can still be useful as a baseline/context signal, provided it is explicitly labelled estimated and not interpreted as current measured congestion, freight-truck speed or a road-segment-specific observation. The bounded sample does not establish full route or port-gate coverage. Flow and incident responses did not include Cache-Control headers; no raw or derived responses were persisted. Written Mappls clarification is still required for the intended transient analytics, derived outputs, retention, attribution, display and agent use before integration.

**Reclaim.city final test result:** The first v1.0.1 offline run had one test assertion error because it checked the request cap at the wrong plan-object level. The assertion was corrected and the user reran the suite: **36/36 passed**. This closes the one-test failure. The original eight-request live result remains complete and does not need to be repeated. Reclaim.city remains a conditional MTC bus-speed proxy, not general-vehicle or truck traffic. Its Chennai result reached the 250-feature cap, Kamarajar returned 13 features near the outer edge of the query radius, the city-summary parser did not capture expected aggregate fields, and police-alert reuse rights remain separate and unresolved.

**ArcGIS:** Only offline tests and `--show-plan` were run. No live request was made because the written-permission and analytical-use rights gate remains open.

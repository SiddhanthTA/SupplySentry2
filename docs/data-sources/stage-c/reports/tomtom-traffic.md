# TomTom Traffic Stage C Report

**Branch:** `phase-2/source-feasibility`  
**Last reviewed:** 2026-12-26  
**Decision:** **DESELECTED for SupplySentry. Do not pursue further TomTom real-time, Traffic Stats API or Traffic Stats Batch evaluation/testing.** The real-time request returned HTTP 401 in two independent clients; the exact authentication/entitlement cause is unresolved. Historical products were researched, but Chennai coverage and downstream rights were not established, and the user chose not to invest further effort in a commercial/evaluation workflow. See [Road Traffic Alternatives — Stage C Research Report](road-traffic-alternatives.md).  
**Evidence status:** Real-time HTTP 401 confirmed twice. The Batch offline test suite passed 13/13 in the user's environment and plan mode showed a two-request metadata-only design with zero network calls. No Batch evaluation was activated, no inventory request was made, no files were downloaded and no Avro data was parsed.

## 1. Executive assessment

TomTom offers several distinct traffic products. They must not be treated as one interchangeable API:

1. **Real-time Traffic API** — current incident details, flow tiles and (on the legacy Maps API) point-to-nearest-road-segment flow data.
2. **Intermediate Traffic API / Intermediate Traffic Evaluation API** — a separate server-side real-time traffic feed with its own product access and evaluation onboarding.
3. **Traffic Stats API / MOVE Portal** — historical, aggregated traffic statistics queried for routes or areas and time windows.
4. **Traffic Stats Batch** — downloadable historical hourly segment-speed data in bulk Avro files.

The current key is marked **Evaluation**. TomTom defines this as billing under an evaluation agreement for contracted customers. It is not the same billing type as self-service **Freemium**. However, this does not establish that every TomTom traffic product is paid-only: TomTom currently advertises free monthly allowances for some APIs, a 30-day Traffic Stats evaluation, and a 60-day Traffic Stats Batch evaluation.

For this project, the practical conclusion is:
- Stop all further TomTom experimentation. The user does not want to activate or troubleshoot additional commercial/evaluation workflows.
- Historical Traffic Stats may be analytically useful in principle, but usefulness does not overcome the unknown Chennai coverage, access conditions and downstream rights.
- Do not describe TomTom as a technically validated or approved Chennai source. India appears in the historical market list from 2015, but the provider warns that market coverage can be limited to selected cities; Chennai Port and Kamarajar/Ennore approaches remain unconfirmed.
- TomTom's evaluation products are not open datasets. Do not assume a free evaluation grants academic publication, public-demo, redistribution or persistent-storage rights.
- Use the alternative-source assessment in [road-traffic-alternatives.md](road-traffic-alternatives.md) for the next road-data work. The existing Batch probe is archived for traceability only; it is not a next action.

## 2. Products and access model

| Product | Data character | Access/pricing evidence | Relevance to SupplySentry |
|---|---|---|---|
| Real-time Traffic API | Current incidents and traffic flow | Pricing page lists free monthly allowances for Traffic Incidents Details (2,500/month), Traffic Flow/Incidents vector or raster tiles (200,000/month), and legacy Traffic Flow Segment Data (20,000/month). Allowances are product-specific. | Potential live road context, but current key's 401 blocks this test. |
| Intermediate Traffic API | Server-side real-time incidents, flow and detailed flow | Separate product and access/market documentation. Do not assume a regular Traffic API key grants it. | Could provide India real-time data, but it is not the endpoint tested in this experiment and has separate access conditions. |
| Traffic Stats API / MOVE Portal | Historical route/area analysis | Self-service 30-day free evaluation is documented. After evaluation, continued product use requires a commercial relationship; a product evaluation project cannot simply be upgraded to Pay-as-you-grow. | Best fit for retrospective congestion baselines and route/area comparison, if Chennai coverage and rights are confirmed. |
| Traffic Stats Batch | Bulk historical hourly segment statistics | Self-service 60-day evaluation; documentation says sample datasets can be downloaded within minutes, without an evaluation agreement or manual provisioning. | Strongest documented option for inspecting actual historical segment-level data structures, but batch geography is coarse and not suited to a tiny port-area polygon. |

### 2.1 What does the current Evaluation billing type mean?

TomTom's API key management documentation defines:
- **Paying:** contracted customer, licensing agreement.
- **Evaluation:** contracted customer, evaluation agreement.
- **Free:** personal key for contracted customers, not billed.
- **Freemium / Pay as You Grow:** self-service billing types.

TomTom's self-service plan documentation separately says:
- **Freemium:** free monthly allowance per API; requests are blocked after that API's allowance is exhausted until renewal; no payment and no credit card required.
- **Pay as you grow:** same free allowance plus prepaid balance for additional usage.
- **Enterprise:** custom agreement.

The same plan page says a product-evaluation (trial) project cannot be upgraded to Pay as you grow; continued use after evaluation requires contacting Sales. Therefore, the user's displayed Evaluation key should not be described as proof of a free, perpetual developer tier. It is an evaluation/contract billing classification. It also does not, by itself, prove that a charge has occurred or that the specific selected Traffic API product requires payment.

### 2.2 Why the live test is stopped

The bounded Orbis v2 Incident Details probe returned HTTP 401 with:
`{"detailedError":{"code":"Unauthorized","message":"You are missing valid authentication credentials"}}`

The independent Python `requests` diagnostic made the same single request and returned HTTP 401 with the same message. The environment variable was confirmed loaded by the user. The MyTomTom key showed Traffic API selected, and domain whitelisting was OFF during both tests. The original probe stopped immediately after the first 401, so neither of its two Maps v4 flow requests was made.

This proves only that the tested Orbis v2 request was rejected for authentication. It does **not** establish the precise cause, prove that the key is invalid, prove that the Traffic API product is paid-only, or prove that TomTom lacks Chennai data. No additional live requests should be made until TomTom clarifies the key/product entitlement or a valid product-specific evaluation key is issued.

## 3. Historical Traffic Stats: what it can provide

Traffic Stats is based on anonymized Floating Car Data (FCD) collected from TomTom navigation devices, in-dash systems and apps. TomTom processes these observations into historical traffic information. It is not raw GPS/probe data and does not expose individual vehicles or device traces.

Documented use cases include:
- Measuring route travel-time stability.
- Identifying road-segment congestion bottlenecks.
- Comparing traffic before and after network changes.
- Studying seasonal, event and incident effects on traffic.
- Comparing accessibility year-on-year.
- Displaying average, median and V85 speeds.
- Using speed and travel-time statistics in transportation models.

Traffic Stats provides two complementary access patterns:

### 3.1 Traffic Stats API (fine-grained route/area query)

The API accepts a route or polygon network, date range(s), time-of-day groups, day-of-week groups, timezone, functional road classes and a probe-source selection. It processes jobs asynchronously and returns downloadable result links after completion.

Documented constraints:
- Area Analysis: maximum date range 366 days; maximum 24 time sets; network convex-hull area at most 20,000 km²; at most five jobs in CALCULATIONS/SCHEDULED per developer key.
- Route Analysis: maximum route length 200 km; at most 20 routes; at most 732 unique days across date ranges; maximum 366 days per date range; maximum 24 date ranges and 24 time sets; at most five jobs in CALCULATIONS/SCHEDULED per key.
- Coordinates are WGS84/EPSG:4326.
- Route definitions should include via points; without them the routing engine is not guaranteed to follow the intended route.
- Area Analysis returns segment statistics for each road segment in each open direction.
- Results are asynchronous. Area outputs include JSON, GeoJSON and SHAPE; Route Analysis also offers XLSX. JSON is gzip-compressed; GeoJSON/SHAPE are packaged.

This API is potentially better than a broad batch download for a precisely bounded Chennai road corridor, provided the city is covered and the trial grants the required access.

### 3.2 Traffic Stats Batch (bulk historical files)

Batch is a file-based option designed for large areas and long periods. Its fundamental record is a road segment (`dsegId`) and a one-hour interval. It supplies:
1. A Road Network Avro file containing segment geometry and static road attributes.
2. A Traffic Stats Avro file containing hourly aggregated speed metrics.

Important limitations:
- No raw probe records and no sub-hourly data.
- Only hours with observed traffic are present; missing segment-hour combinations must not be treated as zero speed, zero traffic, a closure or proof of disruption.
- Data is delivered as gzip-wrapped Avro files through a TomTom-managed Azure Storage account, then copied into customer-managed storage.
- Morton level-8 tiles set a minimum deliverable area. Batch is not suitable for a very small, precise port-area polygon; use the Traffic Stats API for targeted geometry.
- The 60-day evaluation allows sample dataset downloads, but sample availability does not prove that a Chennai-specific sample is included.
- The Batch product is designed for offline analytics, not querying inside TomTom storage.

## 4. Documented data fields

The field lists below come from TomTom's official response schemas. They are documented fields, not fields retrieved by this project.

### 4.1 Traffic Stats Batch — Road Network file

| Field | Meaning / use |
|---|---|
| `dsegId` | Unique directional segment identifier joining network and traffic files. |
| `segmentId`, `newSegmentId` | Optional legacy/current map segment identifiers; relevant to older data and map-version context. |
| `frc` | Functional Road Class, 0–7; 0 is highest-level highway and higher values are less important roads. |
| `speedLimit` | Speed limit in km/h; use only when `hasVerifiedSpeed=true`. |
| `hasVerifiedSpeed` | Whether the speed limit is verified. |
| `streetName` | Road/street name. |
| `length` | Segment length in metres. |
| `fow` | Form of way / road type. |
| `hasHOVLane` | Whether the segment has a high-occupancy-vehicle lane. |
| `bearing` | Direction from segment start to end in degrees. |
| `isNavigable` | Whether the segment is navigable. |
| `isUnderConstruction` | Construction flag. |
| `hasRestrictedAccess` | Restricted-access flag. |
| `geometry` | Segment geometry in WKT. |
| `timeZone` | Segment timezone. |
| `country` | ISO country code. |
| `osmIds` | Associated OpenStreetMap identifiers, if available. |

### 4.2 Traffic Stats Batch — hourly traffic file

Common join field: `dsegId`.

Each `HourlyStats` item contains:
- `hour`: hour of day 0–23, in UTC; e.g. 16 represents 16:00–17:00 UTC.
- `averageSpeedMetersPerHour`: arithmetic mean speed in metres/hour.
- `harmonicAverageSpeedMetersPerHour`: harmonic mean speed in metres/hour.
- `medianSpeedMetersPerHour`: median speed in metres/hour.
- `standardDeviationSpeedMetersPerHour`: speed standard deviation in metres/hour.
- `speedPercentiles`: 19 values, 5th through 95th percentile in 5-point increments.

Unit warning: Batch speed values are metres/hour, not km/h. Convert by dividing by 1,000. The underlying observation/sample count is used internally but is **not exposed** in the documented Batch schema. Empty hours are omitted. Segment IDs/geometries may change with annual road-network updates; join traffic and network files only when their map versions match.

### 4.3 Traffic Stats API — Area Analysis

Top-level metadata:
- `jobName`, `creationTime`, `userPreference`, `dateRanges`, `timeSets`, `network`.
- Network metadata includes `networkName`, `zoneId`, `probeSource`, `mapsVersions`.

Per-segment fields:
- `segmentId`, `newSegmentId`: segment identifiers.
- `speedLimit`: speed limit in requested km/h or mph.
- `frc`: Functional Road Class 0–8 in this API schema.
- `streetName`: road name.
- `distance`: segment length in requested distance units.
- `shape`: geometry as longitude/latitude coordinate pairs.
- `segmentTimeResults`: metrics for each requested date-range/time-set combination.

Per-segment/time-set metrics:
- `harmonicAverageSpeed`
- `medianSpeed`
- `averageSpeed`
- `standardDeviationSpeed`
- `travelTimeStandardDeviation`
- `normalizedSampleSize` (0–1 relative coverage indicator; 1 is the best-covered segment/time-period in that result)
- `averageTravelTime`
- `medianTravelTime`
- `travelTimeRatio` (current time set relative to the first/base time set for the same date range)
- `speedPercentiles` (19 values: 5th, 10th, ... 95th)

### 4.4 Traffic Stats API — Route Analysis

Per-segment results include identifiers, speed limit, FRC, street name, segment length and geometry, plus segment-time statistics such as average/harmonic/median speed, speed variability, travel-time variability, normalized sample size, average/median travel time, travel-time ratio and speed percentiles.

Whole-route summaries include:
- route distance and covered distance;
- harmonic average speed;
- average and median travel time;
- travel-time standard deviation where applicable;
- average travel-time ratio;
- planning time index;
- travel-time percentiles (5th–95th);
- speed percentiles (5th–95th).

### 4.5 Real-time API fields (documented, not retrieved)

The earlier bounded real-time experiment was designed around:
- Flow Segment Data: `frc`, `currentSpeed`, `freeFlowSpeed`, `currentTravelTime`, `freeFlowTravelTime`, `confidence`, `roadClosure`, segment coordinates and optional OpenLR.
- Incident Details: incident ID, GeoJSON geometry, icon category, magnitude of delay, event descriptions/codes, start/end times, from/to descriptions, length, delay, road numbers, time validity, probability of occurrence, report counts/last report time and TMC details where available.

These are current-snapshot fields and must not be represented as historical fields.

## 5. Geographic coverage and Chennai relevance

TomTom's Traffic Stats Market Coverage page lists **India (IN), available from 2015**. This is promising historical market-level evidence. However, the same page explicitly warns that coverage in listed countries can be limited to selected cities and directs users to contact TomTom for specific coverage details.

Therefore:
- India-level market coverage is documented.
- Chennai coverage is **not established** by the public country table.
- Chennai Port, Kamarajar Port and Ennore approach-road segment coverage are **not established**.
- The country start year is not a guarantee that every Indian city or every road segment has continuous data since 2015.
- Coverage and sample density may vary by road class, hour, date and probe source.

Intermediate Traffic API documentation separately lists India as a supported country for its real-time incidents/flow products. This does not validate the regular Traffic API key, does not establish Chennai-specific segment coverage, and does not provide historical records.

For the Chennai pilot, request written confirmation of:
1. Traffic Stats API coverage around Chennai Port, Kamarajar Port and Ennore.
2. Whether the specific port approach roads and major connecting corridors have segment-level observations.
3. Earliest available historical date by road/area and whether coverage is continuous or sparse.
4. Available time granularity and typical sample/coverage indicators.
5. Whether a small Chennai-area trial query is allowed under the free evaluation.
6. Whether Traffic Stats Batch sample data includes India/Chennai or only preselected sample regions.

Do not conflate Chennai Port and Kamarajar Port; validate their road approaches separately.

## 6. Public examples and evidence of real-world use

A public GitHub project, `Joynicc/tomtom-traffic-info-extraction`, demonstrates a practical real-time Traffic API extraction workflow. Its documented outputs include:
- `flow_tiles.csv` / GeoJSON: road pieces with speeds, road class, length and estimated free-flow speed;
- `incident_tiles.csv` / GeoJSON: incident lines and points;
- `incident_details.csv` / GeoJSON: incident detail records where available;
- `flow_segment_samples.csv` / JSON: point-sampled flow segment responses;
- raw vector tile PBF files.

This is a third-party implementation example, not an official TomTom sample dataset and not proof of Chennai coverage or historical Traffic Stats access. Its fields should not be mixed with the separate historical Traffic Stats schemas above.

TomTom's own documentation provides concrete sample response structures and example records for Flow Segment Data, Incident Details, Area Analysis, Route Analysis and Batch Avro. Those official schemas are the authoritative field basis in this report. The examples demonstrate schema shape only; they are not observations collected in Chennai.

## 7. Evaluation, licensing and permitted use

### 7.1 Trial options

TomTom documents:
- Traffic Stats API: 30-day free trial, with an API key available through MOVE after registration.
- MOVE Portal: 30-day free trial.
- Traffic Stats Batch: 60-day evaluation, with sample data available for download after selecting the product in MyTomTom.

This supports a **no-cost evaluation path**, not a claim of indefinite free production use. Continued use after a product evaluation requires contacting TomTom/Sales. The Batch documentation says its 60-day evaluation does not require an evaluation agreement or manual provisioning, but the actual account's product activation and sample-region availability still need verification.

### 7.2 Trial restrictions and Batch-specific distinction

The Traffic Stats Batch documentation currently states that its 60-day evaluation can be started in MyTomTom, with sample datasets available within minutes, without an evaluation agreement and without manual provisioning. This is a product-specific statement and must not be contradicted by assuming that a separate generic Online Evaluation Agreement automatically governs this Batch evaluation.

The Batch documentation does not, on the pages reviewed, fully specify every downstream right for academic publication, public dashboards, derived analytics, persistent storage or redistribution. The delivery is made available through a time-limited Azure SAS credential with read/list permission; TomTom explicitly says to treat this SAS token like a password and not share it outside the organization.

Before using any downloaded sample beyond local technical evaluation:
- Read any click-through terms and product-specific conditions actually presented during Batch activation.
- Do not assume that no evaluation agreement means open-data or unrestricted redistribution rights.
- Do not commit sample data, SAS tokens or downloaded delivery files to GitHub.
- Do not publish trial data, expose it through a public dashboard/API, share it with reviewers/third parties, or distribute derived datasets unless the applicable terms or written TomTom permission explicitly allow that use.
- Ask TomTom to confirm academic research, thesis/paper publication, public demonstration, derived analytics, persistent storage and redistribution rights before those activities.

The separate Online Evaluation Agreement linked in earlier research may apply to other TomTom product evaluations. Its applicability to this specific Batch evaluation is not established by the Batch documentation reviewed here.

### 7.3 Rights decision

**Rights status: OPEN / BLOCKING FOR EXTERNAL PROJECT USE.** The Batch product page advertises a free 60-day evaluation with no evaluation agreement or manual provisioning, but this does not itself establish open-data rights or permission for public project use. A local, bounded schema/feasibility inspection may proceed only under the terms shown in the user's actual activation flow.

## 8. Quality and interpretation limitations

- TomTom's FCD is aggregated/anonymized; it is not a census of all vehicles and does not expose individual vehicle tracks.
- Batch hourly metrics are derived from the same underlying observation set for a given segment/hour, but sample count is not exposed in the Batch schema.
- API Area Analysis provides a normalized sample-size indicator relative to the best-covered segment/time set in the result; it is not an absolute count.
- Missing segment-hour intervals mean no observations were included for that interval, not zero traffic or a closure.
- Segment IDs and geometry can change with annual map versions; maintain map-version provenance and avoid joining across mismatched versions.
- Historical averages and percentiles characterize past traffic patterns. They do not establish a current disruption or predict a future delay.
- Traffic speed deviations alone do not prove a supply-chain disruption. They need corroboration from operational sources and a defensible road-to-port relationship.
- Route Analysis is capped at 200 km and requires route via points for route fidelity.
- Batch level-8 tile geography is coarse for the small Chennai port pilot; Area Analysis is more appropriate for targeted pilot polygons if trial access and coverage are confirmed.

## 9. Final Stage C decision — DESELECTED

**Final decision: DESELECT TomTom from the SupplySentry road-data shortlist.** No additional real-time requests, Traffic Stats API trial, Batch evaluation activation, account troubleshooting, key rotation or billing changes are planned.

Reasons:
1. The tested Orbis v2 Incident Details request returned HTTP 401 in both the original probe and independent Python \`requests\` diagnostic. The exact authentication/entitlement cause was not established, and the result does not prove that all TomTom products are paid-only or that Chennai coverage is absent.
2. The historical Traffic Stats API and Batch products are separate from the tested endpoint. Their documentation was reviewed, but this project did not retrieve historical results or files.
3. India appears in the historical market-coverage table from 2015, but selected-city coverage is explicitly qualified. Chennai Port, Kamarajar Port and their approach roads were never confirmed.
4. Trial/evaluation access does not automatically grant the rights needed for academic publication, public demonstrations, persistent storage, derived-data display or redistribution.
5. Continuing would require more account/product access work with uncertain coverage and rights. The user has chosen not to invest further effort in this path.

### Evidence accounting

- The original real-time probe and its 11 offline tests were run earlier by the user. The live incident request returned HTTP 401 and the probe stopped before the planned Maps v4 flow requests.
- A separate one-request Python \`requests\` diagnostic returned HTTP 401.
- The user subsequently ran the Traffic Stats Batch offline suite: **13/13 tests passed**.
- The user displayed \`--show-plan\`: it described no more than two metadata-only requests, and reported **zero network requests in plan mode**.
- No Batch evaluation was activated, no \`--inventory\` command was run, no Azure listing request was made, no sample data was downloaded, no Avro file was parsed, and no Chennai geography/coverage check was performed.

The offline tests establish local probe behaviour only. They do not establish that TomTom's service is accessible, that the evaluation is free for this account, that data is available for Chennai, or that data can be used in the public/academic project.

### What is retained from this research

The product and field review remains useful as a reference for good traffic-data handling: preserve map version and segment identity, distinguish observed and free-flow speeds, retain timezone and observation windows, treat missing segment-hour data as missing rather than zero, and use actual geometry rather than tile IDs to establish geographic coverage.

Proceed with the alternative-source research in [Road Traffic Alternatives — Stage C Research Report](road-traffic-alternatives.md). The first alternative to validate is Reclaim.city's documented Chennai MTC bus-speed and traffic-police-alert feed, with static road geometry handled separately by the existing OSM/Geofabrik layer and a GCC road-centerline comparison.

## 10. Prepared Batch inventory probe — archived, do not run

The Batch metadata-inventory probe and 13-test offline suite were prepared while evaluating whether a no-cost historical sample could be inspected safely. The user ran the suite and plan display successfully on 2026-12-26, after which the project decision was to stop pursuing TomTom.

**Do not activate Traffic Stats Batch, do not run the \`--inventory\` mode, and do not perform any further TomTom experiment.** This section records what was prepared and what the checks mean; it is not an instruction to continue.

Prepared files:
- Probe: \`experiments/source-probes/stage-c/probe_tomtom_traffic_stats_batch.py\`
- Offline tests: \`experiments/source-probes/stage-c/test_tomtom_traffic_stats_batch.py\`

The 13 tests cover the local request-plan cap, allowed Azure prefixes, storage-name validation, SAS shape/permissions/expiry handling without exposing credentials, blob-path classification, XML listing parsing, continuation-marker handling, and matching files by map-version/tile/date. The user-run result was **13/13 passed**. The plan display described at most two sequential metadata-list requests for \`segmentsV6/\` and \`all/\`, no pagination, no retries, zero file downloads and zero Avro parsing. Plan mode made zero network requests.

No Batch inventory or data-quality result exists. No sample area was selected, no access token was used, no listing was retrieved, and no downloaded geometry can establish Chennai coverage. Keep any local experiment outputs uncommitted. The probe and tests remain in the research branch solely as an audit record of the abandoned evaluation path.

## 11. Sources

### Official TomTom documentation
- [API and SDK key management](https://docs.tomtom.com/platform/documentation/my-tomtom/api-key-management)
- [Plans, balance and top-ups](https://docs.tomtom.com/platform/documentation/my-tomtom/plans-balance-and-top-ups)
- [TomTom pricing](https://docs.tomtom.com/pricing)
- [Traffic Stats overview](https://docs.tomtom.com/traffic-stats/documentation/product-information/introduction)
- [Traffic Stats market coverage](https://docs.tomtom.com/traffic-stats/documentation/product-information/market-coverage)
- [Traffic Stats API overview](https://docs.tomtom.com/traffic-stats/documentation/api/introduction)
- [Area Analysis API and response schema](https://docs.tomtom.com/traffic-stats/documentation/api/area-analysis)
- [Route Analysis API and response schema](https://docs.tomtom.com/traffic-stats/documentation/api/route-analysis)
- [Traffic Stats Batch introduction](https://docs.tomtom.com/traffic-stats/documentation/batch/introduction)
- [Traffic Stats Batch getting started](https://docs.tomtom.com/traffic-stats/documentation/batch/getting-started)
- [Traffic Stats Batch data schema](https://docs.tomtom.com/traffic-stats/documentation/batch/data-schema)
- [Traffic Stats Batch data delivery](https://docs.tomtom.com/traffic-stats/documentation/batch/data-delivery)
- [Traffic Stats Batch getting started](https://docs.tomtom.com/traffic-stats/documentation/batch/getting-started)
- [Traffic Stats Batch FAQ](https://docs.tomtom.com/traffic-stats/documentation/batch/faq)
- [Traffic Stats Batch FAQ](https://docs.tomtom.com/traffic-stats/documentation/batch/faq)
- [Intermediate Traffic API market coverage](https://docs.tomtom.com/intermediate-traffic-service/documentation/market-coverage)
- [Intermediate Traffic Evaluation API overview](https://docs.tomtom.com/intermediate-traffic-service/documentation/tomtom-orbis-maps/evaluation-api/overview)
- [Real-time Maps Flow Segment Data](https://docs.tomtom.com/traffic-api/documentation/tomtom-maps/v1/traffic-flow/flow-segment-data)
- [Real-time Maps Incident Details](https://docs.tomtom.com/traffic-api/documentation/tomtom-maps/v1/traffic-incidents/incident-details)

### Terms and third-party implementation example
- [TomTom Online Evaluation Agreement (PDF)](https://move.tomtom.com/assets/TomTom%20Online%20Evaluation%20Agreement%202023.pdf)
- [Public GitHub example: tomtom-traffic-info-extraction](https://github.com/Joynicc/tomtom-traffic-info-extraction)

---

**Stage C evidence accounting (updated 2026-12-26):** The original real-time probe's 11 offline tests passed and its live Orbis v2 request returned HTTP 401; an independent `requests` diagnostic also returned HTTP 401. The user then ran the separate Batch offline suite and reported 13/13 tests passed; the `--show-plan` output reported zero network requests. No Traffic Stats API request, Batch inventory/listing, download, Avro inspection or Chennai coverage test was performed. Final decision: TomTom DESELECTED. See [road-traffic-alternatives.md](road-traffic-alternatives.md).

# TomTom Traffic Stage C Report

**Branch:** `phase-2/source-feasibility`  
**Last researched:** 2026-12-25  
**Decision:** **Do not pursue the current real-time Traffic API for the Chennai pilot at this stage. Retain TomTom Traffic Stats as a historical-data research candidate only, subject to trial access, Chennai-level coverage confirmation, and written data-use rights.**  
**Evidence status:** Current real-time API access was user-tested and rejected with HTTP 401 twice. Historical Traffic Stats and Batch are documented in detail but have NOT been accessed or tested by this project.

## 1. Executive assessment

TomTom offers several distinct traffic products. They must not be treated as one interchangeable API:

1. **Real-time Traffic API** — current incident details, flow tiles and (on the legacy Maps API) point-to-nearest-road-segment flow data.
2. **Intermediate Traffic API / Intermediate Traffic Evaluation API** — a separate server-side real-time traffic feed with its own product access and evaluation onboarding.
3. **Traffic Stats API / MOVE Portal** — historical, aggregated traffic statistics queried for routes or areas and time windows.
4. **Traffic Stats Batch** — downloadable historical hourly segment-speed data in bulk Avro files.

The current key is marked **Evaluation**. TomTom defines this as billing under an evaluation agreement for contracted customers. It is not the same billing type as self-service **Freemium**. However, this does not establish that every TomTom traffic product is paid-only: TomTom currently advertises free monthly allowances for some APIs, a 30-day Traffic Stats evaluation, and a 60-day Traffic Stats Batch evaluation.

For this project, the practical conclusion is:
- Stop spending effort on the current real-time endpoint/key issue unless a no-cost, correctly entitled path is confirmed.
- Historical Traffic Stats is potentially more useful for an academic feasibility demonstration because it can provide actual past road-segment speed distributions and travel-time statistics.
- Do not claim TomTom is a usable Chennai source yet. India appears in the Traffic Stats market list from 2015, but the page warns that coverage in listed countries may be limited to selected cities and directs users to TomTom for specific coverage. Chennai/Ennore/Kamarajar coverage is therefore **not confirmed**.
- A free evaluation is for evaluation/testing, not automatically permission to publish the data, embed it in a public project, redistribute it, or use it operationally. The surfaced online evaluation agreement grants a limited royalty-free license for internal evaluation/testing and prohibits commercial/revenue-generating use and sharing with third parties. Obtain explicit written permission before any external demo, publication, repository sample, or derived-data sharing.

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

## 9. Recommended Stage C decision and next actions

### Current real-time endpoint
**DEFER / STOP LIVE TESTING.** The tested Orbis v2 endpoint returned 401 in both the original probe and independent `requests` test. Do not repeat requests, rotate keys, enable paid services or alter account billing to force access. If revisited, first ask TomTom Support to confirm the exact key ID's entitlement to Orbis v2 Incident Details and Maps v4 Flow Segment Data. Provide the request Tracking-ID from the user-run test through TomTom's private support channel only.

### Historical Traffic Stats
**CONDITIONAL DOCUMENTATION CANDIDATE; NOT YET TECHNICALLY TESTED.**

A small, separate historical feasibility check is justified only if it remains free and the user explicitly chooses to activate the trial:
1. Inspect whether Traffic Stats API (30-day) or Traffic Stats Batch (60-day) can be activated without payment details or a paid commitment.
2. For Batch, inspect the offered sample dataset region/date metadata before downloading. Do not assume Chennai is included.
3. If a suitable sample is available, download a minimal sample locally and inspect Avro schema, join integrity, timestamp/hour semantics, speed units, missing intervals, geometry and map-version matching. Keep files out of Git.
4. For Chennai-specific validation, use the Traffic Stats API trial only after confirming that a bounded polygon/route around the separate Chennai Port and Kamarajar approaches is covered and allowed.
5. Stop if activation requires a payment commitment, paid plan, unclear contract or rights inconsistent with the intended academic/public project.
6. Obtain written permission for any public demonstration or publication using trial-derived data.

### Do not count historical documentation as a technical pass

Until an actual sample or API result is retrieved and validated:
- no data-quality pass;
- no Chennai endpoint/segment coverage pass;
- no freshness/completeness pass;
- no production integration approval.

The defensible report statement is: **TomTom documents historical road-segment speed statistics and lists India in its Traffic Stats market coverage from 2015; the public documentation does not establish Chennai-specific coverage. A no-cost evaluation exists, but trial data use is restricted to evaluation/testing unless broader rights are granted.**


## 10. Stage C — Traffic Stats Batch inventory preflight

### Current test objective

The next Stage C action is a metadata-only inventory of the sample delivery exposed after the user starts the Traffic Stats Batch 60-day evaluation in MyTomTom and chooses one ready-to-download sample area. The objective is to discover which sample files, map versions, level-8 tile IDs, dates and file sizes are actually available before downloading anything.

The sample selection label must be recorded separately from the blob paths. Tile IDs are only storage partitions and do not identify geography; no Chennai coverage claim can be made from a tile number.

### Why this is staged

TomTom states that Batch uses level-8 Morton tiles and is not intended for small, precise geographies. Its FAQ gives an indicative sample workload of approximately 17 million rows and 5.6 GB in-memory for one tile over seven days. The actual size varies by density and period. Therefore, the first user-run step deliberately downloads zero Avro files. We will inspect the inventory, select a same-map-version/same-tile/specific-date candidate, review file sizes, and only then prepare a tightly bounded file download and streaming parse. Do not recursively download the whole container.

### Delivery details and credential safety

TomTom provides a storage account name, container name and time-limited Azure SAS query string. The documented permission is read/list. The inventory script asks for the account and container interactively and obtains the SAS token through a hidden prompt. It:
- never accepts the SAS token on the command line;
- never prints, writes or includes the SAS token in a summary or URL log;
- does not persist the account/container names;
- makes at most two sequential Azure List Blobs GETs, one for the segmentsV6/ prefix and one for the all/ prefix;
- requests at most 5,000 blob entries per prefix and does not follow continuation markers;
- stops on 401, 403 or 429 and does not retry;
- performs no file download and no Avro parsing.

Outputs are a local summary.json and blob_inventory.csv under data/source-experiments/stage-c/tomtom-traffic-stats-batch/. Keep both local and uncommitted. The manifest contains blob paths and file metadata only; it must not contain credentials.

### Prepared files

- Probe: experiments/source-probes/stage-c/probe_tomtom_traffic_stats_batch.py
- Offline tests: experiments/source-probes/stage-c/test_tomtom_traffic_stats_batch.py

The 13 offline tests cover request-plan limits, allowed prefixes, account/container validation, SAS shape and list permission, SAS expiry/permission metadata without token leakage, expected road-network and traffic path layouts, invalid path rejection, Azure XML listing parsing, continuation-marker handling, matched map-version/tile/date candidates, network shards and unmatched-tile rejection. Tests make no network requests and require only the Python standard library.

### User commands

From the repository root in Windows PowerShell, first pull the research branch and run:

~~~powershell
git pull origin phase-2/source-feasibility
py -3.12 .\experiments\source-probes\stage-c\test_tomtom_traffic_stats_batch.py
py -3.12 .\experiments\source-probes\stage-c\probe_tomtom_traffic_stats_batch.py --show-plan
~~~

Only after the user has independently started the Batch evaluation, selected a sample area, received the Azure delivery details, and checked that the portal did not require payment details or a paid commitment, run:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_tomtom_traffic_stats_batch.py --inventory
~~~

The user should type the sample area label, storage account and container, then paste the SAS query string into the hidden prompt. Do not paste the SAS token into chat, .env, a command argument, a screenshot or GitHub. If the portal requires payment details, upgrade, purchase or a paid commitment, stop and report that screen instead of proceeding.

### Follow-up tests after inventory review

No download or Avro parser is included in this first pass. The inventory determines whether a sample is small enough and whether a complete pair can be selected. After reviewing the manifest and sample-area label, prepare the next bounded step to:
1. Download only the selected Road Network and one dated Traffic Stats file set for the same OPEN_DSEG map version and tile; impose explicit per-file and total-byte caps before transfer.
2. Verify storage transfer completion, declared versus received bytes and SHA-256; do not commit files.
3. Parse the gzip-wrapped Avro streams incrementally, validating the Road Network and hourly Traffic Stats schemas without loading a multi-million-row week into memory.
4. Check dsegId integrity, same-version join coverage, duplicate IDs/segment-hour keys, geometry/WKT coordinate validity, FRC and verified speed-limit semantics, time-zone metadata, UTC hour range, missing hourly observations, finite/non-negative speed metrics and the 19-percentile array (or documented empty case).
5. Convert m/h to km/h only in derived analysis while preserving raw values. Treat absent segment-hour rows as no observed data, never as zero traffic or closure.
6. Use segment geometry, not tile IDs, to test for Chennai Port and Kamarajar Port geography separately. If the sample is from another city, it can validate the file schema and processing approach only; it cannot demonstrate Chennai pilot coverage.
7. Record the path-derived date, map version and identifier type as provenance because those values are not stored inside each Avro record. Join only files with the same map version and dsegId.

No technical or geographic pass is claimed until actual downloaded data is inspected. Even a technically valid sample from another city is not evidence that TomTom has road coverage around Chennai/Ennore/Kamarajar.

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

**Stage C evidence accounting:** The existing 11 offline tests passed in the user's environment. The original live probe returned HTTP 401 on the first Orbis v2 request and stopped as designed. The independent `requests` diagnostic also returned HTTP 401. No Traffic Stats API or Batch request, download, sample inspection or Chennai coverage test has been performed.

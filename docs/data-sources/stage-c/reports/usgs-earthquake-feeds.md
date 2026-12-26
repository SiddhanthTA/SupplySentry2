# Stage C — USGS Earthquake Feeds / ComCat Comparator Report

**Research date:** 2026-12-26  
**Branch:** \`phase-2/source-feasibility\`  
**Portfolio item:** 15 of 15, conditional comparator  
**Comparison target:** GDACS (portfolio item 6)  
**Pilot:** Chennai Port and Kamarajar Port, Tamil Nadu, India  
**Status:** Official API contract re-verified 2026-12-26; probe v1.0.1 and 25 offline regression tests prepared; user-run retrieval pending

## 1. Purpose and decision question

USGS earthquake data are being considered only as a **conditional comparator to GDACS**, not as an automatically retained source. The experiment asks:

1. Does USGS return usable earthquake records near either pilot port in the same historical calendar window used for the saved GDACS sample?
2. Does its event schema, source identifiers, timestamps, magnitude/depth fields or event-detail product inventory add material information beyond the GDACS sample?
3. Is that added information useful enough to justify retaining a second earthquake source, given that GDACS already discovers earthquakes alongside floods and tropical cyclones?

The source is not a tsunami warning service, port-closure service, seismic impact model, damage assessment or shipment-disruption record. An earthquake epicentre near a port does not establish that the port, road, airport, vessel, route or shipment was affected.

## 2. Official source and access method

USGS ANSS Comprehensive Earthquake Catalog (ComCat):

- ComCat overview: https://earthquake.usgs.gov/data/comcat/
- FDSN Event Web Service API documentation: https://earthquake.usgs.gov/fdsnws/event/1/
- Exact query endpoint used by the probe: `https://earthquake.usgs.gov/fdsnws/event/1/query`
- GeoJSON summary format: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php
- GeoJSON detail format: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php
- ComCat data products: https://earthquake.usgs.gov/data/products/
- USGS data licensing: https://www.usgs.gov/data-management/data-licensing

USGS provides predefined rolling GeoJSON feeds (past hour, day, 7 days and 30 days) and a custom FDSN Event Web Service for time-, location- and magnitude-filtered catalog queries. The official API documentation recommends the real-time GeoJSON feeds for automated real-time display when possible. This experiment instead uses the custom FDSN query because the test must match the **fixed historical GDACS date window and separate port-centred radii**. It is a bounded research comparison, not a continuous polling implementation.

The query requests GeoJSON and the earthquake event type. It uses the documented `latitude`, `longitude` and `maxradiuskm` circle-search parameters, with two separate 250 km circles centred on the named ports. USGS explicitly documents `maxradiuskm` as kilometres and makes it mutually exclusive with `maxradius`. The request also uses `orderby=time` and `limit=1000`; the current API documentation says time-ordered requests with a limit of 1,000 or less are not subject to its stated time-range restriction. The fixed date bounds omit a timezone suffix intentionally because the service explicitly assumes UTC when none is supplied. `nodata=204` requests the documented no-data status. [Official API documentation](https://earthquake.usgs.gov/fdsnws/event/1/) The two centres remain separate even though their query areas overlap. An event returned by both queries is expected overlap, not a duplicate-source record; it is deduplicated by USGS event ID while retaining both query memberships.

## 3. Matched test window and geography

The earlier GDACS probe used the date labels **2026-12-10 through 2026-12-24**, inclusive (15 calendar dates). The USGS query uses the equivalent fixed UTC interval:

- Start: \`2026-12-10T00:00:00 UTC\`
- End: \`2026-12-24T23:59:59 UTC\`

This permits a matched calendar-window comparison. It does not resolve the GDACS timestamp timezone question: the earlier audit found that GDACS event date strings were timezone-naive, so the comparator deliberately avoids treating an exact time-of-day match as authoritative.

The two USGS search centres reuse the pilot coordinates already used by the GDACS proximity audit:

| Port | Latitude | Longitude | Query radius |
|---|---:|---:|---:|
| Chennai Port | 13.1012056 | 80.2967783 | 250 km |
| Kamarajar Port | 13.2583333 | 80.3500000 | 250 km |

The 250 km distance is a project screening threshold chosen for this comparison. It is **not** a USGS-defined impact radius, a seismic intensity boundary or a measure of port exposure. The script also calculates each event's point-to-port distance and records whether it falls within 25, 50, 100 or 250 km. These distances are only epicentre proximity measures.

## 4. Bounded request design

Probe:

\`experiments/source-probes/stage-c/probe_usgs_earthquake_feeds.py\`

The maximum is **four sequential GET requests**:

1. One ComCat GeoJSON query within 250 km of Chennai Port for the fixed UTC window.
2. One equivalent query within 250 km of Kamarajar Port.
3. At most one event-detail GeoJSON request for a selected returned event.
4. At most one further event-detail request for a second unique event.

Detail examples are selected deterministically from the returned events, prioritising available significance, magnitude and update time. If no local event has a usable detail URL, no detail request is made. Detail documents are used only to inventory product types and product statuses; product attachments, ShakeMap files, DYFI files and other linked content are not downloaded.

Request safeguards:

- Python standard library only; no new packages.
- No API key, login, account or paid access.
- 45-second timeout; response caps of 5 MiB for each query and 2 MiB for each detail document.
- No retries, pagination, bulk download or database changes.
- Official USGS host allowlist, including redirect validation.
- Stop on HTTP 401, 403 or 429; do not retry or bypass.
- The API's documented no-data response HTTP 204 is treated as a valid empty result, not a malformed JSON response.
- Each port query has a 1,000-record limit. Reaching it triggers a completeness warning and marks the overall USGS query set incomplete; the comparator must not interpret an incomplete/failed query as evidence that no local events exist.
- Raw responses, event CSV and summary are written locally and must not be committed.

The FDSN documentation permits GeoJSON, an event-type filter, circle searches using latitude/longitude/radius, UTC date-time parameters and a maximum query limit of 20,000. It also documents a no-data status option. This probe deliberately uses a smaller 1,000-record per-query cap and the default time ordering.

## 5. Data and quality checks

### Request and response integrity

- HTTP status, JSON media type, final HTTPS URL host, duration, declared/actual bytes and response cap. Only JSON media types are parsed; off-domain or non-HTTPS destinations are refused.
- Valid JSON and GeoJSON FeatureCollection.
- Feature count compared with the response metadata count, where supplied.
- HTTP 204 and empty FeatureCollection handled as valid no-data outcomes.
- 1,000-record cap detection.

### Event structure and semantics

- GeoJSON Feature identity and stable event ID.
- Point geometry and valid longitude/latitude ranges.
- Origin time and update time parsed from epoch milliseconds and retained in UTC.
- Origin time inside the requested time window.
- Returned event type is earthquake.
- Magnitude and magnitude type preserved separately.
- Epicentre depth retained in kilometres, without normalisation; location/depth uncertainty, magnitude uncertainty, station count, azimuthal gap and related quality indicators are preserved when the API supplies them.
- Net, code, alternate IDs, place, status, PAGER alert, significance and tsunami flag preserved as published.
- Missing optional values counted, not replaced with zero or guessed.
- Duplicate IDs within one port query flagged; overlap between the two port queries deduplicated and recorded as expected.
- Distances recalculated to both ports, with 25/50/100/250 km bands.
- Any event outside the requested radius or time interval is explicitly flagged.

### Event-detail sample

- Detail payload is a GeoJSON Feature.
- Returned detail ID must match the requested summary event ID.
- Product types and product statuses are counted, where present.
- Product availability is treated as event-specific and variable.
- Product attachment URLs are not downloaded.

### Comparison against the saved GDACS sample

The script reads the already-saved two-page GDACS pagination run locally:

\`data/source-experiments/stage-c/gdacs-pagination/run_20261224T125127Z/\`

Expected files:

- \`raw_response_page_1_default.json\`
- \`raw_response_page_2_pagenumber_2.json\`

This is an offline read; the script does **not** make another GDACS request. It reports saved GDACS event counts, earthquake counts, unique event IDs, pilot-box point matches, and counts within 250 km of each port. It compares exact USGS/GDACS identifier tokens where available. It does not claim that different provider IDs mean different physical events.

No fuzzy timestamp match is attempted because the GDACS audit found timezone-naive timestamps and the provider's timezone convention remains unresolved. The prior GDACS two-page sample also reached the 100-record cap on both pages. Any USGS records absent from those pages may therefore be described only as additional relative to the **retrieved GDACS sample**, not unique relative to the complete GDACS service result.

If the expected saved GDACS folder is absent, the script records that comparison as unavailable; the USGS requests and results can still be inspected. Supply an alternate saved-run location with \`--gdacs-run-dir\`, or explicitly skip the saved-sample comparison with \`--skip-gdacs-comparison\`.

## 6. Existing GDACS evidence and why this comparison is conditional

The completed GDACS two-page sample contains 200 records: 182 earthquakes, 15 floods and 3 tropical cyclones. Both pages contained 100 records and both reached the documented page cap. The audit found:

- 200 unique IDs and no cross-page overlap.
- 200 valid Point geometries and no required-property gaps.
- Zero point matches inside the coarse Chennai–Ennore–Kamarajar pilot bounding box.
- Zero events within 25, 50, 100 or 250 km of either port.
- The nearest returned event was 1,692.368 km from Kamarajar Port.
- All 200 records' \`fromdate\`, \`todate\` and \`datemodified\` values parsed, but all were timezone-naive.

This is a bounded saved sample, not a complete GDACS inventory. The USGS comparison can test whether another catalog supplies local earthquake records and richer event metadata for the same calendar window. It cannot establish full-dataset uniqueness unless GDACS query completeness and time semantics are separately resolved.

The comparator decision is deliberately conservative:

- If USGS returns no local earthquake records in this fixed window, that is no evidence of additional local event coverage for this sample; it does not prove USGS is generally irrelevant.
- If USGS returns local records while the saved GDACS pages have none, call them additional only relative to those retrieved pages.
- If exact identifiers overlap, inspect the additional fields/products to establish whether USGS contributes material information.
- If identifiers differ, do not assume the underlying physical events differ.
- Retain USGS only if it contributes useful local coverage, reliable cross-source identifiers, material event detail or other evidence beyond GDACS. Otherwise mark it redundant; do not keep it merely to increase source count.

## 7. Interpretation guardrails and rights

- A ComCat earthquake record is not evidence of transport damage, port closure or supply-chain disruption.
- Epicentre-to-port distance is not an intensity, shaking, tsunami or damage footprint.
- Magnitude values from different \`magType\` scales must not be blindly combined or ranked as if they were identical.
- \`sig\` is the catalog significance field, not magnitude.
- \`alert\` is a source-provided PAGER alert field; absence is not a green alert.
- \`tsunami\` is a source flag, not a tsunami warning.
- \`time\`, \`updated\` and ComCat \`metadata.generated\` represent different times and remain separate.
- Event values may be revised as contributors update preferred origins, magnitudes and products. Preserve \`status\`, \`updated\`, \`net\`, \`code\` and alternate identifiers.
- Event-detail product availability is variable; a missing product is not proof that no shaking or impact occurred.

USGS licensing guidance is more nuanced than a blanket “public domain” label: wholly USGS-produced datasets may be released as CC0, while data produced with non-Federal contributors may require CC BY or a more restrictive licence, and some data may not be licensed by USGS. ComCat aggregates contributions from seismic networks worldwide. Cite USGS/ComCat, preserve network and event identifiers, and do not assume every event contribution or linked product has identical terms. This Stage C probe is a bounded research retrieval; downstream long-term storage, public display and redistribution of contributed records/products still require source-specific review. See the [USGS data-licensing guidance](https://www.usgs.gov/data-management/data-licensing) and [USGS credit guidance](https://www.usgs.gov/information-policies-and-instructions/acknowledging-or-crediting-usgs).

## 8. Offline regression tests and user commands

Offline tests:

\`experiments/source-probes/stage-c/test_usgs_earthquake_feeds.py\`

The 25-test suite covers query construction, port separation, distance calculations, valid/no-data/invalid GeoJSON, JSON media-type validation, coordinate validation, duplicate handling, time-window validation, metadata count consistency, event type, record-cap completeness, expected cross-port overlap, CSV preservation of both query memberships, detail-ID/product parsing, GDACS local comparison, incomplete-query decision handling, comparator decision logic, plan limits and HTTPS/USGS URL allowlisting. The suite makes no network requests.

From the repository root in Windows PowerShell:

\`\`\`powershell
py -3.12 .\experiments\source-probes\stage-c\test_usgs_earthquake_feeds.py
\`\`\`

Print the bounded plan without making requests:

\`\`\`powershell
py -3.12 .\experiments\source-probes\stage-c\probe_usgs_earthquake_feeds.py --show-plan
\`\`\`

After reviewing the plan, run the user-controlled experiment:

\`\`\`powershell
py -3.12 .\experiments\source-probes\stage-c\probe_usgs_earthquake_feeds.py
\`\`\`

Expected output folder:

\`data/source-experiments/stage-c/usgs-earthquake-feeds/run_<UTC timestamp>/\`

The run contains the compact \`summary.json\`, raw USGS GeoJSON query responses, up to two detail GeoJSON files and a deduplicated event CSV when events are returned. Keep the output local; do not commit it. Share the complete terminal output and \`summary.json\` for review. No live query is claimed until the user-run output is reviewed.

### 8.1 User-run result — 2026-12-26

The user ran the v1.0.1 probe as run `20261226T071009Z` using Python 3.12.10.

**Local validation**
- Offline regression suite: **25/25 passed**.
- `--show-plan`: displayed the verified FDSN query endpoint and fixed parameters; **zero network requests**.
- Live probe: **2 of 4 maximum GETs** were made. No detail requests were attempted because neither port query returned an event.

**Live retrieval**
- Chennai Port query: HTTP 200; `application/json; charset=utf-8`; 412-byte response; valid GeoJSON FeatureCollection; **0 features**.
- Kamarajar Port query: HTTP 200; `application/json; charset=utf-8`; 412-byte response; valid GeoJSON FeatureCollection; **0 features**.
- Both returned responses identify ComCat API version `2.9.0`, have a generation timestamp, and report the requested 1,000 limit. Neither response reached the configured limit. The API response omitted a metadata `count` property; the empty `features` arrays were parsed successfully.
- Query completeness: `true`; invalid features: 0; duplicates: 0; out-of-window records: 0; out-of-radius records: 0; warnings/errors: none.
- The two saved raw GeoJSON files were supplied and inspected; both are valid empty FeatureCollections. Their SHA-256 hashes and response metadata are recorded in the generated summary.
- Overall technical status: `PASS`. This confirms successful retrieval and parsing of a complete empty result for these two bounded queries; it does not mean the source demonstrated local event coverage.

**Saved GDACS comparison**
- Existing two-page sample: 200 features, including 182 earthquakes; both pages had reached the 100-record page cap in the earlier GDACS experiment.
- Saved GDACS sample: zero events within 250 km of Chennai Port and zero within 250 km of Kamarajar Port.
- USGS: zero returned events for both port circles in the matched 15-calendar-day window.
- Exact ID overlap: none, because the USGS query returned no events. This is not evidence that the catalogues describe different events.

**Interpretation and disposition**

For 2026-12-10 through 2026-12-24 UTC, the experiment found no ComCat earthquake epicentres within either 250 km screening circle. It therefore found no local USGS records to add to the retrieved GDACS sample in this period. The probe is technically successful, but the comparator has demonstrated **no incremental local coverage for this sample**.

Do not generalize this quiet 15-day result into “USGS is useless” or “there were no earthquakes anywhere in the region at other times.” The experiment was intentionally a matched short-window comparison. ComCat remains unpromoted and is not approved for integration. A longer historical frequency/coverage test would only be justified if independent seismic-catalogue coverage is a real project requirement; otherwise, avoid retaining a second hazard source without demonstrated value.


## 9. Current decision

**Current state:** \`DOCUMENTATION_VERIFIED; PROBE_V1.0.1_USER_RUN_COMPLETE; OFFLINE_TESTS_25_OF_25_PASS; TWO_EMPTY_GEOJSON_RESULTS_PARSED\`.

The updated v1.0.1 script and 25-test suite are committed on the research branch. The user-run probe completed on 2026-12-26 with two HTTP 200 empty FeatureCollections, no parser or quality errors and no event-detail requests. USGS ComCat remains a conditional comparator, not an approved source. The user-run result will determine whether its local earthquake coverage or event-detail metadata materially complements GDACS for the Chennai–Ennore–Kamarajar pilot. The experiment does not authorise production integration.

# Stage C — GDACS Multi-Hazard API Feasibility Report

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Source:** Global Disaster Awareness and Coordination System (GDACS)  
**Pilot geography:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Current status:** **ENDPOINT, GEOJSON PARSING AND TWO-PAGE PAGINATION SCREEN PASSED; PILOT PROXIMITY AND RIGHTS CHECKS PENDING**

## 1. Purpose and project role

GDACS is being evaluated as a cross-mode hazard-discovery source. Its role is to identify potentially relevant earthquakes, tropical cyclones and floods that may warrant further investigation around transport assets, corridors or supply-chain locations.

A GDACS event or alert is not evidence that a specific port, road, airport, route or shipment has been disrupted. GDACS must be treated as a discovery and context layer, not as an authoritative local emergency order or a verified impact record.

## 2. Official documentation findings

The official API quick-start guide states:

- GDACS data are free and available through APIs.
- The custom extraction endpoint returns GeoJSON: `/gdacsapi/api/events/geteventlist/SEARCH`.
- The documented search parameters include `eventlist`, `fromdate`, `todate` and `alertlevel`. Examples use earthquake (`EQ`), tropical cyclone (`TC`) and flood (`FL`) event codes.
- The API returns no more than 100 records at once. The guide describes `pagenumber` for retrieving further pages and recommends selective search parameters.
- The feed-reference page states that its listed popular feeds are updated every six minutes.
- The requested acknowledgement is “Global Disaster Awareness and Coordination System, GDACS”.

The March 2025 terms of use explain that some notifications and impact estimates are generated automatically and may contain uncertainties or errors. GDACS says its alerts do not replace official national/local authority information; alerts and automatic impact estimates require prior validation. It also does not guarantee completeness or timeliness.

## 3. Bounded local experiment

A standard-library Python 3.12 probe has been prepared:

`experiments/source-probes/stage-c/probe_gdacs.py`

Run from the repository root in Windows PowerShell:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_gdacs.py
~~~

The probe makes one GET request for a 14-day UTC date window, selecting the documented `EQ`, `TC` and `FL` event types and red/orange/green alert levels. It uses a 30-second timeout, a descriptive User-Agent, no automatic retries and no pagination. It preserves the raw response, records the response status, duration, byte count and SHA-256, and inspects GeoJSON shape, property keys, event-type and alert-level counts, geometry types, duplicate candidate IDs and a coarse pilot-area coordinate screen.

The approximate pilot bounding box is used only to count features with at least one coordinate vertex inside it. It is not a hazard radius, polygon-intersection test or route-impact model.

### First user-run result — 2026-12-24

Run ID `20261224T124510Z` completed the initial endpoint/structure screen:

- One request returned **HTTP 200**, a valid GeoJSON `FeatureCollection`, 134,100 response bytes and a 2.201-second response time.
- The response contained exactly **100 features**, reaching the documented per-response cap. The result may therefore be incomplete for the full 14-day search.
- Event types: 90 earthquakes (`EQ`), 9 floods (`FL`) and 1 tropical cyclone (`TC`). Alert levels: 99 green and 1 orange; no red feature appeared in this returned page.
- All 100 features had `Point` geometry. The returned schema included event and episode IDs, type, alert level, country, event dates, modification time, source, severity data and detail/report/geometry URLs.
- No duplicate event IDs were detected within this page.
- Zero returned point coordinates fell inside the coarse pilot bounding box. This describes only the returned page and this simple point-in-box test; it does **not** show that no event affected or could affect the pilot region.

**Interpretation:** the endpoint, GeoJSON parsing and initial event schema screen passed. The 100-record cap prevents treating this as a complete event inventory. The one-page test did not verify pagination.

Outputs are saved locally under `data/source-experiments/stage-c/gdacs/`. Do not commit raw experiment outputs.

### Pagination follow-up

The official quick-start guide says `pagenumber` can retrieve later blocks of up to 100 events. A bounded follow-up probe has been added at `experiments/source-probes/stage-c/probe_gdacs_pagination.py`. It makes exactly two requests for the same date window: the default first page and `pagenumber=2`, with `pagesize=100`, no retries and a 30-second timeout. It compares event IDs to determine whether page 2 contributes additional events. Even a successful two-page comparison does not prove that the full result set is exhausted.

### Two-page pagination result — 2026-12-24

Run ID `20261224T125127Z`:

- Both requests returned HTTP 200 and parsed as GeoJSON FeatureCollections.
- Page 1 returned 100 features (90 EQ, 9 FL, 1 TC); page 2 returned 100 features (92 EQ, 6 FL, 2 TC).
- Each page contained 100 unique event IDs with no duplicate IDs within that page. The intersection between the two pages was zero; page 2 contributed 100 IDs not seen on page 1.
- Both pages reached 100 records. This verifies that the documented page parameter retrieves a distinct second block, and that at least 200 matching event records were available to this query. It does **not** prove that page 2 is the final page or establish the total matching record count.
- Page 1 and page 2 had the same event-ID set as the first-page probe and a distinct second-page set, respectively; page 1's response hash matched the earlier first-page response hash.

**Interpretation:** the two-page pagination mechanism passed this bounded screen. Exhaustive collection is not a Stage C requirement; the next useful question for this pilot is whether the 200 returned event geometries are geographically close enough to merit further hazard-specific investigation.

### Consolidated final GDACS validation batch

The remaining GDACS checks should be run together and reviewed together. Do not create a sequence of one-off reruns.

**F1 — Offline spatial, temporal and schema audit of the 200 saved features**

Use the saved raw pages to report pilot-box coordinate matches, nearest-event distances to both port reference points, and counts within 25/50/100/250 km screening bands. Also audit event-ID presence and uniqueness, event type and alert-level values, timestamp parsing/timezone semantics, requested-window consistency, numeric/geographically valid coordinates, geometry types, missing required properties, and event start/end/modification-time anomalies. Screening bands are prioritisation aids, not GDACS impact radii. A Point/centroid may be a coarse location rather than the hazard footprint.

**F2 — Small event-detail and geometry-link check**

If the offline audit identifies events plausibly near the pilot, select at most three representative events (prefer the closest distinct event types where available). Inspect their documented detail and geometry URLs with a small bounded request count. Record HTTP status, content type, response shape, geometry type, coordinate coverage and whether detailed geometry improves on the list-page Point. Do not fetch every event or linked report indiscriminately. Do not treat a geometry boundary as an impact footprint without provider semantics.

**F3 — Snapshot/update semantics**

Do not run a stress test. Use the saved first-page response as the baseline and, only if a real field-semantic question remains, make one later controlled re-request of the same query. Compare event IDs, datemodified, event dates and alert levels. One later snapshot can show whether the returned page changed; it cannot establish a stable update SLA or prove unchanged records are current.

**F4 — Rights and operational-use decision**

Review current GDACS terms and attribution requirements for the intended academic prototype. Record separately whether the terms allow automated retrieval, local retention of raw responses, storage of extracted fields, derived analysis, dashboard display and redistribution. If any condition is unclear, classify GDACS as conditional and seek provider clarification before production use. Public endpoint availability is not evidence of reuse permission.

**Completion rule:** GDACS can be marked technically screened for the pilot only after F1 and F2 are reviewed. F3 is a limited snapshot check, not a reliability claim. Rights must be separately resolved before production integration. Even after these checks, GDACS alerts are hazard-awareness evidence, not confirmation of asset damage, port closure, route interruption or company exposure.

### Offline pilot-proximity follow-up

Added `experiments/source-probes/stage-c/analyze_gdacs_pilot_proximity.py`. It reads the two saved raw page files from the pagination run, makes no API requests, and reports point/geometry-vertex matches inside the coarse pilot box plus straight-line distance to the Chennai and Kamarajar reference points. It writes a per-event CSV and summary JSON beside the existing local run files. Distances are only proximity screening, not hazard-impact radii. Run:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\analyze_gdacs_pilot_proximity.py --run-dir .\data\source-experiments\stage-c\gdacs-pagination\run_20261224T125127Z
~~~

Run from the repository root:

~~~powershell
py -3.12 .\experiments\source-probes\stage-c\probe_gdacs_pagination.py
~~~

## 4. What the local output must establish

After the user runs the probe, inspect:

1. Whether the API is reachable and returns HTTP 200, a valid no-data response, or an access/error response.
2. Whether the response is a valid GeoJSON FeatureCollection and the actual property/geometry schema returned.
3. Which event types and alert levels are present in the sample.
4. Whether event identifiers, names, time fields and geometry are present and usable.
5. Whether any event geometry has a coordinate vertex inside the coarse pilot bounding box.
6. Whether duplicate candidate IDs appear in the returned page.
7. Whether the response reaches the documented 100-record limit. If so, the one-page sample may be incomplete and must not be treated as a complete event inventory.

A no-data response is not automatically an API failure. A 401/403 is an access stop; 429 is a rate-limit stop. Do not bypass either. Do not automatically retry a failed request.

## 5. Rights and interpretation limitations

The quick-start guide asks users to acknowledge GDACS as the source. The terms of use describe the data as model-based, provide it “as is”, warn that automatic alerts and impact estimates can contain errors, and require validation against authoritative scientific institutions and national authorities before decision use. The terms also disclaim guarantees of completeness and timeliness.

The official documents reviewed here do not settle every condition for long-term persistence, dashboard display, derived analytics or redistribution. Those conditions remain a separate review item before integration or public demonstration.

## 6. Preliminary assessment

**Preliminary assessment: retain as a high-priority cross-mode hazard-discovery candidate; endpoint, GeoJSON parsing and bounded two-page pagination screens passed. Pilot proximity, event-detail geometry usefulness and rights checks remain open.**

The user-run sample confirms a reachable GeoJSON search interface with usable event identifiers, event types, alert levels, dates, modification times, point geometries and severity fields. The 100-record cap was reached, so completeness remains unverified. The coarse pilot-box count was zero for this page and is not a local-impact determination.

No full-inventory or local-impact claim is made, and production integration is not approved. The remaining checks are consolidated in the final validation batch above: offline spatial/temporal/schema audit, at most three selected detail/geometry checks if relevant events are found, and one later snapshot re-request only if a specific update-semantics question remains. Rights are reviewed separately.

## 7. Official references

- [GDACS API quick start (2025)](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf)
- [GDACS API Swagger](https://www.gdacs.org/gdacsapi/swagger/index.html)
- [GDACS Feed Reference](https://www.gdacs.org/feed_reference.aspx)
- [GDACS Terms of Use (March 2025)](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf)

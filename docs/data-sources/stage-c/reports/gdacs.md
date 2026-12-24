# Stage C — GDACS Multi-Hazard API Feasibility Report

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Source:** Global Disaster Awareness and Coordination System (GDACS)  
**Pilot geography:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Current status:** **BOUNDED ENDPOINT, PARSING, PAGINATION, SPATIAL AND TEMPORAL/SCHEMA SCREENS COMPLETED; QUERY COMPLETENESS UNKNOWN; RIGHTS CONDITIONAL**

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

The probe makes one GET request over a UTC date range from 2026-12-10 through 2026-12-24 (a 14-day difference between boundary dates, covering 15 calendar dates inclusively), selecting the documented `EQ`, `TC` and `FL` event types and red/orange/green alert levels. It uses a 30-second timeout, a descriptive User-Agent, no automatic retries and no pagination. It preserves the raw response, records the response status, duration, byte count and SHA-256, and inspects GeoJSON shape, property keys, event-type and alert-level counts, geometry types, duplicate candidate IDs and a coarse pilot-area coordinate screen.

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

The final checks are grouped into one bounded offline audit. The user has completed the spatial analysis; the remaining executable audit is now available as:

`experiments/source-probes/stage-c/validate_gdacs_saved_pages.py`

**Completed spatial evidence — user-run 2026-12-24**

The existing proximity analysis read the two saved pages and made zero network requests:

- 200 features analysed; all 200 had coordinate data and all were `Point` geometries.
- All 200 event IDs were present and unique in the CSV; no missing event IDs, event types, alert levels, `fromdate`, `todate` or `datemodified` values were found in the generated event rows.
- Event types: 182 EQ, 15 FL and 3 TC. Alert levels: 199 Green and 1 Orange.
- Zero coordinate vertices fell inside the coarse pilot bounding box.
- Zero records were within 25, 50, 100 or 250 km of either port.
- Nearest returned event: an earthquake in Myanmar, 1,692.368 km from Kamarajar Port; nearest to Chennai Port was 1,702.727 km away.

This means the returned two-page sample has no apparent local proximity to the Chennai–Ennore–Kamarajar pilot. It does not prove the full date-bounded query has no relevant events because both pages reached the 100-record cap. The two-page sample was also point-based, not a complete hazard footprint.

**F1 — Consolidated offline temporal and schema audit (user-run 2026-12-24; completed)**

The user ran `experiments/source-probes/stage-c/validate_gdacs_saved_pages.py` against the two saved pages. It made zero network requests and produced `gdacs_final_validation_summary.json` and `gdacs_final_validation_events.csv`.

- 200 features audited; 200 event IDs present and unique across both pages; zero duplicate IDs within or across pages and zero cross-page overlap.
- No missing required properties. One record lacked the optional descriptive `country` value.
- Event types were all within the selected set: 182 EQ, 3 TC and 15 FL. Alert values were 199 GREEN and 1 ORANGE; no unexpected values.
- All 200 geometries were Points with coordinate data; no invalid coordinate groups were found.
- All 600 source date strings across `fromdate`, `todate` and `datemodified` parsed. No parse failures, start-after-end anomalies, calendar-window non-overlaps or modification dates after the query end date were detected.
- All 200 timestamps in each of those three fields were timezone-naive. The probe deliberately did not assign UTC. The calendar-date window check passed, but exact instant ordering/freshness semantics remain unresolved until GDACS confirms the timezone convention.
- The CSV contained 200 rows and no per-record audit flags.
- The spatial results remained unchanged: zero pilot-box matches and zero events within 25/50/100/250 km of either port.

**Interpretation:** the saved sample passes the bounded identifier, required-schema, event/alert vocabulary, timestamp-parse, calendar-window, geometry and coordinate checks. Optional country metadata has one missing value. Timezone semantics are not established. The full query inventory is not complete or proven complete because both pages reached 100 records.

**F2 — Event-detail and geometry-link check (not warranted for this returned sample)**

No event-detail or polygon request was made. No returned event fell inside the pilot box or within the 250 km project screening threshold; the closest returned point was 1,692.368 km from Kamarajar Port. This is a deliberate decision not to spend requests on a geographically remote sample, not a failure of the detail endpoint. The 250 km threshold is a project screening choice, not a GDACS impact radius. Revisit only if a later relevant query returns nearby events.

**F3 — Snapshot/update semantics (not run; deferred)**

No later snapshot request was made. The current sample is geographically remote, and no further snapshot request is justified for this pilot screen. A controlled comparison may be revisited in Stage D if GDACS remains a candidate after source-portfolio comparison. No update SLA or long-term reliability claim is made.

**F4 — Rights and operational-use review (conditional; not cleared)**

The API quick-start requests acknowledgement as “Global Disaster Awareness and Coordination System, GDACS” and points users to the March 2025 disclaimer. The disclaimer warns about model uncertainty, the need for validation against authoritative sources and the lack of a completeness/timeliness guarantee. The reviewed material does not conclusively settle every condition for automated retrieval, raw-response retention, extracted-field storage, derived analytics, dashboard display or redistribution. Keep rights conditional and seek provider clarification before production or public-facing use if these activities are intended.

**Completion rule and disposition:** the bounded technical and data-quality audit of the 200 saved records is complete. Event-detail geometry and a later snapshot are not applicable to this geographically remote sample at this stage. The two-page query remains incomplete/unknown, timestamp timezone semantics need clarification, and rights remain conditional. GDACS is retained as a cross-mode hazard-discovery candidate for comparative evaluation, but demonstrated local value for this Chennai pilot sample is low. No integration approval is granted.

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

The quick-start guide says the API data are free and requests source acknowledgement, but the March 2025 terms document primarily sets out model uncertainty, verification and service disclaimers. The official documents reviewed here do not settle every condition for long-term persistence, dashboard display, derived analytics or redistribution. Those conditions remain a separate review item before integration or public demonstration.

## 6. Preliminary assessment

**Assessment: bounded Stage C technical/data-quality screen complete for the 200 saved records; retain GDACS only as a candidate for comparative evaluation, not as an approved integration.**

The saved sample has 200 unique event IDs, no missing required properties, no unexpected event or alert values, no timestamp parse failures or calendar-window anomalies, and 200 valid Point geometries. One optional `country` value is absent. All event timestamps are timezone-naive, so their exact timezone/instant semantics remain unknown.

For the Chennai–Ennore–Kamarajar pilot, none of the 200 points fell inside the coarse pilot box or within 250 km of either port. The nearest was 1,692.368 km from Kamarajar. This shows low demonstrated local relevance in this returned sample; it does not establish that the full result set, other time windows or other supply-chain geographies lack relevant hazards.

Both pages reached the 100-record cap, so the complete 14-Dec calendar-date search result set remains unknown. The two-page pagination mechanism works, but exhaustive completeness was not tested. No event-detail/polygon or later-snapshot request was warranted for this remote sample. Rights for automated retrieval and downstream storage/display/redistribution remain conditional. Do not claim full coverage, verified local impact or production readiness.

The user's raw responses, generated CSV and JSON are local experiment artifacts and should not be committed.

## 7. Official references

- [GDACS API quick start (2025)](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf)
- [GDACS API Swagger](https://www.gdacs.org/gdacsapi/swagger/index.html)
- [GDACS Feed Reference](https://www.gdacs.org/feed_reference.aspx)
- [GDACS Terms of Use (March 2025)](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf)

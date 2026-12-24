# Stage B source assessment — USGS Earthquake Catalog and Real-Time GeoJSON Feeds

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED_AND_LIVE_FEED_RETRIEVED`; no separate local PowerShell test performed in this checkpoint.  
**Source role:** Global earthquake observations and event history, with detailed location, magnitude, depth and event status.

## 1. What the source provides

The U.S. Geological Survey (USGS) operates an earthquake event catalog and real-time feeds. Relevant data include:
- event magnitude and magnitude type;
- event location/place description;
- origin time and last-updated time;
- geographic point (longitude, latitude, depth);
- event status (for example automatic or reviewed);
- tsunami flag;
- felt reports and intensity measures where available;
- alert/PAGER level where available;
- contributing network/catalog and event identifiers;
- links to event detail, origin, phase, focal mechanism and ShakeMap products when those sub-products exist.

The real-time GeoJSON feed provides global earthquake events. The full FDSN Event Web Service supports custom historical queries and spatial/magnitude filters.

**Critical scope distinction:** USGS is an earthquake source, not an all-disaster feed. It does not provide flood, cyclone, wildfire, road closure, train delay, flight status, port closure or shipment status.

## 2. Official access and endpoints

- Real-time GeoJSON feed documentation: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php
- All earthquakes, past day GeoJSON: https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson
- Summary feed catalogue: https://earthquake.usgs.gov/earthquakes/feed/v1.0/
- FDSN Event Web Service documentation: https://earthquake.usgs.gov/fdsnws/event/1/
- USGS data licensing: https://www.usgs.gov/data-management/data-licensing
- USGS acknowledgement guidance: https://www.usgs.gov/information-policies-and-instructions/acknowledging-or-crediting-usgs

Real-time summary feeds are static HTTPS/GeoJSON URLs. The full FDSN Event Web Service uses GET query parameters:

`https://earthquake.usgs.gov/fdsnws/event/1/query`

The API supports:
- `query` for event records;
- `count` for record counts;
- `catalogs` and `contributors` for reference lists;
- `version` and `application.json` for service metadata.

The official documentation recommends using the real-time GeoJSON feeds for automated applications displaying current earthquake information because they have the best performance and availability for that purpose.

## 3. Authentication and access

- No API key, subscription or user account is stated as required for the public GeoJSON feeds or FDSN Event Web Service.
- Requests are ordinary HTTPS GET calls.
- The endpoints are publicly accessible for programmatic use.
- No paid API tier is listed.

No credentials are needed for a small feasibility query.

## 4. Data formats and response structure

### Real-time feeds
- GeoJSON (JSON FeatureCollection).
- Other real-time formats are linked by USGS, including ATOM, KML, spreadsheet and QuakeML.

### FDSN Event Web Service
- GeoJSON (`format=geojson`);
- CSV (`format=csv`);
- KML (`format=kml`);
- QuakeML 1.2 / XML (`format=quakeml` or `format=xml`);
- plain text for supported methods.

### GeoJSON structure
Top-level:
- `type: FeatureCollection`;
- `metadata.generated`, URL, title, API version, count and status;
- `bbox`;
- `features[]`.

Per event:
- `properties.mag`, `place`, `time`, `updated`, `alert`, `status`, `tsunami`, `sig`, `net`, `code`, `ids`, `sources`, `types`, `nst`, `dmin`, `rms`, `gap`, `magType`, `type`;
- `geometry.type = Point`;
- `geometry.coordinates = [longitude, latitude, depth]`;
- event `id`.

The `time` and `updated` values are Unix epoch milliseconds. Depth is in kilometres, and GeoJSON coordinate order is longitude, latitude, depth. The `alert` field can be null; not every event has a PAGER impact level.

## 5. Geographic coverage

USGS lists global earthquake events, including events outside the United States. Event detection/analysis quality depends on the underlying seismic networks and event magnitude/location; local and regional networks can contribute different levels of detail.

The feed is geographically global, but it is not a uniform sensor grid. Smaller or remote events may be less well constrained, and the number of contributing stations, azimuthal gap and distance fields help describe the strength of an event's network geometry.

For SupplySentry2, the service can supply earthquake events near ports, rail corridors, highways, airports and industrial areas worldwide. The system must calculate proximity to relevant infrastructure and not simply assume that every earthquake affects nearby transport.

## 6. Update frequency and historical depth

### Real-time summary feeds
USGS offers summary feed categories for:
- past hour;
- past day;
- past 7 days;
- past 30 days.

Each category offers significant, M4.5+, M2.5+, M1.0+ and all-earthquake variants. The official feed documentation says these summary feeds are **updated every minute**.

The summary feeds are convenient for recent event monitoring. They are not a long-term historical archive.

### Full catalog
The FDSN query API supports custom `starttime` and `endtime`, plus `updatedafter` to retrieve events updated after a given timestamp. It has long-running catalog data; the user can query historical events using dates and other filters. The API's search range limits depend on area, ordering and result limit (see below).

Do not treat the initial event origin record as immutable. A seismic solution may be revised as more data arrive. Store the event's stable ID and `updated` timestamp so a collector can detect changes. Deleted or superseded event products have explicit handling in the API, including `includedeleted` for GeoJSON/CSV and HTTP 409 behaviour for deleted events under normal queries.

## 7. Usage limits and request constraints

### Summary feeds
- The official summary feeds refresh once per minute.
- No explicit requests-per-minute or monthly API quota was found in the reviewed public documentation.
- Use conditional HTTP requests/caching where available and avoid repeatedly polling more frequently than the published update schedule.

### FDSN Event Web Service
- Maximum query result limit: **20,000 events**. Larger `limit` values generate HTTP 400.
- Time/area combinations have documented evaluation limits that may be enforced in future:
  - whole world with no limit or limit >1,000: 731 days;
  - radius/rectangle with no limit or limit >1,000: 1,830 days;
  - magnitude-sorted radius/rectangle queries: 3,660 days;
  - count queries and very large unbounded requests have a time-range × area complexity limit.
- Queries may be split into smaller time ranges or use `orderby=time` with `limit` ≤1,000 for longer time ranges.
- Supported spatial filters include rectangles (min/max latitude/longitude) and circles (`latitude`, `longitude`, `maxradius` or `maxradiuskm`).
- Other filters include `minmagnitude`, `maxmagnitude`, `mindepth`, `maxdepth`, `eventtype`, `catalog`, `contributor`, alert level and ordering.

No universal public request-per-second quota was established in the reviewed docs. The 20,000 cap is a **record/result limit**, not a number of requests per minute. Be respectful of public service load; use the purpose-built one-minute summary feed for current monitoring.

## 8. Pricing

The reviewed USGS material presents the Earthquake Catalog API and real-time feeds as public data services. No API subscription fee, per-request charge or paid quota tier is stated.

There is no account/payment setup in the documented public API workflow.

## 9. Licensing and attribution

USGS says most USGS-authored/produced information resides in the U.S. public domain and may be used without restriction; it asks users to give proper credit. The USGS Data Licensing page explains that data and compiled datasets can have different rights depending on whether they were produced by USGS employees, external collaborators or incorporate restricted third-party content.

For the USGS earthquake feed/catalog, use the underlying USGS data with source attribution, for example:

`Source: U.S. Geological Survey (USGS)`

Do not assume every image, third-party map layer or linked external product is automatically public domain merely because it appears on a USGS page. The rights of linked/embedded non-USGS material must be checked separately.

## 10. Data quality and interpretation risks

Strengths:
- official authoritative earthquake catalog;
- global event coverage;
- real-time GeoJSON feed updated every minute;
- stable event ID plus updated timestamp;
- magnitude, depth, location and supporting seismological quality indicators;
- long historical queries via FDSN service;
- multiple standard data formats;
- no API key and no published fee.

Risks:
- earthquake magnitudes from different networks may use different magnitude types;
- event records can initially be automatic and later reviewed/updated;
- some fields such as alert, felt reports or intensity may be null;
- uncertainty/coverage varies with station geometry, distance and event size;
- an earthquake occurrence alone does not establish infrastructure damage or service interruption;
- USGS earthquake data are not all-hazard data;
- no guaranteed API uptime or explicit request/minute SLA was found in the reviewed docs.

## 11. Complementarity within SupplySentry2

USGS could provide a detailed earthquake-specific signal that complements GDACS:
- GDACS may flag an event with global alert level and an impact estimate/polygon.
- USGS provides earthquake catalog details such as magnitude, depth, status, station geometry and event revisions.
- a transport-specific source (road traffic, rail operations, flight/NOTAM, port operations) can show whether a transport mode was actually affected.
- Open-Meteo may provide additional weather context, but is not an earthquake confirmation source.

There is partial overlap with GDACS earthquake alerts. Do not automatically integrate both. The extra value of USGS is the detailed earthquake catalogue, quality indicators, revised event products and longer historical queries. For a small project, GDACS alone may be enough for broad multi-hazard screening; USGS should be kept only if more detailed earthquake analysis or event validation is a project requirement.

## 12. Practical testing status and live retrieval

**Completed documentation review:** reviewed the real-time GeoJSON specification, live feed URLs, FDSN query service and query limits, USGS data licensing and acknowledgement guidance.

**Hosted live-feed retrieval succeeded:** the following current endpoint was opened and returned a machine-readable GeoJSON FeatureCollection:
`https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson`

The retrieved response reported:
- HTTP/API status field: 200;
- feed count: 246 events;
- metadata title: "USGS All Earthquakes, Past Day";
- API version: 2.8.2;
- records with event IDs, magnitude, location, origin/update time, status, source/network and [longitude, latitude, depth] geometry.

This is a successful hosted retrieval of the feed response at the research time. It does not establish sustained uptime, completeness for every region or long-term data quality.

**Not completed:** no local PowerShell/Python test, historical FDSN query, pagination/large-query test or downstream data-quality test was performed in this Stage B assessment.

For a later local verification, a small recent India-region query could use:

```powershell
$uri = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2026-12-17&endtime=2026-12-24&minlatitude=5&maxlatitude=38&minlongitude=65&maxlongitude=100&minmagnitude=3"
$response = Invoke-RestMethod -Uri $uri -Method Get
$response.metadata | ConvertTo-Json
$response.features | Select-Object -First 5 | ConvertTo-Json -Depth 8
```

A local test should check returned count, status codes, event IDs, timestamp updates, coordinate order, null fields and revised/deleted event handling. Do not run repeated one-minute polling in Stage B; use Stage C for a limited test.

## 13. Provisional assessment

**Provisional fit: strong free, global, detailed earthquake source; likely optional if GDACS alone meets broad hazard-screening needs.**

Strengths:
- global real-time feed updated every minute;
- free public HTTPS access, no API key;
- GeoJSON, CSV, KML, QuakeML/XML and text;
- detailed magnitude/depth/location/status/quality fields;
- FDSN historical search and incremental `updatedafter`;
- USGS public-domain data principle with attribution.

Limitations:
- earthquake-only; no flood/cyclone/wildfire or transport-operation records;
- some event values are automatic/updated and may change;
- some fields are missing/null;
- no published simple requests-per-minute limit found;
- 20,000 result cap per FDSN query and time/area complexity restrictions;
- no transport impact confirmation;
- partial functional overlap with GDACS.

**Stage B disposition:** retain as a high-quality earthquake-specific candidate, but do not automatically add it alongside GDACS. If the system needs detailed earthquake magnitude/depth/status/history, USGS adds useful depth. If GDACS is sufficient for initial multi-hazard risk discovery, USGS may be an optional corroboration source rather than a mandatory one.

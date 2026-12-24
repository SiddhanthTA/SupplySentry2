# Stage B source assessment — GDACS Multi-hazard Early Warning API

**Research date:** 2026-12-24  
**Project branch:** `phase-2/source-feasibility`  
**Stage:** B — detailed source feasibility  
**Assessment status:** `DOCUMENTATION_VERIFIED`; current authenticated access is not required by the public quickstart, but a live sample query was not successfully retrieved in the hosted research environment.  
**Source role:** Cross-modal natural-hazard event discovery, early warning and estimated impact geometry.

## 1. What GDACS provides

GDACS means the Global Disaster Awareness and Coordination System. It is a cooperation framework involving the European Commission (Joint Research Centre / ECHO) and United Nations entities including OCHA and UNOSAT. It aims to provide notifications and impact estimations after major sudden-onset disasters that may require international assistance.

The Multi-hazard Early Warning API provides structured event listings and event-level details for hazard types including:
- earthquakes (EQ);
- tropical cyclones (TC);
- floods (FL);
- volcanoes (VO);
- forest fires/wildfires (WF);
- drought (DR) and other event categories supported by the catalogue.

The API can return event metadata, alert level, dates, event identifiers and links to deeper resources. The API also exposes polygon/area geometry and supporting impact information for some hazard types, such as affected locations, impact estimates, timelines and population density. Exact sub-resources depend on event type.

GDACS alert levels include Green, Orange and Red (and specialised alert/assessment levels for certain event types). They are GDACS model/assessment categories, not the same thing as an official national emergency declaration.

## 2. Official documentation and endpoints

- Official API Swagger: https://www.gdacs.org/gdacsapi/swagger/index.html
- Official API quickstart v2 (March 2025): https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf
- XML feed reference: https://www.gdacs.org/feed_reference.aspx
- GDACS terms of use (March 2025): https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf
- GDACS event platform: https://www.gdacs.org/
- Contact / technical issues: https://www.gdacs.org/About/contactus.aspx

Main documented search endpoint:

`https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH`

The quickstart shows filtering by event type, date range and alert level. It also documents a cached collection endpoint:

`https://www.gdacs.org/gdacsapi/api/events/geteventlist/events4app`

Other event-level endpoints exposed in the Swagger catalogue include:
- `/api/events/geteventdata` — event detail data;
- `/api/polygons/getgeometry` — event polygons;
- `/api/Export/getaffectedlocations` — affected locations for supported events;
- `/api/Export/getimpact` — impact analysis for supported events;
- `/api/Export/gettimeline` — tropical cyclone timeline;
- `/api/News/getnewsbygdacskey` — news/resource information related to event key;
- Flood GFM endpoints for observed flood mapping products.

The precise field list and parameter constraints must be taken from the Swagger operation for each endpoint and checked against actual JSON.

## 3. Authentication and access

The GDACS API quickstart says data are free and available through the APIs. It does not describe an API-key or login requirement for the documented public event-search endpoint or XML feeds.

The service is accessible through ordinary HTTPS requests. The official quickstart explicitly shows the API URL and query parameters and provides XML feed-reference URLs.

No account or credential creation is required by the documented public quickstart. No key was requested or used for this assessment.

## 4. Formats and data structure

Verified formats:
- **GeoJSON** for the custom event-search API and event/polygon geometry;
- **XML** for the most-requested public feeds via the feed reference page;
- **KML** for geospatial display/export; the bulk KML endpoint is limited to the last four days, while a single event's KML can be obtained from its resource page;
- supporting event sublevels can be retrieved through separate endpoints.

The quickstart specifically says the XML feed has essentially the same basic information as the API but a different schema. Do not assume XML and GeoJSON are field-for-field identical.

The event list is a collection of GeoJSON event objects. The event key combines event type, event ID and episode ID; episode ID matters because the same event may be updated across episodes. Preserve the original identifiers and update timestamps.

## 5. Geographic coverage

GDACS is a global disaster-awareness system. It lists events worldwide and offers event and polygon geometry where available.

The coverage is hazard/product dependent:
- earthquake and tropical cyclone alerts are globally relevant;
- flood data and impact mapping depend on the event/model and underlying available observations;
- wildfire/volcano and other hazard products may have separate detection and modelling boundaries;
- not every event has a precise impact polygon or all sublevel datasets.

A global event database does not mean all hazards are monitored with equal completeness or local resolution. It is an international early-warning and impact-estimation product, not a replacement for each country's official hazard agency.

## 6. Update frequency and historical depth

- GDACS terms state alerts are issued in **near-real-time**.
- The quickstart says the API stores a collection cache and recommends checking the cached `events4app` method or a filtered search and comparing the `datetime` property to detect updates before making another query.
- It supports custom date ranges in search, including examples covering two years for earthquakes and six months for floods.
- The latest-events KML bulk download is limited to events from the last four days; single-event KML is separately accessible.
- The reviewed public documentation does not establish a guaranteed maximum update latency, a formal historical retention period or a service uptime SLA.

Do not confuse near-real-time publication with a completeness/latency guarantee. The terms explicitly disclaim guarantee of alert completeness and timeliness.

## 7. Usage limits and rate limits

The GDACS API quickstart states:
- **maximum 100 event records per response**;
- results are ordered by date using the `todate` property;
- use `pagenumber` for subsequent blocks of 100;
- use `pagesize` to request a smaller block;
- use selective event types, dates and alert levels to reduce unnecessary requests.

The quickstart recommends saving the event collection and checking the `datetime` property for updates before repeatedly querying.

No numeric requests-per-minute, daily quota, per-key limit or paid usage tier is published in the reviewed public quickstart. Because the API is free and public, do not interpret that as permission for aggressive polling. Use caching, conservative schedules and bounded date searches.

## 8. Pricing

The official GDACS API quickstart states: **GDACS data are free and available through its APIs**. No paid tier, API subscription fee or per-request charge is described in the public documentation.

This is a positive fit for an academic feasibility project. Free access does not remove the provider's disclaimer, attribution or completeness limitations.

## 9. Licensing and reuse terms

The official quickstart asks users to acknowledge the source as:

`Global Disaster Awareness and Coordination System, GDACS`

It directs users to the March 2025 terms-of-use document.

The terms state:
- GDACS products combine scientific data and authoritative-source information through models and (semi)automatic algorithms;
- some earthquake, tsunami and tropical cyclone notifications are automatically generated and not human-reviewed before issue;
- alerts and impact estimates may contain uncertainty and errors;
- GDACS alerts do not replace or override local/national official alerts;
- GDACS information is "as is" without warranty;
- near-real-time alerts have no guarantee of completeness or timeliness;
- downtime and frequent data changes without prior notice may occur.

The quickstart's attribution request is clear, but the March 2025 terms are primarily a disclaimer and do not provide a broad, explicit commercial redistribution licence for every underlying source or image. Some event resource entries carry a European Union CC BY 4.0 copyright notice, but that event-level notice should not automatically be generalised to every GDACS resource.

For SupplySentry2:
- preserve GDACS source attribution and direct event links;
- preserve the event type/ID/episode and source update timestamps;
- check the resource-specific copyright notice before redistributing attached maps, images or third-party data;
- do not present GDACS as an official national authority;
- do not use a GDACS alert alone as confirmation of transport closure or a safety decision.

## 10. Data quality and interpretation risks

Strengths:
- global multi-hazard event discovery;
- public free API;
- GeoJSON geometry and XML feed alternatives;
- event-level sub-resource retrieval;
- date/type/alert-level filters;
- 100-record paging and an update-check recommendation;
- source acknowledgement is specified.

Risks:
- automatic earthquake, tsunami and tropical cyclone alerts may not be expert-reviewed before issue;
- GDACS alert level and impact estimates are model-derived, not confirmed ground truth;
- flood/impact geometry depends on available data and methods;
- provider explicitly warns that records may be incomplete, late or temporarily unavailable;
- no uptime SLA;
- 100 results per response means paging or filtered queries for larger event ranges;
- different event types may have different sub-resource schemas;
- a disaster footprint does not show a road/rail/airport closure by itself.

## 11. Complementarity within SupplySentry2

GDACS could be one shared hazard-discovery source for all transport modes:
- road: earthquake/flood/fire/cyclone event geometry can be spatially compared with road traffic incidents and road corridors;
- rail: hazard areas can be compared with rail movement/cancellation reports and the railway network;
- aviation: storm/volcano/hazard areas can be compared with airport locations, NOTAMs and flight status;
- maritime: cyclone/flood/earthquake events can be compared with ports, sea corridors, marine conditions and ship/port activity.

Its role is **hazard discovery and context**, not proof of transport impact. A second operational source should corroborate any transport effect.

Potential complementarity:
- Open-Meteo gives continuous point/grid weather forecasts/reanalysis;
- GDACS gives discrete named disaster events, alert levels and impact areas;
- a transport-specific feed reports actual traffic, train, flight or port disruption.

This is a strong, non-redundant combination when spatial and temporal matching is implemented correctly.

## 12. Practical testing status and next test

**Completed:** reviewed current Swagger operation catalogue, official quickstart v2, XML feed reference, event resource examples, and March 2025 terms-of-use PDF. The quickstart PDF and terms PDF were visually checked.

**Hosted endpoint test:** attempted to retrieve `/api/events/geteventlist/events4app` and a small recent filtered SEARCH query from the hosted web environment. The first returned no machine-readable body in this tool; the filtered query was reported inaccessible. This is a limitation of the hosted retrieval environment and does **not** establish that GDACS is down. No HTTP status or parsed payload was obtained.

**Not completed:** no authenticated API call (not required in docs) was executed with Python/PowerShell, no page-2 test, no event polygon parsing, and no field-level data-quality check.

When entering Stage C, use one small query first, for example:

```powershell
$uri = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=EQ%3BTC%3BFL&fromdate=2026-12-17&todate=2026-12-24&alertlevel=green%3Byellow%3Borange%3Bred&pagenumber=1&pagesize=5"
$response = Invoke-RestMethod -Uri $uri -Method Get
$response | ConvertTo-Json -Depth 12
```

Then inspect:
- HTTP status and response content type;
- FeatureCollection / features and event type;
- event IDs and episode IDs;
- `datetime` / update timestamp;
- alert level and event date/validity;
- geometry, coordinate reference and missing/null fields;
- page count and duplicate/update behaviour.

If a current query returns no events, test a known event ID from a GDACS event resource page rather than assuming the API is broken. Keep the query narrow and avoid frequent repeated polling.

## 13. Provisional assessment

**Provisional fit: high-priority free global multi-hazard supporting source; not a transport-operations source.**

Strengths:
- free global API without documented API-key requirement;
- GeoJSON, XML and KML outputs;
- event details and geometry;
- earthquake, cyclone, flood and other hazard coverage;
- 100 records/page and event update metadata;
- useful spatial/temporal complement to all transport modes.

Limitations:
- model-based alert and impact estimate uncertainty;
- not a local-authority emergency feed and not a confirmed transport-closure source;
- no completeness, latency or uptime guarantee;
- rate limit in requests/minute not published;
- no long-term retention guarantee in reviewed docs;
- per-event resources can have distinct terms/format.

**Stage B disposition:** retain as a high-priority shared hazard source for SupplySentry2. It has a strong chance of providing useful, non-overlapping information across road, rail, air and maritime transport. Stage C should verify actual payloads, pagination, geometry and update behaviour before approval.

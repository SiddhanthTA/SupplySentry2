# Stage C — GDACS Multi-Hazard API Feasibility Report

**Research date:** 2026-12-24  
**Branch:** `phase-2/source-feasibility`  
**Source:** Global Disaster Awareness and Coordination System (GDACS)  
**Pilot geography:** Chennai–Ennore–Kamarajar, Tamil Nadu, India  
**Current status:** **OFFICIAL API DOCUMENTATION VERIFIED; LOCAL ENDPOINT TEST PREPARED**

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

Outputs are saved locally under `data/source-experiments/stage-c/gdacs/`. Do not commit raw experiment outputs.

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

**Documentation-level assessment: retain as a high-priority cross-mode hazard-discovery candidate, pending the bounded local test.**

The official API offers a practical GeoJSON search interface for multiple hazard categories. Its value to SupplySentry2 depends on actual response structure, useful event coverage, geographic relevance, update behaviour and the ability to connect an event to a transport asset without overstating impact.

No endpoint PASS, local-area coverage claim or production-integration approval is made until the user-run probe is reviewed.

## 7. Official references

- [GDACS API quick start (2025)](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf)
- [GDACS API Swagger](https://www.gdacs.org/gdacsapi/swagger/index.html)
- [GDACS Feed Reference](https://www.gdacs.org/feed_reference.aspx)
- [GDACS Terms of Use (March 2025)](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf)

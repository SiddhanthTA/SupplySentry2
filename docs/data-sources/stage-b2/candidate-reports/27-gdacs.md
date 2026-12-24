# Stage B2 candidate 27 — Global Disaster Awareness and Coordination System (GDACS)

**B1 inventory row:** 43  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; actual event relevance and alert-quality checks remain pending.

## 1. What this is

GDACS is a global multi-hazard awareness and coordination system that provides alerts and event information for hazards such as earthquakes, tropical cyclones and floods. It is a discovery and situational-awareness source, not definitive proof of local infrastructure damage.

## 2. Evidence reviewed

- GDACS's [API quick-start guide](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf) says its API data are free and accessible through documented API and feed endpoints.
- The guide describes XML feed access and a web API that can return GeoJSON event records with custom event/date/alert filters.
- It lists KML access for recent events and links to event-specific resources.
- GDACS requests source acknowledgement and points users to its [Terms of Use](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf) and disclaimer.

## 3. Project fit and coverage

**Primary role:** global multi-hazard event discovery.  
**Mode:** cross-mode (maritime, road and air exposure context).  
**Geography:** global.  
**Time behaviour:** event-driven, with alert levels and event updates.

GDACS can provide a shared hazard discovery layer that can be spatially compared with port, airport and road assets. It complements transport-specific sources because it covers multi-hazard events. It should be used as an initial alert source and verified against the relevant national authority or a more detailed impact product.

## 4. Access, cost and rights

GDACS states that API data are free. Its quick-start guide asks users to acknowledge the source and follow the disclaimer/terms. The exact rights for persistent storage, derivative geometry and public display must be read from the current terms PDF before integration. Do not treat free API access as unconditional rights to redistribute source content.

## 5. Limitations and risks

- Alert level is a GDACS assessment, not a confirmed transport disruption classification.
- Event geometry, episode IDs and update semantics must be checked.
- The same disaster may appear as multiple alerts, updates or sub-events.
- Local impact can differ sharply within a large event polygon.
- Absence of a GDACS event does not prove absence of a hazard.

## 6. B2 disposition

**Retain as a primary cross-mode hazard-discovery candidate.** Its global coverage and structured geospatial output are complementary to transport-specific feeds. It should be treated as a discovery signal and checked against official local evidence.

## 7. Unresolved questions

1. Which event IDs and fields are stable across updates?
2. How are event episodes, alert-level changes and cancellations represented?
3. What geometric precision and uncertainty are supplied for each hazard?
4. What data may be stored, transformed and displayed under current terms?

## Sources

- [GDACS API quick-start guide](https://www.gdacs.org/Documents/2025/GDACS_API_quickstart_v2.pdf)
- [GDACS API Swagger](https://www.gdacs.org/gdacsapi/swagger/index.html)
- [GDACS feed reference](https://www.gdacs.org/feed_reference.aspx)
- [GDACS Terms of Use](https://www.gdacs.org/documents/2025/GDACS_Terms_of_use_Mar_25.pdf)
- [B1 consolidated matrix, row 43](../../source-screening-stage-b1.md)

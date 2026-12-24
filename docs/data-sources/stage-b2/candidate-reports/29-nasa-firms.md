# Stage B2 candidate 29 — NASA FIRMS

**B1 inventory row:** 45  
**B1 disposition:** CONDITIONAL  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; product latency, key entitlement and local relevance remain to be tested.

## 1. What this is

NASA's Fire Information for Resource Management System (FIRMS) distributes satellite-based active-fire and thermal-anomaly detections. It is not a general disaster feed and a hotspot does not by itself confirm a damaging facility fire.

## 2. Evidence reviewed

- The official [FIRMS area API page](https://firms2.modaps.eosdis.nasa.gov/api/area/) requires a free MAP_KEY for web-service requests.
- The API page lists a limit of 5,000 transactions per 10-minute interval; larger requests may count as multiple transactions.
- FIRMS provides different satellite/instrument products; spatial resolution, observation time, confidence and latency depend on the selected product.

## 3. Project fit and coverage

**Primary role:** satellite active-fire detection context.  
**Mode:** cross-mode natural-hazard context.  
**Geography:** global product availability, with varying satellite product coverage and revisit/latency.  
**Time behaviour:** new detections arrive with product-specific observation/processing latency.

FIRMS may help identify wildfire or major fire activity near logistics assets. It is less directly suited to industrial-facility fire verification without higher-resolution impact evidence. It can complement GDACS, which may not list every local fire hotspot.

## 4. Access, cost and rights

A free MAP_KEY is required to use web services. Published rate limits must be respected. The precise terms for selected product data, attribution, storage and display should be recorded from the corresponding NASA product documentation before integration. No paid plan is assumed.

## 5. Limitations and risks

- Satellite detections have false positives and omissions, and cloud/smoke or sensor timing can affect observations.
- A hotspot may represent a small fire, industrial heat source or other thermal anomaly; it does not automatically prove a facility incident.
- Observation time and API retrieval time must be kept separate.
- Global availability does not guarantee detection of small fires or coverage at the exact required moment.
- Rate limits can be consumed quickly by broad area/time queries.

## 6. B2 disposition

**Retain as a conditional optional hazard source**, not a primary first-wave connector. Promote only if fire is a material target hazard and the satellite product's resolution, latency and local relevance justify the extra complexity.

## 7. Unresolved questions

1. Which instrument/product and near-real-time latency would be used?
2. Does it detect events at a useful scale around ports, roads and airports?
3. What confidence and quality flags must be retained?
4. What data licence and attribution conditions apply to stored/displayed detections?

## Sources

- [NASA FIRMS Area API](https://firms2.modaps.eosdis.nasa.gov/api/area/)
- [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/)
- [B1 consolidated matrix, row 45](../../source-screening-stage-b1.md)

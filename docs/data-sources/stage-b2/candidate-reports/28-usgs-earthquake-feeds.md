# Stage B2 candidate 28 — USGS Earthquake Feeds

**B1 inventory row:** 44  
**B1 disposition:** KEEP  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED; historical and local event relevance require validation.

## 1. What this is

USGS provides authoritative earthquake event feeds and a searchable earthquake catalog. The summary GeoJSON feeds are designed for programmatic use and carry event metadata and geographic coordinates.

## 2. Evidence reviewed

- The official [GeoJSON Summary Format page](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php) describes summary feeds for different recent time windows and magnitude classes. The output is a GeoJSON FeatureCollection with metadata and event features.
- The detailed [FDSN Event Web Service documentation](https://earthquake.usgs.gov/fdsnws/event/1/USGS) supports custom queries using time, magnitude, geography and output format parameters. USGS recommends summary GeoJSON feeds for automated applications that need current event displays because they provide the best performance and availability for that use.
- The service documentation states timestamps use ISO 8601 and assume UTC when no timezone is provided.

## 3. Project fit and coverage

**Primary role:** earthquake event discovery and spatial hazard context.  
**Mode:** cross-mode; earthquakes can affect port, road and airport infrastructure.  
**Geography:** global catalog, subject to the source's seismic network and event-location uncertainty.  
**Time behaviour:** summary feeds are time-windowed and refreshed; catalog queries support historical retrieval.

This source is complementary to GDACS because it provides detailed earthquake-specific event records. A USGS event is not evidence of damage or closure at a facility; magnitude, depth, location uncertainty, event status and distance must be considered.

## 4. Access, cost and rights

The public GeoJSON and catalog services are documented for programmatic use. No API key or paid subscription is identified for these ordinary endpoints. US government public data are generally open, but check the relevant USGS information/citation guidance before display and preserve source attribution. Request frequency should remain controlled and use the recommended feeds.

## 5. Limitations and risks

- Earthquake epicentres and magnitude estimates can be revised.
- Smaller or remote events may have lower location precision.
- Magnitude and distance alone do not prove transport asset impact.
- USGS and GDACS may report overlapping events; deduplicate by source-native IDs and event matching without discarding provenance.
- Summary feeds cover bounded recent windows; historical analysis needs the catalog service.

## 6. B2 disposition

**Retain as a complementary hazard-specific candidate**, especially if earthquake detail is needed beyond GDACS. It should not be integrated automatically if GDACS already provides enough earthquake fields for the project. Compare fields and event coverage first.

## 7. Unresolved questions

1. Does the recent event feed provide any pilot-relevant nearby events in the evaluation period?
2. Which fields and revision/status changes are needed to preserve event history?
3. Does USGS add materially better detail than GDACS for the chosen event types?
4. What deduplication method will retain both source records and their provenance?

## Sources

- [USGS GeoJSON Summary Format](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php)
- [USGS FDSN Event Web Service](https://earthquake.usgs.gov/fdsnws/event/1/USGS)
- [B1 consolidated matrix, row 44](../../source-screening-stage-b1.md)

# Data Quality Assessment — Initial Framework

**Status:** framework proposal plus one narrow endpoint observation; not a completed multi-source audit.

## 1. Quality dimensions

| Dimension | What to inspect | Possible failure |
|---|---|---|
| Completeness | ID, category, event time, location, geometry, validity, source URL | Cannot identify, date or locate record |
| Validity | Types, allowed ranges, enums, coordinate bounds, timestamp parse | Impossible dates or coordinates |
| Timeliness | Publication-to-retrieval lag, observation age, provider refresh, expiry | Old warning shown as current |
| Temporal semantics | Event vs issue vs observation vs forecast valid time | Forecast mistaken for observation |
| Geospatial precision | Point/line/polygon, coordinate order, CRS, uncertainty | Nearby event falsely assigned to facility |
| Consistency | Provider ID changes, conflicting coordinates, units and categories | Unexplained field drift |
| Uniqueness | Repeated IDs, URLs, content and syndicated articles | Duplicate event cluster |
| Provenance | Provider, URL, provider ID, retrieval time, licence, transformation | Result cannot be audited |
| Persistence | Does record update, disappear, expire, cancel or get superseded? | Current state becomes stale |
| Coverage | Countries, regions, modes, event types and sensor blind spots | Global claims exceed provider reach |
| Interpretability | Meaning of severity, location and activity metrics | Number interpreted incorrectly |
| Reproducibility | Can query, time window, version and dataset be retrieved again? | Experiments cannot be repeated |

## 2. Recommended tests

### A. Schema and field tests

- Record native field names and types before mapping to a common structure.
- Preserve the distinction between a missing property and explicit JSON null where possible.
- Track the percentage of records with a provider ID, parseable event/observation time, usable location and source-specific essential attributes.
- Do not assume every record has the same shape.
- Preserve unrecognised source-specific properties in the raw payload.

### B. Timestamp tests

Keep these concepts distinct:
- Event time: when the event is said to have happened.
- Published/issued time: when the provider published or issued the record.
- Observation time: when a measurement was observed.
- Valid-from and valid-until: when a warning or condition applies.
- Forecast reference time: when a forecast run was initialized.
- Forecast valid time: the time a forecast value describes.
- Retrieval time: when SupplySentry fetched the record.
- Provider-updated time: when the provider says the record changed.

Check timezone and UTC offset, daylight-saving handling, Unix seconds versus milliseconds, impossible future/past values, out-of-order updates and expiry/cancellation.

### C. Geospatial tests

- Record the source CRS. If source data is WGS84 longitude/latitude, record EPSG:4326.
- GeoJSON uses longitude, latitude (and optional elevation/depth) coordinate order. Do not swap based on field names alone.
- Verify geometry type: Point, LineString, Polygon, MultiPolygon or other.
- Validate coordinate ranges, polygon ring closure and coordinate count.
- Preserve source geometry and original precision.
- Record positional uncertainty or affected-area extent where the provider states it.
- A point centroid is not an affected-area polygon. Do not buffer it by an invented radius and call the result an impact area.
- For coarse regional geography, use region-level exposure rather than exact facility matching.

### D. Duplicate and update tests

Use two stages:
1. Same-source identity: stable provider ID, source URL and revision/update time.
2. Cross-source candidate matching: time proximity, spatial overlap/proximity, normalized event class and title/entity similarity.

Fuzzy matching creates a candidate relationship, not permission to delete source records. Keep all provider evidence and updates. A later report may be a correction or separate event.

For updateable sources, keep record history/version snapshots where terms allow. Identify whether the provider appends, replaces, cancels or expires records. Do not infer deletion from absence in a partial query.

### E. Weather and measurement tests

- Keep provider units and variable definitions.
- Inspect sentinel values and null semantics.
- Compare requested coordinates with returned model grid coordinates.
- Record model name, run/reference time, forecast horizon and returned grid location.
- Distinguish forecast, reanalysis, hindcast and in-situ observations.
- Never infer operational closure from high wind, waves, rainfall or visibility alone.

### F. Transport activity tests

- Port activity metrics may be estimated from AIS and port geofences. Validate definitions, vessel classes, gaps and update lag.
- Aircraft state vectors depend on receiver coverage and do not indicate cargo status.
- Traffic-flow estimates are not the same as official closure notices.
- Record units, aggregation interval and geographic area before comparing daily or hourly metrics.

## 3. First observed quality notes — USGS

The USGS past-day GeoJSON feed was retrieved and parsed in the hosted research session on 2026-12-23. Response metadata reported status 200, 225 features and feed-generation time 2026-12-23T12:14:59Z.

The inspected payload had:
- GeoJSON FeatureCollection and feature IDs.
- Properties including magnitude, place, event time, update time, source/status/alert and tsunami-related fields.
- Point geometry with coordinate order longitude, latitude, depth.
- Optional properties that may be null, such as felt/alert-related values in inspected examples.

This establishes:
- The endpoint was reachable through hosted retrieval at that time.
- The response was valid JSON/GeoJSON at a high level.
- Records expose useful IDs, timestamps and point geometry.

It does not establish:
- Correctness/completeness across every returned feature.
- Duplicate-free data or stable IDs across later updates.
- Location uncertainty for each event.
- Operational transport impact.
- Local Windows PowerShell reachability.
- Production SLA or terms approval.

Therefore USGS is ENDPOINT_TESTED and RESPONSE_PARSED; full DATA_QUALITY_CHECKED remains pending.

## 4. Highest-value source-specific checks

| Source | Quality checks |
|---|---|
| GDACS | ID stability, alert revisions, geometry type, event time vs issue time, history pagination |
| Copernicus EMS | Activation issue/last-update times, centroid vs AOI geometry, product versions, product acquisition/processing time, activation-to-product lag, restricted/sensitive products |
| GloFAS / Global Flood Monitoring | Forecast reference/valid times, basin/grid resolution, forecast lead time, hydrological variable units, satellite observation time, missing/quality flags |
| Open-Meteo Marine | Requested vs returned grid point, units, forecast run time, valid time, coastal nulls, horizon |
| PortWatch | Latest actual date in returned rows (not service metadata edit time), port IDs, daily gaps, metric definitions, no geometry in daily table |
| IMD | Issue/validity semantics, port IDs, Coastal Bulletin Port Signal semantics, issuing office, cyclone arrays, polygon CRS, API version/auth/IP behaviour |
| NGA WPI | Port identifiers, ambiguous duplicate names, coordinate CRS, data vintage and field completeness |
| UKMTO | Official ownership/support first; then IDs, coordinates, report/validity times, update history and reuse |
| NOAA Marine Cadastre AIS | MMSI stability, one-minute sampling gaps, geographic receiver coverage, vessel-type classification, UTC time, position outliers, missing vessel dimensions, U.S. EEZ scope |
| Global Fishing Watch | API product-specific coverage, fishing activity classification confidence, vessel identity resolution, AIS/VMS provenance, non-commercial terms |
| OSM/Overpass | Tag completeness, geometry, map vintage, regional variation and licence |
| HERE/TomTom | Country/road-class coverage, incident meaning, confidence/revision fields, update behaviour |
| AviationWeather | Station ID, observation/issue time, METAR/TAF/SIGMET type, geometry, 204 no-data semantics, limits |
| OpenSky | Receiver coverage, position/time gaps, null callsigns, altitude semantics and permissions |
| NASA FIRMS | Sensor/product, acquisition time, confidence, pixel footprint, location uncertainty and cloud gaps |
| RSS/GDELT | Publisher duplication, canonical URLs, publication vs crawl time, stale articles, query relevance, missing coordinates |

## 5. Proposed quality-report fields

For each source and sample window, record:
- Returned record count.
- Percentage with provider ID.
- Percentage with parseable event/observation time.
- Percentage with usable location/geometry.
- Missingness for key source-specific fields.
- Repeated IDs and cross-source duplicate candidates.
- Oldest/newest source timestamps.
- Provider update lag where measurable.
- Unparseable and out-of-range values.
- Units, coordinate order and CRS.
- Correction, cancellation, expiry and retention behaviour.
- Sample selection, retrieval timestamp and query parameters.

Do not set one universal threshold before understanding source purpose. A static port reference does not need a live refresh rate; a news discovery item may legitimately lack precise geometry.

## 6. Reporting rule

Every quality finding must state:
- Sample period and count.
- Actual tested URL or downloaded dataset version.
- Provider timestamps and retrieval timestamp.
- Tests applied.
- What was observed.
- What remains unknown.

Never generalise one sample response to a provider's entire global coverage.

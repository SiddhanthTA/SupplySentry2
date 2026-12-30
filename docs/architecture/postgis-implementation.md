# PostGIS implementation notes

## Purpose and scope

This document records the implementation conventions for the Phase 1 spatial foundation. It builds on the initial database schema and does not establish that any real-world port, terminal, road, airport, facility or route geometry has been validated.

The application uses WGS 84 coordinates with SRID 4326. Facility locations are nullable POINT geometries. Route shapes are nullable LINESTRING geometries. Geometry quality and geometry provenance remain separate from the provenance of the business record.

## Coordinate convention

All application helper inputs use the order:

1. longitude (X)
2. latitude (Y)

Longitude must be between -180 and 180 degrees. Latitude must be between -90 and 90 degrees. Values must be finite numbers. Boolean values are not accepted as coordinates.

The helper functions in app.spatial.geometry build GeoAlchemy2 WKT elements with SRID 4326. A route line requires at least two coordinate pairs and at least two distinct points.

Do not reverse coordinate order. Do not invent a point from a city name, postal code, port label or facility address. Unknown location remains NULL.

## Geometry types and integrity

- facilities.location is geometry(Point, 4326).
- transport_routes.route_geometry is geometry(LineString, 4326).
- Geometry columns are nullable because missing coordinates are a legitimate state.
- A non-null geometry must have geometry quality and geometry provenance.
- Empty geometries are rejected.
- Facility points and every route coordinate must lie within WGS 84 longitude/latitude bounds.
- PostGIS typmods enforce the declared geometry type and SRID.
- The geometry GiST indexes support spatial predicates against geometry columns.

The route geometry is an approximate or evidence-backed path shape, not a navigation instruction. Its endpoints are not required to equal facility points: a facility point may represent an organisation/site location rather than a gate, berth or entrance.

## Spatial query conventions

### Radius searches

Use facilities_within_radius(longitude, latitude, radius_m) for facility radius searches. The helper casts the stored geometry and search point to geography before calling ST_DWithin. The distance parameter is metres, not degrees. A matching GiST expression index on location::geography supports this query form.

Do not use ST_Distance on raw geometry(Point, 4326) for metre distances. Its units would be angular degrees. Geography distance calculations use metres; PostGIS documents that the geography overload of ST_DWithin accepts distance_meters and can use spatial indexes.

### Route bounding boxes

Use routes_intersecting_bbox(west, south, east, north) for route/bounding-box intersection. Bounds are WGS 84 degrees and must satisfy west < east and south < north.

Antimeridian-crossing boxes are deliberately rejected. Split them into western and eastern boxes and combine the results. This helper only tests geometric intersection; it does not determine route legality, travel time, congestion, navigability, closure or disruption.

## Indexes

The schema retains:
- GiST on facilities.location for geometry operations.
- GiST on transport_routes.route_geometry for route intersection operations.
- GiST on the expression (facilities.location::geography) for metre-based radius searches.

A query that casts an indexed geometry column to geography needs an index on the cast expression to use that index. The model declaration and Alembic revision keep the expression index in sync.

## Tests and limits

Database-free tests validate coordinate order, ranges, finite values, line construction, bounding-box inputs and generated SQL.

PostgreSQL/PostGIS integration tests validate:
- installed PostGIS and SRID 4326;
- geometry types and GiST index definitions;
- coordinate round-tripping;
- metre-based facility radius searches;
- route bounding-box intersection;
- rejection of empty and out-of-range geometries.

The integration tests are enabled with RUN_DATABASE_MIGRATION_TESTS=1 and TEST_DATABASE_URL. Run them only against the intended development/test database.

The pilot-region data remains synthetic until authoritative source coordinates and geometry are verified. The schema does not currently include authoritative port gates, berth locations, road legality, HGV restrictions or flight operations.

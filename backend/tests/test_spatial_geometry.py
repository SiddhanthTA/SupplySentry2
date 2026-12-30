"""Unit tests for WGS 84 geometry helpers and SQL query construction."""

from decimal import Decimal

import pytest
from sqlalchemy.dialects import postgresql

from app.spatial.geometry import (
    facilities_within_radius,
    linestring_from_lon_lat,
    point_from_lon_lat,
    routes_intersecting_bbox,
)


def test_point_uses_longitude_then_latitude_and_srid_4326() -> None:
    point = point_from_lon_lat(80.2707, 13.0827)

    assert point.data == "POINT(80.2707 13.0827)"
    assert point.srid == 4326


@pytest.mark.parametrize(
    ("longitude", "latitude"),
    [
        (180, 90),
        (-180, -90),
        (0, 0),
        (Decimal("80.2707"), Decimal("13.0827")),
    ],
)
def test_point_accepts_valid_wgs84_boundaries_and_decimal_values(
    longitude: int | Decimal,
    latitude: int | Decimal,
) -> None:
    point = point_from_lon_lat(longitude, latitude)

    assert point.srid == 4326


@pytest.mark.parametrize(
    ("longitude", "latitude"),
    [
        (180.0001, 0),
        (-180.0001, 0),
        (0, 90.0001),
        (0, -90.0001),
        (float("nan"), 0),
        (0, float("inf")),
    ],
)
def test_point_rejects_out_of_range_or_non_finite_values(
    longitude: float,
    latitude: float,
) -> None:
    with pytest.raises(ValueError):
        point_from_lon_lat(longitude, latitude)


def test_point_rejects_boolean_coordinates() -> None:
    with pytest.raises(TypeError):
        point_from_lon_lat(True, 13.0)


def test_linestring_builds_wgs84_coordinate_sequence() -> None:
    line = linestring_from_lon_lat(
        [(80.2707, 13.0827), (80.275, 13.085), (80.28, 13.09)]
    )

    assert line.data == (
        "LINESTRING(80.2707 13.0827, 80.275 13.085, 80.28 13.09)"
    )
    assert line.srid == 4326


@pytest.mark.parametrize(
    "coordinates",
    [
        [],
        [(80.27, 13.08)],
        [(80.27, 13.08), (80.27, 13.08)],
        [(181, 13), (80, 13)],
        [(80, 91), (81, 92)],
        [(80, 13, 5), (81, 14, 6)],
    ],
)
def test_linestring_rejects_invalid_coordinate_sequences(
    coordinates: list[tuple[float, ...]],
) -> None:
    with pytest.raises(ValueError):
        linestring_from_lon_lat(coordinates)


def test_radius_query_uses_geography_distance_instead_of_degrees() -> None:
    statement = facilities_within_radius(80.2707, 13.0827, 150)
    compiled = str(statement.compile(dialect=postgresql.dialect()))

    assert "ST_DWithin" in compiled
    assert "geography" in compiled.lower()


def test_bbox_query_uses_postgis_intersection() -> None:
    statement = routes_intersecting_bbox(80.0, 12.0, 81.0, 14.0)
    compiled = str(statement.compile(dialect=postgresql.dialect()))

    assert "ST_Intersects" in compiled
    assert "ST_MakeEnvelope" in compiled


@pytest.mark.parametrize("radius", [-1, float("inf"), float("nan"), True])
def test_radius_query_rejects_invalid_radius(radius: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        facilities_within_radius(80.0, 13.0, radius)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("west", "south", "east", "north"),
    [
        (181, 0, 182, 1),
        (0, -91, 1, 0),
        (10, 0, 9, 1),
        (0, 5, 1, 5),
        (170, -10, -170, 10),
    ],
)
def test_bbox_query_rejects_invalid_and_antimeridian_boxes(
    west: float,
    south: float,
    east: float,
    north: float,
) -> None:
    with pytest.raises(ValueError):
        routes_intersecting_bbox(west, south, east, north)

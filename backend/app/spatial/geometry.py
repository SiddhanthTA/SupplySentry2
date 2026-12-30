"""Validated WGS 84 geometry construction and spatial query helpers."""

from collections.abc import Iterable, Sequence
from decimal import Decimal
from math import isfinite

from geoalchemy2 import Geography, WKTElement
from sqlalchemy import Select, cast, func, select

from app.models.network import TransportRoute
from app.models.reference import Facility

Number = int | float | Decimal


def _finite_number(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise TypeError(f"{name} must be a real number, not {type(value).__name__}")

    number = float(value)
    if not isfinite(number):
        raise ValueError(f"{name} must be finite")

    return number


def _coordinate_pair(coordinate: Sequence[object], position: int) -> tuple[float, float]:
    if isinstance(coordinate, (str, bytes)) or len(coordinate) != 2:
        raise ValueError(
            f"Coordinate {position} must contain exactly "
            "two values: (longitude, latitude)"
        )

    longitude = _finite_number(coordinate[0], f"coordinate {position} longitude")
    latitude = _finite_number(coordinate[1], f"coordinate {position} latitude")

    if not -180 <= longitude <= 180:
        raise ValueError(f"Coordinate {position} longitude must be between -180 and 180")
    if not -90 <= latitude <= 90:
        raise ValueError(f"Coordinate {position} latitude must be between -90 and 90")

    return longitude, latitude


def _format_coordinate(value: float) -> str:
    return format(value, ".15g")


def point_from_lon_lat(longitude: Number, latitude: Number) -> WKTElement:
    """Build a WGS 84 point, always accepting longitude before latitude."""
    longitude_value, latitude_value = _coordinate_pair(
        (longitude, latitude),
        position=1,
    )
    return WKTElement(
        "POINT("
        f"{_format_coordinate(longitude_value)} "
        f"{_format_coordinate(latitude_value)}"
        ")",
        srid=4326,
    )


def linestring_from_lon_lat(
    coordinates: Iterable[Sequence[object]],
) -> WKTElement:
    """Build a WGS 84 LineString from at least two distinct lon/lat pairs."""
    points: list[tuple[float, float]] = []
    for position, coordinate in enumerate(coordinates, start=1):
        if not isinstance(coordinate, Sequence):
            raise ValueError(
                f"Coordinate {position} must be a pair: (longitude, latitude)"
            )
        points.append(_coordinate_pair(coordinate, position))

    if len(points) < 2:
        raise ValueError("A route LineString requires at least two coordinates")
    if len(set(points)) < 2:
        raise ValueError("A route LineString requires at least two distinct points")

    coordinate_text = ", ".join(
        f"{_format_coordinate(longitude)} {_format_coordinate(latitude)}"
        for longitude, latitude in points
    )
    return WKTElement(f"LINESTRING({coordinate_text})", srid=4326)


def facilities_within_radius(
    longitude: Number,
    latitude: Number,
    radius_m: Number,
) -> Select[tuple[Facility]]:
    """Select facilities within a radius measured in metres.

    Geography casts are deliberate: geometry(Point, 4326) distance units are
    degrees, while the geography overload of ST_DWithin uses metres.
    """
    radius_value = _finite_number(radius_m, "radius_m")
    if radius_value < 0:
        raise ValueError("radius_m cannot be negative")

    center = point_from_lon_lat(longitude, latitude)
    facility_geography = cast(Facility.location, Geography())
    center_geography = cast(center, Geography())

    return select(Facility).where(
        Facility.location.is_not(None),
        func.ST_DWithin(
            facility_geography,
            center_geography,
            radius_value,
        ),
    )


def routes_intersecting_bbox(
    west: Number,
    south: Number,
    east: Number,
    north: Number,
) -> Select[tuple[TransportRoute]]:
    """Select route lines intersecting a WGS 84 bounding box.

    Bounding boxes crossing the antimeridian are intentionally rejected.
    Split such a search into western and eastern boxes instead.
    """
    west_value = _finite_number(west, "west")
    south_value = _finite_number(south, "south")
    east_value = _finite_number(east, "east")
    north_value = _finite_number(north, "north")

    if not -180 <= west_value <= 180:
        raise ValueError("west must be between -180 and 180")
    if not -180 <= east_value <= 180:
        raise ValueError("east must be between -180 and 180")
    if not -90 <= south_value <= 90:
        raise ValueError("south must be between -90 and 90")
    if not -90 <= north_value <= 90:
        raise ValueError("north must be between -90 and 90")
    if west_value >= east_value:
        raise ValueError(
            "west must be less than east; split antimeridian-crossing "
            "searches into two boxes"
        )
    if south_value >= north_value:
        raise ValueError("south must be less than north")

    envelope = func.ST_MakeEnvelope(
        west_value,
        south_value,
        east_value,
        north_value,
        4326,
    )
    return select(TransportRoute).where(
        TransportRoute.route_geometry.is_not(None),
        func.ST_Intersects(TransportRoute.route_geometry, envelope),
    )

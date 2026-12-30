"""Add WGS 84 geometry guards and a geography radius-search index.

Revision ID: 20261230_02
Revises: 20261230_01
Create Date: 2026-12-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261230_02"
down_revision: str | Sequence[str] | None = "20261230_01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_facilities_location_wgs84_bounds",
        "facilities",
        "location IS NULL OR ("
        "NOT ST_IsEmpty(location) "
        "AND ST_X(location) BETWEEN -180 AND 180 "
        "AND ST_Y(location) BETWEEN -90 AND 90"
        ")",
    )
    op.create_check_constraint(
        "ck_transport_routes_geometry_wgs84_bounds",
        "transport_routes",
        "route_geometry IS NULL OR ("
        "NOT ST_IsEmpty(route_geometry) "
        "AND ST_XMin(Box3D(route_geometry)) BETWEEN -180 AND 180 "
        "AND ST_XMax(Box3D(route_geometry)) BETWEEN -180 AND 180 "
        "AND ST_YMin(Box3D(route_geometry)) BETWEEN -90 AND 90 "
        "AND ST_YMax(Box3D(route_geometry)) BETWEEN -90 AND 90"
        ")",
    )

    # The query helper casts location to geography for metre-based distance.
    # This expression index matches that cast; the ordinary geometry GiST
    # index remains available for geometry predicates and bounding boxes.
    op.create_index(
        "idx_facilities_location_geography",
        "facilities",
        [sa.text("(location::geography)")],
        postgresql_using="gist",
    )


def downgrade() -> None:
    op.drop_index(
        "idx_facilities_location_geography",
        table_name="facilities",
    )
    op.drop_constraint(
        "ck_transport_routes_geometry_wgs84_bounds",
        "transport_routes",
        type_="check",
    )
    op.drop_constraint(
        "ck_facilities_location_wgs84_bounds",
        "facilities",
        type_="check",
    )

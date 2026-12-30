"""Facilities, transport routes and their alternatives."""

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from geoalchemy2 import Geometry
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import CHAR, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import CapacityPeriod, CapacityType, GeometryQuality, TransportMode


class FacilityCapacity(TimestampMixin, Base):
    __tablename__ = "facility_capacities"
    __table_args__ = (
        Index("ix_facility_capacities_facility_type", "facility_id", "capacity_type"),
        Index("ix_facility_capacities_material", "material_id"),
        CheckConstraint(
            "capacity_value > 0",
            name="ck_facility_capacities_positive_value",
        ),
        CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from",
            name="ck_facility_capacities_valid_dates",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    capacity_type: Mapped[CapacityType] = mapped_column(
        enum_type(CapacityType, "facility_capacity_type_enum"),
        nullable=False,
    )
    capacity_value: Mapped[Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    unit_id: Mapped[UUID] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    capacity_period: Mapped[CapacityPeriod] = mapped_column(
        enum_type(CapacityPeriod, "facility_capacity_period_enum"),
        nullable=False,
        default=CapacityPeriod.INSTANT,
    )
    material_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT")
    )
    valid_from: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    valid_to: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class TransportRoute(TimestampMixin, Base):
    __tablename__ = "transport_routes"
    __table_args__ = (
        Index("ix_transport_routes_origin_mode", "origin_facility_id", "mode"),
        Index("ix_transport_routes_destination_mode", "destination_facility_id", "mode"),
        CheckConstraint(
            "origin_facility_id <> destination_facility_id",
            name="ck_transport_routes_distinct_endpoints",
        ),
        CheckConstraint(
            "estimated_transit_hours IS NULL OR estimated_transit_hours > 0",
            name="ck_transport_routes_positive_transit",
        ),
        CheckConstraint(
            "estimated_cost IS NULL OR estimated_cost >= 0",
            name="ck_transport_routes_nonnegative_cost",
        ),
        CheckConstraint(
            "(estimated_cost IS NULL AND currency_code IS NULL) OR "
            "(estimated_cost IS NOT NULL AND currency_code IS NOT NULL)",
            name="ck_transport_routes_cost_currency_pair",
        ),
        CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_transport_routes_currency_format",
        ),
        CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_unit_id IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_unit_id IS NOT NULL)",
            name="ck_transport_routes_capacity_unit_pair",
        ),
        CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_period IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_period IS NOT NULL)",
            name="ck_transport_routes_capacity_period_pair",
        ),
        CheckConstraint(
            "capacity_quantity IS NULL OR capacity_quantity > 0",
            name="ck_transport_routes_positive_capacity",
        ),
        CheckConstraint(
            "(route_geometry IS NULL AND geometry_quality IS NULL "
            "AND geometry_provenance_id IS NULL) OR "
            "(route_geometry IS NOT NULL AND geometry_quality IS NOT NULL "
            "AND geometry_provenance_id IS NOT NULL)",
            name="ck_transport_routes_geometry_metadata_complete",
        ),
        CheckConstraint(
            "route_geometry IS NULL OR (NOT ST_IsEmpty(route_geometry) "
            "AND ST_XMin(Box3D(route_geometry)) BETWEEN -180 AND 180 "
            "AND ST_XMax(Box3D(route_geometry)) BETWEEN -180 AND 180 "
            "AND ST_YMin(Box3D(route_geometry)) BETWEEN -90 AND 90 "
            "AND ST_YMax(Box3D(route_geometry)) BETWEEN -90 AND 90)",
            name="ck_transport_routes_geometry_wgs84_bounds",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    origin_facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    destination_facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    mode: Mapped[TransportMode] = mapped_column(
        enum_type(TransportMode, "transport_mode_enum"),
        nullable=False,
    )
    estimated_transit_hours: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    currency_code: Mapped[str | None] = mapped_column(CHAR(3))
    capacity_quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    capacity_unit_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT")
    )
    capacity_period: Mapped[CapacityPeriod | None] = mapped_column(
        enum_type(CapacityPeriod, "route_capacity_period_enum")
    )
    route_geometry: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="LINESTRING", srid=4326, spatial_index=True)
    )
    geometry_quality: Mapped[GeometryQuality | None] = mapped_column(
        enum_type(GeometryQuality, "route_geometry_quality_enum")
    )
    geometry_provenance_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT")
    )
    assumptions: Mapped[dict | None] = mapped_column(JSONB)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class RouteAlternative(TimestampMixin, Base):
    __tablename__ = "route_alternatives"
    __table_args__ = (
        Index("ix_route_alternatives_primary", "primary_route_id"),
        Index("ix_route_alternatives_alternative", "alternative_route_id"),
        UniqueConstraint(
            "primary_route_id",
            "alternative_route_id",
            name="uq_route_alternative_pair",
        ),
        CheckConstraint(
            "primary_route_id <> alternative_route_id",
            name="ck_route_alternatives_distinct_routes",
        ),
        CheckConstraint(
            "added_transit_hours IS NULL OR added_transit_hours >= 0",
            name="ck_route_alternatives_nonnegative_time",
        ),
        CheckConstraint(
            "added_cost_amount IS NULL OR added_cost_amount >= 0",
            name="ck_route_alternatives_nonnegative_cost",
        ),
        CheckConstraint(
            "(added_cost_amount IS NULL AND cost_currency_code IS NULL) OR "
            "(added_cost_amount IS NOT NULL AND cost_currency_code IS NOT NULL)",
            name="ck_route_alternatives_cost_currency_pair",
        ),
        CheckConstraint(
            "cost_currency_code IS NULL OR cost_currency_code ~ '^[A-Z]{3}$'",
            name="ck_route_alternatives_currency_format",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    primary_route_id: Mapped[UUID] = mapped_column(
        ForeignKey("transport_routes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    alternative_route_id: Mapped[UUID] = mapped_column(
        ForeignKey("transport_routes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    added_cost_amount: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    cost_currency_code: Mapped[str | None] = mapped_column(CHAR(3))
    added_transit_hours: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    assumptions: Mapped[dict | None] = mapped_column(JSONB)
    notes: Mapped[str | None] = mapped_column(String(500))
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )

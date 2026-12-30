"""Scenarios, shipments, route legs, inventory and consumption records."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import CHAR
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import (
    QuantityValueState,
    ScenarioStatus,
    ScenarioType,
    ShipmentLegStatus,
    ShipmentStatus,
)


class Scenario(TimestampMixin, Base):
    __tablename__ = "scenarios"
    __table_args__ = (
        Index("ix_scenarios_status_window", "status", "assumed_window_start"),
        CheckConstraint(
            "assumed_window_end IS NULL OR assumed_window_start IS NULL "
            "OR assumed_window_end >= assumed_window_start",
            name="ck_scenarios_valid_assumed_window",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    scenario_type: Mapped[ScenarioType] = mapped_column(
        enum_type(ScenarioType, "scenario_type_enum"),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(String(1200))
    assumed_window_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    assumed_window_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    status: Mapped[ScenarioStatus] = mapped_column(
        enum_type(ScenarioStatus, "scenario_status_enum"),
        nullable=False,
        default=ScenarioStatus.DRAFT,
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class Shipment(TimestampMixin, Base):
    __tablename__ = "shipments"
    __table_args__ = (
        Index("ix_shipments_buyer_status", "buyer_company_id", "status"),
        Index("ix_shipments_supplier_status", "supplier_company_id", "status"),
        Index("ix_shipments_material", "material_id"),
        Index("ix_shipments_scenario", "scenario_id"),
        Index("ix_shipments_expected_arrival", "expected_arrival_at"),
        CheckConstraint(
            "quantity > 0",
            name="ck_shipments_positive_quantity",
        ),
        CheckConstraint(
            "origin_facility_id <> destination_facility_id",
            name="ck_shipments_distinct_endpoints",
        ),
        CheckConstraint(
            "expected_arrival_at IS NULL OR expected_departure_at IS NULL "
            "OR expected_arrival_at >= expected_departure_at",
            name="ck_shipments_valid_expected_times",
        ),
        CheckConstraint(
            "actual_arrival_at IS NULL OR actual_departure_at IS NULL "
            "OR actual_arrival_at >= actual_departure_at",
            name="ck_shipments_valid_actual_times",
        ),
        CheckConstraint(
            "(freight_cost IS NULL AND currency_code IS NULL) OR "
            "(freight_cost IS NOT NULL AND currency_code IS NOT NULL)",
            name="ck_shipments_freight_cost_currency_pair",
        ),
        CheckConstraint(
            "freight_cost IS NULL OR freight_cost >= 0",
            name="ck_shipments_nonnegative_freight_cost",
        ),
        CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_shipments_currency_format",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)
    buyer_company_id: Mapped[UUID] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    supplier_company_id: Mapped[UUID] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    material_id: Mapped[UUID] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    quantity_unit_id: Mapped[UUID] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    origin_facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    destination_facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    expected_departure_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    expected_arrival_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    actual_departure_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    actual_arrival_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    status: Mapped[ShipmentStatus] = mapped_column(
        enum_type(ShipmentStatus, "shipment_status_enum"),
        nullable=False,
        default=ShipmentStatus.PLANNED,
    )
    freight_cost: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    currency_code: Mapped[str | None] = mapped_column(CHAR(3))
    scenario_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("scenarios.id", ondelete="RESTRICT")
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class ShipmentLeg(TimestampMixin, Base):
    __tablename__ = "shipment_legs"
    __table_args__ = (
        Index("ix_shipment_legs_route", "route_id"),
        UniqueConstraint(
            "shipment_id",
            "sequence_number",
            name="uq_shipment_legs_shipment_sequence",
        ),
        CheckConstraint(
            "sequence_number > 0",
            name="ck_shipment_legs_positive_sequence",
        ),
        CheckConstraint(
            "planned_arrival_at IS NULL OR planned_departure_at IS NULL "
            "OR planned_arrival_at >= planned_departure_at",
            name="ck_shipment_legs_valid_planned_times",
        ),
        CheckConstraint(
            "actual_arrival_at IS NULL OR actual_departure_at IS NULL "
            "OR actual_arrival_at >= actual_departure_at",
            name="ck_shipment_legs_valid_actual_times",
        ),
        CheckConstraint(
            "leg_cost IS NULL OR leg_cost >= 0",
            name="ck_shipment_legs_nonnegative_cost",
        ),
        CheckConstraint(
            "(leg_cost IS NULL AND currency_code IS NULL) OR "
            "(leg_cost IS NOT NULL AND currency_code IS NOT NULL)",
            name="ck_shipment_legs_cost_currency_pair",
        ),
        CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_shipment_legs_currency_format",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    shipment_id: Mapped[UUID] = mapped_column(
        ForeignKey("shipments.id", ondelete="RESTRICT"),
        nullable=False,
    )
    sequence_number: Mapped[int] = mapped_column(nullable=False)
    route_id: Mapped[UUID] = mapped_column(
        ForeignKey("transport_routes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    planned_departure_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    planned_arrival_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    actual_departure_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    actual_arrival_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    leg_cost: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    currency_code: Mapped[str | None] = mapped_column(CHAR(3))
    status: Mapped[ShipmentLegStatus] = mapped_column(
        enum_type(ShipmentLegStatus, "shipment_leg_status_enum"),
        nullable=False,
        default=ShipmentLegStatus.PLANNED,
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class InventorySnapshot(TimestampMixin, Base):
    __tablename__ = "inventory_snapshots"
    __table_args__ = (
        Index(
            "ix_inventory_snapshots_facility_material_time",
            "facility_id",
            "material_id",
            "recorded_at",
        ),
        CheckConstraint(
            "(on_hand_state = 'KNOWN' AND on_hand_quantity IS NOT NULL) OR "
            "(on_hand_state <> 'KNOWN' AND on_hand_quantity IS NULL)",
            name="ck_inventory_snapshots_on_hand_state_matches_value",
        ),
        CheckConstraint(
            "(reserved_state = 'KNOWN' AND reserved_quantity IS NOT NULL) OR "
            "(reserved_state <> 'KNOWN' AND reserved_quantity IS NULL)",
            name="ck_inventory_snapshots_reserved_state_matches_value",
        ),
        CheckConstraint(
            "on_hand_quantity IS NULL OR on_hand_quantity >= 0",
            name="ck_inventory_snapshots_nonnegative_on_hand",
        ),
        CheckConstraint(
            "reserved_quantity IS NULL OR reserved_quantity >= 0",
            name="ck_inventory_snapshots_nonnegative_reserved",
        ),
        CheckConstraint(
            "on_hand_quantity IS NULL OR reserved_quantity IS NULL "
            "OR reserved_quantity <= on_hand_quantity",
            name="ck_inventory_snapshots_reserved_not_above_on_hand",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    material_id: Mapped[UUID] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"),
        nullable=False,
    )
    on_hand_quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    on_hand_state: Mapped[QuantityValueState] = mapped_column(
        enum_type(QuantityValueState, "inventory_on_hand_state_enum"),
        nullable=False,
    )
    reserved_quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    reserved_state: Mapped[QuantityValueState] = mapped_column(
        enum_type(QuantityValueState, "inventory_reserved_state_enum"),
        nullable=False,
    )
    quantity_unit_id: Mapped[UUID] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class MaterialConsumptionRecord(TimestampMixin, Base):
    __tablename__ = "material_consumption_records"
    __table_args__ = (
        Index(
            "ix_material_consumption_facility_material_period",
            "facility_id",
            "material_id",
            "period_start",
        ),
        CheckConstraint(
            "(quantity_state = 'KNOWN' AND quantity IS NOT NULL) OR "
            "(quantity_state <> 'KNOWN' AND quantity IS NULL)",
            name="ck_material_consumption_state_matches_value",
        ),
        CheckConstraint(
            "quantity IS NULL OR quantity >= 0",
            name="ck_material_consumption_nonnegative_quantity",
        ),
        CheckConstraint(
            "period_end IS NULL OR period_start IS NULL OR period_end >= period_start",
            name="ck_material_consumption_valid_period",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    facility_id: Mapped[UUID] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    material_id: Mapped[UUID] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    quantity_state: Mapped[QuantityValueState] = mapped_column(
        enum_type(QuantityValueState, "material_consumption_quantity_state_enum"),
        nullable=False,
    )
    quantity_unit_id: Mapped[UUID] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    period_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    period_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )

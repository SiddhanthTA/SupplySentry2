"""Supplier relationships, material offers and backup supplier options."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import CHAR, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import CapacityPeriod, SupplierRelationshipStatus


class CompanySupplierRelationship(TimestampMixin, Base):
    __tablename__ = "company_supplier_relationships"
    __table_args__ = (
        Index("ix_supplier_relationships_buyer_status", "buyer_company_id", "status"),
        Index("ix_supplier_relationships_supplier", "supplier_company_id"),
        UniqueConstraint(
            "buyer_company_id",
            "supplier_company_id",
            name="uq_company_supplier_relationship_pair",
        ),
        CheckConstraint(
            "buyer_company_id <> supplier_company_id",
            name="ck_company_supplier_relationship_not_self",
        ),
        CheckConstraint(
            "ends_at IS NULL OR starts_at IS NULL OR ends_at >= starts_at",
            name="ck_company_supplier_relationship_valid_dates",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    buyer_company_id: Mapped[UUID] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    supplier_company_id: Mapped[UUID] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    status: Mapped[SupplierRelationshipStatus] = mapped_column(
        enum_type(SupplierRelationshipStatus, "supplier_relationship_status_enum"),
        nullable=False,
        default=SupplierRelationshipStatus.PENDING,
    )
    starts_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    ends_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    notes: Mapped[str | None] = mapped_column(Text)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class SupplierMaterialOffer(TimestampMixin, Base):
    __tablename__ = "supplier_material_offers"
    __table_args__ = (
        Index(
            "ix_supplier_offers_supplier_material_active",
            "supplier_company_id",
            "material_id",
            "is_active",
        ),
        UniqueConstraint(
            "id",
            "material_id",
            name="uq_supplier_material_offers_id_material",
        ),
        UniqueConstraint(
            "id",
            "material_id",
            "supplier_company_id",
            name="uq_supplier_material_offers_id_material_supplier",
        ),
        CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_period IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_period IS NOT NULL)",
            name="ck_supplier_material_offers_capacity_period_pair",
        ),
        CheckConstraint(
            "capacity_quantity IS NULL OR capacity_quantity > 0",
            name="ck_supplier_material_offers_positive_capacity",
        ),
        CheckConstraint(
            "lead_time_days IS NULL OR lead_time_days >= 0",
            name="ck_supplier_material_offers_nonnegative_lead_time",
        ),
        CheckConstraint(
            "minimum_order_quantity IS NULL OR minimum_order_quantity >= 0",
            name="ck_supplier_material_offers_nonnegative_moq",
        ),
        CheckConstraint(
            "(unit_price IS NULL AND currency_code IS NULL "
            "AND price_per_unit_id IS NULL) OR "
            "(unit_price IS NOT NULL AND currency_code IS NOT NULL "
            "AND price_per_unit_id IS NOT NULL)",
            name="ck_supplier_material_offers_price_fields_together",
        ),
        CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_supplier_material_offers_currency_format",
        ),
        CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from",
            name="ck_supplier_material_offers_valid_dates",
        ),
        CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_unit_id IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_unit_id IS NOT NULL)",
            name="ck_supplier_material_offers_capacity_unit_pair",
        ),
        CheckConstraint(
            "(minimum_order_quantity IS NULL AND minimum_order_unit_id IS NULL) OR "
            "(minimum_order_quantity IS NOT NULL AND minimum_order_unit_id IS NOT NULL)",
            name="ck_supplier_material_offers_moq_unit_pair",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    offer_code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    supplier_company_id: Mapped[UUID] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    material_id: Mapped[UUID] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"),
        nullable=False,
    )
    capacity_quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    capacity_unit_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT")
    )
    capacity_period: Mapped[CapacityPeriod | None] = mapped_column(
        enum_type(CapacityPeriod, "offer_capacity_period_enum")
    )
    lead_time_days: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    minimum_order_quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    minimum_order_unit_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT")
    )
    unit_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    currency_code: Mapped[str | None] = mapped_column(CHAR(3))
    price_per_unit_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT")
    )
    valid_from: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    valid_to: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class SupplierAlternative(TimestampMixin, Base):
    __tablename__ = "supplier_alternatives"
    __table_args__ = (
        Index("ix_supplier_alternatives_buyer_material", "buyer_company_id", "material_id"),
        Index("ix_supplier_alternatives_primary_offer", "primary_offer_id"),
        Index("ix_supplier_alternatives_backup_offer", "alternative_offer_id"),
        ForeignKeyConstraint(
            ["buyer_company_id", "primary_supplier_company_id"],
            [
                "company_supplier_relationships.buyer_company_id",
                "company_supplier_relationships.supplier_company_id",
            ],
            name="fk_supplier_alternatives_primary_buyer_relationship",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["buyer_company_id", "alternative_supplier_company_id"],
            [
                "company_supplier_relationships.buyer_company_id",
                "company_supplier_relationships.supplier_company_id",
            ],
            name="fk_supplier_alternatives_backup_buyer_relationship",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["primary_offer_id", "material_id", "primary_supplier_company_id"],
            [
                "supplier_material_offers.id",
                "supplier_material_offers.material_id",
                "supplier_material_offers.supplier_company_id",
            ],
            name="fk_supplier_alternatives_primary_offer_material_supplier",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["alternative_offer_id", "material_id", "alternative_supplier_company_id"],
            [
                "supplier_material_offers.id",
                "supplier_material_offers.material_id",
                "supplier_material_offers.supplier_company_id",
            ],
            name="fk_supplier_alternatives_backup_offer_material_supplier",
            ondelete="RESTRICT",
        ),
        UniqueConstraint(
            "buyer_company_id",
            "primary_offer_id",
            "alternative_offer_id",
            name="uq_supplier_alternative_offer_pair",
        ),
        CheckConstraint(
            "primary_offer_id <> alternative_offer_id",
            name="ck_supplier_alternatives_distinct_offers",
        ),
        CheckConstraint(
            "primary_supplier_company_id <> alternative_supplier_company_id",
            name="ck_supplier_alternatives_distinct_suppliers",
        ),
        CheckConstraint(
            "added_lead_time_hours IS NULL OR added_lead_time_hours >= 0",
            name="ck_supplier_alternatives_nonnegative_lead_time",
        ),
        CheckConstraint(
            "added_cost_amount IS NULL OR added_cost_amount >= 0",
            name="ck_supplier_alternatives_nonnegative_cost",
        ),
        CheckConstraint(
            "(added_cost_amount IS NULL AND cost_currency_code IS NULL) OR "
            "(added_cost_amount IS NOT NULL AND cost_currency_code IS NOT NULL)",
            name="ck_supplier_alternatives_cost_currency_pair",
        ),
        CheckConstraint(
            "cost_currency_code IS NULL OR cost_currency_code ~ '^[A-Z]{3}$'",
            name="ck_supplier_alternatives_currency_format",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    buyer_company_id: Mapped[UUID] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    material_id: Mapped[UUID] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"),
        nullable=False,
    )
    primary_supplier_company_id: Mapped[UUID] = mapped_column(nullable=False)
    primary_offer_id: Mapped[UUID] = mapped_column(nullable=False)
    alternative_supplier_company_id: Mapped[UUID] = mapped_column(nullable=False)
    alternative_offer_id: Mapped[UUID] = mapped_column(nullable=False)
    added_cost_amount: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    cost_currency_code: Mapped[str | None] = mapped_column(CHAR(3))
    added_lead_time_hours: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    assumptions: Mapped[dict | None] = mapped_column(JSONB)
    notes: Mapped[str | None] = mapped_column(Text)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )

"""Reference and identity models: units, companies, facilities and materials."""

from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from geoalchemy2 import Geometry
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import CHAR
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.common import TimestampMixin, enum_type
from app.models.enums import (
    CompanyKind,
    FacilityType,
    GeometryQuality,
    MaterialGroup,
    UnitDimension,
)


class Unit(TimestampMixin, Base):
    __tablename__ = "units"
    __table_args__ = (
        CheckConstraint(
            "conversion_factor_to_base > 0",
            name="ck_units_positive_conversion_factor",
        ),
        CheckConstraint(
            "is_base_unit IS FALSE OR conversion_factor_to_base = 1",
            name="ck_units_base_conversion_factor_is_one",
        ),
        Index(
            "uq_units_one_base_per_dimension",
            "dimension",
            unique=True,
            postgresql_where=text("is_base_unit = true"),
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(16), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    symbol: Mapped[str | None] = mapped_column(String(16))
    dimension: Mapped[UnitDimension] = mapped_column(
        enum_type(UnitDimension, "unit_dimension_enum"),
        nullable=False,
    )
    conversion_factor_to_base: Mapped[Decimal] = mapped_column(
        Numeric(24, 12),
        nullable=False,
        default=Decimal("1"),
    )
    is_base_unit: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class Company(TimestampMixin, Base):
    __tablename__ = "companies"
    __table_args__ = (
        Index("ix_companies_provenance_id", "provenance_id"),
        CheckConstraint(
            "country_code IS NULL OR country_code ~ '^[A-Z]{2}$'",
            name="ck_companies_country_code_format",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[CompanyKind] = mapped_column(
        enum_type(CompanyKind, "company_kind_enum"),
        nullable=False,
    )
    country_code: Mapped[str | None] = mapped_column(CHAR(2))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class Facility(TimestampMixin, Base):
    __tablename__ = "facilities"
    __table_args__ = (
        Index("ix_facilities_owner_company", "owner_company_id"),
        Index("ix_facilities_provenance", "provenance_id"),
        Index("ix_facilities_geometry_provenance", "geometry_provenance_id"),
        Index(
            "idx_facilities_location_geography",
            text("(location::geography)"),
            postgresql_using="gist",
        ),
        CheckConstraint(
            "country_code IS NULL OR country_code ~ '^[A-Z]{2}
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    facility_type: Mapped[FacilityType] = mapped_column(
        enum_type(FacilityType, "facility_type_enum"),
        nullable=False,
    )
    owner_company_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT")
    )
    address_line: Mapped[str | None] = mapped_column(String(250))
    city: Mapped[str | None] = mapped_column(String(120))
    admin_area: Mapped[str | None] = mapped_column(String(120))
    postal_code: Mapped[str | None] = mapped_column(String(24))
    country_code: Mapped[str | None] = mapped_column(CHAR(2))
    region_name: Mapped[str | None] = mapped_column(String(160))
    location: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True)
    )
    geometry_quality: Mapped[GeometryQuality | None] = mapped_column(
        enum_type(GeometryQuality, "facility_geometry_quality_enum")
    )
    geometry_provenance_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT")
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class Material(TimestampMixin, Base):
    __tablename__ = "materials"
    __table_args__ = (
        Index("ix_materials_base_unit", "base_unit_id"),
        Index("ix_materials_provenance", "provenance_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    material_group: Mapped[MaterialGroup] = mapped_column(
        enum_type(MaterialGroup, "material_group_enum"),
        nullable=False,
    )
    base_unit_id: Mapped[UUID] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )
",
            name="ck_facilities_country_code_format",
        ),
        CheckConstraint(
            "(location IS NULL AND geometry_quality IS NULL "
            "AND geometry_provenance_id IS NULL) OR "
            "(location IS NOT NULL AND geometry_quality IS NOT NULL "
            "AND geometry_provenance_id IS NOT NULL)",
            name="ck_facilities_geometry_metadata_complete",
        ),
        CheckConstraint(
            "location IS NULL OR (NOT ST_IsEmpty(location) "
            "AND ST_X(location) BETWEEN -180 AND 180 "
            "AND ST_Y(location) BETWEEN -90 AND 90)",
            name="ck_facilities_location_wgs84_bounds",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    facility_type: Mapped[FacilityType] = mapped_column(
        enum_type(FacilityType, "facility_type_enum"),
        nullable=False,
    )
    owner_company_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("companies.id", ondelete="RESTRICT")
    )
    address_line: Mapped[str | None] = mapped_column(String(250))
    city: Mapped[str | None] = mapped_column(String(120))
    admin_area: Mapped[str | None] = mapped_column(String(120))
    postal_code: Mapped[str | None] = mapped_column(String(24))
    country_code: Mapped[str | None] = mapped_column(CHAR(2))
    region_name: Mapped[str | None] = mapped_column(String(160))
    location: Mapped[Any | None] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True)
    )
    geometry_quality: Mapped[GeometryQuality | None] = mapped_column(
        enum_type(GeometryQuality, "facility_geometry_quality_enum")
    )
    geometry_provenance_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT")
    )
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )


class Material(TimestampMixin, Base):
    __tablename__ = "materials"
    __table_args__ = (
        Index("ix_materials_base_unit", "base_unit_id"),
        Index("ix_materials_provenance", "provenance_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    material_group: Mapped[MaterialGroup] = mapped_column(
        enum_type(MaterialGroup, "material_group_enum"),
        nullable=False,
    )
    base_unit_id: Mapped[UUID] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    provenance_id: Mapped[UUID] = mapped_column(
        ForeignKey("data_provenance.id", ondelete="RESTRICT"),
        nullable=False,
    )

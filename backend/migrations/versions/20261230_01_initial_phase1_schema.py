"""Create the Phase 1 SupplySentry2 schema.

Revision ID: 20261230_01
Revises:
Create Date: 2026-12-30

This migration is intentionally explicit and self-contained. Do not import the
live ORM metadata here: historical migrations must not change when models evolve.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from geoalchemy2 import Geometry
from sqlalchemy.dialects import postgresql

revision: str = "20261230_01"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _enum(name: str, *values: str) -> sa.Enum:
    """Build the same VARCHAR + CHECK enum used by the ORM models."""
    return sa.Enum(
        *values,
        name=name,
        native_enum=False,
        create_constraint=True,
    )


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    ]


def upgrade() -> None:
    # Docker already enables PostGIS on a fresh volume. Keep the migration
    # self-sufficient for databases created outside that Compose setup too.
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    # Reference units.
    op.create_table(
        "units",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("symbol", sa.String(length=16), nullable=True),
        sa.Column(
            "dimension",
            _enum(
                "unit_dimension_enum",
                "MASS",
                "COUNT",
                "DISTANCE",
                "TIME",
                "VOLUME",
                "AREA",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("conversion_factor_to_base", sa.Numeric(24, 12), nullable=False),
        sa.Column("is_base_unit", sa.Boolean(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "conversion_factor_to_base > 0",
            name="ck_units_positive_conversion_factor",
        ),
        sa.CheckConstraint(
            "is_base_unit IS FALSE OR conversion_factor_to_base = 1",
            name="ck_units_base_conversion_factor_is_one",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    # Source catalogue and immutable source evidence are created before
    # provenance because real-data provenance points back to source records.
    op.create_table(
        "source_registry",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=60), nullable=False),
        sa.Column("publisher", sa.String(length=200), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("official_url", sa.Text(), nullable=True),
        sa.Column(
            "source_category",
            _enum(
                "source_category_enum",
                "MARITIME_ENVIRONMENT",
                "PORT_ACTIVITY",
                "ROAD_NETWORK",
                "TRAFFIC_CONTEXT",
                "AIRPORT_REFERENCE",
                "AIR_WEATHER",
                "MARINE_WEATHER",
                "MINERAL_BENCHMARK",
                "HAZARD_ALERT",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column(
            "source_type",
            _enum(
                "source_type_enum",
                "API",
                "DATASET",
                "REPORT",
                "RSS",
                "STATIC_DOWNLOAD",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("licence_name", sa.String(length=180), nullable=True),
        sa.Column("licence_url", sa.Text(), nullable=True),
        sa.Column("terms_url", sa.Text(), nullable=True),
        sa.Column(
            "portfolio_disposition",
            _enum(
                "portfolio_disposition_enum",
                "SELECTED",
                "CONDITIONAL",
                "DEFERRED",
                "NOT_SELECTED",
                "NOT_A_SOURCE",
                "DUPLICATE",
                "REJECTED",
            ),
            nullable=False,
        ),
        sa.Column(
            "access_state",
            _enum(
                "source_access_state_enum",
                "UNKNOWN",
                "PUBLIC",
                "AUTH_REQUIRED",
                "PROVIDER_APPROVAL_REQUIRED",
                "RESTRICTED",
                "BLOCKED",
            ),
            nullable=False,
        ),
        sa.Column(
            "technical_state",
            _enum(
                "source_technical_state_enum",
                "NOT_TESTED",
                "PLANNED",
                "PASSED",
                "PARTIAL",
                "FAILED",
                "BLOCKED",
            ),
            nullable=False,
        ),
        sa.Column(
            "integration_approval",
            _enum(
                "integration_approval_status_enum",
                "NOT_REVIEWED",
                "PENDING",
                "APPROVED",
                "NOT_APPROVED",
                "BLOCKED",
            ),
            nullable=False,
        ),
        sa.Column("permitted_scope", sa.Text(), nullable=True),
        sa.Column("restrictions", sa.Text(), nullable=True),
        sa.Column("attribution_text", sa.Text(), nullable=True),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "portfolio_disposition <> 'SELECTED' OR integration_approval <> 'APPROVED' "
            "OR access_state NOT IN ('BLOCKED', 'PROVIDER_APPROVAL_REQUIRED')",
            name="ck_source_registry_approval_does_not_override_access_gate",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "source_snapshots",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("original_url", sa.Text(), nullable=True),
        sa.Column("dataset_version", sa.String(length=120), nullable=True),
        sa.Column("publisher_updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("content_hash", sa.String(length=128), nullable=True),
        sa.Column("media_type", sa.String(length=120), nullable=True),
        sa.Column("content_encoding", sa.String(length=40), nullable=True),
        sa.Column("file_name", sa.String(length=255), nullable=True),
        sa.Column("content_length_bytes", sa.BigInteger(), nullable=True),
        sa.Column("storage_uri", sa.Text(), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "content_length_bytes IS NULL OR content_length_bytes >= 0",
            name="ck_source_snapshots_nonnegative_content_length",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source_registry.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "source_id",
            "content_hash",
            name="uq_source_snapshots_source_content_hash",
        ),
        sa.UniqueConstraint(
            "id",
            "source_id",
            name="uq_source_snapshots_id_source",
        ),
    )

    op.create_table(
        "source_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("snapshot_id", sa.Uuid(), nullable=False),
        sa.Column("external_id", sa.String(length=200), nullable=True),
        sa.Column("record_locator", sa.String(length=250), nullable=True),
        sa.Column("original_url", sa.Text(), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("forecast_issued_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reporting_period_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reporting_period_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("record_hash", sa.String(length=128), nullable=True),
        sa.Column("parser_version", sa.String(length=80), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from",
            name="ck_source_records_valid_window",
        ),
        sa.CheckConstraint(
            "reporting_period_end IS NULL OR reporting_period_start IS NULL "
            "OR reporting_period_end >= reporting_period_start",
            name="ck_source_records_reporting_period",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source_registry.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["snapshot_id", "source_id"],
            ["source_snapshots.id", "source_snapshots.source_id"],
            name="fk_source_records_snapshot_source",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id",
            "source_id",
            name="uq_source_records_id_source",
        ),
        sa.UniqueConstraint(
            "snapshot_id",
            "record_hash",
            name="uq_source_records_snapshot_record_hash",
        ),
    )

    # Provenance can now refer to the source registry and original evidence.
    op.create_table(
        "data_provenance",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "provenance_type",
            _enum(
                "provenance_type_enum",
                "REAL_OBSERVED",
                "REAL_FORECAST",
                "REAL_ALERT",
                "STATIC_REFERENCE",
                "HISTORICAL_BENCHMARK",
                "SYNTHETIC_ENTITY",
                "SYNTHETIC_SHIPMENT",
                "SYNTHETIC_SCENARIO",
                "USER_ASSUMPTION",
                "SIMULATED_OUTPUT",
                "MODEL_ESTIMATE",
            ),
            nullable=False,
        ),
        sa.Column("source_id", sa.Uuid(), nullable=True),
        sa.Column("source_record_id", sa.Uuid(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("generator_name", sa.String(length=120), nullable=True),
        sa.Column("generator_version", sa.String(length=80), nullable=True),
        sa.Column("assumptions", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "source_record_id IS NULL OR source_id IS NOT NULL",
            name="ck_data_provenance_record_requires_source",
        ),
        sa.CheckConstraint(
            "provenance_type NOT IN "
            "('REAL_OBSERVED', 'REAL_FORECAST', 'REAL_ALERT', "
            "'STATIC_REFERENCE', 'HISTORICAL_BENCHMARK') OR "
            "(source_id IS NOT NULL AND source_record_id IS NOT NULL)",
            name="ck_data_provenance_real_type_requires_source_evidence",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source_registry.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["source_record_id", "source_id"],
            ["source_records.id", "source_records.source_id"],
            name="fk_data_provenance_source_record_source",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Business identity and reference data.
    op.create_table(
        "companies",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column(
            "kind",
            _enum(
                "company_kind_enum",
                "MANUFACTURER",
                "SUPPLIER",
                "LOGISTICS_PROVIDER",
                "PORT_OPERATOR",
                "AIRLINE",
                "DATA_PROVIDER",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("country_code", sa.CHAR(length=2), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "country_code IS NULL OR country_code ~ '^[A-Z]{2}$'",
            name="ck_companies_country_code_format",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "facilities",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column(
            "facility_type",
            _enum(
                "facility_type_enum",
                "FACTORY",
                "WAREHOUSE",
                "PORT",
                "AIRPORT",
                "SUPPLIER_SITE",
                "ROAD_HUB",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("owner_company_id", sa.Uuid(), nullable=True),
        sa.Column("address_line", sa.String(length=250), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("admin_area", sa.String(length=120), nullable=True),
        sa.Column("postal_code", sa.String(length=24), nullable=True),
        sa.Column("country_code", sa.CHAR(length=2), nullable=True),
        sa.Column("region_name", sa.String(length=160), nullable=True),
        sa.Column(
            "location",
            Geometry(geometry_type="POINT", srid=4326, spatial_index=False),
            nullable=True,
        ),
        sa.Column(
            "geometry_quality",
            _enum(
                "facility_geometry_quality_enum",
                "AUTHORITATIVE",
                "APPROXIMATE",
                "SYNTHETIC",
                "UNKNOWN",
            ),
            nullable=True,
        ),
        sa.Column("geometry_provenance_id", sa.Uuid(), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "country_code IS NULL OR country_code ~ '^[A-Z]{2}$'",
            name="ck_facilities_country_code_format",
        ),
        sa.CheckConstraint(
            "(location IS NULL AND geometry_quality IS NULL "
            "AND geometry_provenance_id IS NULL) OR "
            "(location IS NOT NULL AND geometry_quality IS NOT NULL "
            "AND geometry_provenance_id IS NOT NULL)",
            name="ck_facilities_geometry_metadata_complete",
        ),
        sa.ForeignKeyConstraint(
            ["owner_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["geometry_provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "materials",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column(
            "material_group",
            _enum(
                "material_group_enum",
                "LITHIUM",
                "NICKEL",
                "COBALT",
                "NATURAL_GRAPHITE",
                "COPPER",
                "RARE_EARTHS",
            ),
            nullable=False,
        ),
        sa.Column("base_unit_id", sa.Uuid(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["base_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    # Procurement network.
    op.create_table(
        "company_supplier_relationships",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("buyer_company_id", sa.Uuid(), nullable=False),
        sa.Column("supplier_company_id", sa.Uuid(), nullable=False),
        sa.Column(
            "status",
            _enum(
                "supplier_relationship_status_enum",
                "PENDING",
                "ACTIVE",
                "SUSPENDED",
                "ENDED",
            ),
            nullable=False,
        ),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "buyer_company_id <> supplier_company_id",
            name="ck_company_supplier_relationship_not_self",
        ),
        sa.CheckConstraint(
            "ends_at IS NULL OR starts_at IS NULL OR ends_at >= starts_at",
            name="ck_company_supplier_relationship_valid_dates",
        ),
        sa.ForeignKeyConstraint(
            ["buyer_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["supplier_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "buyer_company_id",
            "supplier_company_id",
            name="uq_company_supplier_relationship_pair",
        ),
    )

    op.create_table(
        "supplier_material_offers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("offer_code", sa.String(length=50), nullable=False),
        sa.Column("supplier_company_id", sa.Uuid(), nullable=False),
        sa.Column("material_id", sa.Uuid(), nullable=False),
        sa.Column("capacity_quantity", sa.Numeric(20, 6), nullable=True),
        sa.Column("capacity_unit_id", sa.Uuid(), nullable=True),
        sa.Column(
            "capacity_period",
            _enum(
                "offer_capacity_period_enum",
                "INSTANT",
                "DAY",
                "WEEK",
                "MONTH",
                "QUARTER",
                "YEAR",
            ),
            nullable=True,
        ),
        sa.Column("lead_time_days", sa.Numeric(10, 2), nullable=True),
        sa.Column("minimum_order_quantity", sa.Numeric(20, 6), nullable=True),
        sa.Column("minimum_order_unit_id", sa.Uuid(), nullable=True),
        sa.Column("unit_price", sa.Numeric(20, 6), nullable=True),
        sa.Column("currency_code", sa.CHAR(length=3), nullable=True),
        sa.Column("price_per_unit_id", sa.Uuid(), nullable=True),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_period IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_period IS NOT NULL)",
            name="ck_supplier_material_offers_capacity_period_pair",
        ),
        sa.CheckConstraint(
            "capacity_quantity IS NULL OR capacity_quantity > 0",
            name="ck_supplier_material_offers_positive_capacity",
        ),
        sa.CheckConstraint(
            "lead_time_days IS NULL OR lead_time_days >= 0",
            name="ck_supplier_material_offers_nonnegative_lead_time",
        ),
        sa.CheckConstraint(
            "minimum_order_quantity IS NULL OR minimum_order_quantity >= 0",
            name="ck_supplier_material_offers_nonnegative_moq",
        ),
        sa.CheckConstraint(
            "(unit_price IS NULL AND currency_code IS NULL "
            "AND price_per_unit_id IS NULL) OR "
            "(unit_price IS NOT NULL AND currency_code IS NOT NULL "
            "AND price_per_unit_id IS NOT NULL)",
            name="ck_supplier_material_offers_price_fields_together",
        ),
        sa.CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_supplier_material_offers_currency_format",
        ),
        sa.CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from",
            name="ck_supplier_material_offers_valid_dates",
        ),
        sa.CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_unit_id IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_unit_id IS NOT NULL)",
            name="ck_supplier_material_offers_capacity_unit_pair",
        ),
        sa.CheckConstraint(
            "(minimum_order_quantity IS NULL AND minimum_order_unit_id IS NULL) OR "
            "(minimum_order_quantity IS NOT NULL AND minimum_order_unit_id IS NOT NULL)",
            name="ck_supplier_material_offers_moq_unit_pair",
        ),
        sa.ForeignKeyConstraint(
            ["supplier_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["material_id"],
            ["materials.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["capacity_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["minimum_order_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["price_per_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("offer_code"),
        sa.UniqueConstraint(
            "id",
            "material_id",
            name="uq_supplier_material_offers_id_material",
        ),
        sa.UniqueConstraint(
            "id",
            "material_id",
            "supplier_company_id",
            name="uq_supplier_material_offers_id_material_supplier",
        ),
    )

    op.create_table(
        "supplier_alternatives",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("buyer_company_id", sa.Uuid(), nullable=False),
        sa.Column("material_id", sa.Uuid(), nullable=False),
        sa.Column("primary_supplier_company_id", sa.Uuid(), nullable=False),
        sa.Column("primary_offer_id", sa.Uuid(), nullable=False),
        sa.Column("alternative_supplier_company_id", sa.Uuid(), nullable=False),
        sa.Column("alternative_offer_id", sa.Uuid(), nullable=False),
        sa.Column("added_cost_amount", sa.Numeric(20, 6), nullable=True),
        sa.Column("cost_currency_code", sa.CHAR(length=3), nullable=True),
        sa.Column("added_lead_time_hours", sa.Numeric(10, 2), nullable=True),
        sa.Column("assumptions", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "primary_offer_id <> alternative_offer_id",
            name="ck_supplier_alternatives_distinct_offers",
        ),
        sa.CheckConstraint(
            "primary_supplier_company_id <> alternative_supplier_company_id",
            name="ck_supplier_alternatives_distinct_suppliers",
        ),
        sa.CheckConstraint(
            "added_lead_time_hours IS NULL OR added_lead_time_hours >= 0",
            name="ck_supplier_alternatives_nonnegative_lead_time",
        ),
        sa.CheckConstraint(
            "added_cost_amount IS NULL OR added_cost_amount >= 0",
            name="ck_supplier_alternatives_nonnegative_cost",
        ),
        sa.CheckConstraint(
            "(added_cost_amount IS NULL AND cost_currency_code IS NULL) OR "
            "(added_cost_amount IS NOT NULL AND cost_currency_code IS NOT NULL)",
            name="ck_supplier_alternatives_cost_currency_pair",
        ),
        sa.CheckConstraint(
            "cost_currency_code IS NULL OR cost_currency_code ~ '^[A-Z]{3}$'",
            name="ck_supplier_alternatives_currency_format",
        ),
        sa.ForeignKeyConstraint(
            ["buyer_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["material_id"],
            ["materials.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["buyer_company_id", "primary_supplier_company_id"],
            [
                "company_supplier_relationships.buyer_company_id",
                "company_supplier_relationships.supplier_company_id",
            ],
            name="fk_supplier_alternatives_primary_buyer_relationship",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["buyer_company_id", "alternative_supplier_company_id"],
            [
                "company_supplier_relationships.buyer_company_id",
                "company_supplier_relationships.supplier_company_id",
            ],
            name="fk_supplier_alternatives_backup_buyer_relationship",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["primary_offer_id", "material_id", "primary_supplier_company_id"],
            [
                "supplier_material_offers.id",
                "supplier_material_offers.material_id",
                "supplier_material_offers.supplier_company_id",
            ],
            name="fk_supplier_alternatives_primary_offer_material_supplier",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            [
                "alternative_offer_id",
                "material_id",
                "alternative_supplier_company_id",
            ],
            [
                "supplier_material_offers.id",
                "supplier_material_offers.material_id",
                "supplier_material_offers.supplier_company_id",
            ],
            name="fk_supplier_alternatives_backup_offer_material_supplier",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "buyer_company_id",
            "primary_offer_id",
            "alternative_offer_id",
            name="uq_supplier_alternative_offer_pair",
        ),
    )

    # Facility capacity and single-mode transport network.
    op.create_table(
        "facility_capacities",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("facility_id", sa.Uuid(), nullable=False),
        sa.Column(
            "capacity_type",
            _enum(
                "facility_capacity_type_enum",
                "STORAGE",
                "PRODUCTION",
                "THROUGHPUT",
                "HANDLING",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("capacity_value", sa.Numeric(20, 6), nullable=False),
        sa.Column("unit_id", sa.Uuid(), nullable=False),
        sa.Column(
            "capacity_period",
            _enum(
                "facility_capacity_period_enum",
                "INSTANT",
                "DAY",
                "WEEK",
                "MONTH",
                "QUARTER",
                "YEAR",
            ),
            nullable=False,
        ),
        sa.Column("material_id", sa.Uuid(), nullable=True),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "capacity_value > 0",
            name="ck_facility_capacities_positive_value",
        ),
        sa.CheckConstraint(
            "valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from",
            name="ck_facility_capacities_valid_dates",
        ),
        sa.ForeignKeyConstraint(
            ["facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["material_id"],
            ["materials.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "transport_routes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("origin_facility_id", sa.Uuid(), nullable=False),
        sa.Column("destination_facility_id", sa.Uuid(), nullable=False),
        sa.Column(
            "mode",
            _enum("transport_mode_enum", "MARITIME", "ROAD", "AIR"),
            nullable=False,
        ),
        sa.Column("estimated_transit_hours", sa.Numeric(10, 2), nullable=True),
        sa.Column("estimated_cost", sa.Numeric(20, 6), nullable=True),
        sa.Column("currency_code", sa.CHAR(length=3), nullable=True),
        sa.Column("capacity_quantity", sa.Numeric(20, 6), nullable=True),
        sa.Column("capacity_unit_id", sa.Uuid(), nullable=True),
        sa.Column(
            "capacity_period",
            _enum(
                "route_capacity_period_enum",
                "INSTANT",
                "DAY",
                "WEEK",
                "MONTH",
                "QUARTER",
                "YEAR",
            ),
            nullable=True,
        ),
        sa.Column(
            "route_geometry",
            Geometry(geometry_type="LINESTRING", srid=4326, spatial_index=False),
            nullable=True,
        ),
        sa.Column(
            "geometry_quality",
            _enum(
                "route_geometry_quality_enum",
                "AUTHORITATIVE",
                "APPROXIMATE",
                "SYNTHETIC",
                "UNKNOWN",
            ),
            nullable=True,
        ),
        sa.Column("geometry_provenance_id", sa.Uuid(), nullable=True),
        sa.Column("assumptions", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "origin_facility_id <> destination_facility_id",
            name="ck_transport_routes_distinct_endpoints",
        ),
        sa.CheckConstraint(
            "estimated_transit_hours IS NULL OR estimated_transit_hours > 0",
            name="ck_transport_routes_positive_transit",
        ),
        sa.CheckConstraint(
            "estimated_cost IS NULL OR estimated_cost >= 0",
            name="ck_transport_routes_nonnegative_cost",
        ),
        sa.CheckConstraint(
            "(estimated_cost IS NULL AND currency_code IS NULL) OR "
            "(estimated_cost IS NOT NULL AND currency_code IS NOT NULL)",
            name="ck_transport_routes_cost_currency_pair",
        ),
        sa.CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_transport_routes_currency_format",
        ),
        sa.CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_unit_id IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_unit_id IS NOT NULL)",
            name="ck_transport_routes_capacity_unit_pair",
        ),
        sa.CheckConstraint(
            "(capacity_quantity IS NULL AND capacity_period IS NULL) OR "
            "(capacity_quantity IS NOT NULL AND capacity_period IS NOT NULL)",
            name="ck_transport_routes_capacity_period_pair",
        ),
        sa.CheckConstraint(
            "capacity_quantity IS NULL OR capacity_quantity > 0",
            name="ck_transport_routes_positive_capacity",
        ),
        sa.CheckConstraint(
            "(route_geometry IS NULL AND geometry_quality IS NULL "
            "AND geometry_provenance_id IS NULL) OR "
            "(route_geometry IS NOT NULL AND geometry_quality IS NOT NULL "
            "AND geometry_provenance_id IS NOT NULL)",
            name="ck_transport_routes_geometry_metadata_complete",
        ),
        sa.ForeignKeyConstraint(
            ["origin_facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["destination_facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["capacity_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["geometry_provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "route_alternatives",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("primary_route_id", sa.Uuid(), nullable=False),
        sa.Column("alternative_route_id", sa.Uuid(), nullable=False),
        sa.Column("added_cost_amount", sa.Numeric(20, 6), nullable=True),
        sa.Column("cost_currency_code", sa.CHAR(length=3), nullable=True),
        sa.Column("added_transit_hours", sa.Numeric(10, 2), nullable=True),
        sa.Column("assumptions", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("notes", sa.String(length=500), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "primary_route_id <> alternative_route_id",
            name="ck_route_alternatives_distinct_routes",
        ),
        sa.CheckConstraint(
            "added_transit_hours IS NULL OR added_transit_hours >= 0",
            name="ck_route_alternatives_nonnegative_time",
        ),
        sa.CheckConstraint(
            "added_cost_amount IS NULL OR added_cost_amount >= 0",
            name="ck_route_alternatives_nonnegative_cost",
        ),
        sa.CheckConstraint(
            "(added_cost_amount IS NULL AND cost_currency_code IS NULL) OR "
            "(added_cost_amount IS NOT NULL AND cost_currency_code IS NOT NULL)",
            name="ck_route_alternatives_cost_currency_pair",
        ),
        sa.CheckConstraint(
            "cost_currency_code IS NULL OR cost_currency_code ~ '^[A-Z]{3}$'",
            name="ck_route_alternatives_currency_format",
        ),
        sa.ForeignKeyConstraint(
            ["primary_route_id"],
            ["transport_routes.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["alternative_route_id"],
            ["transport_routes.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "primary_route_id",
            "alternative_route_id",
            name="uq_route_alternative_pair",
        ),
    )

    # Scenarios and movement records.
    op.create_table(
        "scenarios",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column(
            "scenario_type",
            _enum(
                "scenario_type_enum",
                "PORT_DISRUPTION",
                "MARINE_WEATHER",
                "ROAD_DISRUPTION",
                "AIR_DISRUPTION",
                "SUPPLIER_DISRUPTION",
                "MATERIAL_SHORTAGE",
                "COMBINED",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("description", sa.String(length=1200), nullable=True),
        sa.Column("assumed_window_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("assumed_window_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "status",
            _enum(
                "scenario_status_enum",
                "DRAFT",
                "READY",
                "RUNNING",
                "COMPLETED",
                "ARCHIVED",
            ),
            nullable=False,
        ),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "assumed_window_end IS NULL OR assumed_window_start IS NULL "
            "OR assumed_window_end >= assumed_window_start",
            name="ck_scenarios_valid_assumed_window",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "shipments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=60), nullable=False),
        sa.Column("buyer_company_id", sa.Uuid(), nullable=False),
        sa.Column("supplier_company_id", sa.Uuid(), nullable=False),
        sa.Column("material_id", sa.Uuid(), nullable=False),
        sa.Column("quantity", sa.Numeric(20, 6), nullable=False),
        sa.Column("quantity_unit_id", sa.Uuid(), nullable=False),
        sa.Column("origin_facility_id", sa.Uuid(), nullable=False),
        sa.Column("destination_facility_id", sa.Uuid(), nullable=False),
        sa.Column("expected_departure_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expected_arrival_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actual_departure_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actual_arrival_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "status",
            _enum(
                "shipment_status_enum",
                "PLANNED",
                "READY",
                "IN_TRANSIT",
                "DELAYED",
                "DELIVERED",
                "ON_HOLD",
                "CANCELLED",
            ),
            nullable=False,
        ),
        sa.Column("freight_cost", sa.Numeric(20, 6), nullable=True),
        sa.Column("currency_code", sa.CHAR(length=3), nullable=True),
        sa.Column("scenario_id", sa.Uuid(), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint("quantity > 0", name="ck_shipments_positive_quantity"),
        sa.CheckConstraint(
            "origin_facility_id <> destination_facility_id",
            name="ck_shipments_distinct_endpoints",
        ),
        sa.CheckConstraint(
            "expected_arrival_at IS NULL OR expected_departure_at IS NULL "
            "OR expected_arrival_at >= expected_departure_at",
            name="ck_shipments_valid_expected_times",
        ),
        sa.CheckConstraint(
            "actual_arrival_at IS NULL OR actual_departure_at IS NULL "
            "OR actual_arrival_at >= actual_departure_at",
            name="ck_shipments_valid_actual_times",
        ),
        sa.CheckConstraint(
            "(freight_cost IS NULL AND currency_code IS NULL) OR "
            "(freight_cost IS NOT NULL AND currency_code IS NOT NULL)",
            name="ck_shipments_freight_cost_currency_pair",
        ),
        sa.CheckConstraint(
            "freight_cost IS NULL OR freight_cost >= 0",
            name="ck_shipments_nonnegative_freight_cost",
        ),
        sa.CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_shipments_currency_format",
        ),
        sa.ForeignKeyConstraint(
            ["buyer_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["supplier_company_id"],
            ["companies.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["material_id"],
            ["materials.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["quantity_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["origin_facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["destination_facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["scenario_id"],
            ["scenarios.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "shipment_legs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("shipment_id", sa.Uuid(), nullable=False),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("planned_departure_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("planned_arrival_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actual_departure_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actual_arrival_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("leg_cost", sa.Numeric(20, 6), nullable=True),
        sa.Column("currency_code", sa.CHAR(length=3), nullable=True),
        sa.Column(
            "status",
            _enum(
                "shipment_leg_status_enum",
                "PLANNED",
                "IN_TRANSIT",
                "DELAYED",
                "COMPLETED",
                "CANCELLED",
            ),
            nullable=False,
        ),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "sequence_number > 0",
            name="ck_shipment_legs_positive_sequence",
        ),
        sa.CheckConstraint(
            "planned_arrival_at IS NULL OR planned_departure_at IS NULL "
            "OR planned_arrival_at >= planned_departure_at",
            name="ck_shipment_legs_valid_planned_times",
        ),
        sa.CheckConstraint(
            "actual_arrival_at IS NULL OR actual_departure_at IS NULL "
            "OR actual_arrival_at >= actual_departure_at",
            name="ck_shipment_legs_valid_actual_times",
        ),
        sa.CheckConstraint(
            "leg_cost IS NULL OR leg_cost >= 0",
            name="ck_shipment_legs_nonnegative_cost",
        ),
        sa.CheckConstraint(
            "(leg_cost IS NULL AND currency_code IS NULL) OR "
            "(leg_cost IS NOT NULL AND currency_code IS NOT NULL)",
            name="ck_shipment_legs_cost_currency_pair",
        ),
        sa.CheckConstraint(
            "currency_code IS NULL OR currency_code ~ '^[A-Z]{3}$'",
            name="ck_shipment_legs_currency_format",
        ),
        sa.ForeignKeyConstraint(
            ["shipment_id"],
            ["shipments.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["route_id"],
            ["transport_routes.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "shipment_id",
            "sequence_number",
            name="uq_shipment_legs_shipment_sequence",
        ),
    )

    op.create_table(
        "inventory_snapshots",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("facility_id", sa.Uuid(), nullable=False),
        sa.Column("material_id", sa.Uuid(), nullable=False),
        sa.Column("on_hand_quantity", sa.Numeric(20, 6), nullable=True),
        sa.Column(
            "on_hand_state",
            _enum(
                "inventory_on_hand_state_enum",
                "KNOWN",
                "UNKNOWN",
                "UNAVAILABLE",
                "NOT_APPLICABLE",
            ),
            nullable=False,
        ),
        sa.Column("reserved_quantity", sa.Numeric(20, 6), nullable=True),
        sa.Column(
            "reserved_state",
            _enum(
                "inventory_reserved_state_enum",
                "KNOWN",
                "UNKNOWN",
                "UNAVAILABLE",
                "NOT_APPLICABLE",
            ),
            nullable=False,
        ),
        sa.Column("quantity_unit_id", sa.Uuid(), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "(on_hand_state = 'KNOWN' AND on_hand_quantity IS NOT NULL) OR "
            "(on_hand_state <> 'KNOWN' AND on_hand_quantity IS NULL)",
            name="ck_inventory_snapshots_on_hand_state_matches_value",
        ),
        sa.CheckConstraint(
            "(reserved_state = 'KNOWN' AND reserved_quantity IS NOT NULL) OR "
            "(reserved_state <> 'KNOWN' AND reserved_quantity IS NULL)",
            name="ck_inventory_snapshots_reserved_state_matches_value",
        ),
        sa.CheckConstraint(
            "on_hand_quantity IS NULL OR on_hand_quantity >= 0",
            name="ck_inventory_snapshots_nonnegative_on_hand",
        ),
        sa.CheckConstraint(
            "reserved_quantity IS NULL OR reserved_quantity >= 0",
            name="ck_inventory_snapshots_nonnegative_reserved",
        ),
        sa.CheckConstraint(
            "on_hand_quantity IS NULL OR reserved_quantity IS NULL "
            "OR reserved_quantity <= on_hand_quantity",
            name="ck_inventory_snapshots_reserved_not_above_on_hand",
        ),
        sa.ForeignKeyConstraint(
            ["facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["material_id"],
            ["materials.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["quantity_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "material_consumption_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("facility_id", sa.Uuid(), nullable=False),
        sa.Column("material_id", sa.Uuid(), nullable=False),
        sa.Column("quantity", sa.Numeric(20, 6), nullable=True),
        sa.Column(
            "quantity_state",
            _enum(
                "material_consumption_quantity_state_enum",
                "KNOWN",
                "UNKNOWN",
                "UNAVAILABLE",
                "NOT_APPLICABLE",
            ),
            nullable=False,
        ),
        sa.Column("quantity_unit_id", sa.Uuid(), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("provenance_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint(
            "(quantity_state = 'KNOWN' AND quantity IS NOT NULL) OR "
            "(quantity_state <> 'KNOWN' AND quantity IS NULL)",
            name="ck_material_consumption_state_matches_value",
        ),
        sa.CheckConstraint(
            "quantity IS NULL OR quantity >= 0",
            name="ck_material_consumption_nonnegative_quantity",
        ),
        sa.CheckConstraint(
            "period_end IS NULL OR period_start IS NULL OR period_end >= period_start",
            name="ck_material_consumption_valid_period",
        ),
        sa.ForeignKeyConstraint(
            ["facility_id"],
            ["facilities.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["material_id"],
            ["materials.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["quantity_unit_id"],
            ["units.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "provenance_inputs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("output_provenance_id", sa.Uuid(), nullable=False),
        sa.Column("input_provenance_id", sa.Uuid(), nullable=False),
        sa.Column(
            "input_role",
            _enum(
                "provenance_input_role_enum",
                "SOURCE_EVIDENCE",
                "BUSINESS_CONTEXT",
                "SCENARIO_ASSUMPTION",
                "MODEL_INPUT",
                "OTHER",
            ),
            nullable=False,
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        *_timestamps(),
        sa.CheckConstraint(
            "output_provenance_id <> input_provenance_id",
            name="ck_provenance_inputs_not_self_referential",
        ),
        sa.ForeignKeyConstraint(
            ["output_provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["input_provenance_id"],
            ["data_provenance.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "output_provenance_id",
            "input_provenance_id",
            "input_role",
            name="uq_provenance_input_relationship",
        ),
    )

    # B-tree indexes used by common joins, filters and time-window lookups.
    op.create_index(
        "uq_units_one_base_per_dimension",
        "units",
        ["dimension"],
        unique=True,
        postgresql_where=sa.text("is_base_unit = true"),
    )
    op.create_index("ix_companies_provenance_id", "companies", ["provenance_id"])
    op.create_index("ix_facilities_owner_company", "facilities", ["owner_company_id"])
    op.create_index("ix_facilities_provenance", "facilities", ["provenance_id"])
    op.create_index(
        "ix_facilities_geometry_provenance",
        "facilities",
        ["geometry_provenance_id"],
    )
    op.create_index("idx_facilities_location", "facilities", ["location"], postgresql_using="gist")
    op.create_index("ix_materials_base_unit", "materials", ["base_unit_id"])
    op.create_index("ix_materials_provenance", "materials", ["provenance_id"])
    op.create_index(
        "ix_supplier_relationships_buyer_status",
        "company_supplier_relationships",
        ["buyer_company_id", "status"],
    )
    op.create_index(
        "ix_supplier_relationships_supplier",
        "company_supplier_relationships",
        ["supplier_company_id"],
    )
    op.create_index(
        "ix_supplier_offers_supplier_material_active",
        "supplier_material_offers",
        ["supplier_company_id", "material_id", "is_active"],
    )
    op.create_index(
        "ix_supplier_alternatives_buyer_material",
        "supplier_alternatives",
        ["buyer_company_id", "material_id"],
    )
    op.create_index(
        "ix_supplier_alternatives_primary_offer",
        "supplier_alternatives",
        ["primary_offer_id"],
    )
    op.create_index(
        "ix_supplier_alternatives_backup_offer",
        "supplier_alternatives",
        ["alternative_offer_id"],
    )
    op.create_index(
        "ix_facility_capacities_facility_type",
        "facility_capacities",
        ["facility_id", "capacity_type"],
    )
    op.create_index(
        "ix_facility_capacities_material",
        "facility_capacities",
        ["material_id"],
    )
    op.create_index(
        "ix_transport_routes_origin_mode",
        "transport_routes",
        ["origin_facility_id", "mode"],
    )
    op.create_index(
        "ix_transport_routes_destination_mode",
        "transport_routes",
        ["destination_facility_id", "mode"],
    )
    op.create_index(
        "idx_transport_routes_route_geometry",
        "transport_routes",
        ["route_geometry"],
        postgresql_using="gist",
    )
    op.create_index(
        "ix_route_alternatives_primary",
        "route_alternatives",
        ["primary_route_id"],
    )
    op.create_index(
        "ix_route_alternatives_alternative",
        "route_alternatives",
        ["alternative_route_id"],
    )
    op.create_index(
        "ix_data_provenance_source",
        "data_provenance",
        ["source_id"],
    )
    op.create_index(
        "ix_data_provenance_source_record",
        "data_provenance",
        ["source_record_id"],
    )
    op.create_index(
        "ix_provenance_inputs_output",
        "provenance_inputs",
        ["output_provenance_id"],
    )
    op.create_index(
        "ix_provenance_inputs_input",
        "provenance_inputs",
        ["input_provenance_id"],
    )
    op.create_index(
        "ix_source_registry_portfolio_approval",
        "source_registry",
        ["portfolio_disposition", "integration_approval"],
    )
    op.create_index(
        "ix_source_snapshots_source_retrieved",
        "source_snapshots",
        ["source_id", "retrieved_at"],
    )
    op.create_index(
        "ix_source_records_source_observed",
        "source_records",
        ["source_id", "observed_at"],
    )
    op.create_index(
        "ix_source_records_source_valid_from",
        "source_records",
        ["source_id", "valid_from"],
    )
    op.create_index(
        "ix_scenarios_status_window",
        "scenarios",
        ["status", "assumed_window_start"],
    )
    op.create_index(
        "ix_shipments_buyer_status",
        "shipments",
        ["buyer_company_id", "status"],
    )
    op.create_index(
        "ix_shipments_supplier_status",
        "shipments",
        ["supplier_company_id", "status"],
    )
    op.create_index("ix_shipments_material", "shipments", ["material_id"])
    op.create_index("ix_shipments_scenario", "shipments", ["scenario_id"])
    op.create_index(
        "ix_shipments_expected_arrival",
        "shipments",
        ["expected_arrival_at"],
    )
    op.create_index("ix_shipment_legs_route", "shipment_legs", ["route_id"])
    op.create_index(
        "ix_inventory_snapshots_facility_material_time",
        "inventory_snapshots",
        ["facility_id", "material_id", "recorded_at"],
    )
    op.create_index(
        "ix_material_consumption_facility_material_period",
        "material_consumption_records",
        ["facility_id", "material_id", "period_start"],
    )

    # Raw source evidence is append-only. New retrievals create new snapshots
    # and records; existing provider payloads are never rewritten in place.
    op.execute(
        """
        CREATE OR REPLACE FUNCTION prevent_source_evidence_mutation()
        RETURNS trigger
        LANGUAGE plpgsql
        AS $$
        BEGIN
            RAISE EXCEPTION
                'Table % is append-only; create a new source snapshot or record',
                TG_TABLE_NAME
                USING ERRCODE = '55000';
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_source_snapshots_append_only
        BEFORE UPDATE OR DELETE ON source_snapshots
        FOR EACH ROW EXECUTE FUNCTION prevent_source_evidence_mutation();
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_source_records_append_only
        BEFORE UPDATE OR DELETE ON source_records
        FOR EACH ROW EXECUTE FUNCTION prevent_source_evidence_mutation();
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_source_records_append_only ON source_records"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS trg_source_snapshots_append_only ON source_snapshots"
    )
    op.execute("DROP FUNCTION IF EXISTS prevent_source_evidence_mutation()")

    # Drop in reverse dependency order. The PostGIS extension is intentionally
    # retained because it may be shared by other schemas or application code.
    op.drop_table("provenance_inputs")
    op.drop_table("material_consumption_records")
    op.drop_table("inventory_snapshots")
    op.drop_table("shipment_legs")
    op.drop_table("shipments")
    op.drop_table("scenarios")
    op.drop_table("route_alternatives")
    op.drop_table("transport_routes")
    op.drop_table("facility_capacities")
    op.drop_table("supplier_alternatives")
    op.drop_table("supplier_material_offers")
    op.drop_table("company_supplier_relationships")
    op.drop_table("materials")
    op.drop_table("facilities")
    op.drop_table("companies")
    op.drop_table("data_provenance")
    op.drop_table("source_records")
    op.drop_table("source_snapshots")
    op.drop_table("source_registry")
    op.drop_table("units")

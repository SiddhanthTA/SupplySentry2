"""Fast, database-free checks for the registered SQLAlchemy schema."""

from geoalchemy2 import Geometry
from sqlalchemy import CheckConstraint, DateTime, ForeignKeyConstraint

import app.models  # noqa: F401
from app.db.base import Base
from app.models import (
    DataProvenance,
    Facility,
    SourceIngestionAttempt,
    SourceIngestionRun,
    SourceRecord,
    SourceSnapshot,
    SupplierAlternative,
    TransportRoute,
)
from app.models.enums import ProvenanceType, TransportMode

EXPECTED_TABLES = {
    "companies",
    "facilities",
    "materials",
    "units",
    "company_supplier_relationships",
    "supplier_material_offers",
    "supplier_alternatives",
    "facility_capacities",
    "transport_routes",
    "route_alternatives",
    "shipments",
    "shipment_legs",
    "inventory_snapshots",
    "material_consumption_records",
    "scenarios",
    "source_registry",
    "source_snapshots",
    "source_records",
    "data_provenance",
    "provenance_inputs",
    "source_ingestion_runs",
    "source_ingestion_attempts",
}


def test_all_phase_one_and_ingestion_tables_are_registered() -> None:
    assert set(Base.metadata.tables) == EXPECTED_TABLES


def test_transport_modes_are_limited_to_required_modes() -> None:
    assert {mode.value for mode in TransportMode} == {"MARITIME", "ROAD", "AIR"}


def test_provenance_labels_match_the_architecture_contract() -> None:
    assert {item.value for item in ProvenanceType} == {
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
    }


def test_spatial_columns_use_expected_postgis_geometry_types() -> None:
    facility_geometry = Facility.__table__.c.location.type
    route_geometry = TransportRoute.__table__.c.route_geometry.type

    assert isinstance(facility_geometry, Geometry)
    assert facility_geometry.geometry_type == "POINT"
    assert facility_geometry.srid == 4326
    assert isinstance(route_geometry, Geometry)
    assert route_geometry.geometry_type == "LINESTRING"
    assert route_geometry.srid == 4326


def test_raw_source_payload_and_distinct_timestamps_are_available() -> None:
    source_record_columns = SourceRecord.__table__.c

    assert source_record_columns.raw_payload.nullable is False
    assert "retrieved_at" in source_record_columns
    assert "published_at" in source_record_columns
    assert "observed_at" in source_record_columns
    assert "forecast_issued_at" in source_record_columns
    assert "valid_from" in source_record_columns
    assert "valid_to" in source_record_columns
    assert "reporting_period_start" in source_record_columns
    assert "reporting_period_end" in source_record_columns


def test_every_operational_table_has_record_provenance() -> None:
    provenance_tables = {
        "companies",
        "facilities",
        "materials",
        "company_supplier_relationships",
        "supplier_material_offers",
        "supplier_alternatives",
        "facility_capacities",
        "transport_routes",
        "route_alternatives",
        "shipments",
        "shipment_legs",
        "inventory_snapshots",
        "material_consumption_records",
        "scenarios",
    }

    for table_name in provenance_tables:
        assert "provenance_id" in Base.metadata.tables[table_name].c


def test_supplier_alternatives_require_distinct_eligible_suppliers_and_matching_offers() -> None:
    table = SupplierAlternative.__table__
    foreign_key_names = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, ForeignKeyConstraint)
    }
    check_names = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert {
        "fk_supplier_alternatives_primary_buyer_relationship",
        "fk_supplier_alternatives_backup_buyer_relationship",
        "fk_supplier_alternatives_primary_offer_material_supplier",
        "fk_supplier_alternatives_backup_offer_material_supplier",
    }.issubset(foreign_key_names)
    assert "ck_supplier_alternatives_distinct_suppliers" in check_names


def test_source_snapshots_can_reference_original_non_json_files() -> None:
    snapshot_columns = SourceSnapshot.__table__.c
    assert {
        "media_type",
        "content_encoding",
        "file_name",
        "content_length_bytes",
        "storage_uri",
    }.issubset(snapshot_columns.keys())
    assert "record_locator" in SourceRecord.__table__.c

    check_names = {
        constraint.name for constraint in SourceSnapshot.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }
    assert "ck_source_snapshots_nonnegative_content_length" in check_names



def test_real_provenance_requires_a_source_record() -> None:
    constraint_names = {
        constraint.name
        for constraint in DataProvenance.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert "ck_data_provenance_real_type_requires_source_evidence" in constraint_names


def test_named_constraint_names_are_unique_within_each_table() -> None:
    for table in Base.metadata.tables.values():
        named_constraints = [
            constraint.name for constraint in table.constraints if constraint.name
        ]
        assert len(named_constraints) == len(set(named_constraints)), table.name

def test_all_model_datetime_columns_are_timezone_aware() -> None:
    for table in Base.metadata.tables.values():
        for column in table.columns:
            if isinstance(column.type, DateTime):
                assert column.type.timezone, f"{table.name}.{column.name} must be timezone-aware"



def test_spatial_indexes_and_wgs84_integrity_constraints_are_registered() -> None:
    facility_indexes = {index.name for index in Facility.__table__.indexes}
    facility_constraints = {
        constraint.name for constraint in Facility.__table__.constraints
    }
    route_constraints = {
        constraint.name for constraint in TransportRoute.__table__.constraints
    }

    assert "idx_facilities_location_geography" in facility_indexes
    assert "ck_facilities_location_wgs84_bounds" in facility_constraints
    assert "ck_transport_routes_geometry_wgs84_bounds" in route_constraints



def test_ingestion_run_and_attempt_metadata_are_registered() -> None:
    run_columns = SourceIngestionRun.__table__.c
    attempt_columns = SourceIngestionAttempt.__table__.c

    assert {
        "status", "trigger_type", "requested_at", "started_at",
        "completed_at", "attempt_count", "snapshot_count", "record_count",
        "result_summary",
    }.issubset(run_columns.keys())
    assert {
        "resource_key", "attempt_number", "status", "http_status",
        "response_sha256", "response_bytes", "error_code",
    }.issubset(attempt_columns.keys())

"""PostgreSQL/PostGIS integration checks for the initial Alembic migration.

Set RUN_DATABASE_MIGRATION_TESTS=1 and TEST_DATABASE_URL only after applying
migrations to a disposable or explicitly selected test database.
"""

import os
from pathlib import Path
from uuid import uuid4

import pytest
import sqlalchemy as sa
from geoalchemy2 import Geometry
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError, IntegrityError

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"
MIGRATION_REVISION = "20261230_01"

EXPECTED_TABLES = {
    "companies",
    "company_supplier_relationships",
    "data_provenance",
    "facilities",
    "facility_capacities",
    "inventory_snapshots",
    "material_consumption_records",
    "materials",
    "provenance_inputs",
    "route_alternatives",
    "scenarios",
    "shipment_legs",
    "shipments",
    "source_records",
    "source_registry",
    "source_snapshots",
    "supplier_alternatives",
    "supplier_material_offers",
    "transport_routes",
    "units",
}

pytestmark = pytest.mark.skipif(
    not RUN_DATABASE_MIGRATION_TESTS,
    reason="Set RUN_DATABASE_MIGRATION_TESTS=1 to run PostgreSQL/PostGIS checks.",
)


@pytest.fixture(scope="module")
def database_engine() -> Engine:
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required for migration integration tests.")

    engine = sa.create_engine(database_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()


def test_alembic_is_at_expected_head(database_engine: Engine) -> None:
    with database_engine.connect() as connection:
        revision = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar_one()

    assert revision == MIGRATION_REVISION


def test_all_phase_one_tables_exist(database_engine: Engine) -> None:
    actual_tables = set(inspect(database_engine).get_table_names())

    assert EXPECTED_TABLES.issubset(actual_tables), EXPECTED_TABLES - actual_tables


def test_postgis_and_spatial_columns_are_installed(database_engine: Engine) -> None:
    with database_engine.connect() as connection:
        postgis_version = connection.execute(
            text("SELECT postgis_full_version()")
        ).scalar_one()

    assert "POSTGIS" in postgis_version.upper()

    inspector = inspect(database_engine)
    facility_columns = {
        column["name"]: column["type"]
        for column in inspector.get_columns("facilities")
    }
    route_columns = {
        column["name"]: column["type"]
        for column in inspector.get_columns("transport_routes")
    }

    assert isinstance(facility_columns["location"], Geometry)
    assert facility_columns["location"].geometry_type == "POINT"
    assert facility_columns["location"].srid == 4326
    assert isinstance(route_columns["route_geometry"], Geometry)
    assert route_columns["route_geometry"].geometry_type == "LINESTRING"
    assert route_columns["route_geometry"].srid == 4326


def test_postgis_gist_indexes_exist(database_engine: Engine) -> None:
    inspector = inspect(database_engine)

    facility_indexes = {index["name"] for index in inspector.get_indexes("facilities")}
    route_indexes = {index["name"] for index in inspector.get_indexes("transport_routes")}

    assert "idx_facilities_location" in facility_indexes
    assert "idx_transport_routes_route_geometry" in route_indexes


def test_database_check_constraints_reject_invalid_unit_values(database_engine: Engine) -> None:
    statement = text(
        """
        INSERT INTO units (
            id, code, name, symbol, dimension, conversion_factor_to_base,
            is_base_unit, created_at, updated_at
        )
        VALUES (
            :id, :code, 'Invalid test unit', 'BAD', 'MASS', 0,
            false, now(), now()
        )
        """
    )

    with pytest.raises(IntegrityError):
        with database_engine.begin() as connection:
            connection.execute(
                statement,
                {"id": str(uuid4()), "code": f"BAD-{uuid4().hex[:12]}"},
            )


def test_raw_source_evidence_is_append_only(database_engine: Engine) -> None:
    source_id = uuid4()
    snapshot_id = uuid4()
    record_id = uuid4()

    with database_engine.connect() as connection:
        outer_transaction = connection.begin()
        try:
            connection.execute(
                text(
                    """
                    INSERT INTO source_registry (
                        id, code, publisher, name, source_category, source_type,
                        portfolio_disposition, access_state, technical_state,
                        integration_approval, created_at, updated_at
                    )
                    VALUES (
                        :id, :code, 'Test Publisher', 'Test Source', 'OTHER',
                        'OTHER', 'DEFERRED', 'UNKNOWN', 'NOT_TESTED',
                        'NOT_REVIEWED', now(), now()
                    )
                    """
                ),
                {"id": str(source_id), "code": f"TEST-{uuid4().hex[:12]}"},
            )
            connection.execute(
                text(
                    """
                    INSERT INTO source_snapshots (
                        id, source_id, retrieved_at, created_at, updated_at
                    )
                    VALUES (:id, :source_id, now(), now(), now())
                    """
                ),
                {"id": str(snapshot_id), "source_id": str(source_id)},
            )
            connection.execute(
                text(
                    """
                    INSERT INTO source_records (
                        id, source_id, snapshot_id, retrieved_at, raw_payload,
                        created_at, updated_at
                    )
                    VALUES (
                        :id, :source_id, :snapshot_id, now(),
                        '{"test": true}'::jsonb, now(), now()
                    )
                    """
                ),
                {
                    "id": str(record_id),
                    "source_id": str(source_id),
                    "snapshot_id": str(snapshot_id),
                },
            )

            blocked_mutations = (
                (
                    "UPDATE source_snapshots SET dataset_version = 'changed' WHERE id = :id",
                    snapshot_id,
                ),
                ("DELETE FROM source_snapshots WHERE id = :id", snapshot_id),
                (
                    "UPDATE source_records SET parser_version = 'changed' WHERE id = :id",
                    record_id,
                ),
                ("DELETE FROM source_records WHERE id = :id", record_id),
            )

            for sql, row_id in blocked_mutations:
                with pytest.raises(DBAPIError):
                    with connection.begin_nested():
                        connection.execute(text(sql), {"id": str(row_id)})
        finally:
            outer_transaction.rollback()


def test_revision_file_is_an_explicit_historical_migration() -> None:
    migration_path = (
        Path(__file__).resolve().parents[1]
        / "migrations"
        / "versions"
        / "20261230_01_initial_phase1_schema.py"
    )
    migration_source = migration_path.read_text(encoding="utf-8")

    assert f'revision: str = "{MIGRATION_REVISION}"' in migration_source
    assert "Base.metadata.create_all" not in migration_source
    assert "from app.models import" not in migration_source

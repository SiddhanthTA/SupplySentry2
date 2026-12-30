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

from app.models.network import TransportRoute
from app.models.reference import Facility
from app.spatial.geometry import (
    facilities_within_radius,
    routes_intersecting_bbox,
)

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"
INITIAL_MIGRATION_REVISION = "20261230_01"
MIGRATION_REVISION = "20261230_03"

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
    "source_ingestion_runs",
    "source_ingestion_attempts",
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


def test_all_phase_one_and_ingestion_tables_exist(database_engine: Engine) -> None:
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

    assert f'revision: str = "{INITIAL_MIGRATION_REVISION}"' in migration_source
    assert "Base.metadata.create_all" not in migration_source
    assert "from app.models import" not in migration_source



def test_facility_geography_gist_expression_index_exists(
    database_engine: Engine,
) -> None:
    with database_engine.connect() as connection:
        index_definition = connection.execute(
            text(
                """
                SELECT indexdef
                FROM pg_indexes
                WHERE schemaname = current_schema()
                  AND tablename = 'facilities'
                  AND indexname = 'idx_facilities_location_geography'
                """
            )
        ).scalar_one()

    assert "using gist" in index_definition.lower()
    assert "::geography" in index_definition.lower()


def test_spatial_helpers_find_facilities_by_metres_and_routes_by_bbox(
    database_engine: Engine,
) -> None:
    provenance_id = uuid4()
    near_id = uuid4()
    nearby_id = uuid4()
    distant_id = uuid4()
    route_id = uuid4()
    distant_route_id = uuid4()

    with database_engine.connect() as connection:
        transaction = connection.begin()
        try:
            connection.execute(
                text(
                    """
                    INSERT INTO data_provenance (
                        id, provenance_type, notes, created_at, updated_at
                    )
                    VALUES (
                        :id, 'SYNTHETIC_ENTITY',
                        'Temporary PostGIS integration fixture', now(), now()
                    )
                    """
                ),
                {"id": str(provenance_id)},
            )

            facility_insert = text(
                """
                INSERT INTO facilities (
                    id, code, name, facility_type, location,
                    geometry_quality, geometry_provenance_id, provenance_id,
                    created_at, updated_at
                )
                VALUES (
                    :id, :code, :name, 'OTHER', ST_GeomFromEWKT(:location),
                    'SYNTHETIC', :provenance_id, :provenance_id, now(), now()
                )
                """
            )
            facility_rows = (
                (
                    near_id,
                    "POSTGIS-NEAR-001",
                    "Spatial test origin",
                    "SRID=4326;POINT(80.2707 13.0827)",
                ),
                (
                    nearby_id,
                    "POSTGIS-NEAR-002",
                    "Spatial test nearby",
                    "SRID=4326;POINT(80.2717 13.0827)",
                ),
                (
                    distant_id,
                    "POSTGIS-FAR-001",
                    "Spatial test distant",
                    "SRID=4326;POINT(80.2807 13.0827)",
                ),
            )
            for facility_id, code, name, location in facility_rows:
                connection.execute(
                    facility_insert,
                    {
                        "id": str(facility_id),
                        "code": code,
                        "name": name,
                        "location": location,
                        "provenance_id": str(provenance_id),
                    },
                )

            route_insert = text(
                """
                INSERT INTO transport_routes (
                    id, code, origin_facility_id, destination_facility_id,
                    mode, route_geometry, geometry_quality,
                    geometry_provenance_id, provenance_id, created_at, updated_at
                )
                VALUES (
                    :id, :code, :origin_id, :destination_id, 'ROAD',
                    ST_GeomFromEWKT(:route_geometry), 'SYNTHETIC',
                    :provenance_id, :provenance_id, now(), now()
                )
                """
            )
            routes = (
                (
                    route_id,
                    "POSTGIS-ROUTE-NEAR",
                    near_id,
                    nearby_id,
                    "SRID=4326;LINESTRING(80.2707 13.0827,80.2717 13.0827)",
                ),
                (
                    distant_route_id,
                    "POSTGIS-ROUTE-FAR",
                    nearby_id,
                    distant_id,
                    "SRID=4326;LINESTRING(81 13,81.01 13.01)",
                ),
            )
            for (
                current_route_id,
                code,
                origin_id,
                destination_id,
                geometry,
            ) in routes:
                connection.execute(
                    route_insert,
                    {
                        "id": str(current_route_id),
                        "code": code,
                        "origin_id": str(origin_id),
                        "destination_id": str(destination_id),
                        "route_geometry": geometry,
                        "provenance_id": str(provenance_id),
                    },
                )

            nearby_codes = set(
                connection.execute(
                    facilities_within_radius(
                        80.2707,
                        13.0827,
                        150,
                    ).with_only_columns(Facility.code)
                ).scalars()
            )
            intersecting_routes = set(
                connection.execute(
                    routes_intersecting_bbox(
                        80.26,
                        13.07,
                        80.28,
                        13.09,
                    ).with_only_columns(TransportRoute.code)
                ).scalars()
            )

            assert nearby_codes == {"POSTGIS-NEAR-001", "POSTGIS-NEAR-002"}
            assert intersecting_routes == {"POSTGIS-ROUTE-NEAR"}
        finally:
            transaction.rollback()


def test_postgis_rejects_empty_and_out_of_range_geometries(
    database_engine: Engine,
) -> None:
    provenance_id = uuid4()
    origin_id = uuid4()
    destination_id = uuid4()

    with database_engine.connect() as connection:
        transaction = connection.begin()
        try:
            connection.execute(
                text(
                    """
                    INSERT INTO data_provenance (
                        id, provenance_type, notes, created_at, updated_at
                    )
                    VALUES (
                        :id, 'SYNTHETIC_ENTITY',
                        'Temporary invalid-geometry test fixture', now(), now()
                    )
                    """
                ),
                {"id": str(provenance_id)},
            )

            valid_facility_insert = text(
                """
                INSERT INTO facilities (
                    id, code, name, facility_type, location,
                    geometry_quality, geometry_provenance_id, provenance_id,
                    created_at, updated_at
                )
                VALUES (
                    :id, :code, :code, 'OTHER', ST_GeomFromEWKT(:location),
                    'SYNTHETIC', :provenance_id, :provenance_id, now(), now()
                )
                """
            )
            for facility_id, code, location in (
                (origin_id, "POSTGIS-GUARD-ORIGIN", "SRID=4326;POINT(80 13)"),
                (
                    destination_id,
                    "POSTGIS-GUARD-DESTINATION",
                    "SRID=4326;POINT(81 14)",
                ),
            ):
                connection.execute(
                    valid_facility_insert,
                    {
                        "id": str(facility_id),
                        "code": code,
                        "location": location,
                        "provenance_id": str(provenance_id),
                    },
                )

            invalid_facility_insert = text(
                """
                INSERT INTO facilities (
                    id, code, name, facility_type, location,
                    geometry_quality, geometry_provenance_id, provenance_id,
                    created_at, updated_at
                )
                VALUES (
                    :id, :code, :code, 'OTHER', ST_GeomFromEWKT(:location),
                    'SYNTHETIC', :provenance_id, :provenance_id, now(), now()
                )
                """
            )
            for suffix, location in (
                ("OUT-OF-RANGE", "SRID=4326;POINT(181 13)"),
                ("EMPTY", "SRID=4326;POINT EMPTY"),
            ):
                with pytest.raises(IntegrityError):
                    with connection.begin_nested():
                        connection.execute(
                            invalid_facility_insert,
                            {
                                "id": str(uuid4()),
                                "code": f"POSTGIS-{suffix}-{uuid4().hex[:8]}",
                                "location": location,
                                "provenance_id": str(provenance_id),
                            },
                        )

            invalid_route_insert = text(
                """
                INSERT INTO transport_routes (
                    id, code, origin_facility_id, destination_facility_id,
                    mode, route_geometry, geometry_quality,
                    geometry_provenance_id, provenance_id, created_at, updated_at
                )
                VALUES (
                    :id, :code, :origin_id, :destination_id, 'ROAD',
                    ST_GeomFromEWKT(:route_geometry), 'SYNTHETIC',
                    :provenance_id, :provenance_id, now(), now()
                )
                """
            )
            for suffix, route_geometry in (
                ("OUT-OF-RANGE", "SRID=4326;LINESTRING(80 13,181 14)"),
                ("EMPTY", "SRID=4326;LINESTRING EMPTY"),
            ):
                with pytest.raises(IntegrityError):
                    with connection.begin_nested():
                        connection.execute(
                            invalid_route_insert,
                            {
                                "id": str(uuid4()),
                                "code": f"POSTGIS-ROUTE-{suffix}-{uuid4().hex[:8]}",
                                "origin_id": str(origin_id),
                                "destination_id": str(destination_id),
                                "route_geometry": route_geometry,
                                "provenance_id": str(provenance_id),
                            },
                        )
        finally:
            transaction.rollback()



def test_ingestion_tables_have_foreign_keys_and_indexes(database_engine: Engine) -> None:
    inspector = inspect(database_engine)
    run_foreign_keys = inspector.get_foreign_keys("source_ingestion_runs")
    attempt_foreign_keys = inspector.get_foreign_keys("source_ingestion_attempts")
    run_indexes = {
        item["name"] for item in inspector.get_indexes("source_ingestion_runs")
    }
    attempt_indexes = {
        item["name"] for item in inspector.get_indexes("source_ingestion_attempts")
    }

    assert any(item["referred_table"] == "source_registry" for item in run_foreign_keys)
    assert any(
        item["referred_table"] == "source_ingestion_runs"
        for item in attempt_foreign_keys
    )
    assert "ix_source_ingestion_runs_source_started" in run_indexes
    assert "ix_source_ingestion_attempts_run" in attempt_indexes

"""Tests for the seeded D4 source registry catalogue."""

import os

import pytest
import sqlalchemy as sa
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    IntegrationApprovalStatus,
    SourceAccessState,
    SourceTechnicalState,
)
from app.models.sources import SourceRegistry
from app.seeds.source_catalogue import SOURCE_CATALOGUE, seed_source_registry

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"
EXPECTED_SOURCE_CODES = {
    "IMF_PORTWATCH",
    "OPEN_METEO_MARINE",
    "IMD_MARINE_PRODUCTS",
    "OSM_GEOFABRIK_SOUTHERN_ZONE",
    "RECLAIM_CITY_BUS_SPEED",
    "AVIATIONWEATHER_GOV",
    "GDACS",
    "IPA_VESSEL_POSITION_REPORTS",
    "MINISTRY_PORTS_MONTHLY_CARGO",
    "OURAIRPORTS",
    "USGS_MCS_2026",
}


def test_d4_catalogue_contains_the_expected_eleven_sources() -> None:
    codes = {item.code for item in SOURCE_CATALOGUE}

    assert len(SOURCE_CATALOGUE) == 11
    assert codes == EXPECTED_SOURCE_CODES


def test_no_source_is_preapproved_by_the_catalogue() -> None:
    assert all(
        item.technical_state != SourceTechnicalState.NOT_TESTED
        for item in SOURCE_CATALOGUE
    )
    assert all(
        item.code == "IMD_MARINE_PRODUCTS"
        or item.access_state == SourceAccessState.PUBLIC
        for item in SOURCE_CATALOGUE
    )


def test_research_dispositions_and_access_gate_are_preserved() -> None:
    entries = {item.code: item for item in SOURCE_CATALOGUE}

    assert entries["OPEN_METEO_MARINE"].portfolio_disposition.value == "SELECTED"
    assert entries["IMF_PORTWATCH"].portfolio_disposition.value == "CONDITIONAL"
    assert (
        entries["IMD_MARINE_PRODUCTS"].access_state
        == SourceAccessState.PROVIDER_APPROVAL_REQUIRED
    )
    assert (
        entries["IMD_MARINE_PRODUCTS"].technical_state
        == SourceTechnicalState.BLOCKED
    )


def test_catalogue_does_not_include_deselected_tomtom() -> None:
    assert "TOMTOM" not in {item.code for item in SOURCE_CATALOGUE}


@pytest.mark.skipif(
    not RUN_DATABASE_MIGRATION_TESTS,
    reason="Set RUN_DATABASE_MIGRATION_TESTS=1 for PostgreSQL integration tests.",
)
def test_seed_source_registry_is_idempotent_and_preserves_review_state() -> None:
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required.")

    engine = sa.create_engine(database_url, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            session = Session(bind=connection, join_transaction_mode="create_savepoint")
            try:
                existing_codes = set(
                    session.scalars(select(SourceRegistry.code)).all()
                )
                expected_new_codes = EXPECTED_SOURCE_CODES - existing_codes

                first = seed_source_registry(session)
                session.flush()

                # The integration test may run against a database that has
                # already been seeded manually. Verify the actual insert count
                # without assuming the database starts empty.
                assert first.inserted == len(expected_new_codes)
                assert (
                    first.updated + first.unchanged
                    == len(EXPECTED_SOURCE_CODES & existing_codes)
                )
                assert (
                    first.inserted + first.updated + first.unchanged
                    == len(EXPECTED_SOURCE_CODES)
                )

                open_meteo = session.scalar(
                    select(SourceRegistry).where(
                        SourceRegistry.code == "OPEN_METEO_MARINE"
                    )
                )
                assert open_meteo is not None
                assert (
                    open_meteo.integration_approval
                    == IntegrationApprovalStatus.NOT_REVIEWED
                )

                open_meteo.integration_approval = IntegrationApprovalStatus.PENDING
                session.flush()

                second = seed_source_registry(session)
                session.flush()

                assert second.inserted == 0
                assert second.updated == 0
                assert second.unchanged == 11
                assert (
                    open_meteo.integration_approval
                    == IntegrationApprovalStatus.PENDING
                )

                stored_codes = set(
                    session.scalars(select(SourceRegistry.code)).all()
                )
                assert EXPECTED_SOURCE_CODES.issubset(stored_codes)
            finally:
                session.close()
                transaction.rollback()
    finally:
        engine.dispose()

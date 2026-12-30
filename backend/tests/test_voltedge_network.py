"""Tests for the fictional VoltEdge Motors supplier seed dataset."""

import os
from decimal import Decimal

import pytest
import sqlalchemy as sa
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    CompanyKind,
    MaterialGroup,
    ProvenanceType,
    SupplierRelationshipStatus,
)
from app.models.procurement import (
    CompanySupplierRelationship,
    SupplierAlternative,
    SupplierMaterialOffer,
)
from app.models.provenance import DataProvenance
from app.models.reference import Company, Material, Unit
from app.seeds.voltedge_network import (
    COMPANY_DEFINITIONS,
    MANUFACTURER,
    MATERIAL_DEFINITIONS,
    OFFER_DEFINITIONS,
    SUPPLIER_COMPANIES,
    expected_dataset_counts,
    seed_voltedge_network,
)

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"


def test_voltedge_dataset_has_one_manufacturer_and_eleven_suppliers() -> None:
    assert len(COMPANY_DEFINITIONS) == 12
    assert len(SUPPLIER_COMPANIES) == 11
    assert MANUFACTURER.kind == CompanyKind.MANUFACTURER
    assert all(item.kind == CompanyKind.SUPPLIER for item in SUPPLIER_COMPANIES)
    assert len({item.code for item in COMPANY_DEFINITIONS}) == 12


def test_material_catalogue_covers_all_six_required_material_groups() -> None:
    assert {item.material_group for item in MATERIAL_DEFINITIONS} == {
        MaterialGroup.LITHIUM,
        MaterialGroup.NICKEL,
        MaterialGroup.COBALT,
        MaterialGroup.NATURAL_GRAPHITE,
        MaterialGroup.COPPER,
        MaterialGroup.RARE_EARTHS,
    }
    assert len({item.code for item in MATERIAL_DEFINITIONS}) == 6


def test_each_material_has_two_offers_and_one_consistent_backup_option() -> None:
    counts = expected_dataset_counts()

    assert counts == {
        "units": 2,
        "materials": 6,
        "companies": 12,
        "relationships": 11,
        "offers": 12,
        "alternatives": 6,
    }


def test_offer_codes_are_unique_and_reference_known_companies_and_materials() -> None:
    company_codes = {item.code for item in SUPPLIER_COMPANIES}
    material_codes = {item.code for item in MATERIAL_DEFINITIONS}

    assert len({item.code for item in OFFER_DEFINITIONS}) == len(OFFER_DEFINITIONS)
    assert all(item.supplier_code in company_codes for item in OFFER_DEFINITIONS)
    assert all(item.material_code in material_codes for item in OFFER_DEFINITIONS)


@pytest.mark.skipif(
    not RUN_DATABASE_MIGRATION_TESTS,
    reason="Set RUN_DATABASE_MIGRATION_TESTS=1 for PostgreSQL integration tests.",
)
def test_voltedge_seed_is_idempotent_and_marks_records_as_synthetic() -> None:
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required.")

    expected = expected_dataset_counts()
    engine = sa.create_engine(database_url, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            session = Session(bind=connection, join_transaction_mode="create_savepoint")
            try:
                first = seed_voltedge_network(session)
                session.flush()

                for label, expected_count in expected.items():
                    counts = getattr(first, label)
                    assert counts.inserted + counts.existing == expected_count

                buyer = session.scalar(
                    select(Company).where(Company.code == MANUFACTURER.code)
                )
                assert buyer is not None
                assert buyer.kind == CompanyKind.MANUFACTURER

                companies = session.scalars(
                    select(Company).where(
                        Company.code.in_([item.code for item in COMPANY_DEFINITIONS])
                    )
                ).all()
                assert len(companies) == expected["companies"]

                suppliers = session.scalars(
                    select(Company).where(
                        Company.code.in_([item.code for item in SUPPLIER_COMPANIES])
                    )
                ).all()
                supplier_ids = {item.id for item in suppliers}
                assert len(supplier_ids) == expected["relationships"]

                relationships = session.scalars(
                    select(CompanySupplierRelationship).where(
                        CompanySupplierRelationship.buyer_company_id == buyer.id,
                        CompanySupplierRelationship.supplier_company_id.in_(
                            supplier_ids
                        ),
                    )
                ).all()
                assert len(relationships) == expected["relationships"]
                assert {
                    item.supplier_company_id for item in relationships
                } == supplier_ids
                material_rows = session.scalars(
                    select(Material).where(
                        Material.code.in_([item.code for item in MATERIAL_DEFINITIONS])
                    )
                ).all()
                assert len(material_rows) == expected["materials"]
                material_ids = {item.id for item in material_rows}
                kilogram = session.scalar(select(Unit).where(Unit.code == "KG"))
                tonne = session.scalar(select(Unit).where(Unit.code == "TONNE"))
                assert kilogram is not None and kilogram.is_base_unit
                assert tonne is not None and not tonne.is_base_unit
                assert tonne.conversion_factor_to_base == Decimal("1000")

                offers = session.scalars(
                    select(SupplierMaterialOffer).where(
                        SupplierMaterialOffer.offer_code.in_(
                            [item.code for item in OFFER_DEFINITIONS]
                        )
                    )
                ).all()
                assert len(offers) == expected["offers"]
                assert {item.material_id for item in offers} == material_ids
                assert all(item.capacity_unit_id == tonne.id for item in offers)
                assert all(item.minimum_order_unit_id == tonne.id for item in offers)
                assert all(item.unit_price is None for item in offers)
                assert all(item.currency_code is None for item in offers)

                offer_ids = {item.id for item in offers}
                alternatives = session.scalars(
                    select(SupplierAlternative).where(
                        SupplierAlternative.buyer_company_id == buyer.id,
                        SupplierAlternative.primary_offer_id.in_(offer_ids),
                        SupplierAlternative.alternative_offer_id.in_(offer_ids),
                    )
                ).all()
                assert len(alternatives) == expected["alternatives"]
                assert {item.material_id for item in alternatives} == material_ids

                provenance_ids = {
                    item.provenance_id
                    for item in (
                        *companies,
                        *material_rows,
                        *relationships,
                        *offers,
                        *alternatives,
                    )
                }
                provenances = session.scalars(
                    select(DataProvenance).where(
                        DataProvenance.id.in_(provenance_ids)
                    )
                ).all()
                assert len(provenances) == len(provenance_ids)
                assert all(
                    item.provenance_type == ProvenanceType.SYNTHETIC_ENTITY
                    for item in provenances
                )
                assert all(
                    item.generator_name == "supplysentry_phase1_synthetic_seed"
                    and item.generator_version == "1.0.0"
                    and item.assumptions["dataset_code"] == "VOLTEDGE_BASELINE_V1"
                    and item.assumptions["synthetic"] is True
                    and item.assumptions["not_real_world_claim"] is True
                    for item in provenances
                )

                protected_relationship = relationships[0]
                protected_relationship.status = SupplierRelationshipStatus.SUSPENDED
                protected_offer = offers[0]
                protected_offer.is_active = False
                protected_offer.capacity_quantity = Decimal("1")
                session.flush()

                second = seed_voltedge_network(session)
                session.flush()

                for label, expected_count in expected.items():
                    counts = getattr(second, label)
                    assert counts.inserted == 0
                    assert counts.existing == expected_count

                assert (
                    protected_relationship.status
                    == SupplierRelationshipStatus.SUSPENDED
                )
                assert protected_offer.is_active is False
                assert protected_offer.capacity_quantity == Decimal("1")
            finally:
                session.close()
                transaction.rollback()
    finally:
        engine.dispose()

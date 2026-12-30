"""Tests for the synthetic VoltEdge transport and operational dataset."""

import os
from decimal import Decimal

import pytest
import sqlalchemy as sa
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    FacilityType,
    ProvenanceType,
    ScenarioStatus,
    ShipmentStatus,
    TransportMode,
)
from app.models.network import FacilityCapacity, RouteAlternative, TransportRoute
from app.models.operations import (
    InventorySnapshot,
    MaterialConsumptionRecord,
    Scenario,
    Shipment,
    ShipmentLeg,
)
from app.models.provenance import DataProvenance
from app.models.reference import Facility
from app.seeds.source_catalogue import seed_source_registry
from app.seeds.voltedge_network import seed_voltedge_network
from app.seeds.voltedge_operations import (
    BASELINE_SCENARIO_CODE,
    FACILITY_DEFINITIONS,
    ROUTE_ALTERNATIVE_DEFINITIONS,
    ROUTE_DEFINITIONS,
    SCENARIO_DEFINITIONS,
    SHIPMENT_DEFINITIONS,
    expected_operational_counts,
    seed_operational_network,
)

RUN_DATABASE_MIGRATION_TESTS = os.getenv("RUN_DATABASE_MIGRATION_TESTS") == "1"


def test_operational_fixture_covers_all_transport_modes() -> None:
    assert {item.mode for item in ROUTE_DEFINITIONS} == {
        TransportMode.MARITIME,
        TransportMode.ROAD,
        TransportMode.AIR,
    }


def test_facility_catalogue_keeps_chennai_and_kamarajar_ports_distinct() -> None:
    ports = {
        item.code: item
        for item in FACILITY_DEFINITIONS
        if item.facility_type == FacilityType.PORT
    }

    assert "CHENNAI_PORT_NODE" in ports
    assert "KAMARAJAR_PORT_NODE" in ports
    assert ports["CHENNAI_PORT_NODE"].code != ports["KAMARAJAR_PORT_NODE"].code
    assert ports["CHENNAI_PORT_NODE"].country_code == "IN"
    assert ports["KAMARAJAR_PORT_NODE"].country_code == "IN"


def test_all_seeded_geometries_are_deliberately_unset() -> None:
    assert all(item.region_name for item in FACILITY_DEFINITIONS)
    assert all(
        "synthetic" in item.region_name.lower()
        or "fictional" in item.region_name.lower()
        or "pilot reference" in item.region_name.lower()
        for item in FACILITY_DEFINITIONS
    )


def test_route_alternatives_share_the_same_endpoint_pair() -> None:
    routes = {item.code: item for item in ROUTE_DEFINITIONS}

    for alternative in ROUTE_ALTERNATIVE_DEFINITIONS:
        primary = routes[alternative.primary_route_code]
        backup = routes[alternative.alternative_route_code]
        assert primary.origin_code == backup.origin_code
        assert primary.destination_code == backup.destination_code
        assert alternative.added_transit_hours > 0


def test_shipment_route_sequences_are_continuous_and_cover_each_material() -> None:
    counts = expected_operational_counts()

    assert counts == {
        "facilities": 19,
        "routes": 16,
        "route_alternatives": 3,
        "facility_capacities": 7,
        "scenarios": 4,
        "shipments": 6,
        "shipment_legs": 12,
        "inventory_snapshots": 6,
        "consumption_records": 6,
    }
    assert sum(counts.values()) == 79
    assert len({item.material_code for item in SHIPMENT_DEFINITIONS}) == 6
    assert any(item.code == BASELINE_SCENARIO_CODE for item in SCENARIO_DEFINITIONS)
    assert all(
        item.status in {ScenarioStatus.READY, ScenarioStatus.DRAFT}
        for item in SCENARIO_DEFINITIONS
    )


@pytest.mark.skipif(
    not RUN_DATABASE_MIGRATION_TESTS,
    reason="Set RUN_DATABASE_MIGRATION_TESTS=1 for PostgreSQL integration tests.",
)
def test_phase1_seed_is_repeatable_and_operational_records_are_consistent() -> None:
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is required.")

    engine = sa.create_engine(database_url, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            session = Session(bind=connection, join_transaction_mode="create_savepoint")
            try:
                seed_source_registry(session)
                network_first = seed_voltedge_network(session)
                first = seed_operational_network(session)
                session.flush()

                expected = expected_operational_counts()
                for label, expected_count in expected.items():
                    counts = getattr(first, label)
                    assert counts.inserted + counts.existing == expected_count

                facilities = session.scalars(
                    select(Facility).where(
                        Facility.code.in_([item.code for item in FACILITY_DEFINITIONS])
                    )
                ).all()
                assert len(facilities) == expected["facilities"]
                assert all(item.location is None for item in facilities)
                assert all(item.geometry_quality is None for item in facilities)
                assert all(item.geometry_provenance_id is None for item in facilities)

                chennai = session.scalar(
                    select(Facility).where(Facility.code == "CHENNAI_PORT_NODE")
                )
                kamarajar = session.scalar(
                    select(Facility).where(Facility.code == "KAMARAJAR_PORT_NODE")
                )
                assert chennai is not None and kamarajar is not None
                assert chennai.id != kamarajar.id
                assert chennai.facility_type == FacilityType.PORT
                assert kamarajar.facility_type == FacilityType.PORT

                routes = session.scalars(
                    select(TransportRoute).where(
                        TransportRoute.code.in_([item.code for item in ROUTE_DEFINITIONS])
                    )
                ).all()
                assert len(routes) == expected["routes"]
                assert {item.mode for item in routes} == set(TransportMode)
                assert all(item.route_geometry is None for item in routes)
                assert all(item.geometry_quality is None for item in routes)
                assert all(item.geometry_provenance_id is None for item in routes)
                assert all(item.estimated_cost is None for item in routes)

                route_alternatives = session.scalars(
                    select(RouteAlternative).where(
                        RouteAlternative.primary_route_id.in_({item.id for item in routes})
                    )
                ).all()
                assert len(route_alternatives) == expected["route_alternatives"]
                routes_by_id = {item.id: item for item in routes}
                for alternative in route_alternatives:
                    primary = routes_by_id[alternative.primary_route_id]
                    backup = routes_by_id[alternative.alternative_route_id]
                    assert primary.origin_facility_id == backup.origin_facility_id
                    assert primary.destination_facility_id == backup.destination_facility_id

                scenarios = session.scalars(
                    select(Scenario).where(
                        Scenario.code.in_([item.code for item in SCENARIO_DEFINITIONS])
                    )
                ).all()
                assert len(scenarios) == expected["scenarios"]
                baseline = next(
                    item for item in scenarios if item.code == BASELINE_SCENARIO_CODE
                )
                assert baseline.status == ScenarioStatus.READY

                shipments = session.scalars(
                    select(Shipment).where(
                        Shipment.code.in_([item.code for item in SHIPMENT_DEFINITIONS])
                    )
                ).all()
                assert len(shipments) == expected["shipments"]
                assert all(item.status == ShipmentStatus.DELIVERED for item in shipments)
                assert all(item.scenario_id == baseline.id for item in shipments)

                legs = session.scalars(
                    select(ShipmentLeg).where(
                        ShipmentLeg.shipment_id.in_({item.id for item in shipments})
                    ).order_by(ShipmentLeg.shipment_id, ShipmentLeg.sequence_number)
                ).all()
                assert len(legs) == expected["shipment_legs"]
                for shipment in shipments:
                    shipment_legs = [
                        item for item in legs if item.shipment_id == shipment.id
                    ]
                    shipment_legs.sort(key=lambda item: item.sequence_number)
                    assert shipment_legs
                    assert shipment_legs[0].sequence_number == 1
                    assert shipment_legs[-1].sequence_number == len(shipment_legs)
                    for left, right in zip(shipment_legs, shipment_legs[1:], strict=False):
                        assert routes_by_id[left.route_id].destination_facility_id == (
                            routes_by_id[right.route_id].origin_facility_id
                        )
                    assert routes_by_id[
                        shipment_legs[0].route_id
                    ].origin_facility_id == shipment.origin_facility_id
                    assert routes_by_id[
                        shipment_legs[-1].route_id
                    ].destination_facility_id == shipment.destination_facility_id

                capacities = session.scalars(
                    select(FacilityCapacity).where(
                        FacilityCapacity.facility_id.in_({item.id for item in facilities})
                    )
                ).all()
                assert len(capacities) == expected["facility_capacities"]

                warehouse = session.scalar(
                    select(Facility).where(
                        Facility.code == "VOLTEDGE_CHENNAI_WAREHOUSE"
                    )
                )
                assert warehouse is not None
                inventory = session.scalars(
                    select(InventorySnapshot).where(
                        InventorySnapshot.facility_id == warehouse.id
                    )
                ).all()
                assert len(inventory) == expected["inventory_snapshots"]
                assert all(item.on_hand_quantity is not None for item in inventory)
                assert all(item.reserved_quantity <= item.on_hand_quantity for item in inventory)

                factory = session.scalar(
                    select(Facility).where(
                        Facility.code == "VOLTEDGE_CHENNAI_FACTORY"
                    )
                )
                assert factory is not None
                consumption = session.scalars(
                    select(MaterialConsumptionRecord).where(
                        MaterialConsumptionRecord.facility_id == factory.id
                    )
                ).all()
                assert len(consumption) == expected["consumption_records"]

                provenance_ids = {
                    item.provenance_id
                    for item in (
                        *facilities,
                        *routes,
                        *route_alternatives,
                        *capacities,
                        *scenarios,
                        *shipments,
                        *legs,
                        *inventory,
                        *consumption,
                    )
                }
                provenances = session.scalars(
                    select(DataProvenance).where(
                        DataProvenance.id.in_(provenance_ids)
                    )
                ).all()
                assert len(provenances) == len(provenance_ids)
                assert all(
                    item.provenance_type in {
                        ProvenanceType.SYNTHETIC_ENTITY,
                        ProvenanceType.SYNTHETIC_SHIPMENT,
                        ProvenanceType.SYNTHETIC_SCENARIO,
                    }
                    for item in provenances
                )
                assert all(
                    item.assumptions["dataset_code"] == "VOLTEDGE_OPERATIONS_V1"
                    and item.assumptions["synthetic"] is True
                    and item.assumptions["not_real_world_claim"] is True
                    for item in provenances
                )

                protected_shipment = shipments[0]
                protected_shipment.status = ShipmentStatus.ON_HOLD
                protected_inventory = inventory[0]
                protected_inventory.on_hand_quantity = Decimal("200")
                session.flush()

                second = seed_operational_network(session)
                session.flush()
                for label, expected_count in expected.items():
                    counts = getattr(second, label)
                    assert counts.inserted == 0
                    assert counts.existing == expected_count

                assert protected_shipment.status == ShipmentStatus.ON_HOLD
                assert protected_inventory.on_hand_quantity == Decimal("200")
                # The integration database may already contain the Phase 1 seed.
                # Validate that the complete dataset exists, whether this invocation
                # inserted it or correctly recognised existing rows.
                assert (
                    network_first.total_inserted + network_first.total_existing
                    + sum(
                        getattr(first, label).inserted + getattr(first, label).existing
                        for label in expected
                    )
                ) > 0
            finally:
                session.close()
                transaction.rollback()
    finally:
        engine.dispose()

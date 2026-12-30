"""Synthetic facilities, transport and operating dataset for VoltEdge Motors.

The dataset is an internally consistent demonstration fixture. It contains
no provider observations, verified supplier-site addresses, surveyed facility
coordinates, real transport lanes, contracts or commercial quotations.
"""

from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.enums import (
    CapacityPeriod,
    CapacityType,
    FacilityType,
    ProvenanceType,
    QuantityValueState,
    ScenarioStatus,
    ScenarioType,
    ShipmentLegStatus,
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
from app.models.reference import Company, Facility, Material, Unit
from app.services.provenance import create_data_provenance
from app.seeds.voltedge_network import (
    MANUFACTURER,
    MATERIAL_DEFINITIONS,
    SUPPLIER_COMPANIES,
)

DATASET_CODE = "VOLTEDGE_OPERATIONS_V1"
GENERATOR_NAME = "supplysentry_phase1_synthetic_seed"
GENERATOR_VERSION = "1.0.0"
BASELINE_SCENARIO_CODE = "BASELINE_VOLTEDGE_OPERATIONS"


@dataclass(frozen=True, slots=True)
class SeedCounts:
    inserted: int = 0
    existing: int = 0


@dataclass(frozen=True, slots=True)
class OperationalSeedSummary:
    facilities: SeedCounts
    routes: SeedCounts
    route_alternatives: SeedCounts
    facility_capacities: SeedCounts
    scenarios: SeedCounts
    shipments: SeedCounts
    shipment_legs: SeedCounts
    inventory_snapshots: SeedCounts
    consumption_records: SeedCounts

    @property
    def total_inserted(self) -> int:
        return sum(
            item.inserted
            for item in (
                self.facilities,
                self.routes,
                self.route_alternatives,
                self.facility_capacities,
                self.scenarios,
                self.shipments,
                self.shipment_legs,
                self.inventory_snapshots,
                self.consumption_records,
            )
        )

    @property
    def total_existing(self) -> int:
        return sum(
            item.existing
            for item in (
                self.facilities,
                self.routes,
                self.route_alternatives,
                self.facility_capacities,
                self.scenarios,
                self.shipments,
                self.shipment_legs,
                self.inventory_snapshots,
                self.consumption_records,
            )
        )


@dataclass(frozen=True, slots=True)
class FacilityDefinition:
    code: str
    name: str
    facility_type: FacilityType
    owner_company_code: str | None
    country_code: str | None
    city: str | None
    admin_area: str | None
    region_name: str


@dataclass(frozen=True, slots=True)
class RouteDefinition:
    code: str
    origin_code: str
    destination_code: str
    mode: TransportMode
    transit_hours: Decimal
    assumptions: str


@dataclass(frozen=True, slots=True)
class RouteAlternativeDefinition:
    primary_route_code: str
    alternative_route_code: str
    added_transit_hours: Decimal
    notes: str


@dataclass(frozen=True, slots=True)
class ScenarioDefinition:
    code: str
    name: str
    scenario_type: ScenarioType
    status: ScenarioStatus
    description: str


@dataclass(frozen=True, slots=True)
class ShipmentDefinition:
    code: str
    supplier_company_code: str
    material_code: str
    quantity_tonnes: Decimal
    route_codes: tuple[str, ...]
    departure_at: datetime


SUPPLIER_SITE_CODES = {
    item.code: f"SUPPLIER_SITE_{item.code}" for item in SUPPLIER_COMPANIES
}

FACILITY_DEFINITIONS: tuple[FacilityDefinition, ...] = (
    *(
        FacilityDefinition(
            code=SUPPLIER_SITE_CODES[item.code],
            name=f"{item.name} synthetic dispatch site",
            facility_type=FacilityType.SUPPLIER_SITE,
            owner_company_code=item.code,
            country_code=item.country_code,
            city=None,
            admin_area=None,
            region_name=(
                "Synthetic supplier dispatch node; exact physical site and "
                "address are intentionally unspecified."
            ),
        )
        for item in SUPPLIER_COMPANIES
    ),
    FacilityDefinition(
        "EXPORT_PORT_ASTERION",
        "Synthetic export-port gateway for Asterion Lithium Works",
        FacilityType.PORT,
        None,
        "AU",
        None,
        None,
        "Fictional gateway node; not a named or geocoded Australian port.",
    ),
    FacilityDefinition(
        "EXPORT_PORT_NUSANTARA",
        "Synthetic export-port gateway for Nusantara Nickel Works",
        FacilityType.PORT,
        None,
        "ID",
        None,
        None,
        "Fictional gateway node; not a named or geocoded Indonesian port.",
    ),
    FacilityDefinition(
        "EXPORT_AIRPORT_NORTHSTAR",
        "Synthetic export-airport gateway for Northstar Magnet Materials",
        FacilityType.AIRPORT,
        None,
        "JP",
        None,
        None,
        "Fictional gateway node; not a named or geocoded Japanese airport.",
    ),
    FacilityDefinition(
        "CHENNAI_PORT_NODE",
        "Chennai Port planning node (synthetic)",
        FacilityType.PORT,
        None,
        "IN",
        "Chennai",
        "Tamil Nadu",
        (
            "Chennai pilot reference only. No terminal, berth, gate or "
            "approach coordinate is asserted."
        ),
    ),
    FacilityDefinition(
        "KAMARAJAR_PORT_NODE",
        "Kamarajar Port planning node (synthetic)",
        FacilityType.PORT,
        None,
        "IN",
        "Ennore",
        "Tamil Nadu",
        (
            "Separate Kamarajar Port pilot reference. No terminal, berth, "
            "gate or approach coordinate is asserted."
        ),
    ),
    FacilityDefinition(
        "CHENNAI_AIRPORT_NODE",
        "Chennai airport interface (synthetic planning node)",
        FacilityType.AIRPORT,
        None,
        "IN",
        "Chennai",
        "Tamil Nadu",
        (
            "Airport reference node for synthetic planning only; no cargo "
            "terminal or operational status is asserted."
        ),
    ),
    FacilityDefinition(
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        "VoltEdge Chennai materials warehouse (synthetic)",
        FacilityType.WAREHOUSE,
        MANUFACTURER.code,
        "IN",
        "Chennai",
        "Tamil Nadu",
        "Synthetic demonstration facility; not a verified VoltEdge property.",
    ),
    FacilityDefinition(
        "VOLTEDGE_CHENNAI_FACTORY",
        "VoltEdge Chennai EV assembly factory (synthetic)",
        FacilityType.FACTORY,
        MANUFACTURER.code,
        "IN",
        "Chennai",
        "Tamil Nadu",
        "Synthetic demonstration facility; not a verified VoltEdge property.",
    ),
)

ROUTE_DEFINITIONS: tuple[RouteDefinition, ...] = (
    RouteDefinition(
        "ROUTE_ASTERION_SITE_TO_EXPORT_PORT",
        SUPPLIER_SITE_CODES["ASTERION_LITHIUM_WORKS"],
        "EXPORT_PORT_ASTERION",
        TransportMode.ROAD,
        Decimal("8"),
        "Synthetic supplier-to-export-gateway transfer assumption.",
    ),
    RouteDefinition(
        "ROUTE_ASTERION_EXPORT_TO_CHENNAI",
        "EXPORT_PORT_ASTERION",
        "CHENNAI_PORT_NODE",
        TransportMode.MARITIME,
        Decimal("288"),
        "Synthetic baseline maritime corridor duration; not a navigational route.",
    ),
    RouteDefinition(
        "ROUTE_ASTERION_EXPORT_TO_CHENNAI_ALT",
        "EXPORT_PORT_ASTERION",
        "CHENNAI_PORT_NODE",
        TransportMode.MARITIME,
        Decimal("360"),
        "Synthetic longer maritime corridor option; no geographic lane is asserted.",
    ),
    RouteDefinition(
        "ROUTE_NUSANTARA_SITE_TO_EXPORT_PORT",
        SUPPLIER_SITE_CODES["NUSANTARA_NICKEL_WORKS"],
        "EXPORT_PORT_NUSANTARA",
        TransportMode.ROAD,
        Decimal("8"),
        "Synthetic supplier-to-export-gateway transfer assumption.",
    ),
    RouteDefinition(
        "ROUTE_NUSANTARA_EXPORT_TO_CHENNAI",
        "EXPORT_PORT_NUSANTARA",
        "CHENNAI_PORT_NODE",
        TransportMode.MARITIME,
        Decimal("192"),
        "Synthetic baseline maritime corridor duration; not a navigational route.",
    ),
    RouteDefinition(
        "ROUTE_NUSANTARA_EXPORT_TO_CHENNAI_ALT",
        "EXPORT_PORT_NUSANTARA",
        "CHENNAI_PORT_NODE",
        TransportMode.MARITIME,
        Decimal("264"),
        "Synthetic longer maritime corridor option; no geographic lane is asserted.",
    ),
    RouteDefinition(
        "ROUTE_NORTHSTAR_SITE_TO_EXPORT_AIRPORT",
        SUPPLIER_SITE_CODES["NORTHSTAR_MAGNET_MATERIALS"],
        "EXPORT_AIRPORT_NORTHSTAR",
        TransportMode.ROAD,
        Decimal("6"),
        "Synthetic supplier-to-airport transfer assumption.",
    ),
    RouteDefinition(
        "ROUTE_NORTHSTAR_EXPORT_TO_CHENNAI_AIR",
        "EXPORT_AIRPORT_NORTHSTAR",
        "CHENNAI_AIRPORT_NODE",
        TransportMode.AIR,
        Decimal("18"),
        "Synthetic air-cargo corridor duration; not a flight schedule or service.",
    ),
    RouteDefinition(
        "ROUTE_NORTHSTAR_EXPORT_TO_CHENNAI_AIR_ALT",
        "EXPORT_AIRPORT_NORTHSTAR",
        "CHENNAI_AIRPORT_NODE",
        TransportMode.AIR,
        Decimal("30"),
        "Synthetic alternative air-cargo duration; not a flight schedule or service.",
    ),
    RouteDefinition(
        "ROUTE_CHENNAI_PORT_TO_WAREHOUSE",
        "CHENNAI_PORT_NODE",
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        TransportMode.ROAD,
        Decimal("4"),
        "Synthetic port-to-warehouse transfer; no road alignment is asserted.",
    ),
    RouteDefinition(
        "ROUTE_KAMARAJAR_PORT_TO_WAREHOUSE",
        "KAMARAJAR_PORT_NODE",
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        TransportMode.ROAD,
        Decimal("5"),
        "Synthetic port-to-warehouse transfer; no road alignment is asserted.",
    ),
    RouteDefinition(
        "ROUTE_CHENNAI_AIRPORT_TO_WAREHOUSE",
        "CHENNAI_AIRPORT_NODE",
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        TransportMode.ROAD,
        Decimal("3"),
        "Synthetic airport-to-warehouse transfer; no road alignment is asserted.",
    ),
    RouteDefinition(
        "ROUTE_KAVERI_SITE_TO_WAREHOUSE",
        SUPPLIER_SITE_CODES["KAVERI_BATTERY_MATERIALS"],
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        TransportMode.ROAD,
        Decimal("20"),
        "Synthetic domestic road transfer assumption; not a mapped truck route.",
    ),
    RouteDefinition(
        "ROUTE_DECCAN_SITE_TO_WAREHOUSE",
        SUPPLIER_SITE_CODES["DECCAN_GRAPHITE_WORKS"],
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        TransportMode.ROAD,
        Decimal("12"),
        "Synthetic domestic road transfer assumption; not a mapped truck route.",
    ),
    RouteDefinition(
        "ROUTE_COPPERLEAF_SITE_TO_WAREHOUSE",
        SUPPLIER_SITE_CODES["COPPERLEAF_CONDUCTORS"],
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        TransportMode.ROAD,
        Decimal("10"),
        "Synthetic domestic road transfer assumption; not a mapped truck route.",
    ),
    RouteDefinition(
        "ROUTE_WAREHOUSE_TO_FACTORY",
        "VOLTEDGE_CHENNAI_WAREHOUSE",
        "VOLTEDGE_CHENNAI_FACTORY",
        TransportMode.ROAD,
        Decimal("2"),
        "Synthetic internal transfer assumption; not a mapped road route.",
    ),
)

ROUTE_ALTERNATIVE_DEFINITIONS: tuple[RouteAlternativeDefinition, ...] = (
    RouteAlternativeDefinition(
        "ROUTE_ASTERION_EXPORT_TO_CHENNAI",
        "ROUTE_ASTERION_EXPORT_TO_CHENNAI_ALT",
        Decimal("72"),
        "Longer illustrative corridor option; no Suez/Cape routing is asserted.",
    ),
    RouteAlternativeDefinition(
        "ROUTE_NUSANTARA_EXPORT_TO_CHENNAI",
        "ROUTE_NUSANTARA_EXPORT_TO_CHENNAI_ALT",
        Decimal("72"),
        "Longer illustrative corridor option; no Suez/Cape routing is asserted.",
    ),
    RouteAlternativeDefinition(
        "ROUTE_NORTHSTAR_EXPORT_TO_CHENNAI_AIR",
        "ROUTE_NORTHSTAR_EXPORT_TO_CHENNAI_AIR_ALT",
        Decimal("12"),
        "Illustrative alternative air-cargo duration; not a flight schedule.",
    ),
)

SCENARIO_DEFINITIONS: tuple[ScenarioDefinition, ...] = (
    ScenarioDefinition(
        BASELINE_SCENARIO_CODE,
        "VoltEdge baseline operating scenario",
        ScenarioType.OTHER,
        ScenarioStatus.READY,
        (
            "Synthetic baseline used to group the demonstration shipments. "
            "It is not a measured or validated operating plan."
        ),
    ),
    ScenarioDefinition(
        "SCENARIO_CHENNAI_PORT_DELAY",
        "Hypothetical Chennai Port disruption",
        ScenarioType.PORT_DISRUPTION,
        ScenarioStatus.DRAFT,
        (
            "A draft what-if scenario for testing a delay at the Chennai Port "
            "planning node. No real disruption is claimed."
        ),
    ),
    ScenarioDefinition(
        "SCENARIO_CHENNAI_AIR_CARGO_DELAY",
        "Hypothetical Chennai air-cargo disruption",
        ScenarioType.AIR_DISRUPTION,
        ScenarioStatus.DRAFT,
        (
            "A draft what-if scenario for testing air-cargo delay. No real "
            "flight, airport or cargo disruption is claimed."
        ),
    ),
    ScenarioDefinition(
        "SCENARIO_CHENNAI_ROAD_ACCESS_DELAY",
        "Hypothetical Chennai road-access disruption",
        ScenarioType.ROAD_DISRUPTION,
        ScenarioStatus.DRAFT,
        (
            "A draft what-if scenario for testing road-access delay. No real "
            "traffic, road closure or truck restriction is claimed."
        ),
    ),
)

BASELINE_SHIPMENT_START = datetime(2026, 11, 2, 8, 0, tzinfo=UTC)
SHIPMENT_DEFINITIONS: tuple[ShipmentDefinition, ...] = (
    ShipmentDefinition(
        "SHIPMENT_VOLTEDGE_LITHIUM_001",
        "ASTERION_LITHIUM_WORKS",
        "LITHIUM_CARBONATE",
        Decimal("120"),
        (
            "ROUTE_ASTERION_SITE_TO_EXPORT_PORT",
            "ROUTE_ASTERION_EXPORT_TO_CHENNAI",
            "ROUTE_CHENNAI_PORT_TO_WAREHOUSE",
        ),
        BASELINE_SHIPMENT_START,
    ),
    ShipmentDefinition(
        "SHIPMENT_VOLTEDGE_NICKEL_001",
        "NUSANTARA_NICKEL_WORKS",
        "NICKEL_SULPHATE",
        Decimal("100"),
        (
            "ROUTE_NUSANTARA_SITE_TO_EXPORT_PORT",
            "ROUTE_NUSANTARA_EXPORT_TO_CHENNAI",
            "ROUTE_CHENNAI_PORT_TO_WAREHOUSE",
        ),
        BASELINE_SHIPMENT_START + timedelta(days=1),
    ),
    ShipmentDefinition(
        "SHIPMENT_VOLTEDGE_COBALT_001",
        "KAVERI_BATTERY_MATERIALS",
        "COBALT_SULPHATE",
        Decimal("35"),
        ("ROUTE_KAVERI_SITE_TO_WAREHOUSE",),
        BASELINE_SHIPMENT_START + timedelta(days=2),
    ),
    ShipmentDefinition(
        "SHIPMENT_VOLTEDGE_GRAPHITE_001",
        "DECCAN_GRAPHITE_WORKS",
        "NATURAL_GRAPHITE_ANODE",
        Decimal("60"),
        ("ROUTE_DECCAN_SITE_TO_WAREHOUSE",),
        BASELINE_SHIPMENT_START + timedelta(days=3),
    ),
    ShipmentDefinition(
        "SHIPMENT_VOLTEDGE_COPPER_001",
        "COPPERLEAF_CONDUCTORS",
        "COPPER_FOIL",
        Decimal("45"),
        ("ROUTE_COPPERLEAF_SITE_TO_WAREHOUSE",),
        BASELINE_SHIPMENT_START + timedelta(days=4),
    ),
    ShipmentDefinition(
        "SHIPMENT_VOLTEDGE_RARE_EARTH_001",
        "NORTHSTAR_MAGNET_MATERIALS",
        "RARE_EARTH_MAGNET_FEEDSTOCK",
        Decimal("8"),
        (
            "ROUTE_NORTHSTAR_SITE_TO_EXPORT_AIRPORT",
            "ROUTE_NORTHSTAR_EXPORT_TO_CHENNAI_AIR",
            "ROUTE_CHENNAI_AIRPORT_TO_WAREHOUSE",
        ),
        BASELINE_SHIPMENT_START + timedelta(days=5),
    ),
)

INVENTORY_DEFINITIONS = (
    ("LITHIUM_CARBONATE", Decimal("140"), Decimal("40")),
    ("NICKEL_SULPHATE", Decimal("110"), Decimal("30")),
    ("COBALT_SULPHATE", Decimal("45"), Decimal("10")),
    ("NATURAL_GRAPHITE_ANODE", Decimal("75"), Decimal("20")),
    ("COPPER_FOIL", Decimal("50"), Decimal("12")),
    ("RARE_EARTH_MAGNET_FEEDSTOCK", Decimal("10"), Decimal("2")),
)

CONSUMPTION_DEFINITIONS = (
    ("LITHIUM_CARBONATE", Decimal("80")),
    ("NICKEL_SULPHATE", Decimal("70")),
    ("COBALT_SULPHATE", Decimal("25")),
    ("NATURAL_GRAPHITE_ANODE", Decimal("40")),
    ("COPPER_FOIL", Decimal("35")),
    ("RARE_EARTH_MAGNET_FEEDSTOCK", Decimal("5")),
)

SCENARIO_WINDOW_START = datetime(2026, 11, 1, 0, 0, tzinfo=UTC)
SCENARIO_WINDOW_END = datetime(2026, 11, 30, 23, 59, tzinfo=UTC)
INVENTORY_RECORDED_AT = datetime(2026, 11, 30, 18, 0, tzinfo=UTC)
CONSUMPTION_PERIOD_START = datetime(2026, 11, 1, 0, 0, tzinfo=UTC)
CONSUMPTION_PERIOD_END = datetime(2026, 11, 30, 23, 59, tzinfo=UTC)


def _create_provenance(
    session: Session,
    *,
    provenance_type: ProvenanceType,
    record_code: str,
    description: str,
) -> DataProvenance:
    return create_data_provenance(
        session,
        provenance_type=provenance_type,
        generator_name=GENERATOR_NAME,
        generator_version=GENERATOR_VERSION,
        assumptions={
            "dataset_code": DATASET_CODE,
            "record_code": record_code,
            "synthetic": True,
            "not_real_world_claim": True,
            "purpose": "Phase 1 repeatable prototype and test fixture",
        },
        notes=description,
    )


def _get_or_create[ModelT: Base](
    session: Session,
    model: type[ModelT],
    *,
    lookup: dict[str, Any],
    values: dict[str, Any],
    provenance_type: ProvenanceType,
    provenance_description: str,
    verify_fields: tuple[str, ...] = (),
) -> tuple[ModelT, bool]:
    """Insert a stable seed record once; never overwrite an existing row."""
    existing = session.scalar(select(model).filter_by(**lookup))
    if existing is not None:
        for field_name in verify_fields:
            expected = values[field_name]
            actual = getattr(existing, field_name)
            if actual != expected:
                raise ValueError(
                    f"Seed identity conflict in {model.__tablename__} for "
                    f"{lookup}: {field_name} is {actual!r}, expected {expected!r}."
                )
        return existing, False

    record_values = dict(values)
    record_code = str(
        values.get("code")
        or values.get("offer_code")
        or values.get("sequence_number")
        or repr(tuple(sorted(lookup.items())))
    )
    provenance = _create_provenance(
        session,
        provenance_type=provenance_type,
        record_code=record_code,
        description=provenance_description,
    )
    session.flush()
    record_values["provenance_id"] = provenance.id
    record = model(**record_values)
    session.add(record)
    session.flush()
    return record, True


def _bump(counters: dict[str, dict[str, int]], name: str, inserted: bool) -> None:
    counters[name]["inserted" if inserted else "existing"] += 1


def expected_operational_counts() -> dict[str, int]:
    """Validate the fixed fixture's counts and transport-mode coverage."""
    supplier_site_codes = set(SUPPLIER_SITE_CODES.values())
    if len(FACILITY_DEFINITIONS) != 20:
        raise ValueError("The baseline facility catalogue must contain 20 nodes.")
    if len({item.code for item in FACILITY_DEFINITIONS}) != len(FACILITY_DEFINITIONS):
        raise ValueError("Facility codes must be unique.")
    if len({item.code for item in ROUTE_DEFINITIONS}) != len(ROUTE_DEFINITIONS):
        raise ValueError("Route codes must be unique.")
    if {item.mode for item in ROUTE_DEFINITIONS} != set(TransportMode):
        raise ValueError("The route catalogue must cover maritime, road and air.")
    if not supplier_site_codes.issubset({item.code for item in FACILITY_DEFINITIONS}):
        raise ValueError("Every VoltEdge supplier must have a synthetic dispatch site.")
    if len(SHIPMENT_DEFINITIONS) != len(MATERIAL_DEFINITIONS):
        raise ValueError("The baseline must contain one shipment per material.")
    if {item.material_code for item in SHIPMENT_DEFINITIONS} != {
        item.code for item in MATERIAL_DEFINITIONS
    }:
        raise ValueError("Every material must be represented by a shipment.")

    route_by_code = {item.code: item for item in ROUTE_DEFINITIONS}
    for shipment in SHIPMENT_DEFINITIONS:
        if not shipment.route_codes:
            raise ValueError(f"{shipment.code} must contain at least one route leg.")
        selected_routes = [route_by_code[code] for code in shipment.route_codes]
        for previous, following in zip(selected_routes, selected_routes[1:]):
            if previous.destination_code != following.origin_code:
                raise ValueError(f"{shipment.code} has a disconnected route sequence.")
        expected_origin = SUPPLIER_SITE_CODES[shipment.supplier_company_code]
        if selected_routes[0].origin_code != expected_origin:
            raise ValueError(f"{shipment.code} does not start at its supplier site.")
        if selected_routes[-1].destination_code != "VOLTEDGE_CHENNAI_WAREHOUSE":
            raise ValueError(f"{shipment.code} must end at the VoltEdge warehouse.")

    return {
        "facilities": len(FACILITY_DEFINITIONS),
        "routes": len(ROUTE_DEFINITIONS),
        "route_alternatives": len(ROUTE_ALTERNATIVE_DEFINITIONS),
        "facility_capacities": 7,
        "scenarios": len(SCENARIO_DEFINITIONS),
        "shipments": len(SHIPMENT_DEFINITIONS),
        "shipment_legs": sum(len(item.route_codes) for item in SHIPMENT_DEFINITIONS),
        "inventory_snapshots": len(INVENTORY_DEFINITIONS),
        "consumption_records": len(CONSUMPTION_DEFINITIONS),
    }


def seed_operational_network(session: Session) -> OperationalSeedSummary:
    """Seed synthetic facilities, routes, scenarios and operating records.

    Prerequisites: run seed_voltedge_network in the same database first.
    The function flushes but never commits and preserves all existing rows.
    """
    counts = {
        name: {"inserted": 0, "existing": 0}
        for name in (
            "facilities",
            "routes",
            "route_alternatives",
            "facility_capacities",
            "scenarios",
            "shipments",
            "shipment_legs",
            "inventory_snapshots",
            "consumption_records",
        )
    }

    buyer = session.scalar(select(Company).where(Company.code == MANUFACTURER.code))
    warehouse_owner = buyer
    if buyer is None:
        raise ValueError("VoltEdge company seed is missing; run the Step 8 seed first.")

    companies = {
        item.code: session.scalar(select(Company).where(Company.code == item.code))
        for item in SUPPLIER_COMPANIES
    }
    missing_companies = [code for code, company in companies.items() if company is None]
    if missing_companies:
        raise ValueError(f"Supplier company seed is incomplete: {missing_companies}")

    materials = {
        item.code: session.scalar(select(Material).where(Material.code == item.code))
        for item in MATERIAL_DEFINITIONS
    }
    missing_materials = [code for code, material in materials.items() if material is None]
    if missing_materials:
        raise ValueError(f"Material seed is incomplete: {missing_materials}")

    tonne = session.scalar(select(Unit).where(Unit.code == "TONNE"))
    if tonne is None:
        raise ValueError("TONNE unit is missing; run the Step 8 seed first.")

    facilities: dict[str, Facility] = {}
    for definition in FACILITY_DEFINITIONS:
        owner = (
            buyer
            if definition.owner_company_code == MANUFACTURER.code
            else companies.get(definition.owner_company_code)
        )
        if definition.owner_company_code is not None and owner is None:
            raise ValueError(
                f"Facility {definition.code} refers to missing owner "
                f"{definition.owner_company_code}."
            )
        facility, inserted = _get_or_create(
            session,
            Facility,
            lookup={"code": definition.code},
            values={
                "code": definition.code,
                "name": definition.name,
                "facility_type": definition.facility_type,
                "owner_company_id": owner.id if owner else None,
                "city": definition.city,
                "admin_area": definition.admin_area,
                "country_code": definition.country_code,
                "region_name": definition.region_name,
                "location": None,
                "geometry_quality": None,
                "geometry_provenance_id": None,
            },
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            provenance_description=(
                "Fictional facility or planning node. No verified address, "
                "surveyed coordinate or operational ownership is asserted."
            ),
            verify_fields=("name", "facility_type", "owner_company_id", "country_code"),
        )
        facilities[definition.code] = facility
        _bump(counts, "facilities", inserted)

    routes: dict[str, TransportRoute] = {}
    for definition in ROUTE_DEFINITIONS:
        origin = facilities[definition.origin_code]
        destination = facilities[definition.destination_code]
        route, inserted = _get_or_create(
            session,
            TransportRoute,
            lookup={"code": definition.code},
            values={
                "code": definition.code,
                "origin_facility_id": origin.id,
                "destination_facility_id": destination.id,
                "mode": definition.mode,
                "estimated_transit_hours": definition.transit_hours,
                "estimated_cost": None,
                "currency_code": None,
                "capacity_quantity": None,
                "capacity_unit_id": None,
                "capacity_period": None,
                "route_geometry": None,
                "geometry_quality": None,
                "geometry_provenance_id": None,
                "assumptions": {
                    "dataset_code": DATASET_CODE,
                    "synthetic": True,
                    "not_a_mapped_route": True,
                    "description": definition.assumptions,
                },
            },
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            provenance_description=(
                "Synthetic single-mode transport connection and duration "
                "assumption. No mapped alignment, schedule or service is claimed."
            ),
            verify_fields=(
                "origin_facility_id",
                "destination_facility_id",
                "mode",
            ),
        )
        routes[definition.code] = route
        _bump(counts, "routes", inserted)

    for definition in ROUTE_ALTERNATIVE_DEFINITIONS:
        primary = routes[definition.primary_route_code]
        alternative = routes[definition.alternative_route_code]
        if (
            primary.origin_facility_id != alternative.origin_facility_id
            or primary.destination_facility_id != alternative.destination_facility_id
        ):
            raise ValueError(
                "Route alternatives must share the same origin and destination."
            )
        route_alternative, inserted = _get_or_create(
            session,
            RouteAlternative,
            lookup={
                "primary_route_id": primary.id,
                "alternative_route_id": alternative.id,
            },
            values={
                "primary_route_id": primary.id,
                "alternative_route_id": alternative.id,
                "added_cost_amount": None,
                "cost_currency_code": None,
                "added_transit_hours": definition.added_transit_hours,
                "assumptions": {
                    "dataset_code": DATASET_CODE,
                    "synthetic": True,
                    "description": definition.notes,
                },
                "notes": definition.notes,
            },
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            provenance_description=(
                "Synthetic route alternative and incremental transit-time assumption."
            ),
            verify_fields=("primary_route_id", "alternative_route_id"),
        )
        _bump(counts, "route_alternatives", inserted)

    capacity_definitions: list[tuple[str, CapacityType, Decimal, str | None]] = [
        (
            "VOLTEDGE_CHENNAI_WAREHOUSE",
            CapacityType.STORAGE,
            Decimal("6000"),
            None,
        ),
        *(
            (
                "VOLTEDGE_CHENNAI_FACTORY",
                CapacityType.PRODUCTION,
                capacity,
                material_code,
            )
            for material_code, capacity in (
                ("LITHIUM_CARBONATE", Decimal("250")),
                ("NICKEL_SULPHATE", Decimal("220")),
                ("COBALT_SULPHATE", Decimal("90")),
                ("NATURAL_GRAPHITE_ANODE", Decimal("160")),
                ("COPPER_FOIL", Decimal("140")),
                ("RARE_EARTH_MAGNET_FEEDSTOCK", Decimal("30")),
            )
        ),
    ]
    for facility_code, capacity_type, value, material_code in capacity_definitions:
        facility = facilities[facility_code]
        material = materials[material_code] if material_code else None
        capacity, inserted = _get_or_create(
            session,
            FacilityCapacity,
            lookup={
                "facility_id": facility.id,
                "capacity_type": capacity_type,
                "material_id": material.id if material else None,
                "capacity_period": (
                    CapacityPeriod.MONTH
                    if material is not None
                    else CapacityPeriod.INSTANT
                ),
            },
            values={
                "facility_id": facility.id,
                "capacity_type": capacity_type,
                "capacity_value": value,
                "unit_id": tonne.id,
                "capacity_period": (
                    CapacityPeriod.MONTH
                    if material is not None
                    else CapacityPeriod.INSTANT
                ),
                "material_id": material.id if material else None,
            },
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            provenance_description=(
                "Synthetic facility storage or production-capacity assumption; "
                "not a verified engineering or operating limit."
            ),
            verify_fields=("facility_id", "capacity_type", "material_id"),
        )
        _bump(counts, "facility_capacities", inserted)

    scenarios: dict[str, Scenario] = {}
    for definition in SCENARIO_DEFINITIONS:
        scenario, inserted = _get_or_create(
            session,
            Scenario,
            lookup={"code": definition.code},
            values={
                "code": definition.code,
                "name": definition.name,
                "scenario_type": definition.scenario_type,
                "description": definition.description,
                "assumed_window_start": SCENARIO_WINDOW_START,
                "assumed_window_end": SCENARIO_WINDOW_END,
                "status": definition.status,
            },
            provenance_type=ProvenanceType.SYNTHETIC_SCENARIO,
            provenance_description=(
                "Fictional scenario definition for prototype testing; "
                "not a report of an actual disruption."
            ),
            verify_fields=("name", "scenario_type"),
        )
        scenarios[definition.code] = scenario
        _bump(counts, "scenarios", inserted)

    baseline_scenario = scenarios[BASELINE_SCENARIO_CODE]
    shipment_by_code: dict[str, Shipment] = {}
    for definition in SHIPMENT_DEFINITIONS:
        supplier = companies[definition.supplier_company_code]
        material = materials[definition.material_code]
        selected_routes = [routes[code] for code in definition.route_codes]
        origin = facilities[SUPPLIER_SITE_CODES[definition.supplier_company_code]]
        destination = facilities["VOLTEDGE_CHENNAI_WAREHOUSE"]

        if selected_routes[0].origin_facility_id != origin.id:
            raise ValueError(f"{definition.code} does not begin at its supplier site.")
        if selected_routes[-1].destination_facility_id != destination.id:
            raise ValueError(f"{definition.code} does not end at the warehouse.")
        for previous, following in zip(selected_routes, selected_routes[1:]):
            if previous.destination_facility_id != following.origin_facility_id:
                raise ValueError(f"{definition.code} contains disconnected route legs.")

        total_hours = sum(
            (route.estimated_transit_hours for route in selected_routes),
            start=Decimal("0"),
        )
        arrival = definition.departure_at + timedelta(hours=float(total_hours))
        shipment, inserted = _get_or_create(
            session,
            Shipment,
            lookup={"code": definition.code},
            values={
                "code": definition.code,
                "buyer_company_id": buyer.id,
                "supplier_company_id": supplier.id,
                "material_id": material.id,
                "quantity": definition.quantity_tonnes,
                "quantity_unit_id": tonne.id,
                "origin_facility_id": origin.id,
                "destination_facility_id": destination.id,
                "expected_departure_at": definition.departure_at,
                "expected_arrival_at": arrival,
                "actual_departure_at": definition.departure_at,
                "actual_arrival_at": arrival,
                "status": ShipmentStatus.DELIVERED,
                "freight_cost": None,
                "currency_code": None,
                "scenario_id": baseline_scenario.id,
            },
            provenance_type=ProvenanceType.SYNTHETIC_SHIPMENT,
            provenance_description=(
                "Fictional shipment fixture. Quantity, status and times are "
                "invented and do not represent an actual cargo movement."
            ),
            verify_fields=(
                "buyer_company_id",
                "supplier_company_id",
                "material_id",
                "origin_facility_id",
                "destination_facility_id",
            ),
        )
        shipment_by_code[definition.code] = shipment
        _bump(counts, "shipments", inserted)

        elapsed_hours = Decimal("0")
        for sequence_number, route in enumerate(selected_routes, start=1):
            departure = definition.departure_at + timedelta(hours=float(elapsed_hours))
            leg_arrival = departure + timedelta(
                hours=float(route.estimated_transit_hours)
            )
            leg, leg_inserted = _get_or_create(
                session,
                ShipmentLeg,
                lookup={
                    "shipment_id": shipment.id,
                    "sequence_number": sequence_number,
                },
                values={
                    "shipment_id": shipment.id,
                    "sequence_number": sequence_number,
                    "route_id": route.id,
                    "planned_departure_at": departure,
                    "planned_arrival_at": leg_arrival,
                    "actual_departure_at": departure,
                    "actual_arrival_at": leg_arrival,
                    "leg_cost": None,
                    "currency_code": None,
                    "status": ShipmentLegStatus.COMPLETED,
                },
                provenance_type=ProvenanceType.SYNTHETIC_SHIPMENT,
                provenance_description=(
                    "Fictional completed shipment leg; timing is a generated "
                    "planning fixture, not tracking telemetry."
                ),
                verify_fields=("shipment_id", "route_id", "sequence_number"),
            )
            _bump(counts, "shipment_legs", leg_inserted)
            elapsed_hours += route.estimated_transit_hours

    warehouse = facilities["VOLTEDGE_CHENNAI_WAREHOUSE"]
    factory = facilities["VOLTEDGE_CHENNAI_FACTORY"]
    inventory_recorded_at = INVENTORY_RECORDED_AT
    for material_code, on_hand, reserved in INVENTORY_DEFINITIONS:
        material = materials[material_code]
        snapshot, inserted = _get_or_create(
            session,
            InventorySnapshot,
            lookup={
                "facility_id": warehouse.id,
                "material_id": material.id,
                "recorded_at": inventory_recorded_at,
            },
            values={
                "facility_id": warehouse.id,
                "material_id": material.id,
                "on_hand_quantity": on_hand,
                "on_hand_state": QuantityValueState.KNOWN,
                "reserved_quantity": reserved,
                "reserved_state": QuantityValueState.KNOWN,
                "quantity_unit_id": tonne.id,
                "recorded_at": inventory_recorded_at,
            },
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            provenance_description=(
                "Synthetic month-end inventory snapshot; not a warehouse "
                "stocktake or verified inventory balance."
            ),
            verify_fields=("facility_id", "material_id", "recorded_at"),
        )
        _bump(counts, "inventory_snapshots", inserted)

    for material_code, quantity in CONSUMPTION_DEFINITIONS:
        material = materials[material_code]
        record, inserted = _get_or_create(
            session,
            MaterialConsumptionRecord,
            lookup={
                "facility_id": factory.id,
                "material_id": material.id,
                "period_start": CONSUMPTION_PERIOD_START,
                "period_end": CONSUMPTION_PERIOD_END,
            },
            values={
                "facility_id": factory.id,
                "material_id": material.id,
                "quantity": quantity,
                "quantity_state": QuantityValueState.KNOWN,
                "quantity_unit_id": tonne.id,
                "period_start": CONSUMPTION_PERIOD_START,
                "period_end": CONSUMPTION_PERIOD_END,
            },
            provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
            provenance_description=(
                "Synthetic monthly factory material-consumption fixture; "
                "not measured production or consumption."
            ),
            verify_fields=("facility_id", "material_id", "period_start", "period_end"),
        )
        _bump(counts, "consumption_records", inserted)

    return OperationalSeedSummary(
        facilities=SeedCounts(**counts["facilities"]),
        routes=SeedCounts(**counts["routes"]),
        route_alternatives=SeedCounts(**counts["route_alternatives"]),
        facility_capacities=SeedCounts(**counts["facility_capacities"]),
        scenarios=SeedCounts(**counts["scenarios"]),
        shipments=SeedCounts(**counts["shipments"]),
        shipment_legs=SeedCounts(**counts["shipment_legs"]),
        inventory_snapshots=SeedCounts(**counts["inventory_snapshots"]),
        consumption_records=SeedCounts(**counts["consumption_records"]),
    )

"""Synthetic VoltEdge Motors company and supplier seed dataset.

All companies, relationships, material offers and planning values in this
module are fictional prototype data. They are not real suppliers, contracts,
quotes, capacities or market benchmarks.
"""

from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.enums import (
    CapacityPeriod,
    CompanyKind,
    MaterialGroup,
    ProvenanceType,
    SupplierRelationshipStatus,
    UnitDimension,
)
from app.models.procurement import (
    CompanySupplierRelationship,
    SupplierAlternative,
    SupplierMaterialOffer,
)
from app.models.provenance import DataProvenance
from app.models.reference import Company, Material, Unit
from app.services.provenance import create_data_provenance

DATASET_CODE = "VOLTEDGE_BASELINE_V1"
GENERATOR_NAME = "supplysentry_phase1_synthetic_seed"
GENERATOR_VERSION = "1.0.0"

ModelT = TypeVar("ModelT", bound=Base)


@dataclass(frozen=True, slots=True)
class SeedCounts:
    inserted: int = 0
    existing: int = 0


@dataclass(frozen=True, slots=True)
class VoltEdgeSeedSummary:
    units: SeedCounts
    materials: SeedCounts
    companies: SeedCounts
    relationships: SeedCounts
    offers: SeedCounts
    alternatives: SeedCounts

    @property
    def total_inserted(self) -> int:
        return sum(
            counts.inserted
            for counts in (
                self.units,
                self.materials,
                self.companies,
                self.relationships,
                self.offers,
                self.alternatives,
            )
        )

    @property
    def total_existing(self) -> int:
        return sum(
            counts.existing
            for counts in (
                self.units,
                self.materials,
                self.companies,
                self.relationships,
                self.offers,
                self.alternatives,
            )
        )


@dataclass(frozen=True, slots=True)
class CompanyDefinition:
    code: str
    name: str
    kind: CompanyKind
    country_code: str


@dataclass(frozen=True, slots=True)
class MaterialDefinition:
    code: str
    name: str
    material_group: MaterialGroup
    description: str


@dataclass(frozen=True, slots=True)
class OfferDefinition:
    code: str
    supplier_code: str
    material_code: str
    capacity_tonnes_per_month: Decimal
    lead_time_days: Decimal
    minimum_order_tonnes: Decimal


@dataclass(frozen=True, slots=True)
class AlternativeDefinition:
    material_code: str
    primary_offer_code: str
    backup_offer_code: str
    added_lead_time_hours: Decimal


MANUFACTURER = CompanyDefinition(
    code="VOLTEDGE_MOTORS",
    name="VoltEdge Motors",
    kind=CompanyKind.MANUFACTURER,
    country_code="IN",
)

SUPPLIER_COMPANIES: tuple[CompanyDefinition, ...] = (
    CompanyDefinition(
        "ASTERION_LITHIUM_WORKS",
        "Asterion Lithium Works",
        CompanyKind.SUPPLIER,
        "AU",
    ),
    CompanyDefinition(
        "KAVERI_BATTERY_MATERIALS",
        "Kaveri Battery Materials",
        CompanyKind.SUPPLIER,
        "IN",
    ),
    CompanyDefinition(
        "NUSANTARA_NICKEL_WORKS",
        "Nusantara Nickel Works",
        CompanyKind.SUPPLIER,
        "ID",
    ),
    CompanyDefinition(
        "BOREAL_NICKEL_SUPPLY",
        "Boreal Nickel Supply",
        CompanyKind.SUPPLIER,
        "FI",
    ),
    CompanyDefinition(
        "MERIDIAN_COBALT_MATERIALS",
        "Meridian Cobalt Materials",
        CompanyKind.SUPPLIER,
        "ZA",
    ),
    CompanyDefinition(
        "DECCAN_GRAPHITE_WORKS",
        "Deccan Graphite Works",
        CompanyKind.SUPPLIER,
        "IN",
    ),
    CompanyDefinition(
        "ALPINE_ANODE_SUPPLY",
        "Alpine Anode Supply",
        CompanyKind.SUPPLIER,
        "CA",
    ),
    CompanyDefinition(
        "COPPERLEAF_CONDUCTORS",
        "Copperleaf Conductors",
        CompanyKind.SUPPLIER,
        "IN",
    ),
    CompanyDefinition(
        "PACIFIC_COPPER_FOILS",
        "Pacific Copper Foils",
        CompanyKind.SUPPLIER,
        "JP",
    ),
    CompanyDefinition(
        "NORTHSTAR_MAGNET_MATERIALS",
        "Northstar Magnet Materials",
        CompanyKind.SUPPLIER,
        "JP",
    ),
    CompanyDefinition(
        "RHINE_MAGNET_MATERIALS",
        "Rhine Magnet Materials",
        CompanyKind.SUPPLIER,
        "DE",
    ),
)

COMPANY_DEFINITIONS = (MANUFACTURER, *SUPPLIER_COMPANIES)

MATERIAL_DEFINITIONS: tuple[MaterialDefinition, ...] = (
    MaterialDefinition(
        "LITHIUM_CARBONATE",
        "Lithium carbonate",
        MaterialGroup.LITHIUM,
        "Synthetic prototype material definition; not a procurement specification.",
    ),
    MaterialDefinition(
        "NICKEL_SULPHATE",
        "Nickel sulphate",
        MaterialGroup.NICKEL,
        "Synthetic prototype material definition; not a procurement specification.",
    ),
    MaterialDefinition(
        "COBALT_SULPHATE",
        "Cobalt sulphate",
        MaterialGroup.COBALT,
        "Synthetic prototype material definition; not a procurement specification.",
    ),
    MaterialDefinition(
        "NATURAL_GRAPHITE_ANODE",
        "Natural graphite anode material",
        MaterialGroup.NATURAL_GRAPHITE,
        "Synthetic prototype material definition; not a procurement specification.",
    ),
    MaterialDefinition(
        "COPPER_FOIL",
        "Copper foil",
        MaterialGroup.COPPER,
        "Synthetic prototype material definition; not a procurement specification.",
    ),
    MaterialDefinition(
        "RARE_EARTH_MAGNET_FEEDSTOCK",
        "Rare-earth magnet feedstock (aggregate)",
        MaterialGroup.RARE_EARTHS,
        (
            "Synthetic group-level prototype material. It does not represent "
            "individual rare-earth elements or a specific magnet grade."
        ),
    ),
)

OFFER_DEFINITIONS: tuple[OfferDefinition, ...] = (
    OfferDefinition(
        "OFFER_LITHIUM_ASTERION",
        "ASTERION_LITHIUM_WORKS",
        "LITHIUM_CARBONATE",
        Decimal("1800"),
        Decimal("21"),
        Decimal("25"),
    ),
    OfferDefinition(
        "OFFER_LITHIUM_KAVERI",
        "KAVERI_BATTERY_MATERIALS",
        "LITHIUM_CARBONATE",
        Decimal("950"),
        Decimal("27"),
        Decimal("10"),
    ),
    OfferDefinition(
        "OFFER_NICKEL_NUSANTARA",
        "NUSANTARA_NICKEL_WORKS",
        "NICKEL_SULPHATE",
        Decimal("2400"),
        Decimal("24"),
        Decimal("30"),
    ),
    OfferDefinition(
        "OFFER_NICKEL_BOREAL",
        "BOREAL_NICKEL_SUPPLY",
        "NICKEL_SULPHATE",
        Decimal("1250"),
        Decimal("30"),
        Decimal("15"),
    ),
    OfferDefinition(
        "OFFER_COBALT_KAVERI",
        "KAVERI_BATTERY_MATERIALS",
        "COBALT_SULPHATE",
        Decimal("650"),
        Decimal("26"),
        Decimal("10"),
    ),
    OfferDefinition(
        "OFFER_COBALT_MERIDIAN",
        "MERIDIAN_COBALT_MATERIALS",
        "COBALT_SULPHATE",
        Decimal("420"),
        Decimal("34"),
        Decimal("8"),
    ),
    OfferDefinition(
        "OFFER_GRAPHITE_DECCAN",
        "DECCAN_GRAPHITE_WORKS",
        "NATURAL_GRAPHITE_ANODE",
        Decimal("1500"),
        Decimal("18"),
        Decimal("20"),
    ),
    OfferDefinition(
        "OFFER_GRAPHITE_ALPINE",
        "ALPINE_ANODE_SUPPLY",
        "NATURAL_GRAPHITE_ANODE",
        Decimal("900"),
        Decimal("29"),
        Decimal("12"),
    ),
    OfferDefinition(
        "OFFER_COPPER_COPPERLEAF",
        "COPPERLEAF_CONDUCTORS",
        "COPPER_FOIL",
        Decimal("3200"),
        Decimal("16"),
        Decimal("40"),
    ),
    OfferDefinition(
        "OFFER_COPPER_PACIFIC",
        "PACIFIC_COPPER_FOILS",
        "COPPER_FOIL",
        Decimal("2100"),
        Decimal("22"),
        Decimal("25"),
    ),
    OfferDefinition(
        "OFFER_RARE_EARTH_NORTHSTAR",
        "NORTHSTAR_MAGNET_MATERIALS",
        "RARE_EARTH_MAGNET_FEEDSTOCK",
        Decimal("180"),
        Decimal("35"),
        Decimal("5"),
    ),
    OfferDefinition(
        "OFFER_RARE_EARTH_RHINE",
        "RHINE_MAGNET_MATERIALS",
        "RARE_EARTH_MAGNET_FEEDSTOCK",
        Decimal("120"),
        Decimal("42"),
        Decimal("3"),
    ),
)

ALTERNATIVE_DEFINITIONS: tuple[AlternativeDefinition, ...] = (
    AlternativeDefinition(
        "LITHIUM_CARBONATE",
        "OFFER_LITHIUM_ASTERION",
        "OFFER_LITHIUM_KAVERI",
        Decimal("144"),
    ),
    AlternativeDefinition(
        "NICKEL_SULPHATE",
        "OFFER_NICKEL_NUSANTARA",
        "OFFER_NICKEL_BOREAL",
        Decimal("144"),
    ),
    AlternativeDefinition(
        "COBALT_SULPHATE",
        "OFFER_COBALT_KAVERI",
        "OFFER_COBALT_MERIDIAN",
        Decimal("192"),
    ),
    AlternativeDefinition(
        "NATURAL_GRAPHITE_ANODE",
        "OFFER_GRAPHITE_DECCAN",
        "OFFER_GRAPHITE_ALPINE",
        Decimal("264"),
    ),
    AlternativeDefinition(
        "COPPER_FOIL",
        "OFFER_COPPER_COPPERLEAF",
        "OFFER_COPPER_PACIFIC",
        Decimal("144"),
    ),
    AlternativeDefinition(
        "RARE_EARTH_MAGNET_FEEDSTOCK",
        "OFFER_RARE_EARTH_NORTHSTAR",
        "OFFER_RARE_EARTH_RHINE",
        Decimal("168"),
    ),
)


def _synthetic_provenance(
    session: Session,
    *,
    record_code: str,
    description: str,
) -> DataProvenance:
    """Create explicit provenance for one fictional seed record."""
    return create_data_provenance(
        session,
        provenance_type=ProvenanceType.SYNTHETIC_ENTITY,
        generator_name=GENERATOR_NAME,
        generator_version=GENERATOR_VERSION,
        assumptions={
            "dataset_code": DATASET_CODE,
            "record_code": record_code,
            "synthetic": True,
            "not_real_world_claim": True,
            "purpose": "Phase 1 prototype and automated test data",
        },
        notes=description,
    )


def _get_or_create(
    session: Session,
    model: type[ModelT],
    *,
    lookup: dict[str, Any],
    values: dict[str, Any],
    provenance_code: str | None = None,
    provenance_description: str | None = None,
    verify_fields: tuple[str, ...] = (),
) -> tuple[ModelT, bool]:
    """Find a stable seed key or insert it without overwriting existing data."""
    existing = session.scalar(select(model).filter_by(**lookup))
    if existing is not None:
        for field_name in verify_fields:
            expected = values[field_name]
            actual = getattr(existing, field_name)
            if actual != expected:
                raise ValueError(
                    f"Seed conflict in {model.__tablename__} for {lookup}: "
                    f"{field_name} is {actual!r}, expected {expected!r}."
                )
        return existing, False

    record_values = dict(values)
    if provenance_code is not None:
        provenance = _synthetic_provenance(
            session,
            record_code=provenance_code,
            description=provenance_description or "Synthetic VoltEdge seed record.",
        )
        session.flush()
        record_values["provenance_id"] = provenance.id

    record = model(**record_values)
    session.add(record)
    session.flush()
    return record, True


def _increment(
    counters: dict[str, dict[str, int]],
    category: str,
    inserted: bool,
) -> None:
    key = "inserted" if inserted else "existing"
    counters[category][key] += 1


def seed_voltedge_network(session: Session) -> VoltEdgeSeedSummary:
    """Seed VoltEdge, its six materials and a fictional supplier network.

    The function is transaction-neutral: it flushes records but never commits.
    Existing records are preserved. Stable codes and natural relationship keys
    make repeated executions safe.
    """
    counters = {
        category: {"inserted": 0, "existing": 0}
        for category in (
            "units",
            "materials",
            "companies",
            "relationships",
            "offers",
            "alternatives",
        )
    }

    existing_mass_base = session.scalar(
        select(Unit).where(
            Unit.dimension == UnitDimension.MASS,
            Unit.is_base_unit.is_(True),
        )
    )
    if existing_mass_base is not None and existing_mass_base.code != "KG":
        raise ValueError(
            "VoltEdge seed requires KG as the mass base unit, but "
            f"{existing_mass_base.code!r} is already configured as the mass base."
        )

    kilogram, inserted = _get_or_create(
        session,
        Unit,
        lookup={"code": "KG"},
        values={
            "code": "KG",
            "name": "Kilogram",
            "symbol": "kg",
            "dimension": UnitDimension.MASS,
            "conversion_factor_to_base": Decimal("1"),
            "is_base_unit": True,
        },
        verify_fields=(
            "name",
            "symbol",
            "dimension",
            "conversion_factor_to_base",
            "is_base_unit",
        ),
    )
    _increment(counters, "units", inserted)

    tonne, inserted = _get_or_create(
        session,
        Unit,
        lookup={"code": "TONNE"},
        values={
            "code": "TONNE",
            "name": "Metric tonne",
            "symbol": "t",
            "dimension": UnitDimension.MASS,
            "conversion_factor_to_base": Decimal("1000"),
            "is_base_unit": False,
        },
        verify_fields=(
            "name",
            "symbol",
            "dimension",
            "conversion_factor_to_base",
            "is_base_unit",
        ),
    )
    _increment(counters, "units", inserted)

    materials_by_code: dict[str, Material] = {}
    for definition in MATERIAL_DEFINITIONS:
        material, inserted = _get_or_create(
            session,
            Material,
            lookup={"code": definition.code},
            values={
                "code": definition.code,
                "name": definition.name,
                "material_group": definition.material_group,
                "base_unit_id": kilogram.id,
                "description": definition.description,
                "is_active": True,
            },
            provenance_code=definition.code,
            provenance_description=(
                "Fictional VoltEdge material catalogue entry. "
                "Not a technical procurement specification."
            ),
            verify_fields=("name", "material_group", "base_unit_id"),
        )
        materials_by_code[definition.code] = material
        _increment(counters, "materials", inserted)

    companies_by_code: dict[str, Company] = {}
    for definition in COMPANY_DEFINITIONS:
        company, inserted = _get_or_create(
            session,
            Company,
            lookup={"code": definition.code},
            values={
                "code": definition.code,
                "name": definition.name,
                "kind": definition.kind,
                "country_code": definition.country_code,
                "is_active": True,
            },
            provenance_code=definition.code,
            provenance_description=(
                "Fictional company identity created only for the VoltEdge "
                "prototype dataset. It does not assert a real-world entity."
            ),
            verify_fields=("name", "kind", "country_code"),
        )
        companies_by_code[definition.code] = company
        _increment(counters, "companies", inserted)

    buyer = companies_by_code[MANUFACTURER.code]
    for supplier_definition in SUPPLIER_COMPANIES:
        supplier = companies_by_code[supplier_definition.code]
        _, inserted = _get_or_create(
            session,
            CompanySupplierRelationship,
            lookup={
                "buyer_company_id": buyer.id,
                "supplier_company_id": supplier.id,
            },
            values={
                "buyer_company_id": buyer.id,
                "supplier_company_id": supplier.id,
                "status": SupplierRelationshipStatus.ACTIVE,
                "notes": (
                    "Synthetic baseline supplier relationship. Not an actual "
                    "purchase agreement or verified business relationship."
                ),
            },
            provenance_code=(
                f"{MANUFACTURER.code}:{supplier_definition.code}:RELATIONSHIP"
            ),
            provenance_description=(
                "Fictional buyer-supplier relationship for prototype testing."
            ),
        )
        _increment(counters, "relationships", inserted)

    offers_by_code: dict[str, SupplierMaterialOffer] = {}
    offer_definitions_by_code = {
        definition.code: definition for definition in OFFER_DEFINITIONS
    }
    for definition in OFFER_DEFINITIONS:
        supplier = companies_by_code[definition.supplier_code]
        material = materials_by_code[definition.material_code]
        offer, inserted = _get_or_create(
            session,
            SupplierMaterialOffer,
            lookup={"offer_code": definition.code},
            values={
                "offer_code": definition.code,
                "supplier_company_id": supplier.id,
                "material_id": material.id,
                "capacity_quantity": definition.capacity_tonnes_per_month,
                "capacity_unit_id": tonne.id,
                "capacity_period": CapacityPeriod.MONTH,
                "lead_time_days": definition.lead_time_days,
                "minimum_order_quantity": definition.minimum_order_tonnes,
                "minimum_order_unit_id": tonne.id,
                "unit_price": None,
                "currency_code": None,
                "price_per_unit_id": None,
                "is_active": True,
            },
            provenance_code=definition.code,
            provenance_description=(
                "Fictional supplier offer and planning assumptions. "
                "Not a supplier quote, commitment or market benchmark."
            ),
            verify_fields=("supplier_company_id", "material_id"),
        )
        offers_by_code[definition.code] = offer
        _increment(counters, "offers", inserted)

    for definition in ALTERNATIVE_DEFINITIONS:
        primary_offer = offers_by_code[definition.primary_offer_code]
        backup_offer = offers_by_code[definition.backup_offer_code]
        primary_definition = offer_definitions_by_code[definition.primary_offer_code]
        backup_definition = offer_definitions_by_code[definition.backup_offer_code]
        primary_supplier = companies_by_code[primary_definition.supplier_code]
        backup_supplier = companies_by_code[backup_definition.supplier_code]
        _, inserted = _get_or_create(
            session,
            SupplierAlternative,
            lookup={
                "buyer_company_id": buyer.id,
                "primary_offer_id": primary_offer.id,
                "alternative_offer_id": backup_offer.id,
            },
            values={
                "buyer_company_id": buyer.id,
                "material_id": materials_by_code[definition.material_code].id,
                "primary_supplier_company_id": primary_supplier.id,
                "primary_offer_id": primary_offer.id,
                "alternative_supplier_company_id": backup_supplier.id,
                "alternative_offer_id": backup_offer.id,
                "added_cost_amount": None,
                "cost_currency_code": None,
                "added_lead_time_hours": definition.added_lead_time_hours,
                "assumptions": {
                    "dataset_code": DATASET_CODE,
                    "synthetic": True,
                    "lead_time_basis": (
                        "Difference between the two fictional offer lead-time values."
                    ),
                },
                "notes": (
                    "Synthetic backup option for prototype evaluation. "
                    "Not a recommendation or guaranteed supplier capacity."
                ),
            },
            provenance_code=(
                f"{definition.material_code}:"
                f"{definition.primary_offer_code}:"
                f"{definition.backup_offer_code}:ALTERNATIVE"
            ),
            provenance_description=(
                "Fictional supplier alternative and incremental lead-time assumption."
            ),
            verify_fields=(
                "material_id",
                "primary_supplier_company_id",
                "alternative_supplier_company_id",
            ),
        )
        _increment(counters, "alternatives", inserted)

    return VoltEdgeSeedSummary(
        units=SeedCounts(**counters["units"]),
        materials=SeedCounts(**counters["materials"]),
        companies=SeedCounts(**counters["companies"]),
        relationships=SeedCounts(**counters["relationships"]),
        offers=SeedCounts(**counters["offers"]),
        alternatives=SeedCounts(**counters["alternatives"]),
    )


def expected_dataset_counts() -> dict[str, int]:
    """Return validated expected catalogue sizes for tests and documentation."""
    offers_per_material = Counter(item.material_code for item in OFFER_DEFINITIONS)
    material_codes = {item.code for item in MATERIAL_DEFINITIONS}
    if set(offers_per_material) != material_codes:
        raise ValueError("Every material must have at least one supplier offer.")
    if any(count != 2 for count in offers_per_material.values()):
        raise ValueError("The baseline dataset requires two offers per material.")

    offers_by_code = {item.code: item for item in OFFER_DEFINITIONS}
    for alternative in ALTERNATIVE_DEFINITIONS:
        primary = offers_by_code[alternative.primary_offer_code]
        backup = offers_by_code[alternative.backup_offer_code]
        expected_delay = (backup.lead_time_days - primary.lead_time_days) * Decimal("24")
        if primary.material_code != alternative.material_code:
            raise ValueError("Primary offer material does not match its alternative.")
        if backup.material_code != alternative.material_code:
            raise ValueError("Backup offer material does not match its alternative.")
        if expected_delay != alternative.added_lead_time_hours:
            raise ValueError("Alternative lead-time assumption does not match offer values.")

    if {item.material_code for item in ALTERNATIVE_DEFINITIONS} != material_codes:
        raise ValueError("Every material must have one primary/backup supplier pair.")

    return {
        "units": 2,
        "materials": len(MATERIAL_DEFINITIONS),
        "companies": len(COMPANY_DEFINITIONS),
        "relationships": len(SUPPLIER_COMPANIES),
        "offers": len(OFFER_DEFINITIONS),
        "alternatives": len(ALTERNATIVE_DEFINITIONS),
    }

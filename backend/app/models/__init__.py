"""Import and register every SQLAlchemy model for Alembic metadata discovery."""

from app.models.ingestion import SourceIngestionAttempt, SourceIngestionRun
from app.models.network import FacilityCapacity, RouteAlternative, TransportRoute
from app.models.operations import (
    InventorySnapshot,
    MaterialConsumptionRecord,
    Scenario,
    Shipment,
    ShipmentLeg,
)
from app.models.procurement import (
    CompanySupplierRelationship,
    SupplierAlternative,
    SupplierMaterialOffer,
)
from app.models.provenance import DataProvenance, ProvenanceInput
from app.models.reference import Company, Facility, Material, Unit
from app.models.sources import SourceRecord, SourceRegistry, SourceSnapshot

__all__ = [
    "Company",
    "CompanySupplierRelationship",
    "DataProvenance",
    "Facility",
    "FacilityCapacity",
    "InventorySnapshot",
    "Material",
    "MaterialConsumptionRecord",
    "ProvenanceInput",
    "RouteAlternative",
    "Scenario",
    "Shipment",
    "ShipmentLeg",
    "SourceIngestionAttempt",
    "SourceIngestionRun",
    "SourceRecord",
    "SourceRegistry",
    "SourceSnapshot",
    "SupplierAlternative",
    "SupplierMaterialOffer",
    "TransportRoute",
    "Unit",
]

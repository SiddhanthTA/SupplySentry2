"""Run the complete repeatable Phase 1 seed in one transaction.

Run from the backend directory:
    python -m app.seeds.seed_all
"""

from app.db.session import SessionLocal
from app.seeds.source_catalogue import seed_source_registry
from app.seeds.voltedge_network import seed_voltedge_network
from app.seeds.voltedge_operations import seed_operational_network


def main() -> None:
    with SessionLocal.begin() as session:
        source_summary = seed_source_registry(session)
        network_summary = seed_voltedge_network(session)
        operations_summary = seed_operational_network(session)

    print("SupplySentry2 Phase 1 seed complete.")
    print(
        "Source registry: "
        f"{source_summary.inserted} inserted, "
        f"{source_summary.updated} updated, "
        f"{source_summary.unchanged} unchanged."
    )
    print(
        "VoltEdge network: "
        f"{network_summary.total_inserted} inserted, "
        f"{network_summary.total_existing} already present."
    )
    for label in (
        "facilities",
        "routes",
        "route_alternatives",
        "facility_capacities",
        "scenarios",
        "shipments",
        "shipment_legs",
        "inventory_snapshots",
        "consumption_records",
    ):
        counts = getattr(operations_summary, label)
        print(
            f"{label}: {counts.inserted} inserted, "
            f"{counts.existing} already present."
        )
    print(
        "Operational records: "
        f"{operations_summary.total_inserted} inserted, "
        f"{operations_summary.total_existing} already present."
    )
    print(
        "No provider APIs were called. All newly created VoltEdge operational "
        "records are synthetic and explicitly labelled with provenance."
    )


if __name__ == "__main__":
    main()

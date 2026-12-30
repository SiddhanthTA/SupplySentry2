"""CLI entry point for the synthetic VoltEdge company and supplier seed.

Run from the backend directory:
    python -m app.seeds.seed_voltedge_network
"""

from app.db.session import SessionLocal
from app.seeds.voltedge_network import seed_voltedge_network


def main() -> None:
    with SessionLocal.begin() as session:
        summary = seed_voltedge_network(session)

    print("VoltEdge synthetic network seed complete.")
    for label in (
        "units",
        "materials",
        "companies",
        "relationships",
        "offers",
        "alternatives",
    ):
        counts = getattr(summary, label)
        print(
            f"{label}: {counts.inserted} inserted, "
            f"{counts.existing} already present"
        )
    print(
        f"Total: {summary.total_inserted} inserted, "
        f"{summary.total_existing} already present."
    )
    print(
        "All inserted company, material, relationship, offer and alternative "
        "records are marked with SYNTHETIC_ENTITY provenance."
    )


if __name__ == "__main__":
    main()

"""CLI entry point for seeding the D4 source registry catalogue.

Run from the backend directory:
    python -m app.seeds.seed_source_registry
"""

from app.db.session import SessionLocal
from app.seeds.source_catalogue import seed_source_registry


def main() -> None:
    with SessionLocal.begin() as session:
        summary = seed_source_registry(session)

    print(
        "Source registry seed complete: "
        f"{summary.inserted} inserted, "
        f"{summary.updated} updated, "
        f"{summary.unchanged} unchanged."
    )
    print(f"Catalogue entries: {len(summary.source_codes)}")
    for code in summary.source_codes:
        print(f" - {code}")


if __name__ == "__main__":
    main()

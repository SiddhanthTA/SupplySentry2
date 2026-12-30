"""Command-line entry point for Agent 1."""

import argparse
import sys

from app.db.session import SessionLocal
from app.ingestion.agent import MonitoringAndDiscoveryAgent
from app.ingestion.review import (
    approve_ourairports_integration,
    approve_usgs_mcs_2026_integration,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="SupplySentry2 Agent 1: source monitoring and discovery."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List registered sources and review states.")
    approve = commands.add_parser(
        "review-ourairports",
        help="Record the bounded public-domain integration review for OurAirports.",
    )
    approve.add_argument(
        "--confirm-public-domain-review",
        action="store_true",
        required=True,
        help="Confirm that the official terms and displayed collection scope were reviewed.",
    )

    usgs_approve = commands.add_parser(
        "review-usgs-mcs-2026",
        help="Record the bounded CC0 integration review for USGS MCS 2026.",
    )
    usgs_approve.add_argument(
        "--confirm-usgs-cc0-review",
        action="store_true",
        required=True,
        help="Confirm that the official CC0 terms and displayed CSV-only scope were reviewed.",
    )

    check = commands.add_parser("check", help="Check source eligibility without requests.")
    check.add_argument("source_code")

    run = commands.add_parser("run", help="Run an eligible source connector.")
    run.add_argument("source_code")
    run.add_argument(
        "--allow-network",
        action="store_true",
        help="Explicitly allow this command to contact the source provider.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "review-ourairports":
        with SessionLocal() as session:
            result = approve_ourairports_integration(session)
        state = "recorded" if result.changed else "already recorded"
        print(f"{result.source_code}: APPROVED ({state})")
        print(f"Reviewed at: {result.reviewed_at.isoformat()}")
        print(f"Permitted scope: {result.permitted_scope}")
        print("No provider request was made.")
        return 0

    if args.command == "review-usgs-mcs-2026":
        with SessionLocal() as session:
            result = approve_usgs_mcs_2026_integration(session)
        state = "recorded" if result.changed else "already recorded"
        print(f"{result.source_code}: APPROVED ({state})")
        print(f"Reviewed at: {result.reviewed_at.isoformat()}")
        print(f"Permitted scope: {result.permitted_scope}")
        print("No provider request was made.")
        return 0

    agent = MonitoringAndDiscoveryAgent()

    if args.command == "list":
        for code, disposition, access, technical, approval in agent.list_sources():
            print(
                f"{code}: portfolio={disposition}, access={access}, "
                f"technical={technical}, integration_approval={approval}"
            )
        return 0

    if args.command == "check":
        result = agent.check_source(args.source_code)
        if result.eligible:
            print(f"{args.source_code.upper()}: eligible according to registry.")
            print("A real run still requires the explicit --allow-network flag.")
            return 0
        print(f"{args.source_code.upper()}: BLOCKED")
        for reason in result.reasons:
            print(f"- {reason}")
        return 2

    if args.command == "run":
        report = agent.run_source(args.source_code, allow_network=args.allow_network)
        print(f"Run ID: {report.run_id}")
        print(f"Source: {report.source_code}")
        print(f"Status: {report.status.value}")
        print(f"Attempts: {report.attempt_count}")
        print(f"New snapshots: {report.snapshot_count}")
        print(f"New source records: {report.record_count}")
        print(f"Unchanged records skipped: {report.duplicate_count}")
        if report.error_code:
            print(f"Error: {report.error_code}")
        if report.error_message:
            print(f"Detail: {report.error_message}")
        return 0 if report.status.value in {
            "SUCCEEDED", "SUCCEEDED_EMPTY", "UNCHANGED"
        } else 2

    return 2


if __name__ == "__main__":
    sys.exit(main())

"""Explicit, source-specific integration review gates for source connectors."""

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import (
    IntegrationApprovalStatus,
    PortfolioDisposition,
    SourceAccessState,
    SourceTechnicalState,
)
from app.models.sources import SourceRegistry

OURAIRPORTS_TERMS_URL = "https://ourairports.com/data/"
OURAIRPORTS_APPROVED_SCOPE = (
    "Manual, user-initiated retrieval of the four published public-domain CSV "
    "files (airports.csv, runways.csv, countries.csv and regions.csv). Preserve "
    "the complete downloaded files as local raw snapshots for reproducibility; "
    "create source records only for the six researched airports (Chennai, Mumbai, "
    "INS Dega, Bhogapuram, Kolkata and Cochin), their linked landing-surface rows, "
    "India country metadata and related administrative regions. No scheduled or "
    "unattended polling is approved. This is static reference data only, not "
    "airport operations, live runway availability, flight status, cargo throughput "
    "or navigation/safety information."
)


class SourceReviewError(ValueError):
    """Raised when a source does not satisfy the integration-review prerequisites."""


@dataclass(frozen=True, slots=True)
class SourceReviewResult:
    source_code: str
    approval: IntegrationApprovalStatus
    reviewed_at: datetime
    permitted_scope: str
    changed: bool


def approve_ourairports_integration(
    session: Session,
    *,
    reviewed_at: datetime | None = None,
) -> SourceReviewResult:
    """Record the bounded public-domain review; this function makes no requests."""
    source = session.scalar(
        select(SourceRegistry)
        .where(SourceRegistry.code == "OURAIRPORTS")
        .with_for_update()
    )
    if source is None:
        raise SourceReviewError("OURAIRPORTS is not present in source_registry.")

    if source.official_url != OURAIRPORTS_TERMS_URL:
        raise SourceReviewError(
            "The OurAirports official source URL does not match the reviewed page."
        )
    if source.terms_url != OURAIRPORTS_TERMS_URL:
        raise SourceReviewError(
            "The OurAirports terms URL does not match the reviewed page."
        )
    if source.portfolio_disposition != PortfolioDisposition.SELECTED:
        raise SourceReviewError("OurAirports is not SELECTED in the approved research portfolio.")
    if source.access_state != SourceAccessState.PUBLIC:
        raise SourceReviewError("OurAirports is not marked PUBLIC in the source registry.")
    if source.technical_state != SourceTechnicalState.PASSED:
        raise SourceReviewError("OurAirports has not passed technical feasibility.")

    if source.integration_approval in {
        IntegrationApprovalStatus.NOT_APPROVED,
        IntegrationApprovalStatus.BLOCKED,
    }:
        raise SourceReviewError(
            f"Refusing to override the existing {source.integration_approval.value} decision."
        )

    timestamp = reviewed_at or datetime.now(UTC)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise SourceReviewError("Review timestamp must be timezone-aware.")

    already_recorded = (
        source.integration_approval == IntegrationApprovalStatus.APPROVED
        and source.last_reviewed_at is not None
        and source.permitted_scope == OURAIRPORTS_APPROVED_SCOPE
    )
    if already_recorded:
        return SourceReviewResult(
            source_code=source.code,
            approval=source.integration_approval,
            reviewed_at=source.last_reviewed_at,
            permitted_scope=source.permitted_scope,
            changed=False,
        )

    source.integration_approval = IntegrationApprovalStatus.APPROVED
    source.last_reviewed_at = timestamp.astimezone(UTC)
    source.permitted_scope = OURAIRPORTS_APPROVED_SCOPE
    session.commit()

    return SourceReviewResult(
        source_code=source.code,
        approval=source.integration_approval,
        reviewed_at=source.last_reviewed_at,
        permitted_scope=source.permitted_scope,
        changed=True,
    )


USGS_MCS_2026_TERMS_URL = (
    "https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release"
)
USGS_MCS_2026_LICENCE_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
USGS_MCS_2026_APPROVED_SCOPE = (
    "Manual, user-initiated retrieval of the dedicated "
    "MCS2026_Commodities_Data.csv attachment from the uniquely matched 2026 "
    "ScienceBase commodity/world-statistics item. Store the original CSV snapshot "
    "and selected source rows for lithium, nickel, cobalt, natural graphite, copper "
    "and rare-earth groups, retaining the edition, dataset DOI, units, statistic "
    "definitions, year labels, notes and published value markers. The data release "
    "is marked CC0 1.0 Universal. Do not download or reproduce the companion PDF. "
    "No scheduled or unattended polling is approved. This is an annual historical "
    "production/reserve benchmark, not live disruption data, India-specific import "
    "dependency, mine-origin proof or element-level country production for every "
    "rare-earth magnet material."
)


def approve_usgs_mcs_2026_integration(
    session: Session,
    *,
    reviewed_at: datetime | None = None,
) -> SourceReviewResult:
    """Record a bounded CC0 review; this action makes no provider requests."""
    source = session.scalar(
        select(SourceRegistry)
        .where(SourceRegistry.code == "USGS_MCS_2026")
        .with_for_update()
    )
    if source is None:
        raise SourceReviewError("USGS_MCS_2026 is not present in source_registry.")

    if source.official_url != USGS_MCS_2026_TERMS_URL:
        raise SourceReviewError(
            "The USGS official source URL does not match the reviewed data-release page."
        )
    if source.terms_url != USGS_MCS_2026_TERMS_URL:
        raise SourceReviewError(
            "The USGS terms URL does not match the reviewed data-release page."
        )
    if source.licence_name != "CC0 1.0 Universal":
        raise SourceReviewError("The USGS data-release licence is not recorded as CC0 1.0.")
    if source.licence_url != USGS_MCS_2026_LICENCE_URL:
        raise SourceReviewError("The USGS licence URL does not match CC0 1.0.")
    if source.portfolio_disposition != PortfolioDisposition.SELECTED:
        raise SourceReviewError("USGS MCS 2026 is not SELECTED in the approved portfolio.")
    if source.access_state != SourceAccessState.PUBLIC:
        raise SourceReviewError("USGS MCS 2026 is not marked PUBLIC in the source registry.")
    if source.technical_state != SourceTechnicalState.PASSED:
        raise SourceReviewError("USGS MCS 2026 has not passed technical feasibility.")
    if source.integration_approval in {
        IntegrationApprovalStatus.NOT_APPROVED,
        IntegrationApprovalStatus.BLOCKED,
    }:
        raise SourceReviewError(
            f"Refusing to override the existing {source.integration_approval.value} decision."
        )

    timestamp = reviewed_at or datetime.now(UTC)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise SourceReviewError("Review timestamp must be timezone-aware.")

    already_recorded = (
        source.integration_approval == IntegrationApprovalStatus.APPROVED
        and source.last_reviewed_at is not None
        and source.permitted_scope == USGS_MCS_2026_APPROVED_SCOPE
    )
    if already_recorded:
        return SourceReviewResult(
            source_code=source.code,
            approval=source.integration_approval,
            reviewed_at=source.last_reviewed_at,
            permitted_scope=source.permitted_scope,
            changed=False,
        )

    source.integration_approval = IntegrationApprovalStatus.APPROVED
    source.last_reviewed_at = timestamp.astimezone(UTC)
    source.permitted_scope = USGS_MCS_2026_APPROVED_SCOPE
    session.commit()

    return SourceReviewResult(
        source_code=source.code,
        approval=source.integration_approval,
        reviewed_at=source.last_reviewed_at,
        permitted_scope=USGS_MCS_2026_APPROVED_SCOPE,
        changed=True,
    )

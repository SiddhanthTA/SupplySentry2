"""Default-deny source eligibility checks for provider retrieval."""

from dataclasses import dataclass

from app.models.enums import (
    IntegrationApprovalStatus,
    PortfolioDisposition,
    SourceAccessState,
    SourceTechnicalState,
)


@dataclass(frozen=True)
class EligibilityResult:
    eligible: bool
    reasons: tuple[str, ...]


def evaluate_source_eligibility(source: object, *, allow_network: bool) -> EligibilityResult:
    """Return whether a source may be called. This function never makes requests."""
    reasons: list[str] = []

    if getattr(source, "portfolio_disposition", None) != PortfolioDisposition.SELECTED:
        reasons.append("The source is not marked SELECTED in the approved research portfolio.")
    if getattr(source, "technical_state", None) != SourceTechnicalState.PASSED:
        reasons.append("The source does not have a PASSED technical-feasibility state.")
    if getattr(source, "access_state", None) != SourceAccessState.PUBLIC:
        reasons.append("The source access state is not PUBLIC.")
    if (
        getattr(source, "integration_approval", None)
        != IntegrationApprovalStatus.APPROVED
    ):
        reasons.append("Integration approval is not APPROVED.")
    if getattr(source, "last_reviewed_at", None) is None:
        reasons.append("No integration-review timestamp is recorded.")
    if not (getattr(source, "permitted_scope", None) or "").strip():
        reasons.append("No permitted collection scope is recorded.")
    if not allow_network:
        reasons.append("The explicit --allow-network confirmation was not supplied.")

    return EligibilityResult(eligible=not reasons, reasons=tuple(reasons))

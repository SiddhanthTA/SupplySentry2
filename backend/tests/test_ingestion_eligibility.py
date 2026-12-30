"""Tests for the default-deny source permission and integration gate."""

from datetime import UTC, datetime
from types import SimpleNamespace

from app.ingestion.eligibility import evaluate_source_eligibility
from app.models.enums import (
    IntegrationApprovalStatus,
    PortfolioDisposition,
    SourceAccessState,
    SourceTechnicalState,
)


def eligible_source(**overrides):
    values = {
        "portfolio_disposition": PortfolioDisposition.SELECTED,
        "technical_state": SourceTechnicalState.PASSED,
        "access_state": SourceAccessState.PUBLIC,
        "integration_approval": IntegrationApprovalStatus.APPROVED,
        "last_reviewed_at": datetime(2026, 12, 30, tzinfo=UTC),
        "permitted_scope": "Static airport and landing-surface reference data.",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_all_registry_gates_and_network_confirmation_are_required() -> None:
    result = evaluate_source_eligibility(
        eligible_source(), allow_network=True
    )

    assert result.eligible is True
    assert result.reasons == ()


def test_unreviewed_source_is_blocked_even_when_public_and_technically_passed() -> None:
    source = eligible_source(
        integration_approval=IntegrationApprovalStatus.NOT_REVIEWED,
        last_reviewed_at=None,
    )

    result = evaluate_source_eligibility(source, allow_network=True)

    assert result.eligible is False
    assert "Integration approval is not APPROVED." in result.reasons
    assert "No integration-review timestamp is recorded." in result.reasons


def test_conditional_or_restricted_sources_are_blocked() -> None:
    source = eligible_source(
        portfolio_disposition=PortfolioDisposition.CONDITIONAL,
        access_state=SourceAccessState.PROVIDER_APPROVAL_REQUIRED,
    )

    result = evaluate_source_eligibility(source, allow_network=True)

    assert result.eligible is False
    assert len(result.reasons) >= 2


def test_network_confirmation_is_required_after_registry_approval() -> None:
    result = evaluate_source_eligibility(
        eligible_source(), allow_network=False
    )

    assert result.eligible is False
    assert result.reasons == (
        "The explicit --allow-network confirmation was not supplied.",
    )


def test_missing_permitted_scope_blocks_source() -> None:
    result = evaluate_source_eligibility(
        eligible_source(permitted_scope=None), allow_network=True
    )

    assert result.eligible is False
    assert "No permitted collection scope is recorded." in result.reasons

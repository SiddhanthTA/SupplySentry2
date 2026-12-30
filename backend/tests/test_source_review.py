"""Tests for the explicit OurAirports integration-review action."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from app.ingestion.review import (
    OURAIRPORTS_APPROVED_SCOPE,
    OURAIRPORTS_TERMS_URL,
    USGS_MCS_2026_APPROVED_SCOPE,
    USGS_MCS_2026_LICENCE_URL,
    USGS_MCS_2026_TERMS_URL,
    SourceReviewError,
    approve_ourairports_integration,
    approve_usgs_mcs_2026_integration,
)
from app.models.enums import (
    IntegrationApprovalStatus,
    PortfolioDisposition,
    SourceAccessState,
    SourceTechnicalState,
)


class FakeSession:
    def __init__(self, source) -> None:
        self.source = source
        self.committed = False

    def scalar(self, statement):
        return self.source

    def commit(self) -> None:
        self.committed = True


def make_source(**overrides):
    values = {
        "code": "OURAIRPORTS",
        "official_url": OURAIRPORTS_TERMS_URL,
        "terms_url": OURAIRPORTS_TERMS_URL,
        "portfolio_disposition": PortfolioDisposition.SELECTED,
        "access_state": SourceAccessState.PUBLIC,
        "technical_state": SourceTechnicalState.PASSED,
        "integration_approval": IntegrationApprovalStatus.NOT_REVIEWED,
        "last_reviewed_at": None,
        "permitted_scope": "Existing catalogue scope.",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_review_approves_only_the_reviewed_bounded_ourairports_scope() -> None:
    source = make_source()
    session = FakeSession(source)
    timestamp = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)

    result = approve_ourairports_integration(session, reviewed_at=timestamp)

    assert result.changed is True
    assert result.approval == IntegrationApprovalStatus.APPROVED
    assert result.reviewed_at == timestamp
    assert result.permitted_scope == OURAIRPORTS_APPROVED_SCOPE
    assert source.integration_approval == IntegrationApprovalStatus.APPROVED
    assert source.last_reviewed_at == timestamp
    assert session.committed is True


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("portfolio_disposition", PortfolioDisposition.CONDITIONAL),
        ("access_state", SourceAccessState.PROVIDER_APPROVAL_REQUIRED),
        ("technical_state", SourceTechnicalState.BLOCKED),
        ("official_url", "https://example.invalid/"),
        ("terms_url", "https://example.invalid/terms"),
    ],
)
def test_review_refuses_sources_that_fail_a_prerequisite(field, value) -> None:
    source = make_source(**{field: value})
    session = FakeSession(source)

    with pytest.raises(SourceReviewError):
        approve_ourairports_integration(session)

    assert session.committed is False
    assert source.integration_approval == IntegrationApprovalStatus.NOT_REVIEWED


def test_review_does_not_override_a_blocked_or_rejected_decision() -> None:
    for decision in (
        IntegrationApprovalStatus.BLOCKED,
        IntegrationApprovalStatus.NOT_APPROVED,
    ):
        source = make_source(integration_approval=decision)
        session = FakeSession(source)

        with pytest.raises(SourceReviewError):
            approve_ourairports_integration(session)

        assert session.committed is False


def test_review_requires_timezone_aware_timestamp() -> None:
    source = make_source()
    session = FakeSession(source)

    with pytest.raises(SourceReviewError):
        approve_ourairports_integration(
            session,
            reviewed_at=datetime(2026, 12, 30, 12, 0),
        )

    assert session.committed is False


def test_review_is_idempotent_after_approval_is_recorded() -> None:
    timestamp = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)
    source = make_source(
        integration_approval=IntegrationApprovalStatus.APPROVED,
        last_reviewed_at=timestamp,
        permitted_scope=OURAIRPORTS_APPROVED_SCOPE,
    )
    session = FakeSession(source)

    result = approve_ourairports_integration(session)

    assert result.changed is False
    assert result.reviewed_at == timestamp
    assert session.committed is False



def make_usgs_source(**overrides):
    values = {
        "code": "USGS_MCS_2026",
        "official_url": USGS_MCS_2026_TERMS_URL,
        "terms_url": USGS_MCS_2026_TERMS_URL,
        "licence_name": "CC0 1.0 Universal",
        "licence_url": USGS_MCS_2026_LICENCE_URL,
        "portfolio_disposition": PortfolioDisposition.SELECTED,
        "access_state": SourceAccessState.PUBLIC,
        "technical_state": SourceTechnicalState.PASSED,
        "integration_approval": IntegrationApprovalStatus.NOT_REVIEWED,
        "last_reviewed_at": None,
        "permitted_scope": "Existing catalogue scope.",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_usgs_review_approves_only_the_bounded_cc0_csv_scope() -> None:
    source = make_usgs_source()
    session = FakeSession(source)
    timestamp = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)

    result = approve_usgs_mcs_2026_integration(session, reviewed_at=timestamp)

    assert result.changed is True
    assert result.approval == IntegrationApprovalStatus.APPROVED
    assert result.reviewed_at == timestamp
    assert result.permitted_scope == USGS_MCS_2026_APPROVED_SCOPE
    assert source.integration_approval == IntegrationApprovalStatus.APPROVED
    assert session.committed is True


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("portfolio_disposition", PortfolioDisposition.CONDITIONAL),
        ("access_state", SourceAccessState.PROVIDER_APPROVAL_REQUIRED),
        ("technical_state", SourceTechnicalState.BLOCKED),
        ("official_url", "https://example.invalid/"),
        ("terms_url", "https://example.invalid/terms"),
        ("licence_name", "Unknown"),
        ("licence_url", "https://example.invalid/licence"),
    ],
)
def test_usgs_review_refuses_sources_that_fail_a_prerequisite(field, value) -> None:
    source = make_usgs_source(**{field: value})
    session = FakeSession(source)

    with pytest.raises(SourceReviewError):
        approve_usgs_mcs_2026_integration(session)

    assert session.committed is False
    assert source.integration_approval == IntegrationApprovalStatus.NOT_REVIEWED


def test_usgs_review_does_not_override_blocked_or_rejected_decision() -> None:
    for decision in (
        IntegrationApprovalStatus.BLOCKED,
        IntegrationApprovalStatus.NOT_APPROVED,
    ):
        source = make_usgs_source(integration_approval=decision)
        session = FakeSession(source)

        with pytest.raises(SourceReviewError):
            approve_usgs_mcs_2026_integration(session)

        assert session.committed is False


def test_usgs_review_is_idempotent_after_approval_is_recorded() -> None:
    timestamp = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)
    source = make_usgs_source(
        integration_approval=IntegrationApprovalStatus.APPROVED,
        last_reviewed_at=timestamp,
        permitted_scope=USGS_MCS_2026_APPROVED_SCOPE,
    )
    session = FakeSession(source)

    result = approve_usgs_mcs_2026_integration(session)

    assert result.changed is False
    assert result.reviewed_at == timestamp
    assert session.committed is False

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.grounding.models import (
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)
from app.reporting.models import GeneratedSection, PADERReport
from app.review.models import ReviewComment, ReviewPackage, ReviewRecord
from app.review.statuses import ReviewStatus, ReviewerDecision


def make_report() -> PADERReport:
    return PADERReport(
        report_id="report_01",
        reporting_period=GeneratedSection(
            section_id="reporting_period",
            title="Reporting Period",
            content="The reporting period ended on June 30, 2026.",
            evidence_ids=["evidence_date"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        narrative_summary_analysis=GeneratedSection(
            section_id="narrative_summary_analysis",
            title="Narrative Summary Analysis",
            content="The dataset included 125 records.",
            evidence_ids=["evidence_number"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        summary_analysis_cases=GeneratedSection(
            section_id="summary_analysis_cases",
            title="Summary Analysis Cases",
            content="The United States accounted for 25% of cases.",
            evidence_ids=["evidence_country", "evidence_percentage"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        reaction_adverse_event_analysis=GeneratedSection(
            section_id="reaction_adverse_event_analysis",
            title="Reaction Adverse Event Analysis",
            content="Acute kidney injury was reported.",
            evidence_ids=["evidence_reaction"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        serious_cases_15_day_alerts=GeneratedSection(
            section_id="serious_cases_15_day_alerts",
            title="Serious Cases 15 Day Alerts",
            content="There were no serious cases reported.",
            evidence_ids=[],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        trends_important_observations=GeneratedSection(
            section_id="trends_important_observations",
            title="Trends Important Observations",
            content="No unusual trends were observed.",
            evidence_ids=[],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        history_of_actions=GeneratedSection(
            section_id="history_of_actions",
            title="History of Actions",
            content="The action count was 1.",
            evidence_ids=["evidence_action_count"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        case_index_listing=GeneratedSection(
            section_id="case_index_listing",
            title="Case Index Listing",
            content="The case index was complete.",
            evidence_ids=["evidence_case_index"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
    )


def make_validation_report() -> ValidationReport:
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.PASS,
        reason=ValidationReason.VALID,
        message="Claim matches supplied evidence.",
        evidence_ids=["evidence_date"],
    )
    return ValidationReport(
        status=ClaimValidationStatus.PASS,
        total_claims=1,
        passed_claims=1,
        flagged_claims=0,
        results=[result],
        flagged_claim_details=[],
    )


def test_review_record_initializes_in_draft():
    record = ReviewRecord(report=make_report())

    assert record.review_status == ReviewStatus.DRAFT
    assert record.reviewer_decision is None
    assert record.comments == []


def test_review_record_rejects_invalid_final_state():
    with pytest.raises(ValidationError):
        ReviewRecord(
            report=make_report(),
            review_status=ReviewStatus.APPROVED,
            reviewer_decision=ReviewerDecision.FLAGGED,
            reviewer_id="reviewer_1",
            timestamp=datetime.now(timezone.utc),
            validation_result=make_validation_report(),
        )


def test_review_package_requires_comment_for_flagged_state():
    with pytest.raises(ValidationError):
        ReviewPackage(
            package_id="pkg_01",
            report=make_report(),
            validation_result=make_validation_report(),
            review_status=ReviewStatus.FLAGGED,
            reviewer_decision=ReviewerDecision.FLAGGED,
            reviewer_id="reviewer_1",
            flagged_claims=[],
            comments=[],
            timestamp=datetime.now(timezone.utc),
        )


def test_review_comment_requires_timezone_aware_timestamp():
    with pytest.raises(ValidationError):
        ReviewComment(
            comment_id="comment_1",
            reviewer_id="reviewer_1",
            text="Looks good.",
            timestamp=datetime(2024, 1, 1),
        )


def test_review_package_to_dict_serializes_cleanly():
    package = ReviewPackage(
        package_id="pkg_01",
        report=make_report(),
        validation_result=make_validation_report(),
        review_status=ReviewStatus.APPROVED,
        reviewer_decision=ReviewerDecision.APPROVED,
        reviewer_id="reviewer_1",
        comments=[
            ReviewComment(
                comment_id="comment_1",
                reviewer_id="reviewer_1",
                text="Looks good.",
                timestamp=datetime.now(timezone.utc),
            )
        ],
        timestamp=datetime.now(timezone.utc),
    )

    payload = package.to_dict()

    assert payload["package_id"] == "pkg_01"
    assert payload["review_status"] == "APPROVED"
    assert payload["reviewer_decision"] == "APPROVED"
    assert payload["comments"][0]["text"] == "Looks good."

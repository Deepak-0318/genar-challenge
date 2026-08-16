from datetime import datetime, timezone

import pytest

from app.grounding.models import (
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)
from app.reporting.models import GeneratedSection, PADERReport
from app.review.errors import ReviewValidationError
from app.review.review_service import ReviewService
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


def make_validation_report(*, passed: bool = True) -> ValidationReport:
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.PASS if passed else ClaimValidationStatus.FLAG,
        reason=ValidationReason.VALID if passed else ValidationReason.UNSUPPORTED_CLAIM,
        message="Claim matches supplied evidence." if passed else "Claim is unsupported.",
        evidence_ids=["evidence_date"],
    )
    return ValidationReport(
        status=ClaimValidationStatus.PASS if passed else ClaimValidationStatus.FLAG,
        total_claims=1,
        passed_claims=1 if passed else 0,
        flagged_claims=0 if passed else 1,
        results=[result],
        flagged_claim_details=[result] if not passed else [],
    )


def test_review_service_creates_ai_generated_record():
    service = ReviewService()
    record = service.create_report(make_report())

    assert record.review_status == ReviewStatus.AI_GENERATED


def test_review_service_validates_and_promotes_to_human_review():
    service = ReviewService()
    record = service.create_report(make_report())
    record = service.validate_report(record, make_validation_report())

    assert record.review_status == ReviewStatus.VALIDATED

    record = service.move_to_human_review(record)
    assert record.review_status == ReviewStatus.HUMAN_REVIEW


def test_review_service_approves_passed_report():
    service = ReviewService()
    record = service.create_report(make_report())
    record = service.validate_report(record, make_validation_report())
    record = service.move_to_human_review(record)

    package = service.approve(record, "reviewer_1", datetime.now(timezone.utc))

    assert package.review_status == ReviewStatus.APPROVED
    assert package.reviewer_decision == ReviewerDecision.APPROVED


def test_review_service_flags_failed_report():
    service = ReviewService()
    record = service.create_report(make_report())
    record = service.validate_report(record, make_validation_report(passed=False))
    record = service.move_to_human_review(record)

    package = service.flag(record, "reviewer_1", "Evidence and claim disagree.")

    assert package.review_status == ReviewStatus.FLAGGED
    assert package.reviewer_decision == ReviewerDecision.FLAGGED
    assert package.comments[0].text == "Evidence and claim disagree."


def test_review_service_requires_validation_before_final_decision():
    service = ReviewService()
    record = service.create_report(make_report())

    with pytest.raises(ReviewValidationError):
        service.approve(record, "reviewer_1")

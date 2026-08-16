from datetime import datetime, timezone

import pytest

from app.grounding.models import (
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)
from app.reporting.models import GeneratedSection, PADERReport
from app.review.errors import InvalidTransitionError, ReviewValidationError
from app.review.models import ReviewComment, ReviewPackage, ReviewRecord
from app.review.review_service import ReviewService
from app.review.statuses import ReviewStatus, ReviewerDecision
from app.review.validator import ReviewPackageValidator
from app.review.workflow import ReviewWorkflow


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


def make_pass_validation_report() -> ValidationReport:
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


def make_flag_validation_report() -> ValidationReport:
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.FLAG,
        reason=ValidationReason.UNSUPPORTED_CLAIM,
        message="Claim does not match supplied evidence.",
        evidence_ids=["evidence_date"],
    )
    return ValidationReport(
        status=ClaimValidationStatus.FLAG,
        total_claims=1,
        passed_claims=0,
        flagged_claims=1,
        results=[result],
        flagged_claim_details=[result],
    )


def test_phase8_gate_allows_valid_approval():
    service = ReviewService()
    record = service.create_report(make_report())
    record = service.validate_report(record, make_pass_validation_report())
    record = service.move_to_human_review(record)
    final_package = service.approve(record, "reviewer_1", datetime.now(timezone.utc))

    ReviewPackageValidator().validate(final_package)

    assert final_package.review_status == ReviewStatus.APPROVED
    assert final_package.reviewer_decision == ReviewerDecision.APPROVED


def test_phase8_gate_flags_human_rejection():
    service = ReviewService()
    record = service.create_report(make_report())
    record = service.validate_report(record, make_flag_validation_report())
    record = service.move_to_human_review(record)
    final_package = service.flag(
        record,
        "reviewer_1",
        "The claim is inconsistent with the evidence.",
        datetime.now(timezone.utc),
    )

    ReviewPackageValidator().validate(final_package)

    assert final_package.review_status == ReviewStatus.FLAGGED
    assert final_package.reviewer_decision == ReviewerDecision.FLAGGED
    assert final_package.comments[0].text == "The claim is inconsistent with the evidence."


def test_phase8_gate_rejects_invalid_transition():
    record = ReviewRecord(report=make_report())

    with pytest.raises(InvalidTransitionError):
        ReviewWorkflow.transition(record, ReviewStatus.FLAGGED)


def test_phase8_gate_rejects_validation_failure_before_human_review():
    service = ReviewService()
    record = service.create_report(make_report())

    with pytest.raises(ReviewValidationError):
        service.approve(record, "reviewer_1")


def test_phase8_gate_requires_package_integrity_for_flagged_review():
    with pytest.raises(ValueError):
        ReviewPackage(
            package_id="pkg_01",
            report=make_report(),
            validation_result=make_flag_validation_report(),
            review_status=ReviewStatus.FLAGGED,
            reviewer_decision=ReviewerDecision.FLAGGED,
            reviewer_id="reviewer_1",
            comments=[],
            timestamp=datetime.now(timezone.utc),
        )

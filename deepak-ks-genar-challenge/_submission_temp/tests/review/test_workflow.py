from datetime import datetime, timezone

import pytest

from app.grounding.models import (
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)
from app.reporting.models import GeneratedSection, PADERReport
from app.review.errors import InvalidTransitionError
from app.review.models import ReviewComment, ReviewRecord
from app.review.statuses import ReviewStatus, ReviewerDecision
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


def test_workflow_moves_from_draft_to_ai_generated():
    record = ReviewWorkflow.create_ai_generated(make_report())

    assert record.review_status == ReviewStatus.AI_GENERATED


def test_workflow_rejects_invalid_transition():
    record = ReviewRecord(report=make_report())

    with pytest.raises(InvalidTransitionError):
        ReviewWorkflow.transition(record, ReviewStatus.APPROVED)


def test_workflow_allows_validation_and_human_review():
    record = ReviewWorkflow.create_ai_generated(make_report())
    validation_report = make_validation_report()

    validated = ReviewWorkflow.validate_report(record, validation_report)
    assert validated.review_status == ReviewStatus.VALIDATED
    assert validated.validation_result == validation_report

    human_review = ReviewWorkflow.move_to_human_review(validated)
    assert human_review.review_status == ReviewStatus.HUMAN_REVIEW


def test_workflow_approves_only_after_validation_passes():
    record = ReviewWorkflow.create_ai_generated(make_report())
    record = ReviewWorkflow.validate_report(record, make_validation_report())
    record = ReviewWorkflow.move_to_human_review(record)

    approved = ReviewWorkflow.approve(
        record,
        reviewer_id="reviewer_1",
        timestamp=datetime.now(timezone.utc),
    )

    assert approved.review_status == ReviewStatus.APPROVED
    assert approved.reviewer_decision == ReviewerDecision.APPROVED
    assert approved.reviewer_id == "reviewer_1"


def test_workflow_flags_with_comment_and_reason():
    record = ReviewWorkflow.create_ai_generated(make_report())
    record = ReviewWorkflow.validate_report(record, make_validation_report())
    record = ReviewWorkflow.move_to_human_review(record)

    flagged = ReviewWorkflow.flag(
        record,
        reviewer_id="reviewer_1",
        comment="This claim is unsupported by the evidence.",
        timestamp=datetime.now(timezone.utc),
    )

    assert flagged.review_status == ReviewStatus.FLAGGED
    assert flagged.reviewer_decision == ReviewerDecision.FLAGGED
    assert flagged.comments[0].text == "This claim is unsupported by the evidence."


def test_workflow_to_package_contains_serializable_fields():
    record = ReviewWorkflow.create_ai_generated(make_report())
    record = ReviewWorkflow.validate_report(record, make_validation_report())
    record = ReviewWorkflow.move_to_human_review(record)
    record = ReviewWorkflow.flag(
        record,
        reviewer_id="reviewer_1",
        comment="Needs a human sanity check.",
        timestamp=datetime.now(timezone.utc),
    )

    package = ReviewWorkflow.to_package(record, "package_01")

    assert package.package_id == "package_01"
    assert package.review_status == ReviewStatus.FLAGGED
    assert package.reviewer_decision == ReviewerDecision.FLAGGED
    assert package.comments[0].text == "Needs a human sanity check."

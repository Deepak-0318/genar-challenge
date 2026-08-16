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
from app.review.models import ReviewComment, ReviewPackage
from app.review.statuses import ReviewStatus, ReviewerDecision
from app.assembly.models import FinalReportPackage, FinalReportStatus, SectionTraceRecord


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
            title="Narrative Summary and Analysis",
            content="The dataset included 125 records.",
            evidence_ids=["evidence_number"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        summary_analysis_cases=GeneratedSection(
            section_id="summary_analysis_cases",
            title="Summary Analysis of Cases",
            content="The United States accounted for 25% of cases.",
            evidence_ids=["evidence_country", "evidence_percentage"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        reaction_adverse_event_analysis=GeneratedSection(
            section_id="reaction_adverse_event_analysis",
            title="Reaction / Adverse Event Analysis",
            content="Acute kidney injury was reported.",
            evidence_ids=["evidence_reaction"],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        serious_cases_15_day_alerts=GeneratedSection(
            section_id="serious_cases_15_day_alerts",
            title="Serious Cases / 15-Day Alerts",
            content="There were no serious cases reported.",
            evidence_ids=[],
            context_version="1.0",
            prompt_version="1.0",
            generation_metadata={},
        ),
        trends_important_observations=GeneratedSection(
            section_id="trends_important_observations",
            title="Trends and Important Observations",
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


def make_review_package() -> ReviewPackage:
    return ReviewPackage(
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
                text="Approved after review.",
                timestamp=datetime.now(timezone.utc),
            )
        ],
        timestamp=datetime.now(timezone.utc),
    )


def test_section_trace_record_requires_non_empty_fields():
    with pytest.raises(ValidationError):
        SectionTraceRecord(
            section_id="",
            title="Reporting Period",
            evidence_ids=[],
            validation_status="PASS",
        )


@pytest.mark.parametrize(
    "validation_status, review_status, final_status, should_pass",
    [
        (ClaimValidationStatus.PASS, ReviewStatus.APPROVED, FinalReportStatus.APPROVED, True),
        (ClaimValidationStatus.PASS, ReviewStatus.FLAGGED, FinalReportStatus.FLAGGED, True),
        (ClaimValidationStatus.FLAG, ReviewStatus.APPROVED, FinalReportStatus.APPROVED, False),
        (ClaimValidationStatus.PASS, ReviewStatus.HUMAN_REVIEW, FinalReportStatus.APPROVED, False),
    ],
)
def test_final_report_package_state_rules(validation_status, review_status, final_status, should_pass):
    review_package = ReviewPackage(
        package_id="pkg_01",
        report=make_report(),
        validation_result=ValidationReport(
            status=validation_status,
            total_claims=1,
            passed_claims=1 if validation_status == ClaimValidationStatus.PASS else 0,
            flagged_claims=1 if validation_status == ClaimValidationStatus.FLAG else 0,
            results=[],
            flagged_claim_details=[],
        ),
        review_status=review_status,
        reviewer_decision=(ReviewerDecision.APPROVED if review_status == ReviewStatus.APPROVED else ReviewerDecision.FLAGGED if review_status == ReviewStatus.FLAGGED else None),
        reviewer_id="reviewer_1" if review_status in {ReviewStatus.APPROVED, ReviewStatus.FLAGGED} else None,
        comments=[ReviewComment(comment_id="comment_1", reviewer_id="reviewer_1", text="review", timestamp=datetime.now(timezone.utc))] if review_status in {ReviewStatus.APPROVED, ReviewStatus.FLAGGED} else [],
        timestamp=datetime.now(timezone.utc),
    )

    if should_pass:
        package = FinalReportPackage(
            report_id="report_01",
            report=make_report(),
            validation_report=ValidationReport(
                status=validation_status,
                total_claims=1,
                passed_claims=1 if validation_status == ClaimValidationStatus.PASS else 0,
                flagged_claims=1 if validation_status == ClaimValidationStatus.FLAG else 0,
                results=[],
                flagged_claim_details=[],
            ),
            review_package=review_package,
            evidence_traceability=[
                SectionTraceRecord(
                    section_id="reporting_period",
                    title="Reporting Period",
                    evidence_ids=["evidence_date"],
                    validation_status="PASS",
                    review_status=review_status.value,
                )
            ],
            limitations=["Limited evidence availability."],
            out_of_scope_statements=["Causality not established."],
            review_status=review_status,
            final_status=final_status,
            assembly_metadata={"source": "phase9"},
            timestamp=datetime.now(timezone.utc),
        )
        assert package.final_status == final_status
        return

    with pytest.raises(ValidationError):
        FinalReportPackage(
            report_id="report_01",
            report=make_report(),
            validation_report=ValidationReport(
                status=validation_status,
                total_claims=1,
                passed_claims=1 if validation_status == ClaimValidationStatus.PASS else 0,
                flagged_claims=1 if validation_status == ClaimValidationStatus.FLAG else 0,
                results=[],
                flagged_claim_details=[],
            ),
            review_package=review_package,
            evidence_traceability=[],
            limitations=["Limited evidence availability."],
            out_of_scope_statements=["Causality not established."],
            review_status=review_status,
            final_status=final_status,
            assembly_metadata={"source": "phase9"},
            timestamp=datetime.now(timezone.utc),
        )

from datetime import datetime, timezone

import pytest

from app.grounding.models import (
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)
from app.reporting.models import GeneratedSection, PADERReport
from app.review.models import ReviewComment, ReviewPackage
from app.review.statuses import ReviewStatus, ReviewerDecision
from app.assembly.assembler import FinalReportAssembler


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


def test_final_report_assembler_accepts_a_valid_report():
    payload = FinalReportAssembler().assemble(
        report=make_report(),
        validation_report=make_validation_report(),
        review_package=make_review_package(),
        evidence=[{"evidence_id": "evidence_date", "value": "2026-06-30"}],
        limitations=["Evidence is limited to supplied deterministic findings."],
        out_of_scope=["Causality not established."],
        assembly_metadata={"source": "phase9"},
    )

    assert payload["report_id"] == "report_01"
    assert payload["review_status"] == ReviewStatus.APPROVED
    assert payload["report"].report_id == "report_01"
    assert len(payload["evidence_traceability"]) == 8


def test_assembler_rejects_invalid_section_order():
    report = make_report()
    sections = list(report.model_dump().values())
    report.case_index_listing, report.reporting_period = report.reporting_period, report.case_index_listing

    with pytest.raises(ValueError):
        FinalReportAssembler().assemble(
            report=report,
            validation_report=make_validation_report(),
            review_package=make_review_package(),
            limitations=["Evidence is limited to supplied deterministic findings."],
            out_of_scope=["Causality not established."],
        )


def test_assembler_rejects_failed_grounding_validation():
    bad_validation = ValidationReport(
        status=ClaimValidationStatus.FLAG,
        total_claims=1,
        passed_claims=0,
        flagged_claims=1,
        results=[
            ClaimValidationResult(
                claim_id="claim_001",
                status=ClaimValidationStatus.FLAG,
                reason=ValidationReason.UNSUPPORTED_CLAIM,
                message="Claim is unsupported.",
                evidence_ids=["evidence_date"],
            )
        ],
        flagged_claim_details=[],
    )

    with pytest.raises(ValueError):
        FinalReportAssembler().assemble(
            report=make_report(),
            validation_report=bad_validation,
            review_package=make_review_package(),
            limitations=["Evidence is limited to supplied deterministic findings."],
            out_of_scope=["Causality not established."],
        )

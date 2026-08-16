from __future__ import annotations

from app.grounding.claim_extractor import ClaimExtractor
from app.grounding.engine import GroundingEngine
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.gate import GroundingGate
from app.grounding.models import (
    ClaimType,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)
from app.reporting.models import GeneratedSection, PADERReport


def make_section(
    section_id: str,
    content: str,
    evidence_ids: list[str] | None = None,
) -> GeneratedSection:
    return GeneratedSection(
        section_id=section_id,
        title=section_id.replace("_", " ").title(),
        content=content,
        evidence_ids=evidence_ids or [],
        context_version="1.0",
        prompt_version="1.0",
        generation_metadata={},
    )


def make_report(*, valid: bool = True) -> PADERReport:
    if valid:
        return PADERReport(
            report_id="report_valid",
            reporting_period=make_section(
                "reporting_period",
                "The reporting period ended on June 30, 2026.",
                ["evidence_date"],
            ),
            narrative_summary_analysis=make_section(
                "narrative_summary_analysis",
                "The dataset included 125 records.",
                ["evidence_number"],
            ),
            summary_analysis_cases=make_section(
                "summary_analysis_cases",
                "The United States accounted for 25% of cases. "
                "A total of 80 cases were reported.",
                ["evidence_country", "evidence_percentage", "evidence_case_count"],
            ),
            reaction_adverse_event_analysis=make_section(
                "reaction_adverse_event_analysis",
                "Acute kidney injury was reported.",
                ["evidence_reaction"],
            ),
            serious_cases_15_day_alerts=make_section(
                "serious_cases_15_day_alerts",
                "There were no serious cases reported.",
            ),
            trends_important_observations=make_section(
                "trends_important_observations",
                "No unusual trends were observed.",
            ),
            history_of_actions=make_section(
                "history_of_actions",
                "The action count was 1.",
                ["evidence_action_count"],
            ),
            case_index_listing=make_section(
                "case_index_listing",
                "The case index was complete.",
                ["evidence_case_index"],
            ),
        )

    return PADERReport(
        report_id="report_invalid",
        reporting_period=make_section(
            "reporting_period",
            "The reporting period ended on July 1, 2026.",
            ["evidence_date"],
        ),
        narrative_summary_analysis=make_section(
            "narrative_summary_analysis",
            "The dataset included 999 records.",
            ["evidence_number"],
        ),
        summary_analysis_cases=make_section(
            "summary_analysis_cases",
            "Canada accounted for 50% of cases. "
            "A total of 90 cases were reported.",
            ["evidence_country", "evidence_percentage", "evidence_case_count"],
        ),
        reaction_adverse_event_analysis=make_section(
            "reaction_adverse_event_analysis",
            "Hepatic failure was reported. "
            "The most common reaction was acute kidney injury.",
            ["evidence_reaction"],
        ),
        serious_cases_15_day_alerts=make_section(
            "serious_cases_15_day_alerts",
            "There were 9 serious cases reported.",
            ["evidence_serious_cases"],
        ),
        trends_important_observations=make_section(
            "trends_important_observations",
            "The most common reaction was acute kidney injury. "
            "The most common reaction was hepatic failure.",
            ["evidence_reaction"],
        ),
        history_of_actions=make_section(
            "history_of_actions",
            "No regulatory action was reported.",
            [],
        ),
        case_index_listing=make_section(
            "case_index_listing",
            "The finding is supported by reaction_frequency:reaction:case_count:acute_kidney_injury.",
            ["missing_id"],
        ),
    )


def make_evidence(*, valid: bool = True) -> list[dict]:
    if valid:
        return [
            {"evidence_id": "evidence_number", "value": 125},
            {"evidence_id": "evidence_percentage", "value": "25%"},
            {"evidence_id": "evidence_case_count", "case_count": 80},
            {"evidence_id": "evidence_reaction", "reaction": "acute kidney injury"},
            {"evidence_id": "evidence_country", "country": "United States"},
            {"evidence_id": "evidence_date", "value": 30, "date": "2026-06-30"},
            {"evidence_id": "evidence_action_count", "value": 1},
            {"evidence_id": "evidence_case_index", "case_count": 1},
            {"evidence_id": "evidence_serious_cases", "case_count": 0},
        ]

    return [
        {"evidence_id": "evidence_number", "value": 125},
        {"evidence_id": "evidence_percentage", "value": "25%"},
        {"evidence_id": "evidence_case_count", "case_count": 80},
        {"evidence_id": "evidence_reaction", "reaction": "acute kidney injury"},
        {"evidence_id": "evidence_country", "country": "United States"},
        {"evidence_id": "evidence_date", "value": 30, "date": "2026-06-30"},
        {"evidence_id": "evidence_serious_cases", "case_count": 0},
    ]


def _reasons(report: ValidationReport) -> set[ValidationReason]:
    return {result.reason for result in report.results}


def test_phase7_valid_report_passes_the_full_grounding_pipeline():
    report = make_report(valid=True)
    evidence = make_evidence(valid=True)

    claims = ClaimExtractor().extract(report)
    assert claims
    assert any(claim.claim_type == ClaimType.DATE for claim in claims)
    assert any(claim.claim_type == ClaimType.NUMBER for claim in claims)
    assert any(claim.claim_type == ClaimType.PERCENTAGE for claim in claims)
    assert any(claim.claim_type == ClaimType.CASE_COUNT for claim in claims)
    assert any(claim.claim_type == ClaimType.REACTION for claim in claims)
    assert any(claim.claim_type == ClaimType.COUNTRY for claim in claims)

    evidence_index = EvidenceIndex(evidence)
    assert evidence_index.contains("evidence_date")
    assert evidence_index.contains("evidence_country")

    validation_report = GroundingEngine().validate(report, evidence)
    assert isinstance(validation_report, ValidationReport)
    assert validation_report.status == ClaimValidationStatus.PASS
    assert validation_report.flagged_claims == 0
    assert validation_report.flagged_claim_details == []

    gate = GroundingGate().validate(validation_report)
    assert gate.status == ClaimValidationStatus.PASS


def test_phase7_invalid_report_flags_the_intentionally_wrong_claims():
    report = make_report(valid=False)
    evidence = make_evidence(valid=False)

    claims = ClaimExtractor().extract(report)
    assert claims
    assert any(claim.claim_type == ClaimType.EVIDENCE_ID for claim in claims)
    assert any(claim.claim_type == ClaimType.REACTION for claim in claims)
    assert any(claim.claim_type == ClaimType.COUNTRY for claim in claims)
    assert any(claim.claim_type == ClaimType.DATE for claim in claims)

    evidence_index = EvidenceIndex(evidence)
    assert not evidence_index.contains("missing_id")

    validation_report = GroundingEngine().validate(report, evidence)

    assert validation_report.status == ClaimValidationStatus.FLAG
    assert validation_report.flagged_claims > 0
    assert validation_report.flagged_claim_details

    reasons = _reasons(validation_report)
    assert ValidationReason.EVIDENCE_NOT_FOUND in reasons
    assert ValidationReason.UNSUPPORTED_CLAIM in reasons
    assert ValidationReason.CONTRADICTION in reasons
    assert ValidationReason.INCONSISTENT_EVIDENCE in reasons

    messages = "\n".join(result.message for result in validation_report.results)
    assert "missing evidence IDs" in messages.lower() or "missing_id" in messages.lower()
    assert "does not match the supplied evidence" in messages.lower() or "unsupported" in messages.lower()
    assert "contradict" in messages.lower() or "contradiction" in messages.lower()
    assert "inconsistent" in messages.lower()

    assert not any(
        result.status == ClaimValidationStatus.PASS
        for result in validation_report.results
        if "999" in result.message or "50%" in result.message or "90" in result.message or "2026-07-01" in result.message or "hepatic failure" in result.message.lower() or "Canada" in result.message
    )

    gate = GroundingGate().validate(validation_report)
    assert gate.status == ClaimValidationStatus.FLAG
    assert gate is validation_report

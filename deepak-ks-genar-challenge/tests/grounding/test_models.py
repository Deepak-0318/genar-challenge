import pytest
from pydantic import ValidationError

from app.grounding.models import (
    Claim,
    ClaimType,
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
    ValidationReport,
)


def make_claim():
    return Claim(
        claim_id="claim_001",
        section_id="reaction_adverse_event_analysis",
        text="Acute kidney injury was reported in 80 cases.",
        claim_type=ClaimType.CASE_COUNT,
        value=80,
        evidence_ids=[
            "reaction_frequency:reaction:"
            "case_count:acute_kidney_injury"
        ],
    )


def test_claim_creation():
    claim = make_claim()

    assert claim.claim_id == "claim_001"
    assert claim.claim_type == ClaimType.CASE_COUNT
    assert claim.value == 80


def test_claim_rejects_empty_id():
    with pytest.raises(ValidationError):
        Claim(
            claim_id="",
            section_id="reaction_profile",
            text="80 cases were reported.",
            claim_type=ClaimType.CASE_COUNT,
        )


def test_claim_rejects_empty_section():
    with pytest.raises(ValidationError):
        Claim(
            claim_id="claim_001",
            section_id="",
            text="80 cases were reported.",
            claim_type=ClaimType.CASE_COUNT,
        )


def test_claim_rejects_empty_text():
    with pytest.raises(ValidationError):
        Claim(
            claim_id="claim_001",
            section_id="reaction_profile",
            text="",
            claim_type=ClaimType.CASE_COUNT,
        )


def test_validation_result_creation():
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.PASS,
        reason=ValidationReason.VALID,
        message="Claim matches supplied evidence.",
        evidence_ids=["evidence_001"],
    )

    assert result.status == ClaimValidationStatus.PASS
    assert result.reason == ValidationReason.VALID


def test_flagged_validation_result():
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.FLAG,
        reason=ValidationReason.VALUE_MISMATCH,
        message="Generated case count does not match evidence.",
        evidence_ids=["evidence_001"],
    )

    assert result.status == ClaimValidationStatus.FLAG
    assert result.reason == ValidationReason.VALUE_MISMATCH


def test_validation_report_creation():
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.PASS,
        reason=ValidationReason.VALID,
        message="Claim matches supplied evidence.",
        evidence_ids=["evidence_001"],
    )

    report = ValidationReport(
        status=ClaimValidationStatus.PASS,
        total_claims=1,
        passed_claims=1,
        flagged_claims=0,
        results=[result],
        flagged_claim_details=[],
    )

    assert report.total_claims == 1
    assert report.passed_claims == 1
    assert report.flagged_claims == 0


def test_validation_report_flagged_status():
    result = ClaimValidationResult(
        claim_id="claim_001",
        status=ClaimValidationStatus.FLAG,
        reason=ValidationReason.UNSUPPORTED_CLAIM,
        message="Claim is not supported by supplied evidence.",
    )

    report = ValidationReport(
        status=ClaimValidationStatus.FLAG,
        total_claims=1,
        passed_claims=0,
        flagged_claims=1,
        results=[result],
        flagged_claim_details=[result],
    )

    assert report.status == ClaimValidationStatus.FLAG
    assert report.flagged_claims == 1
    assert len(report.flagged_claim_details) == 1


def test_invalid_negative_counts_are_rejected():
    with pytest.raises(ValidationError):
        ValidationReport(
            status=ClaimValidationStatus.PASS,
            total_claims=-1,
            passed_claims=0,
            flagged_claims=0,
        )


def test_claim_types_are_explicit():
    expected = {
        "number",
        "percentage",
        "case_count",
        "reaction",
        "country",
        "date",
        "evidence_id",
        "general_fact",
    }

    assert {
        claim_type.value
        for claim_type in ClaimType
    } == expected
from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus
from app.grounding.number_validator import NumberValidator


def make_evidence(value):
    return {
        "evidence_id": "evidence_001",
        "analysis_id": "case_count",
        "subject": "test",
        "value": value,
    }


def test_number_validator_accepts_equivalent_number():
    claim = Claim(
        claim_id="c1",
        section_id="summary_analysis_cases",
        text="The count was 80.",
        claim_type=ClaimType.NUMBER,
        value=80.0,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([make_evidence(80)])

    result = NumberValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_number_validator_rejects_mismatch():
    claim = Claim(
        claim_id="c2",
        section_id="summary_analysis_cases",
        text="The count was 90.",
        claim_type=ClaimType.NUMBER,
        value=90,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([make_evidence(80)])

    result = NumberValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_number_validator_flags_missing_evidence():
    claim = Claim(
        claim_id="c3",
        section_id="summary_analysis_cases",
        text="The count was 80.",
        claim_type=ClaimType.NUMBER,
        value=80,
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([make_evidence(80)])

    result = NumberValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

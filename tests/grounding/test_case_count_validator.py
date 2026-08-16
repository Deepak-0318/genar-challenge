from __future__ import annotations

from app.grounding.case_count_validator import CaseCountValidator
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus


def test_case_count_validator_accepts_matching_value():
    claim = Claim(
        claim_id="c1",
        section_id="summary_analysis_cases",
        text="80 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=80,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "case_count": 80}
    ])

    result = CaseCountValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_case_count_validator_rejects_mismatch():
    claim = Claim(
        claim_id="c2",
        section_id="summary_analysis_cases",
        text="90 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=90,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "case_count": 80}
    ])

    result = CaseCountValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_case_count_validator_flags_missing_evidence():
    claim = Claim(
        claim_id="c3",
        section_id="summary_analysis_cases",
        text="80 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=80,
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "case_count": 80}
    ])

    result = CaseCountValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

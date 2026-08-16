from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus
from app.grounding.unsupported_claim_validator import UnsupportedClaimValidator


def test_unsupported_claim_validator_flags_missing_evidence_ids():
    claim = Claim(
        claim_id="u1",
        section_id="summary_analysis_cases",
        text="A total of 80 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=80,
        evidence_ids=[],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = UnsupportedClaimValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_unsupported_claim_validator_flags_invalid_reference():
    claim = Claim(
        claim_id="u2",
        section_id="summary_analysis_cases",
        text="A total of 80 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=80,
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = UnsupportedClaimValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_unsupported_claim_validator_flags_unmatched_value():
    claim = Claim(
        claim_id="u3",
        section_id="summary_analysis_cases",
        text="A total of 99 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=99,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = UnsupportedClaimValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

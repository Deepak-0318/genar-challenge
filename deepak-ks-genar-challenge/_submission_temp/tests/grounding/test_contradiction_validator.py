from __future__ import annotations

from app.grounding.contradiction_validator import ContradictionValidator
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus


def test_contradiction_validator_accepts_matching_value():
    claim = Claim(
        claim_id="k1",
        section_id="summary_analysis_cases",
        text="80 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=80,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = ContradictionValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_contradiction_validator_flags_conflicting_value():
    claim = Claim(
        claim_id="k2",
        section_id="summary_analysis_cases",
        text="90 cases were reported.",
        claim_type=ClaimType.CASE_COUNT,
        value=90,
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = ContradictionValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_contradiction_validator_ignores_unrelated_evidence():
    claim = Claim(
        claim_id="k3",
        section_id="summary_analysis_cases",
        text="United States was reported.",
        claim_type=ClaimType.COUNTRY,
        value="United States",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = ContradictionValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS

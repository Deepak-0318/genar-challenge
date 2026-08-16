from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus
from app.grounding.percentage_validator import PercentageValidator


def test_percentage_validator_accepts_normalized_percentage():
    claim = Claim(
        claim_id="p1",
        section_id="summary_analysis_cases",
        text="25% of cases.",
        claim_type=ClaimType.PERCENTAGE,
        value="25.00%",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "value": "25%"}
    ])

    result = PercentageValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_percentage_validator_rejects_mismatch():
    claim = Claim(
        claim_id="p2",
        section_id="summary_analysis_cases",
        text="30% of cases.",
        claim_type=ClaimType.PERCENTAGE,
        value="30%",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "value": "25%"}
    ])

    result = PercentageValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_percentage_validator_flags_missing_evidence():
    claim = Claim(
        claim_id="p3",
        section_id="summary_analysis_cases",
        text="25% of cases.",
        claim_type=ClaimType.PERCENTAGE,
        value="25%",
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "value": "25%"}
    ])

    result = PercentageValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

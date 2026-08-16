from __future__ import annotations

from app.grounding.date_validator import DateValidator
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus


def test_date_validator_accepts_supported_normalized_format():
    claim = Claim(
        claim_id="d1",
        section_id="reporting_period",
        text="The period ended 2026-06-30.",
        claim_type=ClaimType.DATE,
        value="2026-06-30",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "date": "06/30/2026"}
    ])

    result = DateValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_date_validator_rejects_mismatch():
    claim = Claim(
        claim_id="d2",
        section_id="reporting_period",
        text="The period ended 2026-07-01.",
        claim_type=ClaimType.DATE,
        value="2026-07-01",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "date": "2026-06-30"}
    ])

    result = DateValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_date_validator_flags_missing_evidence():
    claim = Claim(
        claim_id="d3",
        section_id="reporting_period",
        text="The period ended 2026-06-30.",
        claim_type=ClaimType.DATE,
        value="2026-06-30",
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "date": "2026-06-30"}
    ])

    result = DateValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

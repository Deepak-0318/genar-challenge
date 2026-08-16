from __future__ import annotations

from app.grounding.evidence_id_validator import EvidenceIDValidator
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus


def test_evidence_id_validator_passes_when_present():
    claim = Claim(
        claim_id="e1",
        section_id="summary_analysis_cases",
        text="The claim references evidence_001.",
        claim_type=ClaimType.EVIDENCE_ID,
        value="evidence_001",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = EvidenceIDValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_evidence_id_validator_flags_missing_id():
    claim = Claim(
        claim_id="e2",
        section_id="summary_analysis_cases",
        text="The claim references evidence_999.",
        claim_type=ClaimType.EVIDENCE_ID,
        value="evidence_999",
        evidence_ids=["evidence_999"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = EvidenceIDValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_evidence_id_validator_detects_all_missing_ids():
    claim = Claim(
        claim_id="e3",
        section_id="summary_analysis_cases",
        text="The claim references missing IDs.",
        claim_type=ClaimType.EVIDENCE_ID,
        value="missing_01",
        evidence_ids=["missing_01", "missing_02"],
    )
    index = EvidenceIndex([{"evidence_id": "evidence_001", "value": 80}])

    result = EvidenceIDValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG
    assert "missing_01" in result.message
    assert "missing_02" in result.message
    
def test_evidence_id_validator_accepts_number_claim():
    claim = Claim(
        claim_id="number_001",
        section_id="summary_analysis_cases",
        text="80 cases were reported.",
        claim_type=ClaimType.NUMBER,
        value=80,
        evidence_ids=["evidence_001"],
    )

    index = EvidenceIndex(
        [
            {
                "evidence_id": "evidence_001",
                "value": 80,
            }
        ]
    )

    result = EvidenceIDValidator().validate(
        claim,
        index,
    )

    assert result.status == ClaimValidationStatus.PASS


def test_evidence_id_validator_flags_invalid_id_on_number_claim():
    claim = Claim(
        claim_id="number_002",
        section_id="summary_analysis_cases",
        text="80 cases were reported.",
        claim_type=ClaimType.NUMBER,
        value=80,
        evidence_ids=["missing_id"],
    )

    index = EvidenceIndex(
        [
            {
                "evidence_id": "evidence_001",
                "value": 80,
            }
        ]
    )

    result = EvidenceIDValidator().validate(
        claim,
        index,
    )

    assert result.status == ClaimValidationStatus.FLAG
    


from __future__ import annotations

from app.grounding.country_validator import CountryValidator
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus


def test_country_validator_accepts_normalized_country():
    claim = Claim(
        claim_id="c1",
        section_id="summary_analysis_cases",
        text="The United States was the most common country.",
        claim_type=ClaimType.COUNTRY,
        value="United States",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "country": " united states "}
    ])

    result = CountryValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_country_validator_rejects_mismatch():
    claim = Claim(
        claim_id="c2",
        section_id="summary_analysis_cases",
        text="Canada was the most common country.",
        claim_type=ClaimType.COUNTRY,
        value="Canada",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "country": "United States"}
    ])

    result = CountryValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_country_validator_flags_missing_evidence():
    claim = Claim(
        claim_id="c3",
        section_id="summary_analysis_cases",
        text="United States was reported.",
        claim_type=ClaimType.COUNTRY,
        value="United States",
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "country": "United States"}
    ])

    result = CountryValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

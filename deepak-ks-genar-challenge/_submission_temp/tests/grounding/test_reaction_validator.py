from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import Claim, ClaimType, ClaimValidationStatus
from app.grounding.reaction_validator import ReactionValidator


def test_reaction_validator_accepts_normalized_name():
    claim = Claim(
        claim_id="r1",
        section_id="reaction_adverse_event_analysis",
        text="Acute Kidney Injury was reported.",
        claim_type=ClaimType.REACTION,
        value="Acute Kidney Injury",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "reaction": "acute kidney injury"}
    ])

    result = ReactionValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.PASS


def test_reaction_validator_rejects_mismatch():
    claim = Claim(
        claim_id="r2",
        section_id="reaction_adverse_event_analysis",
        text="Hepatic failure was reported.",
        claim_type=ClaimType.REACTION,
        value="hepatic failure",
        evidence_ids=["evidence_001"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "reaction": "acute kidney injury"}
    ])

    result = ReactionValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG


def test_reaction_validator_flags_missing_evidence():
    claim = Claim(
        claim_id="r3",
        section_id="reaction_adverse_event_analysis",
        text="Acute kidney injury was reported.",
        claim_type=ClaimType.REACTION,
        value="acute kidney injury",
        evidence_ids=["missing_id"],
    )
    index = EvidenceIndex([
        {"evidence_id": "evidence_001", "reaction": "acute kidney injury"}
    ])

    result = ReactionValidator().validate(claim, index)

    assert result.status == ClaimValidationStatus.FLAG

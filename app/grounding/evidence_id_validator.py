from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ClaimType,
    ValidationReason,
)


class EvidenceIDValidator:
    """Validate evidence references used by extracted claims."""

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:

        missing_ids = evidence_index.missing_ids(
            claim.evidence_ids
        )

        if missing_ids:
            return ClaimValidationResult(
                claim_id=claim.claim_id,
                status=ClaimValidationStatus.FLAG,
                reason=ValidationReason.EVIDENCE_NOT_FOUND,
                message=(
                    "Claim references evidence IDs "
                    "that were not supplied: "
                    f"{missing_ids}"
                ),
                evidence_ids=claim.evidence_ids,
            )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.PASS,
            reason=ValidationReason.VALID,
            message=(
                "All referenced evidence IDs are valid."
            ),
            evidence_ids=claim.evidence_ids,
        )


def validate_evidence_id_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return EvidenceIDValidator().validate(claim, evidence_index)

from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ClaimType,
    ValidationReason,
)


class ReactionValidator:
    """Validate REACTION claims against supplied evidence."""

    @staticmethod
    def _normalize(value: object) -> str | None:
        if value is None:
            return None
        text = str(value).strip().lower()
        text = " ".join(text.split())
        return text or None

    @staticmethod
    def _get_evidence_value(record: object) -> str | None:
        if isinstance(record, dict):
            for key in ("reaction", "subject", "value"):
                if key in record:
                    normalized = ReactionValidator._normalize(record[key])
                    if normalized is not None:
                        return normalized
            return None

        for key in ("reaction", "subject", "value"):
            record_value = getattr(record, key, None)
            normalized = ReactionValidator._normalize(record_value)
            if normalized is not None:
                return normalized
        return None

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:
        if claim.claim_type != ClaimType.REACTION:
            raise ValueError(
                "ReactionValidator only validates REACTION claims."
            )

        missing_ids = evidence_index.missing_ids(claim.evidence_ids)
        if missing_ids:
            return ClaimValidationResult(
                claim_id=claim.claim_id,
                status=ClaimValidationStatus.FLAG,
                reason=ValidationReason.EVIDENCE_NOT_FOUND,
                message=(
                    "Claim references missing evidence IDs: "
                    f"{missing_ids}"
                ),
                evidence_ids=list(claim.evidence_ids),
            )

        claim_value = self._normalize(claim.value)
        if claim_value is None:
            return ClaimValidationResult(
                claim_id=claim.claim_id,
                status=ClaimValidationStatus.FLAG,
                reason=ValidationReason.UNSUPPORTED_CLAIM,
                message="Claim reaction name is absent.",
                evidence_ids=list(claim.evidence_ids),
            )

        for evidence_id in claim.evidence_ids:
            record = evidence_index.get(evidence_id)
            evidence_value = self._get_evidence_value(record)
            if evidence_value is None:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.FLAG,
                    reason=ValidationReason.UNSUPPORTED_CLAIM,
                    message=(
                        "Evidence for "
                        f"{evidence_id} does not provide a reaction value."
                    ),
                    evidence_ids=[evidence_id],
                )
            if claim_value == evidence_value:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.PASS,
                    reason=ValidationReason.VALID,
                    message="Claim reaction matches authoritative evidence.",
                    evidence_ids=list(claim.evidence_ids),
                )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.FLAG,
            reason=ValidationReason.VALUE_MISMATCH,
            message=(
                "Claim reaction does not match the supplied evidence."
            ),
            evidence_ids=list(claim.evidence_ids),
        )


def validate_reaction_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return ReactionValidator().validate(claim, evidence_index)

from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ClaimType,
    ValidationReason,
)


class NumberValidator:
    """Validate NUMBER claims against supplied evidence."""

    @staticmethod
    def _normalize(value: object) -> float | None:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            text = value.strip().rstrip("%")
            try:
                return float(text)
            except ValueError:
                return None
        return None

    @staticmethod
    def _get_evidence_value(record: object) -> float | None:
        if isinstance(record, dict):
            for key in ("value", "count", "case_count", "number"):
                if key in record:
                    parsed = NumberValidator._normalize(record[key])
                    if parsed is not None:
                        return parsed
            return None

        for key in ("value", "count", "case_count", "number"):
            record_value = getattr(record, key, None)
            parsed = NumberValidator._normalize(record_value)
            if parsed is not None:
                return parsed
        return None

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:
        if claim.claim_type != ClaimType.NUMBER:
            raise ValueError(
                "NumberValidator only validates NUMBER claims."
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
                message="Claim value is not a numeric value.",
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
                        "Evidence record for "
                        f"{evidence_id} does not provide a numeric value."
                    ),
                    evidence_ids=[evidence_id],
                )
            if abs(claim_value - evidence_value) < 1e-9:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.PASS,
                    reason=ValidationReason.VALID,
                    message="Claim value matches authoritative evidence.",
                    evidence_ids=list(claim.evidence_ids),
                )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.FLAG,
            reason=ValidationReason.VALUE_MISMATCH,
            message=(
                "Claim numeric value does not match the supplied evidence."
            ),
            evidence_ids=list(claim.evidence_ids),
        )


def validate_number_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return NumberValidator().validate(claim, evidence_index)

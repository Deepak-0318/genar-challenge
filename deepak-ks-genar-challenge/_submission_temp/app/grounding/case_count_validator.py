from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ClaimType,
    ValidationReason,
)


class CaseCountValidator:
    """Validate CASE_COUNT claims against supplied evidence."""

    @staticmethod
    def _normalize(value: object) -> float | None:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            try:
                return float(value.strip())
            except ValueError:
                return None
        return None

    @staticmethod
    def _get_evidence_value(record: object) -> float | None:
        if isinstance(record, dict):
            for key in ("case_count", "count", "value"):
                if key in record:
                    parsed = CaseCountValidator._normalize(record[key])
                    if parsed is not None:
                        return parsed
            return None

        for key in ("case_count", "count", "value"):
            record_value = getattr(record, key, None)
            parsed = CaseCountValidator._normalize(record_value)
            if parsed is not None:
                return parsed
        return None

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:
        if claim.claim_type != ClaimType.CASE_COUNT:
            raise ValueError(
                "CaseCountValidator only validates CASE_COUNT claims."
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
                message="Claim case count is not a valid number.",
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
                        f"{evidence_id} does not provide a case count."
                    ),
                    evidence_ids=[evidence_id],
                )
            if abs(claim_value - evidence_value) < 1e-9:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.PASS,
                    reason=ValidationReason.VALID,
                    message="Claim case count matches authoritative evidence.",
                    evidence_ids=list(claim.evidence_ids),
                )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.FLAG,
            reason=ValidationReason.VALUE_MISMATCH,
            message=(
                "Claim case count does not match the supplied evidence."
            ),
            evidence_ids=list(claim.evidence_ids),
        )


def validate_case_count_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return CaseCountValidator().validate(claim, evidence_index)

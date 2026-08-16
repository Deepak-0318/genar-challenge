from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
)


class ContradictionValidator:
    """Detect contradictions between claim values and evidence."""

    @staticmethod
    def _normalize_numeric(value: object) -> float | None:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return None
            try:
                return float(stripped.rstrip("%"))
            except ValueError:
                return None
        return None

    @staticmethod
    def _normalize_text(value: object) -> str | None:
        if value is None:
            return None
        text = str(value).strip().lower()
        return " ".join(text.split()) or None

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:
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

        for evidence_id in claim.evidence_ids:
            record = evidence_index.get(evidence_id)
            if isinstance(record, dict):
                evidence_value = record.get("value")
            else:
                evidence_value = getattr(record, "value", None)

            if evidence_value is None:
                continue

            if isinstance(evidence_value, (int, float)) or (
                isinstance(evidence_value, str)
                and self._normalize_numeric(evidence_value) is not None
            ):
                claim_numeric = self._normalize_numeric(claim.value)
                evidence_numeric = self._normalize_numeric(evidence_value)
                if (
                    claim_numeric is not None
                    and evidence_numeric is not None
                    and abs(claim_numeric - evidence_numeric) > 1e-9
                ):
                    return ClaimValidationResult(
                        claim_id=claim.claim_id,
                        status=ClaimValidationStatus.FLAG,
                        reason=ValidationReason.CONTRADICTION,
                        message=(
                            "Claim contradicts the supplied evidence value."
                        ),
                        evidence_ids=[evidence_id],
                    )

            elif isinstance(evidence_value, str):
                claim_text = self._normalize_text(claim.value)
                evidence_text = self._normalize_text(evidence_value)
                if (
                    claim_text is not None
                    and evidence_text is not None
                    and claim_text != evidence_text
                ):
                    return ClaimValidationResult(
                        claim_id=claim.claim_id,
                        status=ClaimValidationStatus.FLAG,
                        reason=ValidationReason.CONTRADICTION,
                        message=(
                            "Claim contradicts the supplied evidence text."
                        ),
                        evidence_ids=[evidence_id],
                    )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.PASS,
            reason=ValidationReason.VALID,
            message="No contradiction detected against supplied evidence.",
            evidence_ids=list(claim.evidence_ids),
        )


def validate_contradiction(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return ContradictionValidator().validate(claim, evidence_index)

from __future__ import annotations

import datetime as dt

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ClaimType,
    ValidationReason,
)


class DateValidator:
    """Validate DATE claims against supplied evidence."""

    @staticmethod
    def _normalize(value: object) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        if not text:
            return None
        for fmt in (
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%B %d, %Y",
            "%b %d, %Y",
        ):
            try:
                parsed = dt.datetime.strptime(text, fmt)
                return parsed.strftime("%Y-%m-%d")
            except ValueError:
                continue
        return text

    @staticmethod
    def _get_evidence_value(record: object) -> str | None:
        if isinstance(record, dict):
            for key in ("date", "value"):
                if key in record:
                    normalized = DateValidator._normalize(record[key])
                    if normalized is not None:
                        return normalized
            return None

        for key in ("date", "value"):
            record_value = getattr(record, key, None)
            normalized = DateValidator._normalize(record_value)
            if normalized is not None:
                return normalized
        return None

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:
        if claim.claim_type != ClaimType.DATE:
            raise ValueError(
                "DateValidator only validates DATE claims."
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
                message="Claim date value is absent.",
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
                        f"{evidence_id} does not provide a date value."
                    ),
                    evidence_ids=[evidence_id],
                )
            if claim_value == evidence_value:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.PASS,
                    reason=ValidationReason.VALID,
                    message="Claim date matches authoritative evidence.",
                    evidence_ids=list(claim.evidence_ids),
                )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.FLAG,
            reason=ValidationReason.VALUE_MISMATCH,
            message=(
                "Claim date does not match the supplied evidence."
            ),
            evidence_ids=list(claim.evidence_ids),
        )


def validate_date_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return DateValidator().validate(claim, evidence_index)

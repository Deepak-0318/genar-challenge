from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ClaimType,
    ValidationReason,
)


class CountryValidator:
    """Validate COUNTRY claims against supplied evidence."""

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
            for key in ("country", "country_name", "subject", "value"):
                if key in record:
                    normalized = CountryValidator._normalize(record[key])
                    if normalized is not None:
                        return normalized
            return None

        for key in ("country", "country_name", "subject", "value"):
            record_value = getattr(record, key, None)
            normalized = CountryValidator._normalize(record_value)
            if normalized is not None:
                return normalized
        return None

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:
        if claim.claim_type != ClaimType.COUNTRY:
            raise ValueError(
                "CountryValidator only validates COUNTRY claims."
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
                message="Claim country name is absent.",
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
                        f"{evidence_id} does not provide a country value."
                    ),
                    evidence_ids=[evidence_id],
                )
            if claim_value == evidence_value:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.PASS,
                    reason=ValidationReason.VALID,
                    message="Claim country matches authoritative evidence.",
                    evidence_ids=list(claim.evidence_ids),
                )

        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.FLAG,
            reason=ValidationReason.VALUE_MISMATCH,
            message=(
                "Claim country does not match the supplied evidence."
            ),
            evidence_ids=list(claim.evidence_ids),
        )


def validate_country_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return CountryValidator().validate(claim, evidence_index)

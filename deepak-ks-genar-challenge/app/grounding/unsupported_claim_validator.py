from __future__ import annotations

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimType,
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
)


class UnsupportedClaimValidator:
    """
    Detect claims that cannot be grounded in the supplied evidence.

    Typed factual claims are primarily handled by their dedicated
    validators. This validator provides the generic grounding check
    without incorrectly requiring every qualitative statement to have
    a scalar `value` field.
    """

    @staticmethod
    def _normalize_text(
        value: object,
    ) -> str | None:
        if value is None:
            return None

        text = str(value).strip().lower()
        text = " ".join(text.split())

        return text or None

    @staticmethod
    def _normalize_number(
        value: object,
    ) -> float | None:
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
    def _get_evidence_value(
        record: object,
        claim_type: ClaimType,
    ) -> object | None:
        """
        Resolve the evidence value appropriate for the claim type.
        Typed evidence fields take precedence. If the typed field is
        absent, fall back to the generic `value` field.
        """
        if not isinstance(record, dict):
            return getattr(record, "value", None)

        field_by_type = {
            ClaimType.NUMBER: "value",
            ClaimType.PERCENTAGE: "value",
            ClaimType.CASE_COUNT: "case_count",
            ClaimType.REACTION: "reaction",
            ClaimType.COUNTRY: "country",
            ClaimType.DATE: "date",
            ClaimType.EVIDENCE_ID: "value",
            ClaimType.GENERAL_FACT: "value",
        }

        field = field_by_type.get(
            claim_type,
            "value",
        )

        # Use the typed field when it exists.
        if field in record and record[field] is not None:
            return record[field]

        # Otherwise use the generic value field.
        return record.get("value")

    def validate(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
    ) -> ClaimValidationResult:

        # ---------------------------------------------------------
        # Qualitative claims without explicit evidence references
        # ---------------------------------------------------------
        #
        # These are not automatically unsupported. The dedicated
        # grounding validators and the report-level evidence contract
        # determine whether such claims require deterministic evidence.
        #
        if not claim.evidence_ids:
            if claim.claim_type in {
                ClaimType.GENERAL_FACT,
            }:
                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.PASS,
                    reason=ValidationReason.VALID,
                    message=(
                        "No deterministic evidence reference was "
                        "required for this qualitative claim."
                    ),
                    evidence_ids=[],
                )

            return ClaimValidationResult(
                claim_id=claim.claim_id,
                status=ClaimValidationStatus.FLAG,
                reason=ValidationReason.UNSUPPORTED_CLAIM,
                message=(
                    "Claim has no evidence IDs and therefore cannot "
                    "be supported by the supplied evidence."
                ),
                evidence_ids=[],
            )

        # ---------------------------------------------------------
        # Evidence reference validation
        # ---------------------------------------------------------

        missing_ids = evidence_index.missing_ids(
            claim.evidence_ids
        )

        if missing_ids:
            return ClaimValidationResult(
                claim_id=claim.claim_id,
                status=ClaimValidationStatus.FLAG,
                reason=ValidationReason.EVIDENCE_NOT_FOUND,
                message=(
                    "Claim references evidence IDs that are missing "
                    f"from the supplied index: {missing_ids}"
                ),
                evidence_ids=list(
                    claim.evidence_ids
                ),
            )

        # ---------------------------------------------------------
        # Generic / typed evidence support
        # ---------------------------------------------------------

        for evidence_id in claim.evidence_ids:
            record = evidence_index.get(
                evidence_id
            )

            if isinstance(record, dict):
                typed_field_by_type = {
                    ClaimType.CASE_COUNT: "case_count",
                    ClaimType.REACTION: "reaction",
                    ClaimType.COUNTRY: "country",
                    ClaimType.DATE: "date",
                }
                typed_field = typed_field_by_type.get(
                    claim.claim_type
                )
                if (
                    typed_field is not None
                    and typed_field in record
                    and record[typed_field] is not None
                ):
                    # Typed evidence exists. The specialized validator
                    # is authoritative.
                    continue

            evidence_value = (
                self._get_evidence_value(
                    record,
                    claim.claim_type,
                )
            )

            # No comparable scalar field exists.
            #
            # Specialized validators may still be able to validate
            # this claim. Do not incorrectly flag it here.
            if evidence_value is None:
                continue

            claim_value = claim.value

            if claim_value is None:
                continue

            claim_numeric = (
                self._normalize_number(
                    claim_value
                )
            )

            evidence_numeric = (
                self._normalize_number(
                    evidence_value
                )
            )

            if (
                claim_numeric is not None
                and evidence_numeric is not None
            ):
                if abs(
                    claim_numeric
                    - evidence_numeric
                ) < 1e-9:
                    return ClaimValidationResult(
                        claim_id=claim.claim_id,
                        status=ClaimValidationStatus.PASS,
                        reason=ValidationReason.VALID,
                        message=(
                            "Claim value is supported "
                            "by evidence."
                        ),
                        evidence_ids=list(
                            claim.evidence_ids
                        ),
                    )

                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.FLAG,
                    reason=ValidationReason.UNSUPPORTED_CLAIM,
                    message=(
                        "Claim value does not match "
                        "the supplied evidence."
                    ),
                    evidence_ids=[
                        evidence_id
                    ],
                )

            claim_text = (
                self._normalize_text(
                    claim_value
                )
            )

            evidence_text = (
                self._normalize_text(
                    evidence_value
                )
            )

            if (
                claim_text is not None
                and evidence_text is not None
            ):
                if claim_text == evidence_text:
                    return ClaimValidationResult(
                        claim_id=claim.claim_id,
                        status=ClaimValidationStatus.PASS,
                        reason=ValidationReason.VALID,
                        message=(
                            "Claim text is supported "
                            "by evidence."
                        ),
                        evidence_ids=list(
                            claim.evidence_ids
                        ),
                    )

                return ClaimValidationResult(
                    claim_id=claim.claim_id,
                    status=ClaimValidationStatus.FLAG,
                    reason=ValidationReason.UNSUPPORTED_CLAIM,
                    message=(
                        "Claim text does not match "
                        "the supplied evidence."
                    ),
                    evidence_ids=[
                        evidence_id
                    ],
                )

        # The claim has valid evidence references, but no generic
        # comparable value. The specialized validator is responsible
        # for the typed claim.
        return ClaimValidationResult(
            claim_id=claim.claim_id,
            status=ClaimValidationStatus.PASS,
            reason=ValidationReason.VALID,
            message=(
                "Claim has valid evidence references; "
                "typed grounding is handled by the "
                "specialized validator."
            ),
            evidence_ids=list(
                claim.evidence_ids
            ),
        )


def validate_unsupported_claim(
    claim: Claim,
    evidence_index: EvidenceIndex,
) -> ClaimValidationResult:
    return UnsupportedClaimValidator().validate(
        claim,
        evidence_index,
    )
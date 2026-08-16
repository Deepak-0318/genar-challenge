from __future__ import annotations

from collections import defaultdict

from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReason,
)


class EvidenceConsistencyValidator:
    """Check for inconsistent use of the same evidence across claims."""

    @staticmethod
    def _normalize_number(value: object) -> float | None:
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
    def _normalize_text(value: object) -> str | None:
        if value is None:
            return None
        text = str(value).strip().lower()
        return " ".join(text.split()) or None

    def validate_many(
        self,
        claims: list[Claim],
        evidence_index: EvidenceIndex,
    ) -> list[ClaimValidationResult]:
        by_evidence: dict[str, list[Claim]] = defaultdict(list)
        for claim in claims:
            for evidence_id in claim.evidence_ids:
                if evidence_index.contains(evidence_id):
                    by_evidence[evidence_id].append(claim)

        results: list[ClaimValidationResult] = []
        for evidence_id, matching_claims in by_evidence.items():
            # A single claim cannot be internally inconsistent.
            if len(matching_claims) < 2:
                continue

            seen_numeric: dict[float, list[str]] = defaultdict(list)
            seen_text: dict[str, list[str]] = defaultdict(list)

            for claim in matching_claims:
                normalized_numeric = self._normalize_number(
                    claim.value
                )
                if normalized_numeric is not None:
                    seen_numeric[normalized_numeric].append(claim.claim_id)
                    continue

                normalized_text = self._normalize_text(
                    claim.value
                )
                if normalized_text is not None:
                    seen_text[normalized_text].append(claim.claim_id)

            conflicting_groups = []
            if len(seen_numeric) > 1:
                conflicting_groups.append(seen_numeric)
            if len(seen_text) > 1:
                conflicting_groups.append(seen_text)

            if not conflicting_groups:
                continue

            inconsistent_ids = sorted(
                {
                    claim_id
                    for groups in conflicting_groups
                    for claim_ids in groups.values()
                    for claim_id in claim_ids
                }
            )
            results.append(
                ClaimValidationResult(
                    claim_id=inconsistent_ids[0],
                    status=ClaimValidationStatus.FLAG,
                    reason=ValidationReason.INCONSISTENT_EVIDENCE,
                    message=(
                        "Inconsistent evidence: multiple conflicting "
                        "values were used for the same evidence ID "
                        f"{evidence_id}."
                    ),
                    evidence_ids=[evidence_id],
                )
            )

        return results


def validate_evidence_consistency(
    claims: list[Claim],
    evidence_index: EvidenceIndex,
) -> list[ClaimValidationResult]:
    return EvidenceConsistencyValidator().validate_many(claims, evidence_index)

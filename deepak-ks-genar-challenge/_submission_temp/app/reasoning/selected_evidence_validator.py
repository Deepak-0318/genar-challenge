from __future__ import annotations

from app.reasoning.models import ReasoningResult


class InvalidSelectedEvidenceError(ValueError):
    """
    Raised when the reasoning result selects evidence that was
    not supplied as candidate evidence for the current reasoning call.
    """


class SelectedEvidenceValidator:
    """
    Validates the selected evidence references produced by the
    reasoning layer.

    Contract:

        selected_evidence_ids ⊆ allowed_evidence_ids
    """

    def validate(
        self,
        reasoning: ReasoningResult,
        allowed_evidence_ids: set[str],
    ) -> ReasoningResult:
        """
        Validate selected evidence references.

        Returns the original reasoning object when validation succeeds.
        """

        selected_ids = set(
            reasoning.selected_evidence_ids
        )

        invalid_ids = (
            selected_ids
            - allowed_evidence_ids
        )

        if invalid_ids:
            invalid = sorted(invalid_ids)

            raise InvalidSelectedEvidenceError(
                "Reasoning selected evidence IDs that were "
                "not supplied as candidate evidence: "
                f"{invalid}"
            )

        return reasoning
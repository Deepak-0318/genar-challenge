from __future__ import annotations

from app.reasoning.models import ReasoningResult


class InvalidReviewFlagError(ValueError):
    """
    Raised when a review flag violates the reasoning
    traceability contract.
    """


class ReviewFlagValidator:
    """
    Validates human-review flags against the evidence available
    to the current reasoning operation.

    This validator does not decide whether human review is actually
    required. That decision belongs to the reasoning layer.

    It only verifies that review flags are structurally valid and
    traceable to the evidence supplied to the reasoning engine.
    """

    def validate(
        self,
        reasoning: ReasoningResult,
        allowed_evidence_ids: set[str],
    ) -> ReasoningResult:
        """
        Validate all review flags in a reasoning result.

        Parameters
        ----------
        reasoning:
            Structured reasoning produced by the reasoning layer.

        allowed_evidence_ids:
            Evidence IDs supplied to the current reasoning call.

        Returns
        -------
        ReasoningResult
            The original reasoning object when validation succeeds.

        Raises
        ------
        InvalidReviewFlagError
            If a review flag contains an invalid evidence reference
            or violates the review-flag contract.
        """

        for flag in reasoning.review_flags:
            self._validate_flag(
                flag=flag,
                allowed_evidence_ids=allowed_evidence_ids,
            )

        return reasoning

    @staticmethod
    def _validate_flag(
        *,
        flag,
        allowed_evidence_ids: set[str],
    ) -> None:
        """
        Validate one review flag.
        """

        if not flag.flag_id.strip():
            raise InvalidReviewFlagError(
                "Review flag ID cannot be empty."
            )

        if not flag.reason.strip():
            raise InvalidReviewFlagError(
                f"Review flag '{flag.flag_id}' "
                "must contain a reason."
            )

        if flag.severity is None:
            raise InvalidReviewFlagError(
                f"Review flag '{flag.flag_id}' "
                "must contain a severity."
            )

        invalid_ids = (
            set(flag.evidence_ids)
            - allowed_evidence_ids
        )

        if invalid_ids:
            invalid = sorted(invalid_ids)

            raise InvalidReviewFlagError(
                f"Review flag '{flag.flag_id}' "
                "references invalid evidence IDs: "
                f"{invalid}"
            )
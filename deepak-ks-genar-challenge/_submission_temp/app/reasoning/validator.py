from __future__ import annotations

from app.reasoning.models import ReasoningResult


class InvalidEvidenceReferenceError(ValueError):
    """
    Raised when reasoning references evidence that was not supplied
    to the current reasoning operation.
    """


def _validate_ids(
    evidence_ids: list[str],
    allowed_evidence_ids: set[str],
    location: str,
) -> None:
    """
    Validate a collection of evidence IDs.

    Raises:
        InvalidEvidenceReferenceError:
            If any evidence ID is not allowed.
    """

    invalid_ids = sorted(
        set(evidence_ids) - allowed_evidence_ids
    )

    if not invalid_ids:
        return

    formatted_ids = ", ".join(invalid_ids)

    raise InvalidEvidenceReferenceError(
        "Invalid evidence reference: "
        f"{formatted_ids}; "
        f"location={location}"
    )


def validate_reasoning_evidence(
    reasoning: ReasoningResult,
    allowed_evidence_ids: set[str],
) -> ReasoningResult:
    """
    Validate every evidence reference contained in a reasoning result.

    Validation is performed against the evidence IDs supplied to the
    current reasoning operation, not against the entire evidence
    catalogue.

    The ReasoningResult is returned unchanged when validation succeeds.
    """

    for observation in reasoning.observations:
        _validate_ids(
            observation.evidence_ids,
            allowed_evidence_ids,
            f"observation:{observation.observation_id}",
        )

    for interpretation in reasoning.interpretations:
        _validate_ids(
            interpretation.supporting_evidence_ids,
            allowed_evidence_ids,
            f"interpretation:{interpretation.interpretation_id}",
        )

    for limitation in reasoning.limitations:
        _validate_ids(
            limitation.evidence_ids,
            allowed_evidence_ids,
            f"limitation:{limitation.limitation_id}",
        )

    for review_flag in reasoning.review_flags:
        _validate_ids(
            review_flag.evidence_ids,
            allowed_evidence_ids,
            f"review_flag:{review_flag.flag_id}",
        )

    _validate_ids(
        reasoning.selected_evidence_ids,
        allowed_evidence_ids,
        "selected_evidence_ids",
    )

    return reasoning
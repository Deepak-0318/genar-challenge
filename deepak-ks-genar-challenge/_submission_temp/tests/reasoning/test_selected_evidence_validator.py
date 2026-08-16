import pytest

from app.reasoning.models import ReasoningResult
from app.reasoning.selected_evidence_validator import (
    InvalidSelectedEvidenceError,
    SelectedEvidenceValidator,
)


def make_reasoning(
    selected_evidence_ids=None,
):
    return ReasoningResult(
        section="reaction_profile",
        selected_evidence_ids=(
            selected_evidence_ids or []
        ),
    )


def test_valid_selected_evidence_passes():
    reasoning = make_reasoning(
        [
            "evidence_001",
            "evidence_002",
        ]
    )

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
            "evidence_002",
            "evidence_003",
        },
    )

    assert result is reasoning


def test_single_invalid_selected_evidence_is_rejected():
    reasoning = make_reasoning(
        [
            "evidence_001",
            "fake_evidence_999",
        ]
    )

    validator = SelectedEvidenceValidator()

    with pytest.raises(
        InvalidSelectedEvidenceError,
        match="fake_evidence_999",
    ):
        validator.validate(
            reasoning,
            {
                "evidence_001",
                "evidence_002",
            },
        )


def test_all_invalid_selected_evidence_is_rejected():
    reasoning = make_reasoning(
        [
            "fake_001",
            "fake_002",
        ]
    )

    validator = SelectedEvidenceValidator()

    with pytest.raises(
        InvalidSelectedEvidenceError,
        match="fake_001",
    ):
        validator.validate(
            reasoning,
            {
                "evidence_001",
                "evidence_002",
            },
        )


def test_empty_selection_is_valid():
    reasoning = make_reasoning([])

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_all_candidate_evidence_can_be_selected():
    reasoning = make_reasoning(
        [
            "evidence_001",
            "evidence_002",
            "evidence_003",
        ]
    )

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
            "evidence_002",
            "evidence_003",
        },
    )

    assert result is reasoning


def test_duplicate_selected_ids_are_allowed():
    reasoning = make_reasoning(
        [
            "evidence_001",
            "evidence_001",
            "evidence_002",
        ]
    )

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
            "evidence_002",
        },
    )

    assert result is reasoning


def test_error_lists_all_invalid_ids():
    reasoning = make_reasoning(
        [
            "evidence_001",
            "fake_001",
            "fake_002",
        ]
    )

    validator = SelectedEvidenceValidator()

    with pytest.raises(
        InvalidSelectedEvidenceError
    ) as exc_info:
        validator.validate(
            reasoning,
            {
                "evidence_001",
            },
        )

    message = str(exc_info.value)

    assert "fake_001" in message
    assert "fake_002" in message


def test_validator_does_not_modify_reasoning():
    reasoning = make_reasoning(
        [
            "evidence_001",
            "evidence_002",
        ]
    )

    before = reasoning.model_dump()

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
            "evidence_002",
        },
    )

    assert result is reasoning
    assert result.model_dump() == before


def test_selected_evidence_is_valid_against_exact_candidate_set():
    reasoning = make_reasoning(
        [
            "evidence_002",
        ]
    )

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_002",
        },
    )

    assert result.selected_evidence_ids == [
        "evidence_002"
    ]


def test_candidate_evidence_can_be_larger_than_selection():
    reasoning = make_reasoning(
        [
            "evidence_001",
        ]
    )

    validator = SelectedEvidenceValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
            "evidence_002",
            "evidence_003",
            "evidence_004",
        },
    )

    assert result is reasoning
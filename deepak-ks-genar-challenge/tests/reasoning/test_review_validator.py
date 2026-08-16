import pytest

from app.reasoning.models import (
    ReasoningResult,
    ReviewFlag,
    ReviewSeverity,
)
from app.reasoning.review_validator import (
    InvalidReviewFlagError,
    ReviewFlagValidator,
)


def make_reasoning(
    review_flags=None,
):
    return ReasoningResult(
        section="reaction_profile",
        review_flags=review_flags or [],
    )


def test_valid_review_flag_passes():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason=(
                    "The finding warrants human review."
                ),
                severity=ReviewSeverity.WARNING,
                evidence_ids=[
                    "evidence_001",
                ],
            )
        ]
    )

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_review_flag_without_evidence_is_allowed():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason=(
                    "The finding warrants human review."
                ),
                severity=ReviewSeverity.INFO,
                evidence_ids=[],
            )
        ]
    )

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_invalid_evidence_reference_is_rejected():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Human review is required.",
                severity=ReviewSeverity.HIGH,
                evidence_ids=[
                    "fake_evidence_999",
                ],
            )
        ]
    )

    validator = ReviewFlagValidator()

    with pytest.raises(
        InvalidReviewFlagError,
        match="fake_evidence_999",
    ):
        validator.validate(
            reasoning,
            {
                "evidence_001",
            },
        )


def test_mixed_valid_and_invalid_evidence_is_rejected():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Human review is required.",
                severity=ReviewSeverity.HIGH,
                evidence_ids=[
                    "evidence_001",
                    "fake_evidence_999",
                ],
            )
        ]
    )

    validator = ReviewFlagValidator()

    with pytest.raises(
        InvalidReviewFlagError,
        match="fake_evidence_999",
    ):
        validator.validate(
            reasoning,
            {
                "evidence_001",
            },
        )


def test_info_severity_is_valid():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Additional review may be useful.",
                severity=ReviewSeverity.INFO,
                evidence_ids=[
                    "evidence_001",
                ],
            )
        ]
    )

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_warning_severity_is_valid():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Finding requires review.",
                severity=ReviewSeverity.WARNING,
                evidence_ids=[
                    "evidence_001",
                ],
            )
        ]
    )

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_high_severity_is_valid():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Finding requires urgent review.",
                severity=ReviewSeverity.HIGH,
                evidence_ids=[
                    "evidence_001",
                ],
            )
        ]
    )

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_multiple_review_flags_are_validated():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="First finding requires review.",
                severity=ReviewSeverity.INFO,
                evidence_ids=[
                    "evidence_001",
                ],
            ),
            ReviewFlag(
                flag_id="review_002",
                reason="Second finding requires review.",
                severity=ReviewSeverity.WARNING,
                evidence_ids=[
                    "evidence_002",
                ],
            ),
        ]
    )

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
            "evidence_002",
        },
    )

    assert result is reasoning


def test_empty_review_flags_pass():
    reasoning = make_reasoning()

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning


def test_validator_does_not_modify_reasoning():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Finding requires review.",
                severity=ReviewSeverity.WARNING,
                evidence_ids=[
                    "evidence_001",
                ],
            )
        ]
    )

    before = reasoning.model_dump()

    validator = ReviewFlagValidator()

    result = validator.validate(
        reasoning,
        {
            "evidence_001",
        },
    )

    assert result is reasoning
    assert result.model_dump() == before
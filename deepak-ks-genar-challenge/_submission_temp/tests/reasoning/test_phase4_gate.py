from __future__ import annotations

import pytest

from app.reasoning.models import (
    Confidence,
    InferenceLevel,
    Interpretation,
    Limitation,
    Observation,
    ReasoningResult,
    ReviewFlag,
    ReviewSeverity,
)

from app.reasoning.validator import (
    InvalidEvidenceReferenceError,
    validate_reasoning_evidence,
)

from app.reasoning.review_validator import (
    InvalidReviewFlagError,
    ReviewFlagValidator,
)

from app.reasoning.selected_evidence_validator import (
    InvalidSelectedEvidenceError,
    SelectedEvidenceValidator,
)

from app.reasoning.inference_guard import (
    UnsupportedInferenceError,
    UnsupportedInferenceGuard,
)


EVIDENCE_ID = (
    "reaction_frequency:reaction:"
    "case_count:acute_kidney_injury"
)

ALLOWED_EVIDENCE_IDS = {
    EVIDENCE_ID,
}


def make_valid_reasoning() -> ReasoningResult:
    return ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_001",
                statement=(
                    "Acute kidney injury was "
                    "reported in 80 cases."
                ),
                evidence_ids=[
                    EVIDENCE_ID
                ],
                confidence=Confidence.HIGH,
            )
        ],
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "Acute kidney injury was among "
                    "the reported reactions."
                ),
                supporting_evidence_ids=[
                    EVIDENCE_ID
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ],
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement=(
                    "The reported cases do not "
                    "establish incidence."
                ),
                evidence_ids=[
                    EVIDENCE_ID
                ],
            )
        ],
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason=(
                    "Human review may be appropriate "
                    "for the reported reaction profile."
                ),
                severity=ReviewSeverity.INFO,
                evidence_ids=[
                    EVIDENCE_ID
                ],
            )
        ],
        selected_evidence_ids=[
            EVIDENCE_ID
        ],
    )


def test_phase4_valid_reasoning_passes_all_gates():
    reasoning = make_valid_reasoning()

    # Gate 1:
    # Every evidence reference must exist.
    result = validate_reasoning_evidence(
        reasoning,
        ALLOWED_EVIDENCE_IDS,
    )

    assert result == reasoning

    # Gate 2:
    # Selected evidence must exist.
    result = SelectedEvidenceValidator().validate(
        reasoning,
        ALLOWED_EVIDENCE_IDS,
    )

    assert result == reasoning

    # Gate 3:
    # Human-review flags must be structurally valid
    # and traceable.
    result = ReviewFlagValidator().validate(
        reasoning,
        ALLOWED_EVIDENCE_IDS,
    )

    assert result == reasoning

    # Gate 4:
    # Unsupported inference must be rejected.
    result = UnsupportedInferenceGuard().validate(
        reasoning
    )

    assert result == reasoning


def test_phase4_rejects_unknown_observation_evidence():
    reasoning = make_valid_reasoning()

    reasoning.observations[0].evidence_ids = [
        "unknown_evidence"
    ]

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="Invalid evidence reference",
    ):
        validate_reasoning_evidence(
            reasoning,
            ALLOWED_EVIDENCE_IDS,
        )


def test_phase4_rejects_unknown_interpretation_evidence():
    reasoning = make_valid_reasoning()

    reasoning.interpretations[
        0
    ].supporting_evidence_ids = [
        "unknown_evidence"
    ]

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="Invalid evidence reference",
    ):
        validate_reasoning_evidence(
            reasoning,
            ALLOWED_EVIDENCE_IDS,
        )


def test_phase4_rejects_unknown_limitation_evidence():
    reasoning = make_valid_reasoning()

    reasoning.limitations[0].evidence_ids = [
        "unknown_evidence"
    ]

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="Invalid evidence reference",
    ):
        validate_reasoning_evidence(
            reasoning,
            ALLOWED_EVIDENCE_IDS,
        )


def test_phase4_rejects_unknown_review_flag_evidence():
    reasoning = make_valid_reasoning()

    reasoning.review_flags[0].evidence_ids = [
        "unknown_evidence"
    ]

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="Invalid evidence reference",
    ):
        validate_reasoning_evidence(
            reasoning,
            ALLOWED_EVIDENCE_IDS,
        )


def test_phase4_rejects_unknown_selected_evidence():
    reasoning = make_valid_reasoning()

    reasoning.selected_evidence_ids = [
        "unknown_evidence"
    ]

    with pytest.raises(
        InvalidSelectedEvidenceError,
        match="not supplied as candidate evidence",
    ):
        SelectedEvidenceValidator().validate(
            reasoning,
            ALLOWED_EVIDENCE_IDS,
        )


def test_phase4_rejects_invalid_review_flag():
    reasoning = make_valid_reasoning()

    reasoning.review_flags[0].reason = ""

    with pytest.raises(
        InvalidReviewFlagError,
        match="must contain a reason",
    ):
        ReviewFlagValidator().validate(
            reasoning,
            ALLOWED_EVIDENCE_IDS,
        )


def test_phase4_rejects_causal_interpretation():
    reasoning = make_valid_reasoning()

    reasoning.interpretations[0].statement = (
        "The drug caused acute kidney injury."
    )

    with pytest.raises(
        UnsupportedInferenceError,
        match="causality",
    ):
        UnsupportedInferenceGuard().validate(
            reasoning
        )


def test_phase4_accepts_explicit_incidence_limitation():
    reasoning = make_valid_reasoning()

    reasoning.interpretations.clear()

    reasoning.limitations = [
        Limitation(
            limitation_id="lim_002",
            statement=(
                "The reported cases do not "
                "establish incidence or prevalence."
            ),
            evidence_ids=[
                EVIDENCE_ID
            ],
        )
    ]

    result = UnsupportedInferenceGuard().validate(
        reasoning
    )

    assert result == reasoning


def test_phase4_review_flags_remain_traceable():
    reasoning = make_valid_reasoning()

    result = ReviewFlagValidator().validate(
        reasoning,
        ALLOWED_EVIDENCE_IDS,
    )

    assert (
        result.review_flags[0].evidence_ids
        == [EVIDENCE_ID]
    )


def test_phase4_selected_evidence_is_subset():
    reasoning = make_valid_reasoning()

    result = SelectedEvidenceValidator().validate(
        reasoning,
        ALLOWED_EVIDENCE_IDS,
    )

    assert set(
        result.selected_evidence_ids
    ).issubset(
        ALLOWED_EVIDENCE_IDS
    )
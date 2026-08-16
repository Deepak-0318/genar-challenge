import pytest

from app.reasoning.inference_guard import (
    UnsupportedInferenceError,
    UnsupportedInferenceGuard,
)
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


def make_reasoning(
    *,
    observations=None,
    interpretations=None,
    limitations=None,
    review_flags=None,
):
    return ReasoningResult(
        section="reaction_profile",
        observations=observations or [],
        interpretations=interpretations or [],
        limitations=limitations or [],
        review_flags=review_flags or [],
        selected_evidence_ids=[],
    )


def test_valid_descriptive_observation_passes():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement=(
                    "Acute kidney injury was reported "
                    "in 80 cases."
                ),
                evidence_ids=["evidence_001"],
                confidence=Confidence.HIGH,
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning


def test_causal_claim_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The drug caused acute kidney injury."
                ),
                supporting_evidence_ids=[
                    "evidence_001"
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="causality",
    ):
        guard.validate(reasoning)


def test_incidence_claim_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The incidence of acute kidney "
                    "injury was 7.8%."
                ),
                supporting_evidence_ids=[
                    "evidence_001"
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="incidence",
    ):
        guard.validate(reasoning)


def test_prevalence_claim_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The prevalence of the reaction "
                    "was high."
                ),
                supporting_evidence_ids=[
                    "evidence_001"
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="prevalence",
    ):
        guard.validate(reasoning)


def test_population_risk_claim_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The treatment is associated with "
                    "an increased risk of the reaction."
                ),
                supporting_evidence_ids=[
                    "evidence_001"
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="population risk",
    ):
        guard.validate(reasoning)


def test_relative_risk_claim_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The relative risk was higher "
                    "for this reaction."
                ),
                supporting_evidence_ids=[
                    "evidence_001"
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="relative risk",
    ):
        guard.validate(reasoning)


def test_valid_causality_limitation_is_allowed():
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement=(
                    "The dataset does not establish "
                    "causality."
                ),
                evidence_ids=["evidence_001"],
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning


def test_valid_incidence_limitation_is_allowed():
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement=(
                    "The reported cases do not establish "
                    "incidence."
                ),
                evidence_ids=["evidence_001"],
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning


def test_review_flag_is_checked():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason=(
                    "Human review is needed because "
                    "the treatment caused the reaction."
                ),
                severity=ReviewSeverity.HIGH,
                evidence_ids=["evidence_001"],
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="causality",
    ):
        guard.validate(reasoning)


def test_guard_does_not_modify_reasoning():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement="80 cases were reported.",
                evidence_ids=["evidence_001"],
                confidence=Confidence.HIGH,
            )
        ]
    )

    before = reasoning.model_dump()

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning
    assert result.model_dump() == before
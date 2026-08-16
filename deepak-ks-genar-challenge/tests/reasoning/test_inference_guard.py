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


def test_valid_does_not_permit_incidence_or_prevalence_limitation_is_allowed():
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_no_clinical_context",
                statement=(
                    "The available evidence does not permit determination "
                    "of incidence or prevalence."
                ),
                evidence_ids=["evidence_001"],
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning


def test_valid_lacks_denominator_limitation_is_allowed():
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_no_exposure_data",
                statement=(
                    "The dataset lacks denominator data regarding total patient "
                    "exposure or population size per country, which prevents "
                    "any estimation of geographic incidence, prevalence, or "
                    "relative risk."
                ),
                evidence_ids=["evidence_001"],
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning


@pytest.mark.parametrize(
    "statement",
    [
        "The available data do not permit estimation of incidence.",
        (
            "The dataset lacks denominator data and therefore cannot "
            "establish prevalence."
        ),
        "It is not possible to infer population risk from the available data.",
        "The available evidence is insufficient to determine relative risk.",
        "The data do not establish causality.",
        (
            "The available data cannot establish incidence, prevalence, "
            "relative risk, or causality."
        ),
    ],
)
def test_limitation_statements_that_refer_to_prohibited_concepts_are_allowed(
    statement: str,
):
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_allowed_statement",
                statement=statement,
                evidence_ids=["evidence_001"],
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    result = guard.validate(reasoning)

    assert result is reasoning


@pytest.mark.parametrize(
    "statement",
    [
        "The data show increased incidence and increased risk.",
        "The drug caused the reported events.",
    ],
)
def test_positive_unsupported_claims_are_rejected(
    statement: str,
):
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=statement,
                supporting_evidence_ids=["evidence_001"],
                inference_level=InferenceLevel.INTERPRETATION,
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(UnsupportedInferenceError):
        guard.validate(reasoning)


@pytest.mark.parametrize(
    "statement",
    [
        "The incidence was higher in Country A.",
        "The prevalence was 20%.",
        "The population had increased risk.",
        "The drug caused the reported reactions.",
    ],
)
def test_unsupported_positive_assertions_are_rejected(
    statement: str,
):
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=statement,
                supporting_evidence_ids=["evidence_001"],
                inference_level=InferenceLevel.INTERPRETATION,
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(UnsupportedInferenceError):
        guard.validate(reasoning)


def test_unsupported_incidence_claim_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The incidence was higher in this population."
                ),
                supporting_evidence_ids=["evidence_001"],
                inference_level=InferenceLevel.INTERPRETATION,
            )
        ]
    )

    guard = UnsupportedInferenceGuard()

    with pytest.raises(
        UnsupportedInferenceError,
        match="incidence",
    ):
        guard.validate(reasoning)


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
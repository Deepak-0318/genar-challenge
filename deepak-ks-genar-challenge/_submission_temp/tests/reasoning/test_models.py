import pytest
from pydantic import ValidationError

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


def test_observation_model():
    observation = Observation(
        observation_id="obs_001",
        statement=(
            "Acute kidney injury was reported in "
            "80 cases."
        ),
        evidence_ids=[
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury"
        ],
        confidence=Confidence.HIGH,
    )

    assert observation.observation_id == "obs_001"
    assert len(observation.evidence_ids) == 1


def test_interpretation_model():
    interpretation = Interpretation(
        interpretation_id="int_001",
        statement=(
            "Acute kidney injury is among the more "
            "frequently reported reactions in this dataset."
        ),
        supporting_evidence_ids=[
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury"
        ],
        inference_level=InferenceLevel.INTERPRETATION,
    )

    assert interpretation.inference_level == (
        InferenceLevel.INTERPRETATION
    )


def test_limitation_model():
    limitation = Limitation(
        limitation_id="lim_001",
        statement=(
            "The available data describe reported cases "
            "and do not establish incidence."
        ),
    )

    assert limitation.evidence_ids == []


def test_review_flag_model():
    flag = ReviewFlag(
        flag_id="review_001",
        reason="Potentially important serious reaction.",
        severity=ReviewSeverity.WARNING,
        evidence_ids=[
            "serious_reaction_frequency:reaction:"
            "serious_case_count:acute_kidney_injury"
        ],
    )

    assert flag.severity == ReviewSeverity.WARNING


def test_reasoning_result():
    result = ReasoningResult(
        section="reaction_profile",
        observations=[],
        interpretations=[],
        limitations=[],
        review_flags=[],
        selected_evidence_ids=[],
    )

    assert result.section == "reaction_profile"


def test_extra_fields_are_rejected():
    with pytest.raises(ValidationError):
        Observation(
            observation_id="obs_001",
            statement="Test observation.",
            evidence_ids=["evidence_001"],
            confidence=Confidence.HIGH,
            unsupported_field="should fail",
        )
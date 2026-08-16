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


VALID_ID_1 = "evidence_001"
VALID_ID_2 = "evidence_002"


def make_reasoning(
    *,
    observations=None,
    interpretations=None,
    limitations=None,
    review_flags=None,
    selected_evidence_ids=None,
):
    return ReasoningResult(
        section="reaction_profile",
        observations=observations or [],
        interpretations=interpretations or [],
        limitations=limitations or [],
        review_flags=review_flags or [],
        selected_evidence_ids=(
            selected_evidence_ids or []
        ),
    )


def test_valid_evidence_references_pass():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement="A finding was observed.",
                evidence_ids=[VALID_ID_1],
                confidence=Confidence.HIGH,
            )
        ],
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement="The finding may be relevant.",
                supporting_evidence_ids=[
                    VALID_ID_1
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ],
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement="The dataset does not establish causality.",
                evidence_ids=[VALID_ID_1],
            )
        ],
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Requires human review.",
                severity=ReviewSeverity.WARNING,
                evidence_ids=[VALID_ID_1],
            )
        ],
        selected_evidence_ids=[VALID_ID_1],
    )

    result = validate_reasoning_evidence(
        reasoning,
        {VALID_ID_1},
    )

    assert result is reasoning


def test_invalid_observation_evidence_is_rejected():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement="A finding was observed.",
                evidence_ids=["fake_001"],
                confidence=Confidence.HIGH,
            )
        ]
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="fake_001",
    ):
        validate_reasoning_evidence(
            reasoning,
            {VALID_ID_1},
        )


def test_invalid_interpretation_evidence_is_rejected():
    reasoning = make_reasoning(
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement="An interpretation.",
                supporting_evidence_ids=[
                    "fake_002"
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ]
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="fake_002",
    ):
        validate_reasoning_evidence(
            reasoning,
            {VALID_ID_1},
        )


def test_invalid_limitation_evidence_is_rejected():
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement="A limitation.",
                evidence_ids=["fake_003"],
            )
        ]
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="fake_003",
    ):
        validate_reasoning_evidence(
            reasoning,
            {VALID_ID_1},
        )


def test_invalid_review_flag_evidence_is_rejected():
    reasoning = make_reasoning(
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Human review required.",
                severity=ReviewSeverity.WARNING,
                evidence_ids=["fake_004"],
            )
        ]
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="fake_004",
    ):
        validate_reasoning_evidence(
            reasoning,
            {VALID_ID_1},
        )


def test_invalid_selected_evidence_is_rejected():
    reasoning = make_reasoning(
        selected_evidence_ids=["fake_005"]
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="fake_005",
    ):
        validate_reasoning_evidence(
            reasoning,
            {VALID_ID_1},
        )


def test_multiple_invalid_ids_are_reported_deterministically():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement="A finding.",
                evidence_ids=[
                    "fake_003",
                    "fake_001",
                    "fake_002",
                ],
                confidence=Confidence.MEDIUM,
            )
        ]
    )

    with pytest.raises(
        InvalidEvidenceReferenceError
    ) as exc_info:
        validate_reasoning_evidence(
            reasoning,
            {VALID_ID_1},
        )

    message = str(exc_info.value)

    assert (
        "fake_001, fake_002, fake_003"
        in message
    )
    assert (
        "location=observation:obs_001"
        in message
    )


def test_empty_reference_lists_are_allowed():
    reasoning = make_reasoning(
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement="A general limitation.",
                evidence_ids=[],
            )
        ],
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="General human review.",
                severity=ReviewSeverity.INFO,
                evidence_ids=[],
            )
        ],
        selected_evidence_ids=[],
    )

    result = validate_reasoning_evidence(
        reasoning,
        {VALID_ID_1},
    )

    assert result is reasoning


def test_duplicate_valid_ids_do_not_fail():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement="A finding.",
                evidence_ids=[
                    VALID_ID_1,
                    VALID_ID_1,
                    VALID_ID_2,
                ],
                confidence=Confidence.HIGH,
            )
        ],
        selected_evidence_ids=[
            VALID_ID_1,
            VALID_ID_1,
        ],
    )

    result = validate_reasoning_evidence(
        reasoning,
        {VALID_ID_1, VALID_ID_2},
    )

    assert result is reasoning


def test_validation_does_not_modify_reasoning():
    reasoning = make_reasoning(
        observations=[
            Observation(
                observation_id="obs_001",
                statement="A finding.",
                evidence_ids=[VALID_ID_1],
                confidence=Confidence.HIGH,
            )
        ],
        selected_evidence_ids=[VALID_ID_1],
    )

    before = reasoning.model_dump(
        mode="python"
    )

    result = validate_reasoning_evidence(
        reasoning,
        {VALID_ID_1},
    )

    after = result.model_dump(
        mode="python"
    )

    assert before == after
    assert result is reasoning
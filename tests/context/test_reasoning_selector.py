from __future__ import annotations

import pytest

from app.context.reasoning_selector import (
    collect_reasoning_evidence_ids,
    select_reasoning_types,
    select_section_reasoning,
    select_section_reasoning_objects,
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


REACTION_EVIDENCE = (
    "reaction_frequency:reaction:"
    "case_count:acute_kidney_injury"
)

COUNTRY_EVIDENCE = (
    "country_distribution:country:"
    "case_count:united_states"
)


def make_reaction_reasoning() -> ReasoningResult:
    return ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_reaction",
                statement=(
                    "Acute kidney injury was "
                    "reported in 80 cases."
                ),
                evidence_ids=[
                    REACTION_EVIDENCE
                ],
                confidence=Confidence.HIGH,
            )
        ],
        interpretations=[
            Interpretation(
                interpretation_id="int_reaction",
                statement=(
                    "Acute kidney injury was among "
                    "the reported reactions."
                ),
                supporting_evidence_ids=[
                    REACTION_EVIDENCE
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ],
        limitations=[
            Limitation(
                limitation_id="lim_reaction",
                statement=(
                    "Reported cases do not "
                    "establish incidence."
                ),
                evidence_ids=[
                    REACTION_EVIDENCE
                ],
            )
        ],
        review_flags=[
            ReviewFlag(
                flag_id="review_reaction",
                reason=(
                    "Human review may be appropriate."
                ),
                severity=ReviewSeverity.INFO,
                evidence_ids=[
                    REACTION_EVIDENCE
                ],
            )
        ],
        selected_evidence_ids=[
            REACTION_EVIDENCE
        ],
    )


def make_country_reasoning() -> ReasoningResult:
    return ReasoningResult(
        section="geographic_distribution",
        observations=[
            Observation(
                observation_id="obs_country",
                statement=(
                    "The United States contributed "
                    "300 reported cases."
                ),
                evidence_ids=[
                    COUNTRY_EVIDENCE
                ],
                confidence=Confidence.HIGH,
            )
        ],
        interpretations=[],
        limitations=[],
        review_flags=[],
        selected_evidence_ids=[
            COUNTRY_EVIDENCE
        ],
    )


@pytest.fixture
def reasoning_results() -> tuple[ReasoningResult, ...]:
    return (
        make_reaction_reasoning(),
        make_country_reasoning(),
    )


def test_select_section_reasoning_returns_matching_section(
    reasoning_results,
):
    selected = select_section_reasoning(
        "reaction_profile",
        reasoning_results,
    )

    assert len(selected) == 1
    assert selected[0].section == "reaction_profile"


def test_select_section_reasoning_excludes_other_sections(
    reasoning_results,
):
    selected = select_section_reasoning(
        "reaction_profile",
        reasoning_results,
    )

    assert all(
        reasoning.section == "reaction_profile"
        for reasoning in selected
    )


def test_select_section_reasoning_returns_empty_for_no_match(
    reasoning_results,
):
    selected = select_section_reasoning(
        "temporal_trends",
        reasoning_results,
    )

    assert selected == ()


def test_select_reasoning_types_for_reaction_profile():
    reasoning = make_reaction_reasoning()

    selected = select_reasoning_types(
        reasoning,
        "reaction_profile",
    )

    assert set(selected.keys()) == {
        "observations",
        "interpretations",
        "limitations",
        "review_flags",
    }

    assert len(selected["observations"]) == 1
    assert len(selected["interpretations"]) == 1
    assert len(selected["limitations"]) == 1
    assert len(selected["review_flags"]) == 1


def test_select_reasoning_types_respects_section_configuration():
    reasoning = make_reaction_reasoning()

    selected = select_reasoning_types(
        reasoning,
        "case_overview",
    )

    # case_overview allows observation and interpretation,
    # but not limitation/review.
    assert set(selected.keys()) == {
        "observations",
        "interpretations",
    }


def test_select_reasoning_types_does_not_modify_reasoning():
    reasoning = make_reaction_reasoning()

    original_observations = tuple(
        reasoning.observations
    )
    original_interpretations = tuple(
        reasoning.interpretations
    )

    select_reasoning_types(
        reasoning,
        "reaction_profile",
    )

    assert tuple(
        reasoning.observations
    ) == original_observations

    assert tuple(
        reasoning.interpretations
    ) == original_interpretations


def test_select_section_reasoning_objects(
    reasoning_results,
):
    selected = select_section_reasoning_objects(
        "reaction_profile",
        reasoning_results,
    )

    assert len(selected) == 1

    result = selected[0]

    assert len(result["observations"]) == 1
    assert len(result["interpretations"]) == 1
    assert len(result["limitations"]) == 1
    assert len(result["review_flags"]) == 1


def test_collect_reasoning_evidence_ids():
    reasoning = make_reaction_reasoning()

    evidence_ids = collect_reasoning_evidence_ids(
        (reasoning,)
    )

    assert evidence_ids == (
        REACTION_EVIDENCE,
    )


def test_collect_reasoning_evidence_ids_are_unique():
    reasoning = make_reaction_reasoning()

    reasoning.observations[0].evidence_ids = [
        REACTION_EVIDENCE,
        REACTION_EVIDENCE,
    ]

    evidence_ids = collect_reasoning_evidence_ids(
        (reasoning,)
    )

    assert evidence_ids == (
        REACTION_EVIDENCE,
    )


def test_collect_reasoning_evidence_ids_preserves_first_seen_order():
    reaction = make_reaction_reasoning()
    country = make_country_reasoning()

    evidence_ids = collect_reasoning_evidence_ids(
        (
            reaction,
            country,
        )
    )

    assert evidence_ids == (
        REACTION_EVIDENCE,
        COUNTRY_EVIDENCE,
    )


def test_collects_evidence_from_all_reasoning_types():
    reasoning = make_reaction_reasoning()

    extra_evidence = "evidence_extra"

    reasoning.limitations[0].evidence_ids.append(
        extra_evidence
    )

    evidence_ids = collect_reasoning_evidence_ids(
        (reasoning,)
    )

    assert evidence_ids == (
        REACTION_EVIDENCE,
        extra_evidence,
    )


def test_unknown_section_is_rejected(
    reasoning_results,
):
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        select_section_reasoning(
            "does_not_exist",
            reasoning_results,
        )
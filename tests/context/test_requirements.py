from __future__ import annotations

import pytest

from app.context.requirements import (
    get_allowed_evidence_scopes,
    get_allowed_reasoning_types,
    get_required_analysis_ids,
    get_required_requirements,
    get_requirement,
    get_section_requirements,
)


def test_get_section_requirements():
    requirements = get_section_requirements(
        "reaction_profile"
    )

    assert len(requirements) == 2

    assert [
        requirement.requirement_id
        for requirement in requirements
    ] == [
        "reaction_frequency",
        "serious_reaction_frequency",
    ]


def test_get_required_requirements():
    requirements = get_required_requirements(
        "reaction_profile"
    )

    assert len(requirements) == 2

    assert all(
        requirement.required
        for requirement in requirements
    )


def test_get_required_analysis_ids():
    analysis_ids = get_required_analysis_ids(
        "reaction_profile"
    )

    assert analysis_ids == (
        "reaction_frequency",
        "serious_reaction_frequency",
    )


def test_get_required_analysis_ids_are_unique():
    analysis_ids = get_required_analysis_ids(
        "seriousness_profile"
    )

    assert len(analysis_ids) == len(
        set(analysis_ids)
    )

    assert analysis_ids == (
        "seriousness_distribution",
        "seriousness_flags",
        "seriousness_by_age_group",
        "seriousness_by_sex",
        "seriousness_by_country",
    )


def test_get_allowed_evidence_scopes():
    scopes = get_allowed_evidence_scopes(
        "patient_demographics"
    )

    assert scopes == (
        "age_group",
        "case",
        "sex",
    )


def test_get_allowed_reasoning_types():
    reasoning_types = get_allowed_reasoning_types(
        "reaction_profile"
    )

    assert reasoning_types == (
        "observation",
        "interpretation",
        "limitation",
        "review",
    )


def test_get_allowed_reasoning_types_are_unique():
    reasoning_types = get_allowed_reasoning_types(
        "seriousness_profile"
    )

    assert len(reasoning_types) == len(
        set(reasoning_types)
    )


def test_get_specific_requirement():
    requirement = get_requirement(
        "reaction_profile",
        "reaction_frequency",
    )

    assert (
        requirement.requirement_id
        == "reaction_frequency"
    )

    assert requirement.analysis_ids == [
        "reaction_frequency"
    ]

    assert requirement.evidence_scopes == [
        "reaction"
    ]


def test_get_unknown_requirement():
    with pytest.raises(
        KeyError,
        match="Unknown requirement",
    ):
        get_requirement(
            "reaction_profile",
            "does_not_exist",
        )


def test_unknown_section_is_propagated():
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        get_section_requirements(
            "does_not_exist"
        )


def test_case_overview_requirements():
    analysis_ids = get_required_analysis_ids(
        "case_overview"
    )

    assert analysis_ids == (
        "case_count",
        "case_structure",
    )


def test_temporal_requirements():
    analysis_ids = get_required_analysis_ids(
        "temporal_trends"
    )

    assert analysis_ids == (
        "monthly_case_frequency",
    )


def test_expedited_case_requirements():
    analysis_ids = get_required_analysis_ids(
        "expedited_cases"
    )

    assert analysis_ids == (
        "expedite_distribution",
        "expedite_by_seriousness",
    )
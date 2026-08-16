from __future__ import annotations

import pytest

from app.context.sections import (
    SECTION_CONFIGS,
    get_section_config,
    list_section_ids,
)


EXPECTED_SECTIONS = {
    "case_overview",
    "patient_demographics",
    "seriousness_profile",
    "reaction_profile",
    "outcome_profile",
    "geographic_distribution",
    "temporal_trends",
    "expedited_cases",
}


def test_all_expected_sections_are_registered():
    assert set(
        list_section_ids()
    ) == EXPECTED_SECTIONS


@pytest.mark.parametrize(
    "section_id",
    sorted(EXPECTED_SECTIONS),
)
def test_registered_section_has_valid_config(
    section_id: str,
):
    config = get_section_config(
        section_id
    )

    assert config.section_id == section_id
    assert config.title
    assert config.description
    assert config.prompt_version == "1.0"
    assert config.config_version == "1.0"
    assert config.requirements


def test_reaction_profile_requirements():
    config = get_section_config(
        "reaction_profile"
    )

    analysis_ids = {
        analysis_id
        for requirement in config.requirements
        for analysis_id in requirement.analysis_ids
    }

    assert analysis_ids == {
        "reaction_frequency",
        "serious_reaction_frequency",
    }


def test_patient_demographics_requirements():
    config = get_section_config(
        "patient_demographics"
    )

    analysis_ids = {
        analysis_id
        for requirement in config.requirements
        for analysis_id in requirement.analysis_ids
    }

    assert analysis_ids == {
        "age_group_distribution",
        "age_availability",
        "sex_distribution",
    }


def test_seriousness_profile_requirements():
    config = get_section_config(
        "seriousness_profile"
    )

    analysis_ids = {
        analysis_id
        for requirement in config.requirements
        for analysis_id in requirement.analysis_ids
    }

    assert analysis_ids == {
        "seriousness_distribution",
        "seriousness_flags",
        "seriousness_by_age_group",
        "seriousness_by_sex",
        "seriousness_by_country",
    }


def test_temporal_section_uses_only_temporal_analysis():
    config = get_section_config(
        "temporal_trends"
    )

    analysis_ids = {
        analysis_id
        for requirement in config.requirements
        for analysis_id in requirement.analysis_ids
    }

    assert analysis_ids == {
        "monthly_case_frequency"
    }


def test_unknown_section_is_rejected():
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        get_section_config(
            "does_not_exist"
        )


def test_section_registry_returns_same_configuration():
    config_from_registry = (
        SECTION_CONFIGS["reaction_profile"]
    )

    config_from_function = (
        get_section_config("reaction_profile")
    )

    assert (
        config_from_registry
        == config_from_function
    )


def test_requirements_have_unique_ids():
    for config in SECTION_CONFIGS.values():
        requirement_ids = [
            requirement.requirement_id
            for requirement in config.requirements
        ]

        assert len(requirement_ids) == len(
            set(requirement_ids)
        )


def test_requirements_reference_known_analysis_ids():
    known_analysis_ids = {
        "case_count",
        "case_structure",
        "seriousness_distribution",
        "seriousness_flags",
        "expedite_distribution",
        "age_group_distribution",
        "age_availability",
        "sex_distribution",
        "country_distribution",
        "reaction_frequency",
        "serious_reaction_frequency",
        "outcome_frequency",
        "monthly_case_frequency",
        "seriousness_by_age_group",
        "seriousness_by_sex",
        "seriousness_by_country",
        "expedite_by_seriousness",
    }

    for config in SECTION_CONFIGS.values():
        for requirement in config.requirements:
            assert set(
                requirement.analysis_ids
            ).issubset(
                known_analysis_ids
            )
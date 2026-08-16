import pytest

from app.generate_report import CONTEXT_SECTION_MAP
from app.reasoning.sections import (
    REASONING_SECTIONS,
    get_allowed_analysis_ids,
    get_reasoning_section,
)


def test_all_expected_sections_exist():
    expected = {
        "case_overview",
        "seriousness",
        "expedited_cases",
        "demographics",
        "geographic_distribution",
        "reaction_profile",
        "outcomes",
        "reporting_trends",
    }

    assert set(REASONING_SECTIONS) == expected


def test_case_overview_analyses():
    assert get_allowed_analysis_ids(
        "case_overview"
    ) == (
        "case_count",
        "case_structure",
    )


def test_reaction_profile_analyses():
    assert get_allowed_analysis_ids(
        "reaction_profile"
    ) == (
        "reaction_frequency",
        "serious_reaction_frequency",
    )


def test_context_section_map_uses_registered_reasoning_sections():
    assert set(CONTEXT_SECTION_MAP.values()).issubset(REASONING_SECTIONS)


def test_unknown_section_is_rejected():
    with pytest.raises(KeyError):
        get_reasoning_section("unknown_section")


def test_every_registered_analysis_is_mapped():
    # The metadata registry is the authoritative source for
    # deterministic analysis IDs.
    from app.evidence.metadata import ANALYSIS_METADATA

    registered_ids = set(ANALYSIS_METADATA)

    mapped_ids = {
        analysis_id
        for section in REASONING_SECTIONS.values()
        for analysis_id in section.allowed_analysis_ids
    }

    assert mapped_ids == registered_ids
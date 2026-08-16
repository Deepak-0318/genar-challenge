import pytest

from app.reporting.sections import (
    REPORT_SECTIONS,
    get_report_section,
    get_report_sections,
)


EXPECTED_SECTION_IDS = (
    "reporting_period",
    "narrative_summary_analysis",
    "summary_analysis_cases",
    "reaction_adverse_event_analysis",
    "serious_cases_15_day_alerts",
    "trends_important_observations",
    "history_of_actions",
    "case_index_listing",
)


def test_all_required_sections_are_registered():
    section_ids = tuple(
        section.section_id
        for section in REPORT_SECTIONS
    )

    assert section_ids == EXPECTED_SECTION_IDS


def test_section_count_is_eight():
    assert len(REPORT_SECTIONS) == 8


@pytest.mark.parametrize(
    "section_id",
    EXPECTED_SECTION_IDS,
)
def test_section_can_be_retrieved(section_id):
    section = get_report_section(section_id)

    assert section.section_id == section_id
    assert section.title
    assert section.description
    assert section.unavailable_statement


def test_unknown_section_is_rejected():
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        get_report_section("unknown_section")


def test_get_report_sections_preserves_order():
    sections = get_report_sections()

    assert tuple(
        section.section_id
        for section in sections
    ) == EXPECTED_SECTION_IDS


def test_section_ids_are_unique():
    ids = [
        section.section_id
        for section in REPORT_SECTIONS
    ]

    assert len(ids) == len(set(ids))


def test_section_titles_are_non_empty():
    assert all(
        section.title.strip()
        for section in REPORT_SECTIONS
    )


def test_unavailable_statements_are_explicit():
    for section in REPORT_SECTIONS:
        statement = (
            section.unavailable_statement.lower()
        )

        assert any(
            marker in statement
            for marker in (
                "not available",
                "unavailable",
                "insufficient",
                "was not available",
                "was available",
            )
        )

def test_section_configuration_is_immutable():
    section = REPORT_SECTIONS[0]

    with pytest.raises(
        AttributeError
    ):
        section.title = "Modified"


def test_sections_are_deterministic():
    first = get_report_sections()
    second = get_report_sections()

    assert first == second
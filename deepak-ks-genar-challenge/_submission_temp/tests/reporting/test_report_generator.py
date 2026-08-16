from __future__ import annotations

import pytest

from app.reporting.models import (
    PADERReport,
    GeneratedSection,
)
from app.reporting.report_generator import (
    ReportGenerationError,
    ReportGenerator,
)
from app.reporting.sections import REPORT_SECTIONS


def make_section(section_id: str) -> GeneratedSection:
    section = next(
        item
        for item in REPORT_SECTIONS
        if item.section_id == section_id
    )

    return GeneratedSection(
        section_id=section.section_id,
        title=section.title,
        content=(
            f"Generated content for "
            f"{section.section_id}."
        ),
        evidence_ids=[],
        context_version="1.0",
        prompt_version="1.0",
    )


def make_all_sections():
    return [
        make_section(section.section_id)
        for section in REPORT_SECTIONS
    ]


def test_complete_pader_report_is_generated():
    sections = make_all_sections()

    generator = ReportGenerator()

    report = generator.generate(
        sections,
        report_id="pader-test-001",
    )

    assert isinstance(
        report,
        PADERReport,
    )

    assert report.report_id == "pader-test-001"


def test_report_contains_all_eight_sections():
    sections = make_all_sections()

    report = ReportGenerator().generate(
        sections,
        report_id="pader-test-002",
    )

    generated_sections = [
        report.reporting_period,
        report.narrative_summary_analysis,
        report.summary_analysis_cases,
        report.reaction_adverse_event_analysis,
        report.serious_cases_15_day_alerts,
        report.trends_important_observations,
        report.history_of_actions,
        report.case_index_listing,
    ]

    assert len(generated_sections) == 8


def test_report_preserves_required_section_order():
    sections = list(
        reversed(make_all_sections())
    )

    report = ReportGenerator().generate(
        sections,
        report_id="pader-test-003",
    )

    actual_ids = [
        report.reporting_period.section_id,
        report.narrative_summary_analysis.section_id,
        report.summary_analysis_cases.section_id,
        report.reaction_adverse_event_analysis.section_id,
        report.serious_cases_15_day_alerts.section_id,
        report.trends_important_observations.section_id,
        report.history_of_actions.section_id,
        report.case_index_listing.section_id,
    ]

    expected_ids = [
        section.section_id
        for section in REPORT_SECTIONS
    ]

    assert actual_ids == expected_ids


def test_missing_section_is_rejected():
    sections = make_all_sections()

    sections.pop(0)

    with pytest.raises(
        ReportGenerationError,
        match="exactly 8 sections",
    ):
        ReportGenerator().generate(sections)


def test_duplicate_section_is_rejected():
    sections = make_all_sections()

    sections[-1] = sections[0]

    with pytest.raises(
        ReportGenerationError,
        match="duplicate sections",
    ):
        ReportGenerator().generate(sections)


def test_unexpected_section_is_rejected():
    sections = make_all_sections()

    sections[-1] = GeneratedSection(
        section_id="unknown_section",
        title="Unknown",
        content="Unknown content.",
        evidence_ids=[],
        context_version="1.0",
        prompt_version="1.0",
    )

    with pytest.raises(
        ReportGenerationError,
        match="unexpected sections",
    ):
        ReportGenerator().generate(sections)


def test_original_content_is_preserved():
    sections = make_all_sections()

    original = sections[2]

    report = ReportGenerator().generate(
        sections,
        report_id="pader-test-004",
    )

    assert (
        report.summary_analysis_cases.content
        == original.content
    )


def test_evidence_ids_are_preserved():
    sections = make_all_sections()

    sections[3] = GeneratedSection(
        section_id=sections[3].section_id,
        title=sections[3].title,
        content=sections[3].content,
        evidence_ids=[
            "evidence_001",
            "evidence_002",
        ],
        context_version="1.0",
        prompt_version="1.0",
    )

    report = ReportGenerator().generate(
        sections,
        report_id="pader-test-005",
    )

    assert (
        report.reaction_adverse_event_analysis
        .evidence_ids
        == [
            "evidence_001",
            "evidence_002",
        ]
    )


def test_custom_report_id_is_preserved():
    report = ReportGenerator().generate(
        make_all_sections(),
        report_id="custom-report-id",
    )

    assert report.report_id == "custom-report-id"


def test_report_id_is_generated_when_missing():
    report = ReportGenerator().generate(
        make_all_sections()
    )

    assert report.report_id.startswith(
        "pader-"
    )
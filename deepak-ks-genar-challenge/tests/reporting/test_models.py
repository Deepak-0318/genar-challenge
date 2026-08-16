from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.reporting.models import (
    GeneratedSection,
    PADERReport,
)


def make_section(
    section_id="reporting_period",
) -> GeneratedSection:
    return GeneratedSection(
        section_id=section_id,
        title="Reporting Period",
        content="The reporting period was unavailable.",
        evidence_ids=[],
        context_version="1.0",
        prompt_version="1.0",
    )


def test_generated_section_creation():
    section = make_section()

    assert section.section_id == "reporting_period"
    assert section.content
    assert section.context_version == "1.0"


def test_generated_section_defaults():
    section = make_section()

    assert section.evidence_ids == []
    assert section.generation_metadata == {}


def test_generated_section_rejects_empty_content():
    with pytest.raises(ValidationError):
        GeneratedSection(
            section_id="reporting_period",
            title="Reporting Period",
            content="",
            context_version="1.0",
            prompt_version="1.0",
        )


def test_generated_section_rejects_extra_fields():
    with pytest.raises(ValidationError):
        GeneratedSection(
            section_id="reporting_period",
            title="Reporting Period",
            content="Available.",
            context_version="1.0",
            prompt_version="1.0",
            unsupported_field="bad",
        )


def test_report_contains_all_required_sections():
    sections = {
        "reporting_period": make_section(
            "reporting_period"
        ),
        "narrative_summary_analysis": make_section(
            "narrative_summary_analysis"
        ),
        "summary_analysis_cases": make_section(
            "summary_analysis_cases"
        ),
        "reaction_adverse_event_analysis": make_section(
            "reaction_adverse_event_analysis"
        ),
        "serious_cases_15_day_alerts": make_section(
            "serious_cases_15_day_alerts"
        ),
        "trends_important_observations": make_section(
            "trends_important_observations"
        ),
        "history_of_actions": make_section(
            "history_of_actions"
        ),
        "case_index_listing": make_section(
            "case_index_listing"
        ),
    }

    report = PADERReport(
        report_id="pader_001",
        **sections,
    )

    assert report.reporting_period.section_id == (
        "reporting_period"
    )

    assert report.case_index_listing.section_id == (
        "case_index_listing"
    )


def test_report_defaults_metadata():
    sections = {
        name: make_section(name)
        for name in (
            "reporting_period",
            "narrative_summary_analysis",
            "summary_analysis_cases",
            "reaction_adverse_event_analysis",
            "serious_cases_15_day_alerts",
            "trends_important_observations",
            "history_of_actions",
            "case_index_listing",
        )
    }

    report = PADERReport(
        report_id="pader_001",
        **sections,
    )

    assert report.generation_metadata == {}


def test_report_rejects_missing_section():
    sections = {
        name: make_section(name)
        for name in (
            "reporting_period",
            "narrative_summary_analysis",
            "summary_analysis_cases",
            "reaction_adverse_event_analysis",
            "serious_cases_15_day_alerts",
            "trends_important_observations",
        )
    }

    with pytest.raises(ValidationError):
        PADERReport(
            report_id="pader_001",
            **sections,
        )
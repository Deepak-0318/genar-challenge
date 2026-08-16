from __future__ import annotations

from uuid import uuid4

from app.reporting.models import (
    GeneratedSection,
    PADERReport,
)
from app.reporting.sections import REPORT_SECTIONS


class ReportGenerationError(ValueError):
    """
    Raised when a complete report cannot be assembled.
    """


class ReportGenerator:
    """
    Assemble all generated sections into a complete PADER report.

    This layer does not:
    - call Groq
    - select evidence
    - perform reasoning
    - modify generated section content

    It only verifies completeness and assembles the final
    PADERReport in deterministic section order.
    """

    def generate(
        self,
        sections: list[GeneratedSection]
        | tuple[GeneratedSection, ...],
        report_id: str | None = None,
    ) -> PADERReport:

        expected_ids = tuple(
            section.section_id
            for section in REPORT_SECTIONS
        )

        actual_ids = tuple(
            section.section_id
            for section in sections
        )

        if len(sections) != len(expected_ids):
            raise ReportGenerationError(
                "Complete report requires exactly "
                f"{len(expected_ids)} sections; "
                f"received {len(sections)}."
            )

        if len(set(actual_ids)) != len(actual_ids):
            raise ReportGenerationError(
                "Generated report contains duplicate sections."
            )

        unexpected = sorted(
            set(actual_ids) - set(expected_ids)
        )

        if unexpected:
            raise ReportGenerationError(
                "Generated report contains unexpected sections: "
            f"{unexpected}"
            )

        missing = sorted(
            set(expected_ids) - set(actual_ids)
        )

        if missing:
            raise ReportGenerationError(
            "Generated report is missing sections: "
            f"{missing}"
        )

        section_map = {
            section.section_id: section
            for section in sections
        }

        ordered = [
            section_map[section_id]
            for section_id in expected_ids
        ]

        if report_id is None:
            report_id = f"pader-{uuid4().hex}"

        return PADERReport(
            report_id=report_id,
            reporting_period=ordered[0],
            narrative_summary_analysis=ordered[1],
            summary_analysis_cases=ordered[2],
            reaction_adverse_event_analysis=ordered[3],
            serious_cases_15_day_alerts=ordered[4],
            trends_important_observations=ordered[5],
            history_of_actions=ordered[6],
            case_index_listing=ordered[7],
        )
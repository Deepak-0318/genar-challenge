from __future__ import annotations

from app.context.models import ContextPacket
from app.reporting.models import PADERReport
from app.reporting.sections import REPORT_SECTIONS
from app.reporting.validator import (
    InvalidGeneratedReportError,
    validate_generated_section,
)


class InvalidPADERReportError(ValueError):
    """
    Raised when the complete PADER report violates
    the controlled generation contract.
    """


class ReportSafetyGate:
    """
    Final safety gate for a complete PADER-style report.

    Every generated section is validated against its original
    ContextPacket before the complete report is accepted.
    """

    def validate(
        self,
        report: PADERReport,
        context_packets: dict[str, ContextPacket],
    ) -> PADERReport:

        expected_ids = tuple(
            section.section_id
            for section in REPORT_SECTIONS
        )

        sections = (
            report.reporting_period,
            report.narrative_summary_analysis,
            report.summary_analysis_cases,
            report.reaction_adverse_event_analysis,
            report.serious_cases_15_day_alerts,
            report.trends_important_observations,
            report.history_of_actions,
            report.case_index_listing,
        )

        actual_ids = tuple(
            section.section_id
            for section in sections
        )

        if actual_ids != expected_ids:
            raise InvalidPADERReportError(
                "PADER report sections are not in the "
                "required order."
            )

        if len(set(actual_ids)) != len(actual_ids):
            raise InvalidPADERReportError(
                "PADER report contains duplicate sections."
            )

        missing_context = sorted(
            set(expected_ids)
            - set(context_packets)
        )

        if missing_context:
            raise InvalidPADERReportError(
                "Missing context packets for report sections: "
                f"{missing_context}"
            )

        # Validate report-wide version consistency first.
        self._validate_version_consistency(
            sections
        )

        # Then validate every section against its own
        # ContextPacket.
        for section in sections:
            packet = context_packets[
                section.section_id
            ]

            try:
                validate_generated_section(
                    section,
                    packet,
                )
            except InvalidGeneratedReportError as exc:
                raise InvalidPADERReportError(
                    "Report safety validation failed for "
                    f"section '{section.section_id}': "
                    f"{exc}"
                ) from exc

            if not section.content.strip():
                raise InvalidPADERReportError(
                    "Report section contains empty content: "
                    f"{section.section_id}"
                )
        
        

        return report

    @staticmethod
    def _validate_version_consistency(
        sections,
    ) -> None:
        context_versions = {
            section.context_version
            for section in sections
        }

        if len(context_versions) != 1:
            raise InvalidPADERReportError(
                "Report contains inconsistent context versions."
            )

        prompt_versions = {
            section.prompt_version
            for section in sections
        }

        if len(prompt_versions) != 1:
            raise InvalidPADERReportError(
                "Report contains inconsistent prompt versions."
            )
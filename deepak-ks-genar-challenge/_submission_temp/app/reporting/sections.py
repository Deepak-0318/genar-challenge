from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReportSection:
    """
    Configuration for one controlled report section.
    """

    section_id: str
    title: str
    description: str
    unavailable_statement: str


REPORT_SECTIONS: tuple[ReportSection, ...] = (
    ReportSection(
        section_id="reporting_period",
        title="Reporting Period",
        description=(
            "Reporting period and relevant temporal information."
        ),
        unavailable_statement=(
            "Reporting-period information was not available "
            "in the supplied data."
        ),
    ),
    ReportSection(
        section_id="narrative_summary_analysis",
        title="Narrative Summary and Analysis",
        description=(
            "Overall narrative summary and analysis of the "
            "available safety information."
        ),
        unavailable_statement=(
            "The available data were insufficient to provide "
            "a narrative summary beyond the reported findings."
        ),
    ),
    ReportSection(
        section_id="summary_analysis_cases",
        title="Summary Analysis of Cases",
        description=(
            "Summary analysis of reported cases."
        ),
        unavailable_statement=(
            "Case-summary information was not available "
            "beyond the supplied deterministic findings."
        ),
    ),
    ReportSection(
        section_id="reaction_adverse_event_analysis",
        title="Reaction / Adverse Event Analysis",
        description=(
            "Analysis of reported reactions and adverse events."
        ),
        unavailable_statement=(
            "Additional adverse-event information was not "
            "available beyond the supplied evidence."
        ),
    ),
    ReportSection(
        section_id="serious_cases_15_day_alerts",
        title="Serious Cases / 15-Day Alerts",
        description=(
            "Serious cases and relevant alert information."
        ),
        unavailable_statement=(
            "Information regarding 15-day alerts was not "
            "available in the supplied data."
        ),
    ),
    ReportSection(
        section_id="trends_important_observations",
        title="Trends and Important Observations",
        description=(
            "Temporal trends and important observations."
        ),
        unavailable_statement=(
            "The supplied data were insufficient to establish "
            "additional trends."
        ),
    ),
    ReportSection(
        section_id="history_of_actions",
        title="History of Actions",
        description=(
            "Historical regulatory or safety actions."
        ),
        unavailable_statement=(
            "No history of regulatory or safety actions was "
            "available in the supplied data."
        ),
    ),
    ReportSection(
        section_id="case_index_listing",
        title="Case Index / Listing",
        description=(
            "Case index or listing information."
        ),
        unavailable_statement=(
            "A case-level listing was not available in the "
            "supplied context."
        ),
    ),
)

_SECTION_MAP = {
    section.section_id: section
    for section in REPORT_SECTIONS
}


def get_report_section(
    section_id: str,
) -> ReportSection:
    """
    Return configuration for one report section.
    """

    try:
        return _SECTION_MAP[section_id]
    except KeyError as exc:
        raise KeyError(
            f"Unknown report section: {section_id}"
        ) from exc


def get_report_sections() -> tuple[ReportSection, ...]:
    """
    Return all report sections in deterministic report order.
    """

    return REPORT_SECTIONS
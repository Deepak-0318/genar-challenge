from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class GeneratedSection(BaseModel):
    """
    One controlled LLM-generated report section.

    The section contains prose generated only from the
    supplied ContextPacket.
    """

    model_config = ConfigDict(extra="forbid")

    section_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)

    evidence_ids: list[str] = Field(
        default_factory=list
    )

    context_version: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)

    generation_metadata: dict[str, str] = Field(
        default_factory=dict
    )


class PADERReport(BaseModel):
    """
    Complete controlled PADER-style report.
    """

    model_config = ConfigDict(extra="forbid")

    report_id: str = Field(min_length=1)

    reporting_period: GeneratedSection

    narrative_summary_analysis: GeneratedSection

    summary_analysis_cases: GeneratedSection

    reaction_adverse_event_analysis: GeneratedSection

    serious_cases_15_day_alerts: GeneratedSection

    trends_important_observations: GeneratedSection

    history_of_actions: GeneratedSection

    case_index_listing: GeneratedSection

    generation_metadata: dict[str, str] = Field(
        default_factory=dict
    )
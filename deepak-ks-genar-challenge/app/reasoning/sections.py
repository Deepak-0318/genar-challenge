from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReasoningSection:
    """
    Contract defining which deterministic analyses may support
    reasoning for a report section.
    """

    section_id: str
    description: str
    allowed_analysis_ids: tuple[str, ...]
    reasoning_instructions: tuple[str, ...]


REASONING_SECTIONS: dict[str, ReasoningSection] = {
    "case_overview": ReasoningSection(
        section_id="case_overview",
        description="Overall case volume and case structure.",
        allowed_analysis_ids=(
            "case_count",
            "case_structure",
        ),
        reasoning_instructions=(
            "Describe the reported case volume.",
            "Describe the structure of the dataset where relevant.",
            "Do not infer incidence or population risk.",
        ),
    ),

    "seriousness": ReasoningSection(
        section_id="seriousness",
        description="Overall seriousness profile of reported cases.",
        allowed_analysis_ids=(
            "seriousness_distribution",
            "seriousness_flags",
        ),
        reasoning_instructions=(
            "Describe the distribution of serious and non-serious cases.",
            "Identify prominent seriousness categories.",
            "Do not infer clinical severity beyond the reported flags.",
        ),
    ),

    "expedited_cases": ReasoningSection(
        section_id="expedited_cases",
        description="Expedited case characteristics.",
        allowed_analysis_ids=(
            "expedite_distribution",
            "expedite_by_seriousness",
        ),
        reasoning_instructions=(
            "Describe the distribution of expedited cases.",
            "Compare expedite status with seriousness where supported.",
            "Do not infer why a case was expedited unless supported by evidence.",
        ),
    ),

    "demographics": ReasoningSection(
        section_id="demographics",
        description="Age and sex characteristics of reported cases.",
        allowed_analysis_ids=(
            "age_group_distribution",
            "age_availability",
            "sex_distribution",
            "seriousness_by_age_group",
            "seriousness_by_sex",
        ),
        reasoning_instructions=(
            "Describe the observed age and sex distributions.",
            "Identify notable concentrations in reported cases.",
            "Explicitly acknowledge missing demographic information.",
            "Do not infer population prevalence or demographic risk.",
        ),
    ),

    "geographic_distribution": ReasoningSection(
        section_id="geographic_distribution",
        description="Occurrence-country distribution of reported cases.",
        allowed_analysis_ids=(
            "country_distribution",
            "seriousness_by_country",
        ),
        reasoning_instructions=(
            "Describe the distribution of reported cases by country.",
            "Identify countries with notable reported case counts.",
            "Mention missing country information where relevant.",
            "Do not infer geographic incidence or comparative risk.",
        ),
    ),

    "reaction_profile": ReasoningSection(
        section_id="reaction_profile",
        description="Reported reaction profile.",
        allowed_analysis_ids=(
            "reaction_frequency",
            "serious_reaction_frequency",
        ),
        reasoning_instructions=(
            "Identify frequently reported reactions.",
            "Identify reactions with notable serious-case representation.",
            "Use exact evidence-supported frequencies.",
            "Do not infer causality or incidence.",
        ),
    ),

    "outcomes": ReasoningSection(
        section_id="outcomes",
        description="Reported reaction outcomes.",
        allowed_analysis_ids=(
            "outcome_frequency",
        ),
        reasoning_instructions=(
            "Describe the distribution of reported outcomes.",
            "Identify prominent outcome categories.",
            "Do not infer clinical effectiveness or causality.",
        ),
    ),

    "reporting_trends": ReasoningSection(
        section_id="reporting_trends",
        description="Temporal distribution of reported cases.",
        allowed_analysis_ids=(
            "monthly_case_frequency",
        ),
        reasoning_instructions=(
            "Describe temporal patterns in reported case counts.",
            "Identify notable increases or decreases in reporting.",
            "Do not interpret reporting changes as changes in incidence.",
        ),
    ),
}


def get_reasoning_section(
    section_id: str,
) -> ReasoningSection:
    """
    Return a registered reasoning section.

    Raises:
        KeyError: if the section is not registered.
    """

    try:
        return REASONING_SECTIONS[section_id]
    except KeyError as exc:
        raise KeyError(
            f"Unknown reasoning section: {section_id}"
        ) from exc


def get_allowed_analysis_ids(
    section_id: str,
) -> tuple[str, ...]:
    """
    Return deterministic analyses allowed for a section.
    """

    return get_reasoning_section(
        section_id
    ).allowed_analysis_ids
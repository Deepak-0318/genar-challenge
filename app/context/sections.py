from __future__ import annotations

from app.context.models import (
    SectionConfig,
    SectionRequirement,
)


SECTION_CONFIGS: dict[str, SectionConfig] = {
    "case_overview": SectionConfig(
        section_id="case_overview",
        title="Case Overview",
        description=(
            "Overview of the case population and "
            "case structure."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="case_counts",
                description=(
                    "Unique case count and case structure."
                ),
                analysis_ids=[
                    "case_count",
                    "case_structure",
                ],
                evidence_scopes=[
                    "case",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                ],
            ),
        ],
    ),

    "patient_demographics": SectionConfig(
        section_id="patient_demographics",
        title="Patient Demographics",
        description=(
            "Distribution and availability of patient "
            "demographic characteristics."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="age_distribution",
                description=(
                    "Distribution of cases across age groups."
                ),
                analysis_ids=[
                    "age_group_distribution",
                ],
                evidence_scopes=[
                    "age_group",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                ],
            ),
            SectionRequirement(
                requirement_id="age_availability",
                description=(
                    "Availability of normalized patient age."
                ),
                analysis_ids=[
                    "age_availability",
                ],
                evidence_scopes=[
                    "case",
                ],
                reasoning_types=[
                    "observation",
                    "limitation",
                ],
            ),
            SectionRequirement(
                requirement_id="sex_distribution",
                description=(
                    "Distribution of cases by sex."
                ),
                analysis_ids=[
                    "sex_distribution",
                ],
                evidence_scopes=[
                    "sex",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                ],
            ),
        ],
    ),

    "seriousness_profile": SectionConfig(
        section_id="seriousness_profile",
        title="Seriousness Profile",
        description=(
            "Overall seriousness and independent "
            "seriousness flag patterns."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="seriousness_distribution",
                description=(
                    "Overall serious versus non-serious "
                    "case distribution."
                ),
                analysis_ids=[
                    "seriousness_distribution",
                ],
                evidence_scopes=[
                    "case",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                ],
            ),
            SectionRequirement(
                requirement_id="seriousness_flags",
                description=(
                    "Independent seriousness flag "
                    "frequencies."
                ),
                analysis_ids=[
                    "seriousness_flags",
                ],
                evidence_scopes=[
                    "seriousness_flag",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "review",
                ],
            ),
            SectionRequirement(
                requirement_id="seriousness_by_age",
                description=(
                    "Seriousness distribution by age group."
                ),
                analysis_ids=[
                    "seriousness_by_age_group",
                ],
                evidence_scopes=[
                    "age_group",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                ],
            ),
            SectionRequirement(
                requirement_id="seriousness_by_sex",
                description=(
                    "Seriousness distribution by sex."
                ),
                analysis_ids=[
                    "seriousness_by_sex",
                ],
                evidence_scopes=[
                    "sex",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                ],
            ),
            SectionRequirement(
                requirement_id="seriousness_by_country",
                description=(
                    "Seriousness distribution by "
                    "occurrence country."
                ),
                analysis_ids=[
                    "seriousness_by_country",
                ],
                evidence_scopes=[
                    "country",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                ],
            ),
        ],
    ),

    "reaction_profile": SectionConfig(
        section_id="reaction_profile",
        title="Reaction Profile",
        description=(
            "Reported adverse reaction frequencies and "
            "serious reaction patterns."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="reaction_frequency",
                description=(
                    "Frequency of reported reaction "
                    "preferred terms."
                ),
                analysis_ids=[
                    "reaction_frequency",
                ],
                evidence_scopes=[
                    "reaction",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                    "review",
                ],
            ),
            SectionRequirement(
                requirement_id="serious_reaction_frequency",
                description=(
                    "Reaction frequencies stratified "
                    "by seriousness."
                ),
                analysis_ids=[
                    "serious_reaction_frequency",
                ],
                evidence_scopes=[
                    "reaction",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                    "review",
                ],
            ),
        ],
    ),

    "outcome_profile": SectionConfig(
        section_id="outcome_profile",
        title="Outcome Profile",
        description=(
            "Distribution of reported reaction outcomes."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="outcome_frequency",
                description=(
                    "Frequency of reported reaction "
                    "outcomes."
                ),
                analysis_ids=[
                    "outcome_frequency",
                ],
                evidence_scopes=[
                    "outcome",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                ],
            ),
        ],
    ),

    "geographic_distribution": SectionConfig(
        section_id="geographic_distribution",
        title="Geographic Distribution",
        description=(
            "Distribution of cases by occurrence country."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="country_distribution",
                description=(
                    "Case-level occurrence-country "
                    "distribution."
                ),
                analysis_ids=[
                    "country_distribution",
                ],
                evidence_scopes=[
                    "country",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                ],
            ),
        ],
    ),

    "temporal_trends": SectionConfig(
        section_id="temporal_trends",
        title="Temporal Trends",
        description=(
            "Distribution of unique cases over time."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="monthly_case_frequency",
                description=(
                    "Monthly unique-case frequency."
                ),
                analysis_ids=[
                    "monthly_case_frequency",
                ],
                evidence_scopes=[
                    "month",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                    "review",
                ],
            ),
        ],
    ),

    "expedited_cases": SectionConfig(
        section_id="expedited_cases",
        title="Expedited Cases",
        description=(
            "Distribution of expedited cases and their "
            "relationship with seriousness."
        ),
        requirements=[
            SectionRequirement(
                requirement_id="expedite_distribution",
                description=(
                    "Expedited versus non-expedited "
                    "case distribution."
                ),
                analysis_ids=[
                    "expedite_distribution",
                ],
                evidence_scopes=[
                    "case",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                ],
            ),
            SectionRequirement(
                requirement_id="expedite_by_seriousness",
                description=(
                    "Expedite criteria distribution "
                    "by seriousness."
                ),
                analysis_ids=[
                    "expedite_by_seriousness",
                ],
                evidence_scopes=[
                    "expedite_status",
                ],
                reasoning_types=[
                    "observation",
                    "interpretation",
                    "limitation",
                ],
            ),
        ],
    ),
}


def get_section_config(
    section_id: str,
) -> SectionConfig:
    """
    Return the configuration for a report section.

    Raises:
        KeyError:
            If the section is not registered.
    """

    try:
        return SECTION_CONFIGS[section_id]
    except KeyError as exc:
        raise KeyError(
            f"Unknown report section: {section_id}"
        ) from exc


def list_section_ids() -> tuple[str, ...]:
    """
    Return all registered report section IDs.
    """

    return tuple(SECTION_CONFIGS.keys())
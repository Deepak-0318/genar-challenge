from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AnalysisMetadata:
    """
    Traceability metadata for one deterministic analysis.
    """

    analysis_id: str
    analysis_type: str
    analysis_level: str
    finding_scope: str

    source_fields: tuple[str, ...]
    derived_fields: tuple[str, ...] = ()

    description: str = ""


ANALYSIS_METADATA: dict[str, AnalysisMetadata] = {
    "case_count": AnalysisMetadata(
        analysis_id="case_count",
        analysis_type="case_count",
        analysis_level="case",
        finding_scope="case",
        source_fields=("safetyreportid",),
        description="Unique case count.",
    ),

    "case_structure": AnalysisMetadata(
        analysis_id="case_structure",
        analysis_type="case_structure",
        analysis_level="case",
        finding_scope="case",
        source_fields=("safetyreportid",),
        description="Case and row structure.",
    ),

    "seriousness_distribution": AnalysisMetadata(
        analysis_id="seriousness_distribution",
        analysis_type="distribution",
        analysis_level="case",
        finding_scope="case",
        source_fields=("safetyreportid", "serious"),
        description="Serious versus non-serious case distribution.",
    ),

    "seriousness_flags": AnalysisMetadata(
        analysis_id="seriousness_flags",
        analysis_type="flag_distribution",
        analysis_level="case",
        finding_scope="seriousness_flag",
        source_fields=(
            "safetyreportid",
            "seriousnessdeath",
            "seriousnesslifethreatening",
            "seriousnesshospitalization",
            "seriousnessdisabling",
            "seriousnesscongenitalanomali",
            "seriousnessother",
        ),
        description="Independent seriousness flag frequencies.",
    ),

    "expedite_distribution": AnalysisMetadata(
        analysis_id="expedite_distribution",
        analysis_type="distribution",
        analysis_level="case",
        finding_scope="case",
        source_fields=(
            "safetyreportid",
            "fulfillexpeditecriteria",
        ),
        description="Expedited versus non-expedited case distribution.",
    ),

    "age_group_distribution": AnalysisMetadata(
        analysis_id="age_group_distribution",
        analysis_type="distribution",
        analysis_level="case",
        finding_scope="age_group",
        source_fields=(
            "safetyreportid",
            "patient_patientonsetage",
            "patient_patientonsetageunit",
        ),
        derived_fields=("age_group",),
        description="Case-level age-group distribution.",
    ),

    "age_availability": AnalysisMetadata(
        analysis_id="age_availability",
        analysis_type="availability",
        analysis_level="case",
        finding_scope="case",
        source_fields=(
            "safetyreportid",
            "patient_patientonsetage",
            "patient_patientonsetageunit",
        ),
        derived_fields=("age_years",),
        description="Availability of normalized patient age.",
    ),

    "sex_distribution": AnalysisMetadata(
        analysis_id="sex_distribution",
        analysis_type="distribution",
        analysis_level="case",
        finding_scope="sex",
        source_fields=(
            "safetyreportid",
            "patient_patientsex",
        ),
        description="Case-level sex distribution.",
    ),

    "country_distribution": AnalysisMetadata(
        analysis_id="country_distribution",
        analysis_type="distribution",
        analysis_level="case",
        finding_scope="country",
        source_fields=(
            "safetyreportid",
            "occurcountry",
        ),
        derived_fields=("country_normalized",),
        description="Case-level occurrence-country distribution.",
    ),

    "reaction_frequency": AnalysisMetadata(
        analysis_id="reaction_frequency",
        analysis_type="frequency",
        analysis_level="case",
        finding_scope="reaction",
        source_fields=(
            "safetyreportid",
            "patient_reaction_reactionmeddrapt",
        ),
        description="Case-level reaction PT frequency.",
    ),

    "serious_reaction_frequency": AnalysisMetadata(
        analysis_id="serious_reaction_frequency",
        analysis_type="frequency",
        analysis_level="case",
        finding_scope="reaction",
        source_fields=(
            "safetyreportid",
            "patient_reaction_reactionmeddrapt",
            "serious",
        ),
        description="Case-level reaction frequency stratified by seriousness.",
    ),

    "outcome_frequency": AnalysisMetadata(
        analysis_id="outcome_frequency",
        analysis_type="frequency",
        analysis_level="case",
        finding_scope="outcome",
        source_fields=(
            "safetyreportid",
            "patient_reaction_reactionoutcome",
        ),
        description="Case-level reaction outcome frequency.",
    ),

    "monthly_case_frequency": AnalysisMetadata(
        analysis_id="monthly_case_frequency",
        analysis_type="time_distribution",
        analysis_level="case",
        finding_scope="month",
        source_fields=(
            "safetyreportid",
            "receivedate",
        ),
        description="Monthly unique-case frequency.",
    ),

    "seriousness_by_age_group": AnalysisMetadata(
        analysis_id="seriousness_by_age_group",
        analysis_type="cross_tabulation",
        analysis_level="case",
        finding_scope="age_group",
        source_fields=(
            "safetyreportid",
            "serious",
            "patient_patientonsetage",
            "patient_patientonsetageunit",
        ),
        derived_fields=("age_group",),
        description="Seriousness distribution by age group.",
    ),

    "seriousness_by_sex": AnalysisMetadata(
        analysis_id="seriousness_by_sex",
        analysis_type="cross_tabulation",
        analysis_level="case",
        finding_scope="sex",
        source_fields=(
            "safetyreportid",
            "serious",
            "patient_patientsex",
        ),
        description="Seriousness distribution by sex.",
    ),

    "seriousness_by_country": AnalysisMetadata(
        analysis_id="seriousness_by_country",
        analysis_type="cross_tabulation",
        analysis_level="case",
        finding_scope="country",
        source_fields=(
            "safetyreportid",
            "serious",
            "occurcountry",
        ),
        derived_fields=("country_normalized",),
        description="Seriousness distribution by occurrence country.",
    ),

    "expedite_by_seriousness": AnalysisMetadata(
        analysis_id="expedite_by_seriousness",
        analysis_type="cross_tabulation",
        analysis_level="case",
        finding_scope="expedite_status",
        source_fields=(
            "safetyreportid",
            "fulfillexpeditecriteria",
            "serious",
        ),
        description="Expedite criteria distribution by seriousness.",
    ),
}
from app.evidence.metadata import (
    ANALYSIS_METADATA,
    AnalysisMetadata,
)


EXPECTED_ANALYSIS_IDS = {
    "case_count",
    "case_structure",
    "seriousness_distribution",
    "seriousness_flags",
    "expedite_distribution",
    "age_group_distribution",
    "age_availability",
    "sex_distribution",
    "country_distribution",
    "reaction_frequency",
    "serious_reaction_frequency",
    "outcome_frequency",
    "monthly_case_frequency",
    "seriousness_by_age_group",
    "seriousness_by_sex",
    "seriousness_by_country",
    "expedite_by_seriousness",
}


def test_all_phase_2_analyses_have_metadata():
    assert set(ANALYSIS_METADATA) == EXPECTED_ANALYSIS_IDS


def test_metadata_objects_have_required_fields():
    for metadata in ANALYSIS_METADATA.values():
        assert isinstance(
            metadata,
            AnalysisMetadata,
        )

        assert metadata.analysis_id
        assert metadata.analysis_type
        assert metadata.analysis_level
        assert metadata.finding_scope
        assert metadata.source_fields


def test_all_analyses_are_case_level():
    for metadata in ANALYSIS_METADATA.values():
        assert metadata.analysis_level == "case"


def test_reaction_analyses_have_reaction_source_field():
    for analysis_id in (
        "reaction_frequency",
        "serious_reaction_frequency",
    ):
        metadata = ANALYSIS_METADATA[analysis_id]

        assert (
            "patient_reaction_reactionmeddrapt"
            in metadata.source_fields
        )


def test_country_analyses_have_country_source_field():
    for analysis_id in (
        "country_distribution",
        "seriousness_by_country",
    ):
        metadata = ANALYSIS_METADATA[analysis_id]

        assert "occurcountry" in metadata.source_fields
        assert (
            "country_normalized"
            in metadata.derived_fields
        )
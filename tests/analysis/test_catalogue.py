from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.catalogue import (
    ANALYSES,
    run_analysis_catalogue,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_catalogue_runs_all_registered_analyses():
    dataframe = get_dataframe()

    results = run_analysis_catalogue(dataframe)

    assert len(results) == len(ANALYSES)


def test_catalogue_analysis_ids_are_unique():
    dataframe = get_dataframe()

    results = run_analysis_catalogue(dataframe)

    analysis_ids = [
        result.analysis_id
        for result in results
    ]

    assert len(analysis_ids) == len(
        set(analysis_ids)
    )


def test_catalogue_contains_expected_analyses():
    dataframe = get_dataframe()

    results = run_analysis_catalogue(dataframe)

    analysis_ids = {
        result.analysis_id
        for result in results
    }

    expected = {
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

    assert analysis_ids == expected


def test_catalogue_is_reproducible():
    dataframe = get_dataframe()

    first = run_analysis_catalogue(dataframe)
    second = run_analysis_catalogue(dataframe)

    assert first == second


def test_catalogue_returns_analysis_results():
    dataframe = get_dataframe()

    results = run_analysis_catalogue(dataframe)

    for result in results:
        assert result.analysis_id
        assert result.analysis_type
        assert result.level
        assert result.metric
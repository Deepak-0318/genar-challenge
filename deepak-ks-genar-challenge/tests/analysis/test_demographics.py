from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.demographics import (
    analyze_age_groups,
    analyze_age_availability,
    analyze_sex_distribution,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_age_group_distribution():
    dataframe = get_dataframe()

    result = analyze_age_groups(dataframe)

    assert result.denominator == 1024

    assert {
        key: value["count"]
        for key, value in result.result.items()
    } == {
        "65-74": 267,
        "75-84": 258,
        "18-64": 249,
        "85+": 150,
        "missing": 84,
        "1-17": 10,
        "<1": 6,
    }


def test_age_availability():
    dataframe = get_dataframe()

    result = analyze_age_availability(dataframe)

    assert result.result["available"]["count"] == 940
    assert result.result["missing"]["count"] == 84


def test_sex_distribution():
    dataframe = get_dataframe()

    result = analyze_sex_distribution(dataframe)

    assert result.denominator == 1024

    assert {
        key: value["count"]
        for key, value in result.result.items()
    } == {
        "female": 503,
        "male": 493,
        "missing": 28,
    }


def test_demographic_analysis_is_reproducible():
    dataframe = get_dataframe()

    assert analyze_age_groups(dataframe) == analyze_age_groups(
        dataframe
    )

    assert analyze_sex_distribution(dataframe) == analyze_sex_distribution(
        dataframe
    )
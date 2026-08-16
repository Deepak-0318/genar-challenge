from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.descriptive import (
    analyze_seriousness_by_age_group,
    analyze_seriousness_by_sex,
    analyze_seriousness_by_country,
    analyze_expedite_by_seriousness,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_seriousness_by_age_group():
    dataframe = get_dataframe()

    result = analyze_seriousness_by_age_group(
        dataframe
    )

    assert result.denominator == 1024

    assert result.result["65-74"] == {
        "not_serious": 1,
        "serious": 266,
    }

    assert result.result["18-64"] == {
        "not_serious": 0,
        "serious": 249,
    }

    assert result.result["missing"] == {
        "not_serious": 0,
        "serious": 84,
    }


def test_seriousness_by_sex():
    dataframe = get_dataframe()

    result = analyze_seriousness_by_sex(
        dataframe
    )

    assert result.denominator == 1024

    assert result.result["female"] == {
        "not_serious": 0,
        "serious": 503,
    }

    assert result.result["male"] == {
        "not_serious": 1,
        "serious": 492,
    }

    assert result.result["missing"] == {
        "not_serious": 0,
        "serious": 28,
    }


def test_seriousness_by_country():
    dataframe = get_dataframe()

    result = analyze_seriousness_by_country(
        dataframe
    )

    assert result.denominator == 1024

    assert result.result["eu"] == {
        "not_serious": 0,
        "serious": 325,
    }

    assert result.result["united kingdom"] == {
        "not_serious": 0,
        "serious": 278,
    }

    assert result.result["france"] == {
        "not_serious": 0,
        "serious": 187,
    }

    assert result.result["united states"] == {
        "not_serious": 1,
        "serious": 3,
    }

    assert result.result["missing"] == {
        "not_serious": 0,
        "serious": 7,
    }


def test_expedite_by_seriousness():
    dataframe = get_dataframe()

    result = analyze_expedite_by_seriousness(
        dataframe
    )

    assert result.denominator == 1024

    assert result.result["yes"] == {
        "not_serious": 0,
        "serious": 1023,
    }

    assert result.result["no"] == {
        "not_serious": 1,
        "serious": 0,
    }


def test_descriptive_analyses_are_reproducible():
    dataframe = get_dataframe()

    assert (
        analyze_seriousness_by_age_group(dataframe)
        == analyze_seriousness_by_age_group(dataframe)
    )

    assert (
        analyze_seriousness_by_sex(dataframe)
        == analyze_seriousness_by_sex(dataframe)
    )

    assert (
        analyze_seriousness_by_country(dataframe)
        == analyze_seriousness_by_country(dataframe)
    )

    assert (
        analyze_expedite_by_seriousness(dataframe)
        == analyze_expedite_by_seriousness(dataframe)
    )
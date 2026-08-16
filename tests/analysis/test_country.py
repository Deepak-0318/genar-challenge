from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.country import (
    analyze_country_distribution,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_country_distribution():
    dataframe = get_dataframe()

    result = analyze_country_distribution(dataframe)

    assert result.analysis_id == "country_distribution"
    assert result.level == "case"
    assert result.denominator == 1024

    counts = {
        key: value["count"]
        for key, value in result.result.items()
    }

    assert counts == {
        "eu": 325,
        "united kingdom": 278,
        "france": 187,
        "canada": 55,
        "italy": 52,
        "germany": 39,
        "spain": 26,
        "poland": 21,
        "portugal": 9,
        "missing": 7,
        "belgium": 4,
        "united states": 4,
        "ie": 3,
        "ro": 2,
        "sweden": 2,
        "sa": 2,
        "hr": 2,
        "ua": 2,
        "fi": 1,
        "australia": 1,
        "indonesia": 1,
        "china": 1,
    }


def test_country_distribution_has_complete_denominator():
    dataframe = get_dataframe()

    result = analyze_country_distribution(dataframe)

    total = sum(
        item["count"]
        for item in result.result.values()
    )

    assert total == 1024


def test_country_distribution_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_country_distribution(dataframe)
    second = analyze_country_distribution(dataframe)

    assert first == second
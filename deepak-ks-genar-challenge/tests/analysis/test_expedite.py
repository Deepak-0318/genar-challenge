from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.expedite import (
    analyze_expedite_distribution,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_expedite_distribution():
    dataframe = get_dataframe()

    result = analyze_expedite_distribution(dataframe)

    assert result.analysis_id == "expedite_distribution"
    assert result.level == "case"
    assert result.denominator == 1024

    assert result.result["counts"] == {
        "yes": 1023,
        "no": 1,
        "missing": 0,
    }


def test_expedite_percentages():
    dataframe = get_dataframe()

    result = analyze_expedite_distribution(dataframe)

    percentages = result.result["percentages"]

    assert percentages["yes"] == 99.9023
    assert percentages["no"] == 0.0977
    assert percentages["missing"] == 0.0


def test_expedite_analysis_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_expedite_distribution(dataframe)
    second = analyze_expedite_distribution(dataframe)

    assert first == second
from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.outcome import (
    analyze_outcome_frequency,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_outcome_frequency():
    dataframe = get_dataframe()

    result = analyze_outcome_frequency(dataframe)

    assert result.analysis_id == "outcome_frequency"
    assert result.level == "case"
    assert result.denominator == 1024
    assert len(result.result) == 6

    assert result.result["recovered/resolved"] == {
        "case_count": 492,
        "percentage": 48.0469,
    }

    assert result.result["unknown"] == {
        "case_count": 327,
        "percentage": 31.9336,
    }

    assert result.result["recovering/resolving"] == {
        "case_count": 225,
        "percentage": 21.9727,
    }

    assert result.result[
        "not recovered/not resolved/ongoing"
    ] == {
        "case_count": 195,
        "percentage": 19.0430,
    }

    assert result.result["fatal"] == {
        "case_count": 67,
        "percentage": 6.5430,
    }

    assert result.result[
        "recovered/resolved with sequelae"
    ] == {
        "case_count": 21,
        "percentage": 2.0508,
    }


def test_outcome_frequency_is_not_forced_to_sum_to_100():
    dataframe = get_dataframe()

    result = analyze_outcome_frequency(dataframe)

    total_percentage = sum(
        item["percentage"]
        for item in result.result.values()
    )

    assert total_percentage > 100.0


def test_outcome_frequency_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_outcome_frequency(dataframe)
    second = analyze_outcome_frequency(dataframe)

    assert first == second
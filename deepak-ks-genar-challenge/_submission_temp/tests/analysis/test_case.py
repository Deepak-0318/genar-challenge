from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.case import (
    analyze_case_count,
    analyze_case_structure,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_unique_case_count():
    dataframe = get_dataframe()

    result = analyze_case_count(dataframe)

    assert result.analysis_id == "case_count"
    assert result.level == "case"
    assert result.metric == "count"
    assert result.result == 1024


def test_case_structure():
    dataframe = get_dataframe()

    result = analyze_case_structure(dataframe)

    assert result.result == {
        "total_rows": 1068,
        "unique_cases": 1024,
        "single_row_cases": 983,
        "multi_row_cases": 41,
        "maximum_rows_per_case": 3,
    }


def test_case_count_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_case_count(dataframe)
    second = analyze_case_count(dataframe)

    assert first == second
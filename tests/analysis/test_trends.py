from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.trends import (
    analyze_monthly_case_frequency,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_monthly_case_frequency():
    dataframe = get_dataframe()

    result = analyze_monthly_case_frequency(
        dataframe
    )

    assert result.analysis_id == (
        "monthly_case_frequency"
    )

    assert result.level == "case"
    assert result.denominator == 1024
    assert len(result.result) == 13

    assert result.result["2024-12"] == {
        "case_count": 21,
        "percentage": 2.0508,
    }

    assert result.result["2025-02"] == {
        "case_count": 94,
        "percentage": 9.1797,
    }

    assert result.result["2025-07"] == {
        "case_count": 109,
        "percentage": 10.6445,
    }

    assert result.result["2025-10"] == {
        "case_count": 102,
        "percentage": 9.9609,
    }

    assert result.result["2025-12"] == {
        "case_count": 83,
        "percentage": 8.1055,
    }


def test_monthly_counts_reconcile_to_total_cases():
    dataframe = get_dataframe()

    result = analyze_monthly_case_frequency(
        dataframe
    )

    total = sum(
        item["case_count"]
        for item in result.result.values()
    )

    assert total == 1024


def test_monthly_case_frequency_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_monthly_case_frequency(
        dataframe
    )

    second = analyze_monthly_case_frequency(
        dataframe
    )

    assert first == second
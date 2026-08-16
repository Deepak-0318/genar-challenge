from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.seriousness import (
    analyze_seriousness_distribution,
    analyze_seriousness_flags,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_seriousness_distribution():
    dataframe = get_dataframe()

    result = analyze_seriousness_distribution(dataframe)

    assert result.analysis_id == "seriousness_distribution"
    assert result.level == "case"
    assert result.denominator == 1024

    assert result.result["counts"] == {
        "serious": 1023,
        "not_serious": 1,
    }


def test_seriousness_flag_counts():
    dataframe = get_dataframe()

    result = analyze_seriousness_flags(dataframe)

    flags = result.result

    assert flags["death"]["yes"] == 67
    assert flags["life_threatening"]["yes"] == 105
    assert flags["hospitalization"]["yes"] == 480
    assert flags["disabling"]["yes"] == 43
    assert flags["congenital_anomaly"]["yes"] == 7
    assert flags["other"]["yes"] == 905


def test_seriousness_analysis_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_seriousness_distribution(dataframe)
    second = analyze_seriousness_distribution(dataframe)

    assert first == second
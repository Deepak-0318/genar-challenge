from pathlib import Path

from app.data.quality import validate_dataset
from app.analysis.reaction import (
    analyze_reaction_frequency,
    analyze_serious_reaction_frequency,
)


DATASET_PATH = Path(
    "data/Bisoprolol_icsr_sample_1068rows.xlsx"
)


def get_dataframe():
    dataset = validate_dataset(DATASET_PATH)

    assert dataset.is_valid

    return dataset.dataframe


def test_reaction_frequency():
    dataframe = get_dataframe()

    result = analyze_reaction_frequency(dataframe)

    assert result.analysis_id == "reaction_frequency"
    assert result.level == "case"
    assert result.denominator == 1024

    assert len(result.result) == 1112

    assert result.result["Acute kidney injury"] == {
        "case_count": 80,
        "percentage": 7.8125,
    }

    assert result.result["Drug ineffective"] == {
        "case_count": 54,
        "percentage": 5.2734,
    }

    assert result.result["Hypotension"] == {
        "case_count": 45,
        "percentage": 4.3945,
    }


def test_reaction_frequency_top_reactions():
    dataframe = get_dataframe()

    result = analyze_reaction_frequency(dataframe)

    ranked = sorted(
        result.result.items(),
        key=lambda item: (
            -item[1]["case_count"],
            item[0],
        ),
    )

    assert ranked[:5] == [
        (
            "Acute kidney injury",
            {
                "case_count": 80,
                "percentage": 7.8125,
            },
        ),
        (
            "Drug ineffective",
            {
                "case_count": 54,
                "percentage": 5.2734,
            },
        ),
        (
            "Hypotension",
            {
                "case_count": 45,
                "percentage": 4.3945,
            },
        ),
        (
            "Drug interaction",
            {
                "case_count": 43,
                "percentage": 4.1992,
            },
        ),
        (
            "Dyspnoea",
            {
                "case_count": 38,
                "percentage": 3.7109,
            },
        ),
    ]


def test_reaction_frequency_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_reaction_frequency(dataframe)
    second = analyze_reaction_frequency(dataframe)

    assert first == second
    
def test_serious_reaction_frequency():
    dataframe = get_dataframe()

    result = analyze_serious_reaction_frequency(
        dataframe
    )

    assert result.analysis_id == (
        "serious_reaction_frequency"
    )

    assert result.level == "case"
    assert result.denominator == 1024
    assert len(result.result) == 1112

    assert result.result["Acute kidney injury"] == {
        "total_case_count": 80,
        "serious_case_count": 80,
        "non_serious_case_count": 0,
        "serious_case_percentage": 100.0,
    }

    assert result.result["Drug ineffective"] == {
        "total_case_count": 54,
        "serious_case_count": 53,
        "non_serious_case_count": 1,
        "serious_case_percentage": 98.1481,
    }


def test_serious_reaction_counts_reconcile():
    dataframe = get_dataframe()

    result = analyze_serious_reaction_frequency(
        dataframe
    )

    for values in result.result.values():
        assert (
            values["serious_case_count"]
            + values["non_serious_case_count"]
            == values["total_case_count"]
        )


def test_serious_reaction_frequency_is_reproducible():
    dataframe = get_dataframe()

    first = analyze_serious_reaction_frequency(
        dataframe
    )

    second = analyze_serious_reaction_frequency(
        dataframe
    )

    assert first == second
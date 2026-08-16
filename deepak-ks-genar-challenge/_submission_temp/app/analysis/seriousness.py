from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


SERIOUSNESS_COLUMN = "serious"

SERIOUSNESS_FLAGS = {
    "death": "seriousnessdeath",
    "life_threatening": "seriousnesslifethreatening",
    "hospitalization": "seriousnesshospitalization",
    "disabling": "seriousnessdisabling",
    "congenital_anomaly": "seriousnesscongenitalanomali",
    "other": "seriousnessother",
}


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one deterministic observation per case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def analyze_seriousness_distribution(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate serious vs non-serious case distribution."""

    case_df = _case_level_dataframe(dataframe)

    counts = (
        case_df[SERIOUSNESS_COLUMN]
        .value_counts()
        .to_dict()
    )

    denominator = len(case_df)

    result = {
        "serious": int(counts.get("serious", 0)),
        "not_serious": int(counts.get("not serious", 0)),
    }

    percentages = {
        key: (
            round(value / denominator * 100, 4)
            if denominator
            else 0.0
        )
        for key, value in result.items()
    }

    return AnalysisResult(
        analysis_id="seriousness_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result={
            "counts": result,
            "percentages": percentages,
        },
        denominator=denominator,
    )


def analyze_seriousness_flags(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate independent seriousness-flag frequencies."""

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    flags = {}

    for name, column in SERIOUSNESS_FLAGS.items():
        yes_count = int(
            (case_df[column] == "yes").sum()
        )

        flags[name] = {
            "yes": yes_count,
            "no": int(
                (case_df[column] == "no").sum()
            ),
            "yes_percentage": (
                round(yes_count / denominator * 100, 4)
                if denominator
                else 0.0
            ),
        }

    return AnalysisResult(
        analysis_id="seriousness_flags",
        analysis_type="flag_distribution",
        level="case",
        metric="count_and_percentage",
        result=flags,
        denominator=denominator,
    )
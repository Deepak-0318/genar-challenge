from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


COUNTRY_COLUMN = "country_normalized"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def analyze_country_distribution(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate case-level occurrence-country distribution."""

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    counts = (
        case_df[COUNTRY_COLUMN]
        .value_counts(dropna=False)
    )

    result = {}

    for country, count in counts.items():
        key = (
            "missing"
            if pd.isna(country)
            else str(country)
        )

        count = int(count)

        result[key] = {
            "count": count,
            "percentage": (
                round(count / denominator * 100, 4)
                if denominator
                else 0.0
            ),
        }

    return AnalysisResult(
        analysis_id="country_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result=result,
        denominator=denominator,
    )
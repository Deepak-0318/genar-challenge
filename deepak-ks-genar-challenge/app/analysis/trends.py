from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


RECEIVEDATE_COLUMN = "receivedate"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def analyze_monthly_case_frequency(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """
    Calculate monthly unique-case frequency using receivedate.
    """

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    dates = pd.to_datetime(
        case_df[RECEIVEDATE_COLUMN].astype("string"),
        format="%Y%m%d",
        errors="coerce",
    )

    monthly_counts = (
        dates.dt.to_period("M")
        .value_counts()
        .sort_index()
    )

    result = {}

    for month, count in monthly_counts.items():
        count = int(count)

        result[str(month)] = {
            "case_count": count,
            "percentage": (
                round(
                    count / denominator * 100,
                    4,
                )
                if denominator
                else 0.0
            ),
        }

    return AnalysisResult(
        analysis_id="monthly_case_frequency",
        analysis_type="time_distribution",
        level="case",
        metric="monthly_case_count_and_percentage",
        result=result,
        denominator=denominator,
    )
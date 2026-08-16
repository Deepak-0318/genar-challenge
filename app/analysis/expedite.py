from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


EXPEDITE_COLUMN = "fulfillexpeditecriteria"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def analyze_expedite_distribution(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate expedited vs non-expedited case distribution."""

    case_df = _case_level_dataframe(dataframe)

    counts = (
        case_df[EXPEDITE_COLUMN]
        .value_counts(dropna=False)
        .to_dict()
    )

    denominator = len(case_df)

    expedited = int(counts.get("yes", 0))
    non_expedited = int(counts.get("no", 0))
    missing = int(case_df[EXPEDITE_COLUMN].isna().sum())

    percentages = {
        "yes": (
            round(expedited / denominator * 100, 4)
            if denominator
            else 0.0
        ),
        "no": (
            round(non_expedited / denominator * 100, 4)
            if denominator
            else 0.0
        ),
        "missing": (
            round(missing / denominator * 100, 4)
            if denominator
            else 0.0
        ),
    }

    return AnalysisResult(
        analysis_id="expedite_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result={
            "counts": {
                "yes": expedited,
                "no": non_expedited,
                "missing": missing,
            },
            "percentages": percentages,
        },
        denominator=denominator,
    )
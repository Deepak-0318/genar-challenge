from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


def analyze_case_count(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate the exact number of unique cases."""

    unique_case_count = int(
        dataframe[CASE_ID_COLUMN].nunique()
    )

    return AnalysisResult(
        analysis_id="case_count",
        analysis_type="case_count",
        level="case",
        metric="count",
        result=unique_case_count,
    )


def analyze_case_structure(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate deterministic case/reaction row structure."""

    case_counts = dataframe[CASE_ID_COLUMN].value_counts()

    result = {
        "total_rows": int(len(dataframe)),
        "unique_cases": int(case_counts.size),
        "single_row_cases": int((case_counts == 1).sum()),
        "multi_row_cases": int((case_counts > 1).sum()),
        "maximum_rows_per_case": (
            int(case_counts.max())
            if not case_counts.empty
            else 0
        ),
    }

    return AnalysisResult(
        analysis_id="case_structure",
        analysis_type="case_structure",
        level="case",
        metric="structure",
        result=result,
    )
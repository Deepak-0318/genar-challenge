from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


OUTCOME_COLUMN = "patient_reaction_reactionoutcome"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def _extract_outcome_tokens(value: object) -> set[str]:
    """
    Extract unique outcome values from a multi-value field.

    Outcomes are analyzed independently from reaction PTs.
    """

    if pd.isna(value):
        return set()

    return {
        item.strip()
        for item in str(value).split(",")
        if item.strip()
    }


def analyze_outcome_frequency(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """
    Calculate case-level outcome frequency.

    Each case contributes at most once to each
    distinct outcome.
    """

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    outcome_cases: dict[str, set] = {}

    for _, row in case_df.iterrows():
        case_id = row[CASE_ID_COLUMN]

        outcomes = _extract_outcome_tokens(
            row[OUTCOME_COLUMN]
        )

        for outcome in outcomes:
            outcome_cases.setdefault(
                outcome,
                set(),
            ).add(case_id)

    result = {}

    for outcome, case_ids in sorted(
        outcome_cases.items()
    ):
        count = len(case_ids)

        result[outcome] = {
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
        analysis_id="outcome_frequency",
        analysis_type="frequency",
        level="case",
        metric="case_count_and_percentage",
        result=result,
        denominator=denominator,
    )
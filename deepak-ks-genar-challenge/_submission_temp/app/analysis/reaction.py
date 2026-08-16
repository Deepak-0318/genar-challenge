from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


REACTION_PT_COLUMN = "patient_reaction_reactionmeddrapt"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def _extract_reaction_tokens(value: object) -> set[str]:
    """
    Extract unique reaction PT values from a multi-value field.

    PTs are intentionally treated independently from outcomes.
    """

    if pd.isna(value):
        return set()

    return {
        item.strip()
        for item in str(value).split(",")
        if item.strip()
    }


def analyze_reaction_frequency(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """
    Calculate case-level reaction PT frequency.

    Each case contributes at most once to each PT.
    """

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    reaction_cases: dict[str, set] = {}

    for _, row in case_df.iterrows():
        case_id = row[CASE_ID_COLUMN]

        reactions = _extract_reaction_tokens(
            row[REACTION_PT_COLUMN]
        )

        for reaction in reactions:
            reaction_cases.setdefault(
                reaction,
                set(),
            ).add(case_id)

    result = {}

    for reaction, case_ids in sorted(
        reaction_cases.items()
    ):
        count = len(case_ids)

        result[reaction] = {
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
        analysis_id="reaction_frequency",
        analysis_type="frequency",
        level="case",
        metric="case_count_and_percentage",
        result=result,
        denominator=denominator,
    )
    
def analyze_serious_reaction_frequency(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """
    Calculate case-level reaction frequency stratified by seriousness.

    Each case contributes at most once to a given reaction PT.
    Seriousness is evaluated at the case level.
    """

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    reaction_cases: dict[str, dict[str, set]] = {}

    for _, row in case_df.iterrows():
        case_id = row[CASE_ID_COLUMN]
        serious = row["serious"]

        reactions = _extract_reaction_tokens(
            row[REACTION_PT_COLUMN]
        )

        for reaction in reactions:
            reaction_cases.setdefault(
                reaction,
                {
                    "total": set(),
                    "serious": set(),
                },
            )

            reaction_cases[reaction]["total"].add(case_id)

            if serious == "serious":
                reaction_cases[reaction]["serious"].add(
                    case_id
                )

    result = {}

    for reaction, values in sorted(
        reaction_cases.items()
    ):
        total = len(values["total"])
        serious = len(values["serious"])
        non_serious = total - serious

        result[reaction] = {
            "total_case_count": total,
            "serious_case_count": serious,
            "non_serious_case_count": non_serious,
            "serious_case_percentage": (
                round(
                    serious / total * 100,
                    4,
                )
                if total
                else 0.0
            ),
        }

    return AnalysisResult(
        analysis_id="serious_reaction_frequency",
        analysis_type="frequency",
        level="case",
        metric="seriousness_stratified_case_frequency",
        result=result,
        denominator=denominator,
    )
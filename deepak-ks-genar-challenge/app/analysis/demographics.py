from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


AGE_GROUP_COLUMN = "age_group"
AGE_YEARS_COLUMN = "age_years"
SEX_COLUMN = "patient_patientsex"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def analyze_age_groups(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate case-level age-group distribution."""

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    counts = (
        case_df[AGE_GROUP_COLUMN]
        .value_counts(dropna=False)
    )

    result = {}

    for age_group, count in counts.items():
        key = (
            "missing"
            if pd.isna(age_group)
            else str(age_group)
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
        analysis_id="age_group_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result=result,
        denominator=denominator,
    )


def analyze_age_availability(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate availability of normalized age."""

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    missing = int(
        case_df[AGE_YEARS_COLUMN].isna().sum()
    )

    available = denominator - missing

    return AnalysisResult(
        analysis_id="age_availability",
        analysis_type="availability",
        level="case",
        metric="count_and_percentage",
        result={
            "available": {
                "count": available,
                "percentage": (
                    round(available / denominator * 100, 4)
                    if denominator
                    else 0.0
                ),
            },
            "missing": {
                "count": missing,
                "percentage": (
                    round(missing / denominator * 100, 4)
                    if denominator
                    else 0.0
                ),
            },
        },
        denominator=denominator,
    )


def analyze_sex_distribution(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate case-level sex distribution."""

    case_df = _case_level_dataframe(dataframe)
    denominator = len(case_df)

    counts = case_df[SEX_COLUMN].value_counts(
        dropna=False
    )

    result = {}

    for sex, count in counts.items():
        key = (
            "missing"
            if pd.isna(sex)
            else str(sex)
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
        analysis_id="sex_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result=result,
        denominator=denominator,
    )
from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.data.schema import CASE_ID_COLUMN


AGE_GROUP_COLUMN = "age_group"
SEX_COLUMN = "patient_patientsex"
COUNTRY_COLUMN = "country_normalized"
SERIOUSNESS_COLUMN = "serious"
EXPEDITE_COLUMN = "fulfillexpeditecriteria"


def _case_level_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Return one observation per unique case."""

    return dataframe.drop_duplicates(
        subset=[CASE_ID_COLUMN]
    ).copy()


def _cross_tabulation(
    dataframe: pd.DataFrame,
    row_column: str,
    column_column: str,
    analysis_id: str,
) -> AnalysisResult:
    """Create a deterministic case-level cross-tabulation."""

    case_df = _case_level_dataframe(dataframe)

    table = pd.crosstab(
        case_df[row_column],
        case_df[column_column],
        dropna=False,
    )

    result = {}

    for row_value in table.index:
        row_key = (
            "missing"
            if pd.isna(row_value)
            else str(row_value)
        )

        result[row_key] = {}

        for column_value in table.columns:
            if pd.isna(column_value):
                column_key = "missing"
            else:
                column_key = str(column_value).strip().lower()
                    
                if column_key == "not serious":
                    column_key = "not_serious"
                        
            result[row_key][column_key] = int(
                table.loc[row_value, column_value]
            )   
            

            result[row_key][column_key] = int(
                table.loc[row_value, column_value]
            )

    return AnalysisResult(
        analysis_id=analysis_id,
        analysis_type="cross_tabulation",
        level="case",
        metric="count",
        result=result,
        denominator=len(case_df),
    )


def analyze_seriousness_by_age_group(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate seriousness by age group."""

    return _cross_tabulation(
        dataframe=dataframe,
        row_column=AGE_GROUP_COLUMN,
        column_column=SERIOUSNESS_COLUMN,
        analysis_id="seriousness_by_age_group",
    )


def analyze_seriousness_by_sex(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate seriousness by sex."""

    return _cross_tabulation(
        dataframe=dataframe,
        row_column=SEX_COLUMN,
        column_column=SERIOUSNESS_COLUMN,
        analysis_id="seriousness_by_sex",
    )


def analyze_seriousness_by_country(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate seriousness by occurrence country."""

    return _cross_tabulation(
        dataframe=dataframe,
        row_column=COUNTRY_COLUMN,
        column_column=SERIOUSNESS_COLUMN,
        analysis_id="seriousness_by_country",
    )


def analyze_expedite_by_seriousness(
    dataframe: pd.DataFrame,
) -> AnalysisResult:
    """Calculate expedite criteria by seriousness."""

    return _cross_tabulation(
        dataframe=dataframe,
        row_column=EXPEDITE_COLUMN,
        column_column=SERIOUSNESS_COLUMN,
        analysis_id="expedite_by_seriousness",
    )
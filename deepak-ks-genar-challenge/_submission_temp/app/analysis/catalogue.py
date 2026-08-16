from __future__ import annotations

import pandas as pd

from app.analysis.models import AnalysisResult
from app.analysis.case import (
    analyze_case_count,
    analyze_case_structure,
)
from app.analysis.country import (
    analyze_country_distribution,
)
from app.analysis.demographics import (
    analyze_age_groups,
    analyze_age_availability,
    analyze_sex_distribution,
)
from app.analysis.descriptive import (
    analyze_seriousness_by_age_group,
    analyze_seriousness_by_country,
    analyze_seriousness_by_sex,
    analyze_expedite_by_seriousness,
)
from app.analysis.expedite import (
    analyze_expedite_distribution,
)
from app.analysis.outcome import (
    analyze_outcome_frequency,
)
from app.analysis.reaction import (
    analyze_reaction_frequency,
    analyze_serious_reaction_frequency,
)
from app.analysis.seriousness import (
    analyze_seriousness_distribution,
    analyze_seriousness_flags,
)
from app.analysis.trends import (
    analyze_monthly_case_frequency,
)


ANALYSES = (
    analyze_case_count,
    analyze_case_structure,
    analyze_seriousness_distribution,
    analyze_seriousness_flags,
    analyze_expedite_distribution,
    analyze_age_groups,
    analyze_age_availability,
    analyze_sex_distribution,
    analyze_country_distribution,
    analyze_reaction_frequency,
    analyze_serious_reaction_frequency,
    analyze_outcome_frequency,
    analyze_monthly_case_frequency,
    analyze_seriousness_by_age_group,
    analyze_seriousness_by_sex,
    analyze_seriousness_by_country,
    analyze_expedite_by_seriousness,
)

def run_analysis_catalogue(
    dataframe: pd.DataFrame,
) -> tuple[AnalysisResult, ...]:
    """
    Run every registered deterministic analysis.

    The catalogue only orchestrates analyses. It does not
    interpret or modify their results.
    """

    results = tuple(
        analysis(dataframe)
        for analysis in ANALYSES
    )

    return results
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AnalysisRequirement:
    analysis_id: str
    required: bool = True


@dataclass(frozen=True)
class ReportTypeConfig:
    report_type: str
    sections: tuple[str, ...]
    analysis_ids: tuple[str, ...]
    evidence_scopes: tuple[str, ...] = ()
    required_metrics: tuple[str, ...] = (
        "numerical_accuracy",
        "grounding_accuracy",
        "unsupported_claim_rate",
        "evidence_traceability",
        "section_completeness",
        "validation_failure_rate",
    )
    model_version: str = "1.0"
    analysis_version: str = "1.0"
    prompt_versions: dict[str, str] = field(default_factory=lambda: {
        "system": "1.0",
        "generation": "1.0",
        "reasoning": "1.0",
    })
    dataset_version: str = "1.0"
    metadata: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "report_type": self.report_type,
            "sections": list(self.sections),
            "analysis_ids": list(self.analysis_ids),
            "evidence_scopes": list(self.evidence_scopes),
            "required_metrics": list(self.required_metrics),
            "model_version": self.model_version,
            "analysis_version": self.analysis_version,
            "prompt_versions": dict(self.prompt_versions),
            "dataset_version": self.dataset_version,
            "metadata": dict(self.metadata),
        }


PADER_REPORT_TYPE = ReportTypeConfig(
    report_type="PADER",
    sections=(
        "reporting_period",
        "narrative_summary_analysis",
        "summary_analysis_cases",
        "reaction_adverse_event_analysis",
        "serious_cases_15_day_alerts",
        "trends_important_observations",
        "history_of_actions",
        "case_index_listing",
    ),
    analysis_ids=(
        "case_count",
        "case_structure",
        "seriousness_distribution",
        "seriousness_flags",
        "expedite_distribution",
        "age_group_distribution",
        "age_availability",
        "sex_distribution",
        "country_distribution",
        "reaction_frequency",
        "serious_reaction_frequency",
        "outcome_frequency",
        "monthly_case_frequency",
        "seriousness_by_age_group",
        "seriousness_by_sex",
        "seriousness_by_country",
        "expedite_by_seriousness",
    ),
    evidence_scopes=(
        "case",
        "age_group",
        "sex",
        "country",
        "reaction",
        "outcome",
        "month",
        "seriousness_flag",
    ),
    metadata={
        "notes": "Current PADER configuration maps to the existing deterministic report sections and evidence catalogue.",
    },
)

PSUR_REPORT_TYPE = ReportTypeConfig(
    report_type="PSUR",
    sections=("executive_summary", "safety_summary"),
    analysis_ids=("case_count", "reaction_frequency"),
    evidence_scopes=("case", "reaction"),
    metadata={
        "status": "configuration_placeholder",
        "notes": "PSUR sections are configuration-ready placeholders; full regulatory mapping not implemented.",
    },
)

PBRER_REPORT_TYPE = ReportTypeConfig(
    report_type="PBRER",
    sections=("overview", "signal_evaluation"),
    analysis_ids=("case_count", "reaction_frequency"),
    evidence_scopes=("case", "reaction"),
    metadata={
        "status": "configuration_placeholder",
        "notes": "PBRER sections are configuration-ready placeholders; full regulatory mapping not implemented.",
    },
)

DSUR_REPORT_TYPE = ReportTypeConfig(
    report_type="DSUR",
    sections=("summary", "safety_evaluation"),
    analysis_ids=("case_count", "country_distribution"),
    evidence_scopes=("case", "country"),
    metadata={
        "status": "configuration_placeholder",
        "notes": "DSUR sections are configuration-ready placeholders; full regulatory mapping not implemented.",
    },
)

REPORT_TYPE_CONFIGS = {
    "PADER": PADER_REPORT_TYPE,
    "PSUR": PSUR_REPORT_TYPE,
    "PBRER": PBRER_REPORT_TYPE,
    "DSUR": DSUR_REPORT_TYPE,
}


def get_report_type_config(report_type: str) -> ReportTypeConfig:
    if report_type not in REPORT_TYPE_CONFIGS:
        raise KeyError(f"Unknown report type: {report_type}")
    return REPORT_TYPE_CONFIGS[report_type]


def build_version1_engine(report_type: str) -> ReportTypeConfig:
    return get_report_type_config(report_type)

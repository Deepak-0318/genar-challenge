from __future__ import annotations

from datetime import datetime, timezone
from statistics import mean

from app.evaluation.models import (
    AggregateEvaluationResult,
    EvaluationConfiguration,
    MetricResult,
    ReportEvaluationResult,
)


def _safe_ratio(numerator: int, denominator: int) -> float:
    if denominator == 0:
        return 0.0
    return float(numerator) / float(denominator)


def _metric_result(name: str, numerator: int, denominator: int) -> MetricResult:
    return MetricResult(
        name=name,
        numerator=numerator,
        denominator=denominator,
        value=_safe_ratio(numerator, denominator),
    )


def evaluate_single_report(
    *,
    report_id: str | None = None,
    numerical_accuracy: tuple[int, int] | None = None,
    grounding_accuracy: tuple[int, int] | None = None,
    unsupported_claim_rate: tuple[int, int] | None = None,
    evidence_traceability: tuple[int, int] | None = None,
    section_completeness: tuple[int, int] | None = None,
    validation_failure_rate: tuple[int, int] | None = None,
    metadata: dict | None = None,
) -> ReportEvaluationResult:
    metrics = {
        "numerical_accuracy": _metric_result(
            "numerical_accuracy",
            *(numerical_accuracy or (0, 0)),
        ),
        "grounding_accuracy": _metric_result(
            "grounding_accuracy",
            *(grounding_accuracy or (0, 0)),
        ),
        "unsupported_claim_rate": _metric_result(
            "unsupported_claim_rate",
            *(unsupported_claim_rate or (0, 0)),
        ),
        "evidence_traceability": _metric_result(
            "evidence_traceability",
            *(evidence_traceability or (0, 0)),
        ),
        "section_completeness": _metric_result(
            "section_completeness",
            *(section_completeness or (0, 0)),
        ),
        "validation_failure_rate": _metric_result(
            "validation_failure_rate",
            *(validation_failure_rate or (0, 0)),
        ),
    }

    totals = {
        key: value.numerator for key, value in metrics.items()
    }

    return ReportEvaluationResult(
        report_id=report_id,
        metrics=metrics,
        totals=totals,
        config_version="1.0",
        timestamp=datetime.now(timezone.utc),
    )


def aggregate_evaluations(
    evaluations: list[ReportEvaluationResult],
    evaluation_id: str = "aggregate_eval",
) -> AggregateEvaluationResult:
    if not evaluations:
        return AggregateEvaluationResult(
            evaluation_id=evaluation_id,
            total_reports=0,
            metrics={
                name: _metric_result(name, 0, 0)
                for name in (
                    "numerical_accuracy",
                    "grounding_accuracy",
                    "unsupported_claim_rate",
                    "evidence_traceability",
                    "section_completeness",
                    "validation_failure_rate",
                )
            },
            totals={
                name: 0
                for name in (
                    "numerical_accuracy",
                    "grounding_accuracy",
                    "unsupported_claim_rate",
                    "evidence_traceability",
                    "section_completeness",
                    "validation_failure_rate",
                )
            },
            config_version="1.0",
            timestamp=datetime.now(timezone.utc),
        )

    metric_names = list(evaluations[0].metrics.keys())
    aggregated = {}
    totals = {}

    for metric_name in metric_names:
        numerators = [item.metrics[metric_name].numerator for item in evaluations]
        denominators = [item.metrics[metric_name].denominator for item in evaluations]
        total_numerator = sum(numerators)
        total_denominator = sum(denominators)
        aggregated[metric_name] = _metric_result(metric_name, total_numerator, total_denominator)
        totals[metric_name] = total_numerator

    return AggregateEvaluationResult(
        evaluation_id=evaluation_id,
        total_reports=len(evaluations),
        metrics=aggregated,
        totals=totals,
        config_version="1.0",
        timestamp=datetime.now(timezone.utc),
    )


class EvaluationEngine:
    def __init__(self, configuration: EvaluationConfiguration | None = None) -> None:
        self.configuration = configuration or EvaluationConfiguration()

    def evaluate_report(self, report_id: str | None = None, **metrics) -> ReportEvaluationResult:
        return evaluate_single_report(report_id=report_id, **metrics)

    def aggregate(self, evaluations: list[ReportEvaluationResult], evaluation_id: str = "aggregate_eval") -> AggregateEvaluationResult:
        return aggregate_evaluations(evaluations, evaluation_id=evaluation_id)

    def evaluate_many(self, report_inputs: list[dict]) -> list[ReportEvaluationResult]:
        return [self.evaluate_report(**item) for item in report_inputs]

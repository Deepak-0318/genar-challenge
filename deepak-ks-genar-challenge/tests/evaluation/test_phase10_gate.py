from __future__ import annotations

from app.evaluation.engine import EvaluationEngine, aggregate_evaluations, evaluate_single_report


def test_evaluation_framework_supports_single_report():
    result = evaluate_single_report(
        report_id="report_01",
        numerical_accuracy=(9, 10),
        grounding_accuracy=(8, 10),
        unsupported_claim_rate=(1, 10),
        evidence_traceability=(10, 10),
        section_completeness=(8, 8),
        validation_failure_rate=(0, 10),
    )

    assert result.report_id == "report_01"
    assert result.metrics["numerical_accuracy"].value == 0.9
    assert result.metrics["grounding_accuracy"].value == 0.8


def test_evaluation_framework_supports_multiple_reports_and_aggregation():
    engine = EvaluationEngine()
    reports = [
        {"report_id": "r1", "numerical_accuracy": (5, 5), "grounding_accuracy": (4, 5), "unsupported_claim_rate": (1, 5), "evidence_traceability": (5, 5), "section_completeness": (4, 4), "validation_failure_rate": (1, 5)},
        {"report_id": "r2", "numerical_accuracy": (4, 5), "grounding_accuracy": (5, 5), "unsupported_claim_rate": (0, 5), "evidence_traceability": (5, 5), "section_completeness": (4, 4), "validation_failure_rate": (0, 5)},
    ]
    evaluations = engine.evaluate_many(reports)
    aggregate = engine.aggregate(evaluations)

    assert len(evaluations) == 2
    assert aggregate.total_reports == 2
    assert aggregate.metrics["numerical_accuracy"].value == 0.9
    assert aggregate.metrics["grounding_accuracy"].value == 0.9


def test_zero_denominator_is_handled_safely():
    result = evaluate_single_report(report_id="empty", numerical_accuracy=(0, 0))
    assert result.metrics["numerical_accuracy"].value == 0.0
    assert result.metrics["numerical_accuracy"].denominator == 0


def test_perfect_results_are_supported():
    result = evaluate_single_report(
        report_id="report_perfect",
        numerical_accuracy=(10, 10),
        grounding_accuracy=(10, 10),
        unsupported_claim_rate=(0, 10),
        evidence_traceability=(10, 10),
        section_completeness=(8, 8),
        validation_failure_rate=(0, 10),
    )
    for metric in result.metrics.values():
        assert metric.value >= 0.0


def test_deliberately_bad_results_are_supported():
    result = evaluate_single_report(
        report_id="report_bad",
        numerical_accuracy=(1, 10),
        grounding_accuracy=(2, 10),
        unsupported_claim_rate=(8, 10),
        evidence_traceability=(2, 10),
        section_completeness=(3, 8),
        validation_failure_rate=(8, 10),
    )
    assert result.metrics["numerical_accuracy"].value == 0.1
    assert result.metrics["unsupported_claim_rate"].value == 0.8

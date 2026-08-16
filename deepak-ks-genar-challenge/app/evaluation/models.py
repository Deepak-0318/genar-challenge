from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class MetricResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    numerator: int = 0
    denominator: int = 0
    value: float = 0.0


class ReportEvaluationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_id: str | None = None
    metrics: dict[str, MetricResult] = Field(default_factory=dict)
    totals: dict[str, int] = Field(default_factory=dict)
    config_version: str = "1.0"
    timestamp: datetime | None = None

    def metric(self, name: str) -> MetricResult:
        return self.metrics[name]


class AggregateEvaluationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evaluation_id: str = Field(min_length=1)
    total_reports: int = 0
    metrics: dict[str, MetricResult] = Field(default_factory=dict)
    totals: dict[str, int] = Field(default_factory=dict)
    config_version: str = "1.0"
    timestamp: datetime | None = None


class EvaluationConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evaluation_version: str = "1.0"
    required_metrics: tuple[str, ...] = (
        "numerical_accuracy",
        "grounding_accuracy",
        "unsupported_claim_rate",
        "evidence_traceability",
        "section_completeness",
        "validation_failure_rate",
    )
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluationRun(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1)
    report_id: str | None = None
    configuration: EvaluationConfiguration = Field(default_factory=EvaluationConfiguration)
    metrics: dict[str, MetricResult] = Field(default_factory=dict)
    timestamp: datetime | None = None

    def ensure_timestamp(self) -> datetime:
        if self.timestamp is None:
            self.timestamp = datetime.now(timezone.utc)
        return self.timestamp

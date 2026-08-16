from __future__ import annotations

import re
from typing import Any

from app.analysis.models import AnalysisResult
from app.evidence.models import Evidence
from app.evidence.metadata import (
    ANALYSIS_METADATA,
    AnalysisMetadata,
)


def normalize_identifier(value: object) -> str:
    text = str(value).strip().lower()

    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text)

    return text.strip("_")


def build_evidence_id(
    analysis_id: str,
    scope: str,
    metric: str,
    subject: str | None = None,
) -> str:
    parts = [
        normalize_identifier(analysis_id),
        normalize_identifier(scope),
        normalize_identifier(metric),
    ]

    if subject is not None:
        parts.append(normalize_identifier(subject))

    return ":".join(parts)


def _create_evidence(
    result: AnalysisResult,
    metadata: AnalysisMetadata,
    *,
    subject: str | None,
    value: Any,
    metric: str | None = None,
) -> Evidence:

    evidence_metric = metric or result.metric

    evidence_id = build_evidence_id(
        result.analysis_id,
        metadata.finding_scope,
        evidence_metric,
        subject,
    )

    return Evidence(
        evidence_id=evidence_id,
        analysis_id=result.analysis_id,
        analysis_type=metadata.analysis_type,
        scope=metadata.finding_scope,
        metric=evidence_metric,
        subject=subject,
        value=value,
        denominator=result.denominator,
        source_fields=metadata.source_fields,
        source_level=metadata.analysis_level,
        metadata={
            "description": metadata.description,
            "derived_fields": metadata.derived_fields,
        },
    )


def _generate_scalar_evidence(
    result: AnalysisResult,
    metadata: AnalysisMetadata,
) -> list[Evidence]:

    return [
        _create_evidence(
            result,
            metadata,
            subject="all_cases",
            value=result.result,
        )
    ]


def _generate_keyed_evidence(
    result: AnalysisResult,
    metadata: AnalysisMetadata,
) -> list[Evidence]:
    evidence = []
    for subject, value in result.result.items():
        evidence.append(
            _create_evidence(
                result,
                metadata,
                subject=str(subject),
                value=_primary_value(
                    result,
                    value,
                ),
            )
        )
    return evidence


def generate_evidence(
    result: AnalysisResult,
) -> tuple[Evidence, ...]:
    """
    Convert one deterministic AnalysisResult into traceable Evidence.
    """

    if result.analysis_id not in ANALYSIS_METADATA:
        raise ValueError(
            f"Unregistered analysis: {result.analysis_id}"
        )

    metadata = ANALYSIS_METADATA[result.analysis_id]

    if result.analysis_id == "seriousness_distribution":
        evidence = (
            _generate_seriousness_distribution_evidence(
                result,
                metadata,
            )
        )

    elif result.analysis_id == "seriousness_flags":
        evidence = (
            _generate_seriousness_flags_evidence(
                result,
                metadata,
            )
        )

    elif result.analysis_type == "cross_tabulation":
        evidence = (
            _generate_cross_tabulation_evidence(
                result,
                metadata,
            )
        )

    elif not isinstance(result.result, dict):
        evidence = _generate_scalar_evidence(
            result,
            metadata,
        )

    else:
        evidence = _generate_keyed_evidence(
            result,
            metadata,
        )

    return tuple(evidence)

    
def _primary_value(
    result: AnalysisResult,
    value: object,
) -> object:
    """
    Extract the primary deterministic value from a nested
    result entry.

    The AnalysisResult.metric determines which field represents
    the primary finding value.
    """

    if not isinstance(value, dict):
        return value

    metric = result.metric

    metric_to_value_key = {
        "case_count_and_percentage": "case_count",
        "monthly_case_count_and_percentage": "case_count",
        "count_and_percentage": "count",
        "case_count": "case_count",
        "seriousness_stratified_case_frequency":
            "total_case_count",
    }

    value_key = metric_to_value_key.get(metric)

    if value_key is not None and value_key in value:
        return value[value_key]

    return value

def _generate_seriousness_distribution_evidence(
    result: AnalysisResult,
    metadata: AnalysisMetadata,
) -> list[Evidence]:
    """Generate one evidence item for each seriousness category."""

    counts = result.result.get("counts", {})

    evidence = []

    for subject, value in counts.items():
        evidence.append(
            _create_evidence(
                result,
                metadata,
                subject=str(subject),
                value=value,
            )
        )

    return evidence

def _generate_seriousness_flags_evidence(
    result: AnalysisResult,
    metadata: AnalysisMetadata,
) -> list[Evidence]:
    """
    Generate one evidence item per seriousness flag.

    The primary value is the number of cases where the
    flag is affirmative.
    """

    evidence = []

    for subject, values in result.result.items():
        if not isinstance(values, dict):
            continue

        value = values.get("yes")

        evidence.append(
            _create_evidence(
                result,
                metadata,
                subject=str(subject),
                value=value,
            )
        )

    return evidence

def _generate_cross_tabulation_evidence(
    result: AnalysisResult,
    metadata: AnalysisMetadata,
) -> list[Evidence]:
    """
    Flatten a two-dimensional case-level cross-tabulation.

    Example:

        {
            "65-74": {
                "not_serious": 1,
                "serious": 266,
            }
        }

    becomes evidence subjects:

        65-74:not_serious
        65-74:serious
    """

    evidence = []

    for row_subject, values in result.result.items():
        if not isinstance(values, dict):
            continue

        for column_subject, value in values.items():
            subject = (
                f"{row_subject}:{column_subject}"
            )

            evidence.append(
                _create_evidence(
                    result,
                    metadata,
                    subject=subject,
                    value=value,
                )
            )

    return evidence

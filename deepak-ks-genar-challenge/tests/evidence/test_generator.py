from app.evidence.generator import (
    build_evidence_id,
    normalize_identifier,
)


def test_normalize_identifier():
    assert normalize_identifier(
        "Acute Kidney Injury"
    ) == "acute_kidney_injury"


def test_normalize_identifier_removes_special_characters():
    assert normalize_identifier(
        "2025-07"
    ) == "2025_07"


def test_build_evidence_id_with_subject():
    result = build_evidence_id(
        analysis_id="reaction_frequency",
        scope="case",
        metric="case_count",
        subject="Acute Kidney Injury",
    )

    assert result == (
        "reaction_frequency:case:case_count:"
        "acute_kidney_injury"
    )


def test_build_evidence_id_without_subject():
    result = build_evidence_id(
        analysis_id="case_count",
        scope="case",
        metric="count",
    )

    assert result == "case_count:case:count"


def test_evidence_id_is_deterministic():
    first = build_evidence_id(
        "reaction_frequency",
        "case",
        "case_count",
        "Acute Kidney Injury",
    )

    second = build_evidence_id(
        "reaction_frequency",
        "case",
        "case_count",
        "Acute Kidney Injury",
    )

    assert first == second


def test_different_subjects_produce_different_ids():
    first = build_evidence_id(
        "reaction_frequency",
        "case",
        "case_count",
        "Acute Kidney Injury",
    )

    second = build_evidence_id(
        "reaction_frequency",
        "case",
        "case_count",
        "Hypotension",
    )

    assert first != second
    
import pandas as pd

from app.analysis.models import AnalysisResult
from app.evidence.generator import generate_evidence
from app.evidence.metadata import ANALYSIS_METADATA


def test_generate_scalar_case_count_evidence():
    result = AnalysisResult(
        analysis_id="case_count",
        analysis_type="case_count",
        level="case",
        metric="count",
        result=1024,
        denominator=None,
    )

    evidence = generate_evidence(result)

    assert len(evidence) == 1

    item = evidence[0]

    assert item.analysis_id == "case_count"
    assert item.scope == "case"
    assert item.metric == "count"
    assert item.subject == "all_cases"
    assert item.value == 1024
    assert item.source_fields == ("safetyreportid",)
    assert item.source_level == "case"


def test_generate_keyed_frequency_evidence():
    result = AnalysisResult(
        analysis_id="reaction_frequency",
        analysis_type="frequency",
        level="case",
        metric="case_count",
        result={
            "Acute kidney injury": {
                "case_count": 80,
                "percentage": 7.8125,
            },
            "Hypotension": {
                "case_count": 45,
                "percentage": 4.3945,
            },
        },
        denominator=1024,
    )

    evidence = generate_evidence(result)

    assert len(evidence) == 2

    acute = next(
        item
        for item in evidence
        if item.subject == "Acute kidney injury"
    )

    assert acute.value == 80
    assert acute.denominator == 1024
    assert acute.scope == "reaction"
    assert (
        "patient_reaction_reactionmeddrapt"
        in acute.source_fields
    )


def test_generate_monthly_frequency_evidence():
    result = AnalysisResult(
        analysis_id="monthly_case_frequency",
        analysis_type="time_distribution",
        level="case",
        metric="case_count",
        result={
            "2025-06": 84,
            "2025-07": 109,
        },
        denominator=1024,
    )

    evidence = generate_evidence(result)

    assert len(evidence) == 2

    july = next(
        item
        for item in evidence
        if item.subject == "2025-07"
    )

    assert july.value == 109
    assert july.scope == "month"
    assert july.denominator == 1024
    assert july.source_fields == (
        "safetyreportid",
        "receivedate",
    )


def test_generated_evidence_ids_are_deterministic():
    result = AnalysisResult(
        analysis_id="case_count",
        analysis_type="case_count",
        level="case",
        metric="count",
        result=1024,
    )

    first = generate_evidence(result)
    second = generate_evidence(result)

    assert first == second


def test_metadata_is_propagated():
    result = AnalysisResult(
        analysis_id="country_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result={
            "eu": {
                "count": 325,
                "percentage": 31.7383,
            },
        },
        denominator=1024,
    )

    evidence = generate_evidence(result)

    assert len(evidence) == 1

    item = evidence[0]

    metadata = ANALYSIS_METADATA[
        "country_distribution"
    ]

    assert item.analysis_type == metadata.analysis_type
    assert item.source_fields == metadata.source_fields
    assert item.source_level == metadata.analysis_level
    
def test_generate_seriousness_distribution_evidence():
    result = AnalysisResult(
        analysis_id="seriousness_distribution",
        analysis_type="distribution",
        level="case",
        metric="count_and_percentage",
        result={
            "counts": {
                "serious": 1023,
                "not_serious": 1,
            },
            "percentages": {
                "serious": 99.9023,
                "not_serious": 0.0977,
            },
        },
        denominator=1024,
    )

    evidence = generate_evidence(result)

    serious = next(
        item
        for item in evidence
        if item.subject == "serious"
    )

    assert serious.value == 1023
    assert serious.scope == "case"


def test_generate_seriousness_flags_evidence():
    result = AnalysisResult(
        analysis_id="seriousness_flags",
        analysis_type="flag_distribution",
        level="case",
        metric="count_and_percentage",
        result={
            "death": {
                "yes": 67,
                "no": 957,
                "yes_percentage": 6.543,
            },
        },
        denominator=1024,
    )

    evidence = generate_evidence(result)

    assert len(evidence) == 1

    death = evidence[0]

    assert death.subject == "death"
    assert death.value == 67
    assert death.scope == "seriousness_flag"


def test_generate_cross_tabulation_evidence():
    result = AnalysisResult(
        analysis_id="seriousness_by_age_group",
        analysis_type="cross_tabulation",
        level="case",
        metric="count",
        result={
            "65-74": {
                "not_serious": 1,
                "serious": 266,
            },
        },
        denominator=1024,
    )

    evidence = generate_evidence(result)

    serious = next(
        item
        for item in evidence
        if item.subject == "65-74:serious"
    )

    assert serious.value == 266
    assert serious.scope == "age_group"
from __future__ import annotations

from version1.config import (
    DSUR_REPORT_TYPE,
    PADER_REPORT_TYPE,
    PBRER_REPORT_TYPE,
    PSUR_REPORT_TYPE,
    build_version1_engine,
    get_report_type_config,
)


def test_pader_configuration_exists():
    config = get_report_type_config("PADER")
    assert config.report_type == "PADER"
    assert config.sections
    assert "reporting_period" in config.sections


def test_same_engine_can_consume_report_configuration():
    config = build_version1_engine("PADER")
    assert config.report_type == "PADER"
    assert config.analysis_ids
    assert config.model_version == "1.0"


def test_required_pader_sections_are_configurable():
    assert len(PADER_REPORT_TYPE.sections) == 8
    assert PADER_REPORT_TYPE.sections[0] == "reporting_period"


def test_analysis_dependencies_are_configurable():
    assert "case_count" in PADER_REPORT_TYPE.analysis_ids
    assert "reaction_frequency" in PADER_REPORT_TYPE.analysis_ids


def test_prompt_versions_are_traceable():
    assert PADER_REPORT_TYPE.prompt_versions["system"] == "1.0"
    assert PADER_REPORT_TYPE.prompt_versions["generation"] == "1.0"
    assert PADER_REPORT_TYPE.prompt_versions["reasoning"] == "1.0"


def test_dataset_version_is_traceable():
    assert PADER_REPORT_TYPE.dataset_version == "1.0"


def test_analysis_version_is_traceable():
    assert PADER_REPORT_TYPE.analysis_version == "1.0"


def test_model_version_is_traceable():
    assert PADER_REPORT_TYPE.model_version == "1.0"


def test_evidence_tracing_still_works():
    config = get_report_type_config("PADER")
    assert "reaction" in config.evidence_scopes
    assert "country" in config.evidence_scopes


def test_evaluation_configuration_is_available():
    assert "numerical_accuracy" in PADER_REPORT_TYPE.required_metrics
    assert "validation_failure_rate" in PADER_REPORT_TYPE.required_metrics


def test_future_report_types_are_represented_without_separate_engines():
    assert PSUR_REPORT_TYPE.report_type == "PSUR"
    assert PBRER_REPORT_TYPE.report_type == "PBRER"
    assert DSUR_REPORT_TYPE.report_type == "DSUR"
    assert len({PSUR_REPORT_TYPE.report_type, PBRER_REPORT_TYPE.report_type, DSUR_REPORT_TYPE.report_type}) == 3

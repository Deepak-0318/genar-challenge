from app.evidence.models import Evidence


def test_evidence_can_be_created():
    evidence = Evidence(
        evidence_id="case_count:case:count:all_cases",
        analysis_id="case_count",
        analysis_type="case_count",
        scope="case",
        metric="count",
        subject="all_cases",
        value=1024,
        denominator=None,
        source_fields=("safetyreportid",),
        source_level="case",
        metadata={},
    )

    assert evidence.evidence_id == (
        "case_count:case:count:all_cases"
    )
    assert evidence.analysis_id == "case_count"
    assert evidence.scope == "case"
    assert evidence.value == 1024
    assert evidence.source_fields == ("safetyreportid",)


def test_evidence_is_immutable():
    evidence = Evidence(
        evidence_id="test",
        analysis_id="case_count",
        analysis_type="case_count",
        scope="case",
        metric="count",
        subject="all_cases",
        value=1024,
        denominator=None,
        source_fields=("safetyreportid",),
        source_level="case",
        metadata={},
    )

    try:
        evidence.value = 999
        assert False, "Evidence should be immutable"
    except AttributeError:
        pass
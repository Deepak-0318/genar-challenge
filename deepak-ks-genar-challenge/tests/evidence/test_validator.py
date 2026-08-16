from dataclasses import replace

from app.analysis.catalogue import run_analysis_catalogue
from app.evidence.catalogue import build_evidence_catalogue
from app.evidence.validator import validate_evidence_catalogue
from tests.analysis.test_catalogue import get_dataframe


def get_catalogue():
    dataframe = get_dataframe()
    results = run_analysis_catalogue(dataframe)
    return build_evidence_catalogue(results)


def test_valid_catalogue():
    catalogue = get_catalogue()

    result = validate_evidence_catalogue(catalogue)

    assert result.valid is True
    assert result.issues == ()


def test_catalogue_counts_are_valid():
    catalogue = get_catalogue()

    result = validate_evidence_catalogue(catalogue)

    assert result.valid
    
def test_duplicate_evidence_id_is_detected():
    catalogue = get_catalogue()

    first = catalogue.evidence[0]

    duplicate = first

    broken = replace(
        catalogue,
        evidence=(
            first,
            duplicate,
            *catalogue.evidence[1:],
        ),
        evidence_count=catalogue.evidence_count + 1,
    )

    result = validate_evidence_catalogue(broken)

    assert result.valid is False

    assert any(
        issue.code == "DUPLICATE_EVIDENCE_ID"
        for issue in result.issues
    )
    
def test_missing_source_fields_are_detected():
    catalogue = get_catalogue()

    first = catalogue.evidence[0]

    broken_first = replace(
        first,
        source_fields=(),
    )

    broken = replace(
        catalogue,
        evidence=(
            broken_first,
            *catalogue.evidence[1:],
        ),
    )

    result = validate_evidence_catalogue(broken)

    assert result.valid is False

    assert any(
        issue.code == "MISSING_SOURCE_FIELDS"
        for issue in result.issues
    )
    
def test_unknown_analysis_is_detected():
    catalogue = get_catalogue()

    first = catalogue.evidence[0]

    broken_first = replace(
        first,
        analysis_id="unknown_analysis",
    )

    broken = replace(
        catalogue,
        evidence=(
            broken_first,
            *catalogue.evidence[1:],
        ),
    )

    result = validate_evidence_catalogue(broken)

    assert result.valid is False

    assert any(
        issue.code == "UNKNOWN_ANALYSIS"
        for issue in result.issues
    )
    

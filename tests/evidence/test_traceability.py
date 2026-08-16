from app.analysis.catalogue import run_analysis_catalogue
from app.evidence.catalogue import build_evidence_catalogue
from app.evidence.validator import validate_evidence_catalogue
from tests.analysis.test_catalogue import get_dataframe


def get_catalogue():
    dataframe = get_dataframe()
    results = run_analysis_catalogue(dataframe)
    return build_evidence_catalogue(results)


def test_every_analysis_has_traceable_evidence():
    dataframe = get_dataframe()

    results = run_analysis_catalogue(dataframe)
    catalogue = build_evidence_catalogue(results)

    result = validate_evidence_catalogue(catalogue)

    assert result.valid is True

    result_analysis_ids = {
        item.analysis_id
        for item in results
    }

    evidence_analysis_ids = {
        item.analysis_id
        for item in catalogue.evidence
    }

    assert result_analysis_ids == evidence_analysis_ids


def test_every_evidence_has_traceability_fields():
    catalogue = get_catalogue()

    for evidence in catalogue.evidence:
        assert evidence.evidence_id
        assert evidence.analysis_id
        assert evidence.analysis_type
        assert evidence.scope
        assert evidence.metric
        assert evidence.source_level
        assert evidence.source_fields


def test_evidence_ids_are_unique():
    catalogue = get_catalogue()

    evidence_ids = [
        item.evidence_id
        for item in catalogue.evidence
    ]

    assert len(evidence_ids) == len(set(evidence_ids))


def test_evidence_ids_are_deterministic():
    dataframe = get_dataframe()

    results_1 = run_analysis_catalogue(dataframe)
    results_2 = run_analysis_catalogue(dataframe)

    catalogue_1 = build_evidence_catalogue(results_1)
    catalogue_2 = build_evidence_catalogue(results_2)

    ids_1 = [
        item.evidence_id
        for item in catalogue_1.evidence
    ]

    ids_2 = [
        item.evidence_id
        for item in catalogue_2.evidence
    ]

    assert ids_1 == ids_2
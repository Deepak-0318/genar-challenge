from app.analysis.catalogue import run_analysis_catalogue
from app.evidence.catalogue import (
    CATALOGUE_VERSION,
    build_evidence_catalogue,
)
from tests.analysis.test_catalogue import get_dataframe


def get_catalogue():
    dataframe = get_dataframe()
    results = run_analysis_catalogue(dataframe)

    return build_evidence_catalogue(results)


def test_catalogue_contains_all_analyses():
    catalogue = get_catalogue()

    assert catalogue.analysis_count == 17


def test_catalogue_evidence_count_matches():
    catalogue = get_catalogue()

    assert catalogue.evidence_count == len(
        catalogue.evidence
    )


def test_catalogue_version():
    catalogue = get_catalogue()

    assert catalogue.version == CATALOGUE_VERSION


def test_lookup_by_evidence_id():
    catalogue = get_catalogue()

    first = catalogue.evidence[0]

    found = catalogue.get_by_id(
        first.evidence_id
    )

    assert found == first


def test_lookup_by_analysis():
    catalogue = get_catalogue()

    evidence = catalogue.get_by_analysis(
        "reaction_frequency"
    )

    assert evidence
    assert all(
        item.analysis_id == "reaction_frequency"
        for item in evidence
    )


def test_lookup_by_scope():
    catalogue = get_catalogue()

    evidence = catalogue.get_by_scope(
        "reaction"
    )

    assert evidence
    assert all(
        item.scope == "reaction"
        for item in evidence
    )


def test_catalogue_to_dict():
    catalogue = get_catalogue()

    data = catalogue.to_dict()

    assert data["version"] == CATALOGUE_VERSION
    assert data["analysis_count"] == 17
    assert data["evidence_count"] == len(
        data["evidence"]
    )
    assert isinstance(data["evidence"], list)
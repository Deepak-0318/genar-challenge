from app.analysis.catalogue import run_analysis_catalogue
from app.evidence.generator import generate_evidence
from app.evidence.metadata import ANALYSIS_METADATA


def test_all_registered_analyses_generate_evidence():
    from tests.analysis.test_catalogue import get_dataframe

    dataframe = get_dataframe()

    results = run_analysis_catalogue(dataframe)

    assert len(results) == len(ANALYSIS_METADATA)

    for result in results:
        assert result.analysis_id in ANALYSIS_METADATA

        evidence = generate_evidence(result)

        assert evidence, (
            f"No evidence generated for "
            f"{result.analysis_id}"
        )

        for item in evidence:
            assert item.analysis_id == result.analysis_id
            assert item.evidence_id
            assert item.source_fields
            assert item.source_level
            assert item.scope
            assert item.metric
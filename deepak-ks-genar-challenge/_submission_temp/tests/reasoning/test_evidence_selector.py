from collections import Counter

import pytest

from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.models import Evidence
from app.reasoning.evidence_selector import (
    select_evidence_by_analysis,
    select_evidence_for_section,
)


def make_evidence(
    evidence_id: str,
    analysis_id: str,
    subject: str,
    value: int = 10,
) -> Evidence:
    return Evidence(
        evidence_id=evidence_id,
        analysis_id=analysis_id,
        analysis_type="distribution",
        scope="case",
        metric="count",
        subject=subject,
        value=value,
        denominator=100,
        source_fields=("safetyreportid",),
        source_level="case",
        metadata={},
    )


def make_catalogue(
    *evidence: Evidence,
) -> EvidenceCatalogue:
    return EvidenceCatalogue(
        version="1.0",
        evidence=tuple(evidence),
        analysis_count=len(
            {item.analysis_id for item in evidence}
        ),
        evidence_count=len(evidence),
        metadata={},
    )


def test_select_reaction_profile_evidence():
    catalogue = make_catalogue(
        make_evidence(
            "reaction_frequency:reaction:case_count:a",
            "reaction_frequency",
            "Reaction A",
        ),
        make_evidence(
            "serious_reaction_frequency:reaction:case_count:b",
            "serious_reaction_frequency",
            "Reaction B",
        ),
        make_evidence(
            "country_distribution:country:case_count:france",
            "country_distribution",
            "france",
        ),
    )

    selected = select_evidence_for_section(
        catalogue,
        "reaction_profile",
    )

    assert {
        item.analysis_id
        for item in selected
    } == {
        "reaction_frequency",
        "serious_reaction_frequency",
    }

    # The configured value is a MAXIMUM of 20 per analysis,
    # not a requirement to return 20 records when fewer exist.
    assert len(selected) == 2


def test_reaction_profile_limits_each_analysis():
    reaction_evidence = [
        make_evidence(
            f"reaction_frequency:reaction:case_count:{i}",
            "reaction_frequency",
            f"Reaction {i}",
            value=i,
        )
        for i in range(30)
    ]

    serious_evidence = [
        make_evidence(
            f"serious_reaction_frequency:reaction:case_count:{i}",
            "serious_reaction_frequency",
            f"Serious Reaction {i}",
            value=i,
        )
        for i in range(30)
    ]

    catalogue = make_catalogue(
        *reaction_evidence,
        *serious_evidence,
    )

    selected = select_evidence_for_section(
        catalogue,
        "reaction_profile",
    )

    counts = Counter(
        item.analysis_id
        for item in selected
    )

    assert counts["reaction_frequency"] == 20
    assert counts["serious_reaction_frequency"] == 20
    assert len(selected) == 40


def test_reaction_profile_selects_highest_values():
    evidence = [
        make_evidence(
            f"reaction_frequency:reaction:case_count:{i}",
            "reaction_frequency",
            f"Reaction {i}",
            value=i,
        )
        for i in range(30)
    ]

    catalogue = make_catalogue(*evidence)

    selected = select_evidence_for_section(
        catalogue,
        "reaction_profile",
    )

    selected_values = [
        item.value
        for item in selected
    ]

    assert selected_values == list(
        range(29, 9, -1)
    )


def test_reaction_profile_selection_is_deterministic():
    evidence = [
        make_evidence(
            f"reaction_frequency:reaction:case_count:{i}",
            "reaction_frequency",
            f"Reaction {i}",
            value=i,
        )
        for i in range(30)
    ]

    catalogue_1 = make_catalogue(
        *evidence
    )

    catalogue_2 = make_catalogue(
        *reversed(evidence)
    )

    selected_1 = select_evidence_for_section(
        catalogue_1,
        "reaction_profile",
    )

    selected_2 = select_evidence_for_section(
        catalogue_2,
        "reaction_profile",
    )

    ids_1 = [
        item.evidence_id
        for item in selected_1
    ]

    ids_2 = [
        item.evidence_id
        for item in selected_2
    ]

    assert ids_1 == ids_2


def test_disallowed_analysis_is_excluded():
    catalogue = make_catalogue(
        make_evidence(
            "reaction_frequency:reaction:case_count:a",
            "reaction_frequency",
            "Reaction A",
        ),
        make_evidence(
            "country_distribution:country:case_count:france",
            "country_distribution",
            "france",
        ),
    )

    selected = select_evidence_for_section(
        catalogue,
        "reaction_profile",
    )

    assert all(
        item.analysis_id == "reaction_frequency"
        for item in selected
    )


def test_unknown_section_is_rejected():
    catalogue = make_catalogue(
        make_evidence(
            "case_count:case:count:total",
            "case_count",
            "total",
        ),
    )

    with pytest.raises(KeyError):
        select_evidence_for_section(
            catalogue,
            "unknown_section",
        )


def test_evidence_objects_are_preserved():
    evidence = make_evidence(
        "case_count:case:count:total",
        "case_count",
        "total",
    )

    catalogue = make_catalogue(evidence)

    selected = select_evidence_for_section(
        catalogue,
        "case_overview",
    )

    assert len(selected) == 1
    assert selected[0] == evidence
    assert selected[0] is evidence


def test_evidence_ids_are_preserved():
    evidence_1 = make_evidence(
        "case_count:case:count:total",
        "case_count",
        "total",
    )

    evidence_2 = make_evidence(
        "case_structure:case:structure:multi_row",
        "case_structure",
        "multi_row",
    )

    catalogue = make_catalogue(
        evidence_2,
        evidence_1,
    )

    selected = select_evidence_for_section(
        catalogue,
        "case_overview",
    )

    assert {
        item.evidence_id
        for item in selected
    } == {
        "case_count:case:count:total",
        "case_structure:case:structure:multi_row",
    }


def test_selection_order_is_deterministic():
    evidence_a = make_evidence(
        "case_count:case:count:total",
        "case_count",
        "total",
    )

    evidence_b = make_evidence(
        "case_structure:case:structure:multi_row",
        "case_structure",
        "multi_row",
    )

    catalogue_1 = make_catalogue(
        evidence_b,
        evidence_a,
    )

    catalogue_2 = make_catalogue(
        evidence_a,
        evidence_b,
    )

    selected_1 = select_evidence_for_section(
        catalogue_1,
        "case_overview",
    )

    selected_2 = select_evidence_for_section(
        catalogue_2,
        "case_overview",
    )

    ids_1 = [
        item.evidence_id
        for item in selected_1
    ]

    ids_2 = [
        item.evidence_id
        for item in selected_2
    ]

    assert ids_1 == ids_2


def test_empty_candidate_set():
    catalogue = make_catalogue(
        make_evidence(
            "country_distribution:country:case_count:france",
            "country_distribution",
            "france",
        ),
    )

    selected = select_evidence_for_section(
        catalogue,
        "reaction_profile",
    )

    assert selected == ()


def test_select_evidence_by_analysis():
    target = make_evidence(
        "reaction_frequency:reaction:case_count:a",
        "reaction_frequency",
        "Reaction A",
    )

    other = make_evidence(
        "country_distribution:country:case_count:france",
        "country_distribution",
        "france",
    )

    catalogue = make_catalogue(
        other,
        target,
    )

    selected = select_evidence_by_analysis(
        catalogue,
        "reaction_frequency",
    )

    assert selected == (target,)


def test_select_evidence_by_analysis_returns_empty_for_unknown_analysis():
    catalogue = make_catalogue(
        make_evidence(
            "case_count:case:count:total",
            "case_count",
            "total",
        ),
    )

    selected = select_evidence_by_analysis(
        catalogue,
        "unknown_analysis",
    )

    assert selected == ()
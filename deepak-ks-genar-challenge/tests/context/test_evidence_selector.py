from __future__ import annotations

import pytest

from app.context.evidence_selector import (
    select_evidence_by_analysis_ids,
    select_section_evidence,
    selected_analysis_ids,
)

from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.models import Evidence


def make_evidence(
    evidence_id: str,
    analysis_id: str,
    subject: str,
    value: int,
) -> Evidence:
    return Evidence(
        evidence_id=evidence_id,
        analysis_id=analysis_id,
        analysis_type="frequency",
        scope="reaction",
        metric="case_count",
        subject=subject,
        value=value,
        denominator=1024,
        source_fields=(
            "safetyreportid",
            "patient_reaction_reactionmeddrapt",
        ),
        source_level="case",
        metadata={},
    )


@pytest.fixture
def catalogue() -> EvidenceCatalogue:
    evidence = (
        make_evidence(
            "reaction_001",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
        make_evidence(
            "reaction_002",
            "reaction_frequency",
            "Hypotension",
            45,
        ),
        make_evidence(
            "serious_reaction_001",
            "serious_reaction_frequency",
            "Acute kidney injury",
            70,
        ),
        make_evidence(
            "country_001",
            "country_distribution",
            "United States",
            300,
        ),
        make_evidence(
            "age_001",
            "age_group_distribution",
            "65-74",
            250,
        ),
    )

    return EvidenceCatalogue(
        version="1.0",
        evidence=evidence,
        analysis_count=5,
        evidence_count=len(evidence),
        metadata={},
    )


def test_reaction_profile_selects_only_relevant_analysis(
    catalogue: EvidenceCatalogue,
):
    selected = select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    assert len(selected) == 3

    assert {
        item.analysis_id
        for item in selected
    } == {
        "reaction_frequency",
        "serious_reaction_frequency",
    }


def test_reaction_profile_excludes_country_evidence(
    catalogue: EvidenceCatalogue,
):
    selected = select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    assert all(
        item.analysis_id
        != "country_distribution"
        for item in selected
    )


def test_reaction_profile_excludes_age_evidence(
    catalogue: EvidenceCatalogue,
):
    selected = select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    assert all(
        item.analysis_id
        != "age_group_distribution"
        for item in selected
    )


def test_selected_evidence_preserves_catalogue_order(
    catalogue: EvidenceCatalogue,
):
    selected = select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    assert [
        item.evidence_id
        for item in selected
    ] == [
        "reaction_001",
        "reaction_002",
        "serious_reaction_001",
    ]


def test_selected_evidence_is_subset_of_catalogue(
    catalogue: EvidenceCatalogue,
):
    selected = select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    catalogue_ids = {
        item.evidence_id
        for item in catalogue.evidence
    }

    selected_ids = {
        item.evidence_id
        for item in selected
    }

    assert selected_ids.issubset(
        catalogue_ids
    )


def test_select_by_analysis_ids():
    catalogue = EvidenceCatalogue(
        version="1.0",
        evidence=(
            make_evidence(
                "reaction_001",
                "reaction_frequency",
                "Acute kidney injury",
                80,
            ),
            make_evidence(
                "country_001",
                "country_distribution",
                "United States",
                300,
            ),
        ),
        analysis_count=2,
        evidence_count=2,
        metadata={},
    )

    selected = select_evidence_by_analysis_ids(
        catalogue,
        {"reaction_frequency"},
    )

    assert len(selected) == 1

    assert selected[0].evidence_id == (
        "reaction_001"
    )


def test_select_by_multiple_analysis_ids():
    catalogue = EvidenceCatalogue(
        version="1.0",
        evidence=(
            make_evidence(
                "reaction_001",
                "reaction_frequency",
                "Acute kidney injury",
                80,
            ),
            make_evidence(
                "serious_001",
                "serious_reaction_frequency",
                "Acute kidney injury",
                70,
            ),
            make_evidence(
                "country_001",
                "country_distribution",
                "United States",
                300,
            ),
        ),
        analysis_count=3,
        evidence_count=3,
        metadata={},
    )

    selected = select_evidence_by_analysis_ids(
        catalogue,
        {
            "reaction_frequency",
            "serious_reaction_frequency",
        },
    )

    assert [
        item.analysis_id
        for item in selected
    ] == [
        "reaction_frequency",
        "serious_reaction_frequency",
    ]


def test_empty_analysis_selection_returns_empty(
    catalogue: EvidenceCatalogue,
):
    selected = select_evidence_by_analysis_ids(
        catalogue,
        set(),
    )

    assert selected == ()


def test_selected_analysis_ids_are_unique(
    catalogue: EvidenceCatalogue,
):
    selected = select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    assert selected_analysis_ids(
        selected
    ) == (
        "reaction_frequency",
        "serious_reaction_frequency",
    )


def test_selected_analysis_ids_preserve_order(
    catalogue: EvidenceCatalogue,
):
    selected = (
        catalogue.evidence[1],
        catalogue.evidence[0],
        catalogue.evidence[3],
    )

    assert selected_analysis_ids(
        selected
    ) == (
        "reaction_frequency",
        "country_distribution",
    )


def test_unknown_section_is_rejected(
    catalogue: EvidenceCatalogue,
):
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        select_section_evidence(
            "does_not_exist",
            catalogue,
        )


def test_original_catalogue_is_not_modified(
    catalogue: EvidenceCatalogue,
):
    original_ids = tuple(
        item.evidence_id
        for item in catalogue.evidence
    )

    select_section_evidence(
        "reaction_profile",
        catalogue,
    )

    assert tuple(
        item.evidence_id
        for item in catalogue.evidence
    ) == original_ids
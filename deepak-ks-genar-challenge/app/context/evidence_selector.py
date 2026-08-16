from __future__ import annotations

from app.context.requirements import (
    get_required_analysis_ids,
)
from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.models import Evidence


def select_section_evidence(
    section_id: str,
    catalogue: EvidenceCatalogue,
) -> tuple[Evidence, ...]:
    """
    Select only the evidence required by a report section.

    Selection is deterministic and based on the analysis IDs
    configured for the section.

    The original catalogue is never modified.
    """

    required_analysis_ids = set(
        get_required_analysis_ids(section_id)
    )

    return tuple(
        evidence
        for evidence in catalogue.evidence
        if evidence.analysis_id in required_analysis_ids
    )


def select_evidence_by_analysis_ids(
    catalogue: EvidenceCatalogue,
    analysis_ids: set[str] | frozenset[str],
) -> tuple[Evidence, ...]:
    """
    Select evidence belonging to explicitly supplied analysis IDs.

    This is the lower-level deterministic selection primitive.
    """

    return tuple(
        evidence
        for evidence in catalogue.evidence
        if evidence.analysis_id in analysis_ids
    )


def selected_analysis_ids(
    evidence: tuple[Evidence, ...],
) -> tuple[str, ...]:
    """
    Return unique analysis IDs represented by selected evidence.

    Ordering follows the evidence catalogue.
    """

    analysis_ids: list[str] = []

    for item in evidence:
        if item.analysis_id not in analysis_ids:
            analysis_ids.append(
                item.analysis_id
            )

    return tuple(analysis_ids)
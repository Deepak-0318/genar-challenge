from __future__ import annotations

from collections import defaultdict

from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.models import Evidence
from app.reasoning.sections import get_reasoning_section


SECTION_EVIDENCE_LIMITS: dict[str, dict[str, int]] = {
    "reaction_profile": {
        "reaction_frequency": 20,
        "serious_reaction_frequency": 20,
    },
}


def _numeric_value(value: object) -> float | None:
    """Convert an evidence value to a numeric value when possible."""

    if isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return None

    return None


def _evidence_rank_key(
    evidence: Evidence,
) -> tuple:
    """
    Deterministic ranking key.

    Higher numeric values rank first.

    Ties are resolved deterministically using:
        1. subject
        2. evidence ID
    """

    numeric_value = _numeric_value(
        evidence.value
    )

    if numeric_value is None:
        return (
            1,
            0,
            (evidence.subject or "").lower(),
            evidence.evidence_id,
        )

    return (
        0,
        -numeric_value,
        (evidence.subject or "").lower(),
        evidence.evidence_id,
    )


def _select_limited_evidence(
    evidence: list[Evidence],
    limit: int | None,
) -> list[Evidence]:
    """
    Rank evidence deterministically and apply an optional limit.
    """

    ordered = sorted(
        evidence,
        key=_evidence_rank_key,
    )

    if limit is None:
        return ordered

    return ordered[:limit]


def select_evidence_for_section(
    catalogue: EvidenceCatalogue,
    section_id: str,
) -> tuple[Evidence, ...]:
    """
    Select evidence allowed for a specific reasoning section.

    Selection is deterministic and based on the section's
    allowed analysis IDs.

    Where a section defines evidence limits, the highest-value
    evidence for each analysis is selected up to that limit.

    The original catalogue is never modified.
    """

    section = get_reasoning_section(
        section_id
    )

    allowed_analysis_ids = set(
        section.allowed_analysis_ids
    )

    limits = SECTION_EVIDENCE_LIMITS.get(
        section_id,
        {},
    )

    grouped: dict[str, list[Evidence]] = defaultdict(list)

    for evidence in catalogue.evidence:
        if evidence.analysis_id in allowed_analysis_ids:
            grouped[evidence.analysis_id].append(
                evidence
            )

    selected: list[Evidence] = []

    for analysis_id in section.allowed_analysis_ids:
        candidates = grouped.get(
            analysis_id,
            [],
        )

        if not candidates:
            continue

        limit = limits.get(
            analysis_id
        )

        selected.extend(
            _select_limited_evidence(
                candidates,
                limit,
            )
        )

    return tuple(selected)


def select_evidence_by_analysis(
    catalogue: EvidenceCatalogue,
    analysis_id: str,
) -> tuple[Evidence, ...]:
    """
    Select all evidence belonging to one deterministic analysis.

    This lower-level function intentionally does not apply
    section-specific evidence limits.
    """

    selected = [
        evidence
        for evidence in catalogue.evidence
        if evidence.analysis_id == analysis_id
    ]

    return tuple(
        sorted(
            selected,
            key=lambda evidence: evidence.evidence_id,
        )
    )
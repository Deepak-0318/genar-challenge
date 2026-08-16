from __future__ import annotations

from app.context.requirements import (
    get_allowed_reasoning_types,
)
from app.reasoning.models import (
    Interpretation,
    Limitation,
    Observation,
    ReasoningResult,
    ReviewFlag,
)

from app.context.sections import get_section_config


def select_section_reasoning(
    section_id: str,
    reasoning_results: tuple[ReasoningResult, ...],
) -> tuple[ReasoningResult, ...]:
    """
    Select reasoning results relevant to a report section.

    The section must be registered in the context configuration.

    Selection is deterministic and does not modify the
    supplied reasoning results.
    """

    # Validate that the section is registered.
    get_section_config(section_id)

    return tuple(
        reasoning
        for reasoning in reasoning_results
        if reasoning.section == section_id
    )
    
def select_reasoning_types(
    reasoning: ReasoningResult,
    section_id: str,
) -> dict[str, tuple]:
    """
    Select only the reasoning object types permitted by the
    section configuration.

    Returns a mapping containing only allowed reasoning types.
    """

    allowed_types = set(
        get_allowed_reasoning_types(section_id)
    )

    selected: dict[str, tuple] = {}

    if "observation" in allowed_types:
        selected["observations"] = tuple(
            reasoning.observations
        )

    if "interpretation" in allowed_types:
        selected["interpretations"] = tuple(
            reasoning.interpretations
        )

    if "limitation" in allowed_types:
        selected["limitations"] = tuple(
            reasoning.limitations
        )

    if "review" in allowed_types:
        selected["review_flags"] = tuple(
            reasoning.review_flags
        )

    return selected


def select_section_reasoning_objects(
    section_id: str,
    reasoning_results: tuple[ReasoningResult, ...],
) -> tuple[dict[str, tuple], ...]:
    """
    Select the allowed reasoning object types from all
    reasoning results belonging to a section.

    Results preserve the original reasoning-result order.
    """

    selected_results = select_section_reasoning(
        section_id,
        reasoning_results,
    )

    return tuple(
        select_reasoning_types(
            reasoning,
            section_id,
        )
        for reasoning in selected_results
    )


def collect_reasoning_evidence_ids(
    reasoning_results: tuple[ReasoningResult, ...],
) -> tuple[str, ...]:
    """
    Collect unique evidence IDs referenced by the supplied
    reasoning results.

    Ordering follows first appearance.
    """

    evidence_ids: list[str] = []

    for reasoning in reasoning_results:
        for observation in reasoning.observations:
            for evidence_id in observation.evidence_ids:
                if evidence_id not in evidence_ids:
                    evidence_ids.append(evidence_id)

        for interpretation in reasoning.interpretations:
            for evidence_id in (
                interpretation.supporting_evidence_ids
            ):
                if evidence_id not in evidence_ids:
                    evidence_ids.append(evidence_id)

        for limitation in reasoning.limitations:
            for evidence_id in limitation.evidence_ids:
                if evidence_id not in evidence_ids:
                    evidence_ids.append(evidence_id)

        for review_flag in reasoning.review_flags:
            for evidence_id in review_flag.evidence_ids:
                if evidence_id not in evidence_ids:
                    evidence_ids.append(evidence_id)

        for evidence_id in reasoning.selected_evidence_ids:
            if evidence_id not in evidence_ids:
                evidence_ids.append(evidence_id)

    return tuple(evidence_ids)
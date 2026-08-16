from __future__ import annotations

from typing import Any

from app.context.models import (
    ContextEvidence,
    ContextInterpretation,
    ContextObservation,
    ContextPacket,
    ContextReasoning,
)
from app.context.requirements import (
    get_section_requirements,
)
from app.context.reasoning_selector import (
    select_section_reasoning,
    select_reasoning_types,
)
from app.evidence.models import Evidence
from app.reasoning.models import ReasoningResult


CONTEXT_VERSION = "1.0"


def _to_context_evidence(
    evidence: Evidence,
) -> ContextEvidence:
    return ContextEvidence(
        evidence_id=evidence.evidence_id,
        analysis_id=evidence.analysis_id,
        subject=evidence.subject,
        value=evidence.value,
        denominator=evidence.denominator,
    )


def _to_context_reasoning(
    reasoning: ReasoningResult,
    section_id: str,
) -> ContextReasoning:
    selected = select_reasoning_types(
        reasoning,
        section_id,
    )

    observations = tuple(
        ContextObservation(
            observation_id=item.observation_id,
            statement=item.statement,
            evidence_ids=item.evidence_ids,
        )
        for item in selected.get(
            "observations",
            (),
        )
    )

    interpretations = tuple(
        ContextInterpretation(
            interpretation_id=item.interpretation_id,
            statement=item.statement,
            supporting_evidence_ids=(
                item.supporting_evidence_ids
            ),
        )
        for item in selected.get(
            "interpretations",
            (),
        )
    )

    limitations = tuple(
        item.statement
        for item in selected.get(
            "limitations",
            (),
        )
    )

    review_flags = tuple(
        item.reason
        for item in selected.get(
            "review_flags",
            (),
        )
    )

    return ContextReasoning(
        observations=list(observations),
        interpretations=list(interpretations),
        limitations=list(limitations),
        review_flags=list(review_flags),
    )


def generate_context_packet(
    *,
    section_id: str,
    evidence: tuple[Evidence, ...],
    reasoning_results: tuple[ReasoningResult, ...],
    context_version: str = CONTEXT_VERSION,
) -> ContextPacket:
    """
    Generate the minimal context packet for one report section.

    Evidence and reasoning must already have been selected by the
    context-selection layer.

    This function does not retrieve additional catalogue items.
    """

    requirements = get_section_requirements(
        section_id
    )

    selected_reasoning = select_section_reasoning(
        section_id,
        reasoning_results,
    )

    config_version = "1.0"
    prompt_version = "1.0"

    context_evidence = [
        _to_context_evidence(item)
        for item in evidence
    ]

    context_reasoning = ContextReasoning()

    if selected_reasoning:
        # Multiple reasoning results for one section are merged
        # deterministically while preserving their order.
        merged_observations = []
        merged_interpretations = []
        merged_limitations = []
        merged_review_flags = []

        for reasoning in selected_reasoning:
            selected = _to_context_reasoning(
                reasoning,
                section_id,
            )

            merged_observations.extend(
                selected.observations
            )

            merged_interpretations.extend(
                selected.interpretations
            )

            merged_limitations.extend(
                selected.limitations
            )

            merged_review_flags.extend(
                selected.review_flags
            )

        context_reasoning = ContextReasoning(
            observations=merged_observations,
            interpretations=merged_interpretations,
            limitations=merged_limitations,
            review_flags=merged_review_flags,
        )

    return ContextPacket(
        context_version=context_version,
        prompt_version=prompt_version,
        section_config_version=config_version,
        section_id=section_id,
        requirements=[
            requirement.requirement_id
            for requirement in requirements
        ],
        evidence=context_evidence,
        reasoning=context_reasoning,
        metadata={
            "evidence_count": len(
                context_evidence
            ),
            "reasoning_result_count": len(
                selected_reasoning
            ),
        },
    )
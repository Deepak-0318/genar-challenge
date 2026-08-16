from __future__ import annotations

from app.context.models import ContextPacket
from app.context.requirements import (
    get_required_analysis_ids,
    get_allowed_evidence_scopes,
)
from app.context.sections import get_section_config


class InvalidContextError(ValueError):
    """
    Raised when a context packet violates the section
    context contract.
    """


def validate_context_packet(
    packet: ContextPacket,
) -> ContextPacket:
    """
    Validate that a context packet contains only information
    permitted for its configured section.
    """

    config = get_section_config(
        packet.section_id
    )

    required_analysis_ids = set(
        get_required_analysis_ids(
            packet.section_id
        )
    )

    allowed_scopes = set(
        get_allowed_evidence_scopes(
            packet.section_id
        )
    )

    configured_requirement_ids = {
        requirement.requirement_id
        for requirement in config.requirements
    }

    if not set(
        packet.requirements
    ).issubset(
        configured_requirement_ids
    ):
        raise InvalidContextError(
            "Context packet contains requirements "
            "not configured for the section."
        )

    for evidence in packet.evidence:
        if evidence.analysis_id not in (
            required_analysis_ids
        ):
            raise InvalidContextError(
                "Context packet contains evidence "
                "from an analysis not allowed for "
                f"section '{packet.section_id}': "
                f"{evidence.analysis_id}"
            )

    # Validate evidence references from reasoning.
    evidence_ids = {
        evidence.evidence_id
        for evidence in packet.evidence
    }

    for observation in (
        packet.reasoning.observations
    ):
        if not set(
            observation.evidence_ids
        ).issubset(evidence_ids):
            raise InvalidContextError(
                "Observation references evidence "
                "outside the context packet."
            )

    for interpretation in (
        packet.reasoning.interpretations
    ):
        if not set(
            interpretation.supporting_evidence_ids
        ).issubset(evidence_ids):
            raise InvalidContextError(
                "Interpretation references evidence "
                "outside the context packet."
            )

    return packet
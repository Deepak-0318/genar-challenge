from __future__ import annotations

import pytest

from app.context.models import (
    ContextEvidence,
    ContextObservation,
    ContextPacket,
    ContextReasoning,
)
from app.context.validator import (
    InvalidContextError,
    validate_context_packet,
)
from app.context.versioning import (
    build_context_fingerprint,
)
from app.context.templates import (
    build_context_prompt,
)


REACTION_ID = (
    "reaction_frequency:reaction:"
    "case_count:acute_kidney_injury"
)


def make_valid_packet() -> ContextPacket:
    return ContextPacket(
        section_id="reaction_profile",
        requirements=[
            "reaction_frequency",
            "serious_reaction_frequency",
        ],
        evidence=[
            ContextEvidence(
                evidence_id=REACTION_ID,
                analysis_id="reaction_frequency",
                subject="Acute kidney injury",
                value=80,
                denominator=1024,
            )
        ],
        reasoning=ContextReasoning(
            observations=[
                ContextObservation(
                    observation_id="obs_001",
                    statement=(
                        "Acute kidney injury was "
                        "reported in 80 cases."
                    ),
                    evidence_ids=[
                        REACTION_ID
                    ],
                )
            ]
        ),
    )


def test_valid_packet_passes_gate():
    packet = make_valid_packet()

    result = validate_context_packet(
        packet
    )

    assert result == packet


def test_packet_rejects_unrelated_analysis():
    packet = make_valid_packet()

    packet.evidence.append(
        ContextEvidence(
            evidence_id="country_001",
            analysis_id="country_distribution",
            subject="United States",
            value=300,
            denominator=1024,
        )
    )

    with pytest.raises(
        InvalidContextError,
        match="not allowed",
    ):
        validate_context_packet(packet)


def test_packet_rejects_unknown_requirement():
    packet = make_valid_packet()

    packet.requirements.append(
        "full_catalogue"
    )

    with pytest.raises(
        InvalidContextError,
        match="requirements",
    ):
        validate_context_packet(packet)


def test_packet_rejects_reasoning_evidence_leak():
    packet = make_valid_packet()

    packet.reasoning.observations[
        0
    ].evidence_ids = [
        "evidence_not_in_packet"
    ]

    with pytest.raises(
        InvalidContextError,
        match="outside the context packet",
    ):
        validate_context_packet(packet)


def test_packet_fingerprint_is_present():
    packet = make_valid_packet()

    fingerprint = (
        build_context_fingerprint(packet)
    )

    assert len(fingerprint) == 64


def test_packet_prompt_contains_only_packet_evidence():
    packet = make_valid_packet()

    prompt = build_context_prompt(
        packet
    )

    assert REACTION_ID in prompt
    assert "country_001" not in prompt


def test_packet_prompt_is_section_specific():
    packet = make_valid_packet()

    prompt = build_context_prompt(
        packet
    )

    assert "reaction_profile" in prompt
    assert "Reaction Profile" in prompt


def test_packet_does_not_contain_full_catalogue():
    packet = make_valid_packet()

    prompt = build_context_prompt(
        packet
    )

    assert "EvidenceCatalogue" not in prompt
    assert "full_catalogue" not in prompt


def test_same_packet_produces_same_fingerprint():
    first = make_valid_packet()
    second = make_valid_packet()

    assert (
        build_context_fingerprint(first)
        == build_context_fingerprint(second)
    )


def test_different_section_cannot_reuse_packet_without_change():
    packet = make_valid_packet()

    original = (
        build_context_fingerprint(packet)
    )

    packet.section_id = (
        "geographic_distribution"
    )

    changed = (
        build_context_fingerprint(packet)
    )

    assert original != changed
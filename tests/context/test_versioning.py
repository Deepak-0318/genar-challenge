from __future__ import annotations

from app.context.models import (
    ContextPacket,
    ContextReasoning,
)
from app.context.versioning import (
    build_context_fingerprint,
    get_context_versions,
)


def make_packet(
    value: int = 80,
) -> ContextPacket:
    return ContextPacket(
        section_id="reaction_profile",
        requirements=[
            "reaction_frequency"
        ],
        evidence=[],
        reasoning=ContextReasoning(),
        metadata={
            "value": value
        },
    )


def test_fingerprint_is_deterministic():
    packet = make_packet()

    assert (
        build_context_fingerprint(packet)
        == build_context_fingerprint(packet)
    )


def test_fingerprint_is_sha256_length():
    fingerprint = build_context_fingerprint(
        make_packet()
    )

    assert len(fingerprint) == 64


def test_fingerprint_changes_when_context_changes():
    first = build_context_fingerprint(
        make_packet(80)
    )

    second = build_context_fingerprint(
        make_packet(81)
    )

    assert first != second


def test_versions_are_returned():
    packet = make_packet()

    versions = get_context_versions(
        packet
    )

    assert versions == {
        "context_version": "1.0",
        "prompt_version": "1.0",
        "section_config_version": "1.0",
    }
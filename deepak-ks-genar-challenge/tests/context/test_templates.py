from __future__ import annotations

from app.context.models import (
    ContextEvidence,
    ContextPacket,
    ContextReasoning,
)
from app.context.templates import (
    TEMPLATE_VERSION,
    build_context_messages,
    build_context_prompt,
)


def make_packet() -> ContextPacket:
    return ContextPacket(
        section_id="reaction_profile",
        requirements=[
            "reaction_frequency",
            "serious_reaction_frequency",
        ],
        evidence=[
            ContextEvidence(
                evidence_id="evidence_001",
                analysis_id="reaction_frequency",
                subject="Acute kidney injury",
                value=80,
                denominator=1024,
            )
        ],
        reasoning=ContextReasoning(),
    )


def test_context_prompt_contains_section():
    prompt = build_context_prompt(
        make_packet()
    )

    assert "reaction_profile" in prompt


def test_context_prompt_contains_evidence():
    prompt = build_context_prompt(
        make_packet()
    )

    assert "evidence_001" in prompt
    assert "Acute kidney injury" in prompt
    assert "80" in prompt


def test_context_prompt_contains_requirements():
    prompt = build_context_prompt(
        make_packet()
    )

    assert "reaction_frequency" in prompt
    assert "serious_reaction_frequency" in prompt


def test_context_prompt_contains_template_version():
    prompt = build_context_prompt(
        make_packet()
    )

    assert (
        f"CONTEXT TEMPLATE VERSION: "
        f"{TEMPLATE_VERSION}"
        in prompt
    )


def test_context_prompt_contains_context_version():
    prompt = build_context_prompt(
        make_packet()
    )

    assert "context_version" in prompt
    assert '"1.0"' in prompt


def test_context_prompt_does_not_have_catalogue_object():
    prompt = build_context_prompt(
        make_packet()
    )

    assert "EvidenceCatalogue" not in prompt


def test_context_prompt_is_deterministic():
    packet = make_packet()

    assert (
        build_context_prompt(packet)
        == build_context_prompt(packet)
    )


def test_context_messages_have_system_and_user():
    messages = build_context_messages(
        make_packet()
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"


def test_context_messages_contain_section():
    messages = build_context_messages(
        make_packet()
    )

    assert "reaction_profile" in (
        messages[0]["content"]
    )

    assert "reaction_profile" in (
        messages[1]["content"]
    )
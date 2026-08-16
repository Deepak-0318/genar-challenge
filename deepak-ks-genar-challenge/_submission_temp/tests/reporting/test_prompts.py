import json

from app.context.models import (
    ContextEvidence,
    ContextObservation,
    ContextReasoning,
    ContextPacket,
)
from app.reporting.prompts import (
    GENERATION_PROMPT_VERSION,
    SYSTEM_PROMPT,
    build_generation_prompt,
)


def make_packet(
    section_id="reaction_adverse_event_analysis",
):
    return ContextPacket(
        context_version="1.0",
        prompt_version="1.0",
        section_config_version="1.0",
        section_id=section_id,
        requirements=[
            "Use reported reactions only.",
            "Do not infer causality.",
        ],
        evidence=[
            ContextEvidence(
                evidence_id="evidence_001",
                analysis_id="reaction_frequency",
                subject="acute_kidney_injury",
                value=80,
                denominator=500,
            )
        ],
        reasoning=ContextReasoning(
            observations=[
                ContextObservation(
                    observation_id="obs_001",
                    statement=(
                        "Acute kidney injury was reported "
                        "in 80 cases."
                    ),
                    evidence_ids=["evidence_001"],
                )
            ],
            interpretations=[],
            limitations=[
                "The reported cases do not establish incidence."
            ],
            review_flags=[],
        ),
        metadata={
            "test": "true",
        },
    )


def test_prompt_contains_system_instructions():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert SYSTEM_PROMPT in prompt


def test_prompt_contains_section_id():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert (
        "reaction_adverse_event_analysis"
        in prompt
    )


def test_prompt_contains_section_title():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert (
        "Reaction / Adverse Event Analysis"
        in prompt
    )


def test_prompt_contains_selected_evidence():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert "evidence_001" in prompt
    assert "acute_kidney_injury" in prompt
    assert "80" in prompt


def test_prompt_contains_reasoning():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert "obs_001" in prompt
    assert (
        "Acute kidney injury was reported"
        in prompt
    )


def test_prompt_contains_limitations():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert (
        "Additional adverse-event information was not"
        in prompt
    )


def test_prompt_contains_generation_rules():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert "Do not invent numbers." in prompt
    assert "Do not make causal claims." in prompt
    assert (
        "Do not infer incidence or prevalence."
        in prompt
    )


def test_prompt_contains_prompt_version():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert (
        GENERATION_PROMPT_VERSION
        in prompt
    )


def test_prompt_contains_output_contract():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    assert "output_contract" in prompt
    assert '"section_id"' in prompt
    assert '"content"' in prompt
    assert '"evidence_ids"' in prompt


def test_prompt_is_json_serializable():
    packet = make_packet()

    prompt = build_generation_prompt(packet)

    # The context packet itself should be represented
    # as JSON inside the prompt.
    payload_start = prompt.find(
        '"context_packet"'
    )

    assert payload_start >= 0

    assert json.dumps(
        packet.model_dump(mode="json")
    )
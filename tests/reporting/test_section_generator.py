from __future__ import annotations

import pytest

from app.context.models import (
    ContextEvidence,
    ContextObservation,
    ContextPacket,
    ContextReasoning,
)
from app.reporting.models import GeneratedSection
from app.reporting.section_generator import (
    SectionGenerationError,
    SectionGenerator,
)


class FakeProvider:
    def __init__(self, result):
        self.result = result
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.result


def make_packet(
    section_id="reaction_adverse_event_analysis",
):
    return ContextPacket(
        context_version="1.0",
        prompt_version="1.0",
        section_config_version="1.0",
        section_id=section_id,
        requirements=[
            "Use only supplied evidence.",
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
                        "Acute kidney injury was "
                        "reported in 80 cases."
                    ),
                    evidence_ids=["evidence_001"],
                )
            ],
            interpretations=[],
            limitations=[],
            review_flags=[],
        ),
    )


def make_result(
    section_id="reaction_adverse_event_analysis",
    context_version="1.0",
    evidence_ids=None,
):
    if evidence_ids is None:
        evidence_ids = ["evidence_001"]

    return GeneratedSection(
        section_id=section_id,
        title="Reaction / Adverse Event Analysis",
        content=(
            "Acute kidney injury was reported "
            "in the supplied cases."
        ),
        evidence_ids=evidence_ids,
        context_version=context_version,
        prompt_version="1.0",
    )


def test_generator_returns_generated_section():
    packet = make_packet()
    result = make_result()

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    generated = generator.generate(packet)

    assert generated == result


def test_generator_sends_prompt_to_provider():
    packet = make_packet()
    result = make_result()

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    generator.generate(packet)

    assert len(provider.prompts) == 1
    assert packet.section_id in provider.prompts[0]


def test_generator_rejects_wrong_section_id():
    packet = make_packet()

    result = make_result(
        section_id="reporting_period"
    )

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    with pytest.raises(
        SectionGenerationError,
        match="section ID",
    ):
        generator.generate(packet)


def test_generator_rejects_wrong_context_version():
    packet = make_packet()

    result = make_result(
        context_version="2.0"
    )

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    with pytest.raises(
        SectionGenerationError,
        match="context version",
    ):
        generator.generate(packet)


def test_generator_rejects_unknown_evidence_id():
    packet = make_packet()

    result = make_result(
        evidence_ids=[
            "evidence_999"
        ]
    )

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    with pytest.raises(
        SectionGenerationError,
        match="outside the supplied context",
    ):
        generator.generate(packet)


def test_generator_allows_empty_evidence_references():
    packet = make_packet()

    result = make_result(
        evidence_ids=[]
    )

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    generated = generator.generate(packet)

    assert generated.evidence_ids == []


def test_generator_allows_multiple_valid_evidence_ids():
    packet = make_packet()

    packet.evidence.append(
        ContextEvidence(
            evidence_id="evidence_002",
            analysis_id="case_count",
            subject=None,
            value=500,
            denominator=None,
        )
    )

    result = make_result(
        evidence_ids=[
            "evidence_001",
            "evidence_002",
        ]
    )

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    generated = generator.generate(packet)

    assert generated.evidence_ids == [
        "evidence_001",
        "evidence_002",
    ]


def test_generator_does_not_modify_result():
    packet = make_packet()
    result = make_result()

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    generated = generator.generate(packet)

    assert generated is result


def test_generator_uses_controlled_context_only():
    packet = make_packet()
    result = make_result()

    provider = FakeProvider(result)

    generator = SectionGenerator(provider)

    generator.generate(packet)

    prompt = provider.prompts[0]

    assert "evidence_001" in prompt
    assert "acute_kidney_injury" in prompt

    # The generator receives no catalogue/raw-data argument.
    assert len(provider.prompts) == 1
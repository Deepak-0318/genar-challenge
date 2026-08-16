from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.context.models import (
    ContextEvidence,
    ContextInterpretation,
    ContextObservation,
    ContextPacket,
    ContextReasoning,
    SectionConfig,
    SectionRequirement,
)


def test_section_requirement_defaults():
    requirement = SectionRequirement(
        requirement_id="reaction_frequency",
        description=(
            "Reaction frequency evidence."
        ),
    )

    assert (
        requirement.requirement_id
        == "reaction_frequency"
    )

    assert requirement.required is True

    assert requirement.analysis_ids == []
    assert requirement.evidence_scopes == []
    assert requirement.reasoning_types == []


def test_section_config_defaults():
    config = SectionConfig(
        section_id="reaction_profile",
        title="Reaction Profile",
        description=(
            "Reported reaction profile."
        ),
    )

    assert config.section_id == (
        "reaction_profile"
    )

    assert config.prompt_version == "1.0"
    assert config.config_version == "1.0"
    assert config.requirements == []


def test_context_evidence():
    evidence = ContextEvidence(
        evidence_id="evidence_001",
        analysis_id="reaction_frequency",
        subject="Acute kidney injury",
        value=80,
        denominator=1024,
    )

    assert evidence.evidence_id == (
        "evidence_001"
    )

    assert evidence.value == 80
    assert evidence.denominator == 1024


def test_context_observation():
    observation = ContextObservation(
        observation_id="obs_001",
        statement=(
            "Acute kidney injury was "
            "reported in 80 cases."
        ),
        evidence_ids=["evidence_001"],
    )

    assert observation.observation_id == (
        "obs_001"
    )

    assert observation.evidence_ids == [
        "evidence_001"
    ]


def test_context_interpretation():
    interpretation = ContextInterpretation(
        interpretation_id="int_001",
        statement=(
            "Acute kidney injury was "
            "among the reported reactions."
        ),
        supporting_evidence_ids=[
            "evidence_001"
        ],
    )

    assert (
        interpretation.supporting_evidence_ids
        == ["evidence_001"]
    )


def test_context_reasoning():
    reasoning = ContextReasoning(
        observations=[
            ContextObservation(
                observation_id="obs_001",
                statement="Test observation.",
                evidence_ids=[
                    "evidence_001"
                ],
            )
        ],
        interpretations=[],
        limitations=[
            "Incidence cannot be established."
        ],
        review_flags=[
            "Human review may be appropriate."
        ],
    )

    assert len(reasoning.observations) == 1
    assert len(reasoning.limitations) == 1
    assert len(reasoning.review_flags) == 1


def test_context_packet():
    packet = ContextPacket(
        section_id="reaction_profile",
        requirements=[
            "reaction_frequency"
        ],
        evidence=[
            ContextEvidence(
                evidence_id="evidence_001",
                analysis_id=(
                    "reaction_frequency"
                ),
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
                        "Acute kidney injury "
                        "was reported in 80 cases."
                    ),
                    evidence_ids=[
                        "evidence_001"
                    ],
                )
            ]
        ),
    )

    assert packet.section_id == (
        "reaction_profile"
    )

    assert packet.context_version == "1.0"

    assert len(packet.evidence) == 1

    assert (
        packet.evidence[0].evidence_id
        == "evidence_001"
    )


def test_context_models_forbid_extra_fields():
    with pytest.raises(
        ValidationError
    ):
        SectionConfig(
            section_id="reaction_profile",
            title="Reaction Profile",
            description="Test",
            unexpected_field="invalid",
        )
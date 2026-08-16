from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SectionRequirement(BaseModel):
    """
    Defines what information a report section is allowed
    and expected to receive.
    """

    model_config = ConfigDict(extra="forbid")

    requirement_id: str = Field(min_length=1)

    description: str = Field(min_length=1)

    analysis_ids: list[str] = Field(
        default_factory=list
    )

    evidence_scopes: list[str] = Field(
        default_factory=list
    )

    reasoning_types: list[str] = Field(
        default_factory=list
    )

    required: bool = True


class SectionConfig(BaseModel):
    """
    Configuration describing the context requirements for
    one report section.
    """

    model_config = ConfigDict(extra="forbid")

    section_id: str = Field(min_length=1)

    title: str = Field(min_length=1)

    description: str = Field(min_length=1)

    requirements: list[SectionRequirement] = Field(
        default_factory=list
    )

    prompt_version: str = Field(
        default="1.0",
        min_length=1,
    )

    config_version: str = Field(
        default="1.0",
        min_length=1,
    )


class ContextEvidence(BaseModel):
    """
    Evidence explicitly selected for a section context.
    """

    model_config = ConfigDict(extra="forbid")

    evidence_id: str = Field(min_length=1)

    analysis_id: str = Field(min_length=1)

    subject: str | None = None

    value: Any

    denominator: int | None = None


class ContextObservation(BaseModel):
    """
    Observation selected from the reasoning layer.
    """

    model_config = ConfigDict(extra="forbid")

    observation_id: str = Field(min_length=1)

    statement: str = Field(min_length=1)

    evidence_ids: list[str] = Field(
        default_factory=list
    )


class ContextInterpretation(BaseModel):
    """
    Interpretation selected from the reasoning layer.
    """

    model_config = ConfigDict(extra="forbid")

    interpretation_id: str = Field(min_length=1)

    statement: str = Field(min_length=1)

    supporting_evidence_ids: list[str] = Field(
        default_factory=list
    )


class ContextReasoning(BaseModel):
    """
    Minimal reasoning context supplied to the report-generation LLM.
    """

    model_config = ConfigDict(extra="forbid")

    observations: list[ContextObservation] = Field(
        default_factory=list
    )

    interpretations: list[ContextInterpretation] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )

    review_flags: list[str] = Field(
        default_factory=list
    )


class ContextPacket(BaseModel):
    """
    Minimal, reproducible context supplied to an LLM for one
    report section.

    The packet intentionally contains only selected evidence
    and selected reasoning.
    """

    model_config = ConfigDict(extra="forbid")

    context_version: str = Field(
        default="1.0",
        min_length=1,
    )

    prompt_version: str = Field(
        default="1.0",
        min_length=1,
    )

    section_config_version: str = Field(
        default="1.0",
        min_length=1,
    )

    section_id: str = Field(min_length=1)

    requirements: list[str] = Field(
        default_factory=list
    )

    evidence: list[ContextEvidence] = Field(
        default_factory=list
    )

    reasoning: ContextReasoning

    metadata: dict[str, Any] = Field(
        default_factory=dict
    )
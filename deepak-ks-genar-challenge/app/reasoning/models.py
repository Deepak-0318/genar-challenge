from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Confidence(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class InferenceLevel(str, Enum):
    OBSERVATION = "observation"
    INTERPRETATION = "interpretation"


class ReviewSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    HIGH = "high"


class Observation(BaseModel):
    """
    A factual observation grounded in deterministic evidence.
    """

    model_config = ConfigDict(extra="forbid")

    observation_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)
    confidence: Confidence


class Interpretation(BaseModel):
    """
    A constrained interpretation of one or more observations.
    """

    model_config = ConfigDict(extra="forbid")

    interpretation_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    supporting_evidence_ids: list[str] = Field(
        min_length=1
    )
    inference_level: InferenceLevel


class Limitation(BaseModel):
    """
    A limitation or boundary on interpretation.
    """

    model_config = ConfigDict(extra="forbid")

    limitation_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    evidence_ids: list[str] = Field(default_factory=list)


class ReviewFlag(BaseModel):
    """
    A finding requiring human review.
    """

    model_config = ConfigDict(extra="forbid")

    flag_id: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    severity: ReviewSeverity
    evidence_ids: list[str] = Field(default_factory=list)


class ReasoningResult(BaseModel):
    """
    Structured reasoning produced from deterministic evidence.

    The LLM may interpret evidence but may not introduce
    unsupported evidence references.
    """

    model_config = ConfigDict(extra="forbid")

    section: str = Field(min_length=1)

    observations: list[Observation] = Field(
        default_factory=list
    )

    interpretations: list[Interpretation] = Field(
        default_factory=list
    )

    limitations: list[Limitation] = Field(
        default_factory=list
    )

    review_flags: list[ReviewFlag] = Field(
        default_factory=list
    )

    selected_evidence_ids: list[str] = Field(
        default_factory=list
    )
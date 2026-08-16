from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ClaimType(str, Enum):
    NUMBER = "number"
    PERCENTAGE = "percentage"
    CASE_COUNT = "case_count"
    REACTION = "reaction"
    COUNTRY = "country"
    DATE = "date"
    EVIDENCE_ID = "evidence_id"
    GENERAL_FACT = "general_fact"


class ClaimValidationStatus(str, Enum):
    PASS = "pass"
    FLAG = "flag"


class ValidationReason(str, Enum):
    VALID = "valid"
    EVIDENCE_NOT_FOUND = "evidence_not_found"
    VALUE_MISMATCH = "value_mismatch"
    UNSUPPORTED_CLAIM = "unsupported_claim"
    CONTRADICTION = "contradiction"
    INCONSISTENT_EVIDENCE = "inconsistent_evidence"


class Claim(BaseModel):
    """
    A factual claim extracted from generated report prose.
    """

    model_config = ConfigDict(extra="forbid")

    claim_id: str = Field(min_length=1)

    section_id: str = Field(min_length=1)

    text: str = Field(min_length=1)

    claim_type: ClaimType

    value: str | int | float | None = None

    evidence_ids: list[str] = Field(
        default_factory=list
    )


class ClaimValidationResult(BaseModel):
    """
    Validation result for one extracted claim.
    """

    model_config = ConfigDict(extra="forbid")

    claim_id: str = Field(min_length=1)

    status: ClaimValidationStatus

    reason: ValidationReason

    message: str = Field(min_length=1)

    evidence_ids: list[str] = Field(
        default_factory=list
    )


class ValidationReport(BaseModel):
    """
    Complete grounding-validation result for a generated report.
    """

    model_config = ConfigDict(extra="forbid")

    status: ClaimValidationStatus

    total_claims: int = Field(ge=0)

    passed_claims: int = Field(ge=0)

    flagged_claims: int = Field(ge=0)

    results: list[ClaimValidationResult] = Field(
        default_factory=list
    )

    flagged_claim_details: list[ClaimValidationResult] = Field(
        default_factory=list
    )
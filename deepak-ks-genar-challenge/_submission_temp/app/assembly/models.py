from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.grounding.models import ClaimValidationStatus, ValidationReport
from app.reporting.models import PADERReport
from app.review.models import ReviewPackage
from app.review.statuses import ReviewStatus, ReviewerDecision


class FinalReportStatus(str, Enum):
    APPROVED = "APPROVED"
    FLAGGED = "FLAGGED"
    DRAFT = "DRAFT"


class SectionTraceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    section_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    evidence_ids: list[str] = Field(default_factory=list)
    validation_status: str = Field(min_length=1)
    review_status: str | None = None


class ReviewSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: ReviewStatus
    reviewer_decision: str | None = None
    reviewer_id: str | None = None
    comments: list[str] = Field(default_factory=list)
    flagged_claims: list[str] = Field(default_factory=list)
    timestamp: datetime | None = None
    validation_status: str | None = None

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")
        return value.astimezone(timezone.utc)


class FinalReportPackage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_id: str = Field(min_length=1)
    report: PADERReport
    validation_report: ValidationReport
    review_package: ReviewPackage
    evidence_traceability: list[SectionTraceRecord] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    out_of_scope_statements: list[str] = Field(default_factory=list)
    review_status: ReviewStatus
    final_status: FinalReportStatus
    assembly_metadata: dict[str, str] = Field(default_factory=dict)
    formatting_version: str = "1.0"
    report_version: str = "1.0"
    timestamp: datetime | None = None

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")
        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def validate_final_state(self):
        if self.final_status == FinalReportStatus.APPROVED:
            if self.validation_report.status != ClaimValidationStatus.PASS:
                raise ValueError("APPROVED final report requires PASS validation.")
            if self.review_package.review_status != ReviewStatus.APPROVED:
                raise ValueError("APPROVED final report requires APPROVED review status.")
            if self.review_package.reviewer_decision == ReviewerDecision.FLAGGED:
                raise ValueError("APPROVED final report requires a non-FLAGGED reviewer decision.")

        if self.final_status == FinalReportStatus.FLAGGED:
            if self.validation_report.status != ClaimValidationStatus.PASS:
                raise ValueError("FLAGGED final report requires PASS validation.")
            if self.review_package.review_status != ReviewStatus.FLAGGED:
                raise ValueError("FLAGGED final report requires FLAGGED review status.")

        return self

    def to_dict(self) -> dict:
        return {
            "report_id": self.report_id,
            "report": self.report.model_dump(mode="json"),
            "validation_report": self.validation_report.model_dump(mode="json"),
            "review_package": self.review_package.model_dump(mode="json"),
            "evidence_traceability": [item.model_dump(mode="json") for item in self.evidence_traceability],
            "limitations": self.limitations,
            "out_of_scope_statements": self.out_of_scope_statements,
            "review_status": self.review_status.value,
            "final_status": self.final_status,
            "assembly_metadata": self.assembly_metadata,
            "formatting_version": self.formatting_version,
            "report_version": self.report_version,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

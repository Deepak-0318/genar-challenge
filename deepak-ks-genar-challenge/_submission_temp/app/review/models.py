from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.grounding.models import ClaimValidationResult, ValidationReport
from app.reporting.models import PADERReport
from app.review.statuses import ReviewStatus, ReviewerDecision


class ReviewComment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    comment_id: str = Field(min_length=1)
    reviewer_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    timestamp: datetime

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")
        return value.astimezone(timezone.utc)


class ReviewRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report: PADERReport
    review_status: ReviewStatus = ReviewStatus.DRAFT
    reviewer_decision: ReviewerDecision | None = None
    reviewer_id: str | None = None
    flagged_claims: list[ClaimValidationResult] = Field(default_factory=list)
    comments: list[ReviewComment] = Field(default_factory=list)
    timestamp: datetime | None = None
    validation_result: ValidationReport | None = None

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")
        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def validate_state_consistency(self):
        if self.review_status == ReviewStatus.HUMAN_REVIEW:
            if self.reviewer_decision is not None:
                raise ValueError("HUMAN_REVIEW cannot have a final reviewer decision")
            return self

        if self.review_status in {ReviewStatus.APPROVED, ReviewStatus.FLAGGED}:
            if self.reviewer_decision is None:
                raise ValueError("final review status requires a reviewer decision")
            if self.reviewer_decision.value != self.review_status.value:
                raise ValueError("review_status and reviewer_decision do not match")
            if not self.reviewer_id:
                raise ValueError("reviewer_id is required for final review status")
            if self.timestamp is None:
                raise ValueError("timestamp is required for final review status")
            if self.validation_result is None:
                raise ValueError("validation_result is required for final review status")
            return self

        if self.reviewer_decision is not None:
            raise ValueError("reviewer_decision can only be set at final review states")

        return self


class ReviewPackage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    package_id: str = Field(min_length=1)
    report: PADERReport
    validation_result: ValidationReport
    review_status: ReviewStatus
    reviewer_decision: ReviewerDecision | None = None
    reviewer_id: str | None = None
    flagged_claims: list[ClaimValidationResult] = Field(default_factory=list)
    comments: list[ReviewComment] = Field(default_factory=list)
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
    def validate_package(self):
        if self.review_status == ReviewStatus.HUMAN_REVIEW:
            if self.reviewer_decision is not None:
                raise ValueError("HUMAN_REVIEW cannot have a final reviewer decision")
            return self

        if self.review_status in {ReviewStatus.APPROVED, ReviewStatus.FLAGGED}:
            if self.reviewer_decision is None:
                raise ValueError("final review status requires reviewer_decision")
            if self.reviewer_decision.value != self.review_status.value:
                raise ValueError("review_status and reviewer_decision do not match")
            if not self.reviewer_id:
                raise ValueError("reviewer_id is required for final status")
            if self.timestamp is None:
                raise ValueError("timestamp is required for final status")
            if not self.comments and self.review_status == ReviewStatus.FLAGGED:
                raise ValueError("FLAGGED review must contain at least one comment")

        return self

    def to_dict(self) -> dict:
        return {
            "package_id": self.package_id,
            "report": self.report.model_dump(mode="json"),
            "validation_result": self.validation_result.model_dump(mode="json"),
            "review_status": self.review_status.value,
            "reviewer_decision": self.reviewer_decision.value if self.reviewer_decision else None,
            "reviewer_id": self.reviewer_id,
            "flagged_claims": [item.model_dump(mode="json") for item in self.flagged_claims],
            "comments": [item.model_dump(mode="json") for item in self.comments],
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

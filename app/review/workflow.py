from __future__ import annotations

from datetime import datetime, timezone

from app.grounding.models import ClaimValidationResult, ValidationReport
from app.reporting.models import PADERReport
from app.review.errors import InvalidTransitionError
from app.review.models import (
    ReviewComment,
    ReviewPackage,
    ReviewRecord,
    ReviewStatus,
    ReviewerDecision,
)


class ReviewWorkflow:
    """Deterministic state machine for the human review workflow."""

    VALID_TRANSITIONS = {
        ReviewStatus.DRAFT: {ReviewStatus.AI_GENERATED},
        ReviewStatus.AI_GENERATED: {ReviewStatus.VALIDATED},
        ReviewStatus.VALIDATED: {ReviewStatus.HUMAN_REVIEW},
        ReviewStatus.HUMAN_REVIEW: {ReviewStatus.APPROVED, ReviewStatus.FLAGGED},
    }

    @staticmethod
    def transition(record: ReviewRecord, next_status: ReviewStatus) -> ReviewRecord:
        current = record.review_status
        if current not in ReviewWorkflow.VALID_TRANSITIONS:
            raise InvalidTransitionError(f"No transitions are allowed from {current}")
        if next_status not in ReviewWorkflow.VALID_TRANSITIONS[current]:
            raise InvalidTransitionError(
                f"Invalid transition: {current} -> {next_status}"
            )
        record.review_status = next_status
        return record

    @staticmethod
    def create_ai_generated(report: PADERReport) -> ReviewRecord:
        record = ReviewRecord(report=report)
        return ReviewWorkflow.transition(record, ReviewStatus.AI_GENERATED)

    @staticmethod
    def validate_report(
        record: ReviewRecord,
        validation_result: ValidationReport,
    ) -> ReviewRecord:
        ReviewWorkflow.transition(record, ReviewStatus.VALIDATED)
        record.validation_result = validation_result
        record.flagged_claims = list(validation_result.flagged_claim_details)
        return record

    @staticmethod
    def move_to_human_review(record: ReviewRecord) -> ReviewRecord:
        return ReviewWorkflow.transition(record, ReviewStatus.HUMAN_REVIEW)

    @staticmethod
    def approve(
        record: ReviewRecord,
        reviewer_id: str,
        timestamp: datetime | None = None,
        comments: list[ReviewComment] | None = None,
        flagged_claims: list[ClaimValidationResult] | None = None,
    ) -> ReviewRecord:
        if record.review_status != ReviewStatus.HUMAN_REVIEW:
            raise InvalidTransitionError(
                "Approval requires the workflow to be in HUMAN_REVIEW."
            )
        if record.validation_result is None:
            raise ValueError("Validation result is required before approval.")
        if record.validation_result.status != "pass":
            raise InvalidTransitionError(
                "A report with failed grounding validation cannot be approved."
            )

        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        record.reviewer_id = reviewer_id
        record.reviewer_decision = ReviewerDecision.APPROVED
        record.timestamp = timestamp
        record.review_status = ReviewStatus.APPROVED
        if comments:
            record.comments.extend(comments)
        if flagged_claims:
            record.flagged_claims.extend(flagged_claims)
        return record

    @staticmethod
    def flag(
        record: ReviewRecord,
        reviewer_id: str,
        comment: str,
        timestamp: datetime | None = None,
        flagged_claims: list[ClaimValidationResult] | None = None,
    ) -> ReviewRecord:
        if record.review_status != ReviewStatus.HUMAN_REVIEW:
            raise InvalidTransitionError(
                "Flagging requires the workflow to be in HUMAN_REVIEW."
            )
        if not comment.strip():
            raise ValueError("A flag explanation must not be empty.")

        if timestamp is None:
            timestamp = datetime.now(timezone.utc)

        record.reviewer_id = reviewer_id
        record.reviewer_decision = ReviewerDecision.FLAGGED
        record.timestamp = timestamp
        record.review_status = ReviewStatus.FLAGGED
        record.comments.append(
            ReviewComment(
                comment_id=f"comment-{len(record.comments) + 1}",
                reviewer_id=reviewer_id,
                text=comment,
                timestamp=timestamp,
            )
        )
        if flagged_claims:
            record.flagged_claims.extend(flagged_claims)
        return record

    @staticmethod
    def to_package(record: ReviewRecord, package_id: str) -> ReviewPackage:
        if record.validation_result is None:
            raise ValueError("A review package requires a validation result")

        review_status = record.review_status
        reviewer_decision = record.reviewer_decision
        return ReviewPackage(
            package_id=package_id,
            report=record.report,
            validation_result=record.validation_result,
            review_status=review_status,
            reviewer_decision=reviewer_decision,
            reviewer_id=record.reviewer_id,
            flagged_claims=list(record.flagged_claims),
            comments=list(record.comments),
            timestamp=record.timestamp,
        )

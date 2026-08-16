from __future__ import annotations

from datetime import datetime, timezone

from app.grounding.models import ValidationReport
from app.reporting.models import PADERReport
from app.review.errors import ReviewValidationError
from app.review.models import ReviewComment, ReviewPackage, ReviewRecord
from app.review.workflow import ReviewWorkflow


class ReviewService:
    """Facade for creating and advancing review records."""

    def __init__(self, workflow: ReviewWorkflow | None = None) -> None:
        self.workflow = workflow or ReviewWorkflow()

    def create_report(self, report: PADERReport) -> ReviewRecord:
        return self.workflow.create_ai_generated(report)

    def validate_report(
        self,
        record: ReviewRecord,
        validation_result: ValidationReport,
    ) -> ReviewRecord:
        return self.workflow.validate_report(record, validation_result)

    def move_to_human_review(self, record: ReviewRecord) -> ReviewRecord:
        return self.workflow.move_to_human_review(record)

    def approve(
        self,
        record: ReviewRecord,
        reviewer_id: str,
        timestamp: datetime | None = None,
        comments: list[ReviewComment] | None = None,
    ) -> ReviewPackage:
        if record.validation_result is None:
            raise ReviewValidationError("Validation result required before approval.")
        approved = self.workflow.approve(
            record,
            reviewer_id=reviewer_id,
            timestamp=timestamp,
            comments=comments,
        )
        return self.workflow.to_package(approved, package_id=f"package-{record.report.report_id}")

    def flag(
        self,
        record: ReviewRecord,
        reviewer_id: str,
        comment: str,
        timestamp: datetime | None = None,
    ) -> ReviewPackage:
        if record.validation_result is None:
            raise ReviewValidationError("Validation result required before flagging.")
        flagged = self.workflow.flag(
            record,
            reviewer_id=reviewer_id,
            comment=comment,
            timestamp=timestamp,
        )
        return self.workflow.to_package(flagged, package_id=f"package-{record.report.report_id}")

    def package(self, record: ReviewRecord, package_id: str) -> ReviewPackage:
        return self.workflow.to_package(record, package_id)

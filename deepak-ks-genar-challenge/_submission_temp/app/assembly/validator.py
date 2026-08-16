from __future__ import annotations

from app.assembly.models import FinalReportPackage
from app.grounding.models import ClaimValidationStatus
from app.review.statuses import ReviewStatus, ReviewerDecision


class FinalReportPackageValidator:
    """Validate a final assembled report package."""

    def validate(self, package: FinalReportPackage) -> FinalReportPackage:
        if not package.report_id.strip():
            raise ValueError("Final report package requires a report_id.")
        if not package.report.reporting_period.content.strip():
            raise ValueError("Reporting Period content is required.")
        if not package.evidence_traceability:
            raise ValueError("Evidence traceability is required.")
        if not package.limitations:
            raise ValueError("At least one limitation must be present.")
        if not package.out_of_scope_statements:
            raise ValueError("At least one out-of-scope statement must be present.")
        if package.review_package.review_status == ReviewStatus.HUMAN_REVIEW:
            raise ValueError("Incomplete human review cannot be final.")
        if package.validation_report.status == ClaimValidationStatus.FLAG:
            raise ValueError("Flagged grounding validation cannot produce an approved report.")
        if package.final_status == "APPROVED":
            if package.validation_report.status != ClaimValidationStatus.PASS:
                raise ValueError("APPROVED final report requires PASS validation.")
            if package.review_package.review_status != ReviewStatus.APPROVED:
                raise ValueError("APPROVED final report requires APPROVED review status.")
            if package.review_package.reviewer_decision == ReviewerDecision.FLAGGED:
                raise ValueError("APPROVED final report requires a non-FLAGGED reviewer decision.")
        if package.final_status == "FLAGGED":
            if package.validation_report.status != ClaimValidationStatus.PASS:
                raise ValueError("FLAGGED final report requires PASS validation.")
            if package.review_package.review_status != ReviewStatus.FLAGGED:
                raise ValueError("FLAGGED final report requires FLAGGED review status.")
        return package

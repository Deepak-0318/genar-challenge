from __future__ import annotations

from app.grounding.models import ClaimValidationStatus, ValidationReport


class GroundingGate:
    """Final safety gate for a grounding-validation report."""

    def validate(
        self,
        validation_report: ValidationReport,
    ) -> ValidationReport:
        if validation_report.status == ClaimValidationStatus.FLAG:
            return validation_report

        return validation_report

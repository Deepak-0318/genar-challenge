from __future__ import annotations

from app.grounding.models import ClaimValidationStatus, ValidationReport


class GroundingReport:
    """Deterministic summary object for grounding validation outcomes."""

    def __init__(self, validation_report: ValidationReport) -> None:
        self.validation_report = validation_report

    @property
    def status(self) -> ClaimValidationStatus:
        return self.validation_report.status

    @property
    def total_claims(self) -> int:
        return self.validation_report.total_claims

    @property
    def passed_claims(self) -> int:
        return self.validation_report.passed_claims

    @property
    def flagged_claims(self) -> int:
        return self.validation_report.flagged_claims

    @property
    def results(self):
        return self.validation_report.results

    @property
    def flagged_claim_details(self):
        return self.validation_report.flagged_claim_details

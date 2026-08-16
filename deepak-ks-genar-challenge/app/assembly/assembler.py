from __future__ import annotations

from datetime import datetime, timezone

from app.grounding.models import ClaimValidationStatus, ValidationReport
from app.reporting.models import PADERReport
from app.reporting.sections import REPORT_SECTIONS
from app.review.models import ReviewPackage
from app.review.statuses import ReviewStatus


class FinalReportAssembler:
    """Deterministic final report assembler that enforces reporting and review prerequisites."""

    SECTION_IDS = tuple(section.section_id for section in REPORT_SECTIONS)

    def assemble(
        self,
        report: PADERReport,
        validation_report: ValidationReport,
        review_package: ReviewPackage,
        evidence: list[dict] | None = None,
        limitations: list[str] | None = None,
        out_of_scope: list[str] | None = None,
        assembly_metadata: dict[str, str] | None = None,
    ) -> dict:
        self._verify_required_sections(report)
        self._verify_section_order(report)
        self._verify_validation_status(validation_report)
        self._verify_review_status(review_package)
        self._verify_approved_state(validation_report, review_package)

        traceability = []
        for section in self._iter_sections(report):
            traceability.append(
                {
                    "section_id": section.section_id,
                    "title": section.title,
                    "evidence_ids": list(section.evidence_ids),
                    "validation_status": validation_report.status.value,
                    "review_status": review_package.review_status.value,
                }
            )

        if evidence is None:
            evidence = []

        return {
            "report_id": report.report_id,
            "report": report,
            "validation_report": validation_report,
            "review_package": review_package,
            "evidence_traceability": traceability,
            "limitations": list(limitations or []),
            "out_of_scope_statements": list(out_of_scope or []),
            "review_status": review_package.review_status,
            "assembly_metadata": dict(assembly_metadata or {"generator": "phase9"}),
            "formatting_version": "1.0",
            "report_version": "1.0",
            "timestamp": datetime.now(timezone.utc),
            "evidence": evidence,
        }

    @staticmethod
    def _iter_sections(report: PADERReport):
        return (
            report.reporting_period,
            report.narrative_summary_analysis,
            report.summary_analysis_cases,
            report.reaction_adverse_event_analysis,
            report.serious_cases_15_day_alerts,
            report.trends_important_observations,
            report.history_of_actions,
            report.case_index_listing,
        )

    def _verify_required_sections(self, report: PADERReport) -> None:
        actual = tuple(section.section_id for section in self._iter_sections(report))
        if actual != self.SECTION_IDS:
            raise ValueError("Final report is missing one or more required sections.")

    def _verify_section_order(self, report: PADERReport) -> None:
        actual = tuple(section.section_id for section in self._iter_sections(report))
        if actual != self.SECTION_IDS:
            raise ValueError("Final report section order is invalid.")

    @staticmethod
    def _verify_validation_status(validation_report: ValidationReport) -> None:
        if validation_report.status != ClaimValidationStatus.PASS:
            raise ValueError("Final approved report requires a passing grounding validation result.")

    @staticmethod
    def _verify_review_status(review_package: ReviewPackage) -> None:
        if review_package.review_status not in {ReviewStatus.APPROVED, ReviewStatus.FLAGGED, ReviewStatus.HUMAN_REVIEW}:
            raise ValueError("Human review must be completed before assembly.")
        if review_package.review_status == ReviewStatus.HUMAN_REVIEW:
            raise ValueError("Human review is incomplete and cannot produce an approved final report.")

    @staticmethod
    def _verify_approved_state(
        validation_report: ValidationReport,
        review_package: ReviewPackage,
    ) -> None:
        if validation_report.status != ClaimValidationStatus.PASS:
            raise ValueError("Final report cannot be approved when grounding validation failed.")
        if review_package.review_status != ReviewStatus.APPROVED:
            raise ValueError("Final report cannot be approved unless human review approved it.")
        if review_package.reviewer_decision and review_package.reviewer_decision.value == "FLAGGED":
            raise ValueError("FLAGGED review cannot become an APPROVED final report.")

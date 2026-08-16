from __future__ import annotations

from datetime import datetime, timezone

from app.assembly.assembler import FinalReportAssembler
from app.assembly.models import FinalReportPackage, FinalReportStatus
from app.assembly.validator import FinalReportPackageValidator
from app.grounding.models import ValidationReport
from app.reporting.models import PADERReport
from app.review.models import ReviewPackage


class FinalReportService:
    """Assemble and validate the final PADER report package."""

    def __init__(self, assembler: FinalReportAssembler | None = None) -> None:
        self.assembler = assembler or FinalReportAssembler()
        self.validator = FinalReportPackageValidator()

    def assemble(
        self,
        report: PADERReport,
        validation_report: ValidationReport,
        review_package: ReviewPackage,
        evidence: list[dict] | None = None,
        limitations: list[str] | None = None,
        out_of_scope: list[str] | None = None,
        assembly_metadata: dict[str, str] | None = None,
    ) -> FinalReportPackage:
        payload = self.assembler.assemble(
            report=report,
            validation_report=validation_report,
            review_package=review_package,
            evidence=evidence,
            limitations=limitations,
            out_of_scope=out_of_scope,
            assembly_metadata=assembly_metadata,
        )

        final_status = (
            FinalReportStatus.APPROVED if review_package.review_status.value == "APPROVED" else FinalReportStatus.FLAGGED
        )

        package = FinalReportPackage(
            report_id=payload["report_id"],
            report=payload["report"],
            validation_report=payload["validation_report"],
            review_package=payload["review_package"],
            evidence_traceability=[
                {
                    "section_id": item["section_id"],
                    "title": item["title"],
                    "evidence_ids": item["evidence_ids"],
                    "validation_status": item["validation_status"],
                    "review_status": item["review_status"],
                }
                for item in payload["evidence_traceability"]
            ],
            limitations=list(payload["limitations"]),
            out_of_scope_statements=list(payload["out_of_scope_statements"]),
            review_status=payload["review_status"],
            final_status=final_status,
            assembly_metadata=payload["assembly_metadata"],
            timestamp=payload["timestamp"],
        )

        return self.validator.validate(package)

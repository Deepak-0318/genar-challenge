from __future__ import annotations

from dataclasses import dataclass

from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.metadata import ANALYSIS_METADATA


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str


@dataclass(frozen=True)
class EvidenceValidationResult:
    valid: bool
    issues: tuple[ValidationIssue, ...] = ()


def validate_evidence_catalogue(
    catalogue: EvidenceCatalogue,
) -> EvidenceValidationResult:
    """
    Validate structural and traceability guarantees of an
    EvidenceCatalogue.
    """

    issues: list[ValidationIssue] = []

    evidence = catalogue.evidence

    # ---------------------------------------------------------
    # Catalogue counts
    # ---------------------------------------------------------

    actual_analysis_ids = {
        item.analysis_id
        for item in evidence
    }

    if catalogue.analysis_count != len(actual_analysis_ids):
        issues.append(
            ValidationIssue(
                code="ANALYSIS_COUNT_MISMATCH",
                message=(
                    "Catalogue analysis_count does not match "
                    "the number of analyses represented by evidence."
                ),
            )
        )

    if catalogue.evidence_count != len(evidence):
        issues.append(
            ValidationIssue(
                code="EVIDENCE_COUNT_MISMATCH",
                message=(
                    "Catalogue evidence_count does not match "
                    "the actual evidence count."
                ),
            )
        )

    # ---------------------------------------------------------
    # Evidence ID uniqueness
    # ---------------------------------------------------------

    evidence_ids = [
        item.evidence_id
        for item in evidence
    ]

    duplicate_ids = {
        evidence_id
        for evidence_id in evidence_ids
        if evidence_ids.count(evidence_id) > 1
    }

    if duplicate_ids:
        issues.append(
            ValidationIssue(
                code="DUPLICATE_EVIDENCE_ID",
                message=(
                    "Duplicate evidence IDs detected: "
                    + ", ".join(sorted(duplicate_ids))
                ),
            )
        )

    # ---------------------------------------------------------
    # Per-evidence validation
    # ---------------------------------------------------------

    for item in evidence:

        if not item.evidence_id.strip():
            issues.append(
                ValidationIssue(
                    code="MISSING_EVIDENCE_ID",
                    message="Evidence has an empty evidence_id.",
                )
            )

        # -----------------------------------------------------
        # Analysis registration
        # -----------------------------------------------------

        metadata = ANALYSIS_METADATA.get(
            item.analysis_id
        )

        if metadata is None:
            issues.append(
                ValidationIssue(
                    code="UNKNOWN_ANALYSIS",
                    message=(
                        f"Evidence '{item.evidence_id}' "
                        f"references unknown analysis "
                        f"'{item.analysis_id}'."
                    ),
                )
            )
            continue

        # -----------------------------------------------------
        # Required fields
        # -----------------------------------------------------

        if not item.analysis_type.strip():
            issues.append(
                ValidationIssue(
                    code="MISSING_ANALYSIS_TYPE",
                    message=(
                        f"Evidence '{item.evidence_id}' "
                        "has no analysis_type."
                    ),
                )
            )

        if not item.scope.strip():
            issues.append(
                ValidationIssue(
                    code="MISSING_SCOPE",
                    message=(
                        f"Evidence '{item.evidence_id}' "
                        "has no scope."
                    ),
                )
            )

        if not item.metric.strip():
            issues.append(
                ValidationIssue(
                    code="MISSING_METRIC",
                    message=(
                        f"Evidence '{item.evidence_id}' "
                        "has no metric."
                    ),
                )
            )

        if not item.source_level.strip():
            issues.append(
                ValidationIssue(
                    code="MISSING_SOURCE_LEVEL",
                    message=(
                        f"Evidence '{item.evidence_id}' "
                        "has no source_level."
                    ),
                )
            )

        # -----------------------------------------------------
        # Source traceability
        # -----------------------------------------------------

        if not item.source_fields:
            issues.append(
                ValidationIssue(
                    code="MISSING_SOURCE_FIELDS",
                    message=(
                        f"Evidence '{item.evidence_id}' "
                        "has no source fields."
                    ),
                )
            )

        # -----------------------------------------------------
        # Source level consistency
        # -----------------------------------------------------

        if item.source_level != metadata.analysis_level:
            issues.append(
                ValidationIssue(
                    code="SOURCE_LEVEL_MISMATCH",
                    message=(
                        f"Evidence '{item.evidence_id}' has "
                        f"source_level='{item.source_level}', "
                        f"but analysis metadata declares "
                        f"'{metadata.analysis_level}'."
                    ),
                )
            )

        # -----------------------------------------------------
        # Analysis type consistency
        # -----------------------------------------------------

        if item.analysis_type != metadata.analysis_type:
            issues.append(
                ValidationIssue(
                    code="ANALYSIS_TYPE_MISMATCH",
                    message=(
                        f"Evidence '{item.evidence_id}' has "
                        f"analysis_type='{item.analysis_type}', "
                        f"but metadata declares "
                        f"'{metadata.analysis_type}'."
                    ),
                )
            )

        # -----------------------------------------------------
        # Scope consistency
        # -----------------------------------------------------

        if item.scope != metadata.finding_scope:
            issues.append(
                ValidationIssue(
                    code="SCOPE_MISMATCH",
                    message=(
                        f"Evidence '{item.evidence_id}' has "
                        f"scope='{item.scope}', "
                        f"but metadata declares "
                        f"'{metadata.finding_scope}'."
                    ),
                )
            )

        # -----------------------------------------------------
        # Denominator
        # -----------------------------------------------------

        if item.denominator is not None:
            if not isinstance(item.denominator, int):
                issues.append(
                    ValidationIssue(
                        code="INVALID_DENOMINATOR",
                        message=(
                            f"Evidence '{item.evidence_id}' "
                            "has a non-integer denominator."
                        ),
                    )
                )
            elif item.denominator <= 0:
                issues.append(
                    ValidationIssue(
                        code="INVALID_DENOMINATOR",
                        message=(
                            f"Evidence '{item.evidence_id}' "
                            "has a non-positive denominator."
                        ),
                    )
                )

    return EvidenceValidationResult(
        valid=not issues,
        issues=tuple(issues),
    )
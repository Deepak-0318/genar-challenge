from __future__ import annotations

import re

from app.context.models import ContextPacket
from app.reporting.models import GeneratedSection


class InvalidGeneratedReportError(ValueError):
    """
    Raised when generated report content violates
    the controlled-generation contract.
    """


# These patterns represent claims that cannot be accepted
# as unsupported conclusions in the generated report.
PROHIBITED_PATTERNS = (
    (
        "causality",
        (
            r"\bcaused\b",
            r"\bcauses\b",
            r"\bcausal\b",
            r"\bcausally\b",
            r"\bdue to\b",
            r"\bresulted from\b",
            r"\bresulting from\b",
        ),
    ),
    (
        "incidence",
        (
            r"\bincidence\b",
            r"\bprevalence\b",
        ),
    ),
    (
        "unsupported risk",
        (
            r"\bincreased risk\b",
            r"\bdecreased risk\b",
            r"\bhigher risk\b",
            r"\blower risk\b",
        ),
    ),
)


def _is_explicit_limitation(
    text: str,
) -> bool:
    """
    Determine whether prohibited terminology is being
    used explicitly as a limitation rather than as a claim.
    """

    normalized = text.lower()

    limitation_markers = (
        "do not establish",
        "does not establish",
        "cannot establish",
        "not sufficient to establish",
        "insufficient to establish",
        "cannot determine",
        "not available",
        "unavailable",
        "insufficient",
        "cannot be determined",
        "cannot be assessed",
    )

    return any(
        marker in normalized
        for marker in limitation_markers
    )


def validate_generated_section(
    section: GeneratedSection,
    packet: ContextPacket,
) -> GeneratedSection:
    """
    Validate one generated report section.

    Checks:
    - section identity
    - context version
    - evidence traceability
    - prohibited unsupported inferences
    """

    if section.section_id != packet.section_id:
        raise InvalidGeneratedReportError(
            "Generated section ID does not match "
            "the supplied context packet."
        )

    if section.context_version != packet.context_version:
        raise InvalidGeneratedReportError(
            "Generated section context version does not "
            "match the supplied context packet."
        )

    allowed_evidence_ids = {
        evidence.evidence_id
        for evidence in packet.evidence
    }

    invalid_evidence_ids = (
        set(section.evidence_ids)
        - allowed_evidence_ids
    )

    if invalid_evidence_ids:
        raise InvalidGeneratedReportError(
            "Generated section references evidence "
            "outside the supplied context packet: "
            f"{sorted(invalid_evidence_ids)}"
        )

    normalized_content = section.content.lower()

    for category, patterns in PROHIBITED_PATTERNS:
        for pattern in patterns:
            if not re.search(
                pattern,
                normalized_content,
            ):
                continue

            if _is_explicit_limitation(
                normalized_content
            ):
                continue

            raise InvalidGeneratedReportError(
                "Unsupported generated inference detected: "
                f"category={category}"
            )

    return section
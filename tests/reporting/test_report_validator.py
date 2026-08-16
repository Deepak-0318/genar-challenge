from __future__ import annotations

import pytest

from app.context.models import (
    ContextEvidence,
    ContextPacket,
    ContextReasoning,
)
from app.reporting.models import (
    GeneratedSection,
    PADERReport,
)
from app.reporting.report_generator import (
    ReportGenerator,
)
from app.reporting.report_validator import (
    InvalidPADERReportError,
    ReportSafetyGate,
)
from app.reporting.sections import REPORT_SECTIONS


def make_packet(section_id: str):
    return ContextPacket(
        context_version="1.0",
        prompt_version="1.0",
        section_config_version="1.0",
        section_id=section_id,
        requirements=[
            "Use supplied evidence only."
        ],
        evidence=[
            ContextEvidence(
                evidence_id=(
                    f"{section_id}_evidence"
                ),
                analysis_id="case_count",
                subject=None,
                value=10,
                denominator=None,
            )
        ],
        reasoning=ContextReasoning(
            observations=[],
            interpretations=[],
            limitations=[],
            review_flags=[],
        ),
    )


def make_section(section_id: str):
    section = next(
        item
        for item in REPORT_SECTIONS
        if item.section_id == section_id
    )

    return GeneratedSection(
        section_id=section_id,
        title=section.title,
        content=(
            f"Reported information for "
            f"{section.title}."
        ),
        evidence_ids=[
            f"{section_id}_evidence"
        ],
        context_version="1.0",
        prompt_version="1.0",
    )


def make_report():
    sections = [
        make_section(section.section_id)
        for section in REPORT_SECTIONS
    ]

    return ReportGenerator().generate(
        sections,
        report_id="pader-test",
    )


def make_context_packets():
    return {
        section.section_id: make_packet(
            section.section_id
        )
        for section in REPORT_SECTIONS
    }


def test_valid_complete_report_passes():
    report = make_report()
    packets = make_context_packets()

    result = ReportSafetyGate().validate(
        report,
        packets,
    )

    assert result is report


def test_missing_context_packet_is_rejected():
    report = make_report()
    packets = make_context_packets()

    packets.pop("reporting_period")

    with pytest.raises(
        InvalidPADERReportError,
        match="Missing context packets",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_wrong_section_order_is_rejected():
    report = make_report()
    packets = make_context_packets()

    report.summary_analysis_cases = (
        report.reporting_period
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="required order",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_invalid_evidence_reference_is_rejected():
    report = make_report()
    packets = make_context_packets()

    report.reaction_adverse_event_analysis = (
        GeneratedSection(
            section_id=(
                "reaction_adverse_event_analysis"
            ),
            title=(
                "Reaction / Adverse Event Analysis"
            ),
            content="Valid content.",
            evidence_ids=[
                "evidence_that_does_not_exist"
            ],
            context_version="1.0",
            prompt_version="1.0",
        )
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="safety validation failed",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_causal_claim_is_rejected():
    report = make_report()
    packets = make_context_packets()

    report.reaction_adverse_event_analysis = (
        GeneratedSection(
            section_id=(
                "reaction_adverse_event_analysis"
            ),
            title=(
                "Reaction / Adverse Event Analysis"
            ),
            content=(
                "The drug caused the reported reaction."
            ),
            evidence_ids=[
                "reaction_adverse_event_analysis_evidence"
            ],
            context_version="1.0",
            prompt_version="1.0",
        )
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="safety validation failed",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_incidence_limitation_is_allowed():
    report = make_report()
    packets = make_context_packets()

    report.reaction_adverse_event_analysis = (
        GeneratedSection(
            section_id=(
                "reaction_adverse_event_analysis"
            ),
            title=(
                "Reaction / Adverse Event Analysis"
            ),
            content=(
                "The reported cases do not "
                "establish incidence."
            ),
            evidence_ids=[
                "reaction_adverse_event_analysis_evidence"
            ],
            context_version="1.0",
            prompt_version="1.0",
        )
    )

    result = ReportSafetyGate().validate(
        report,
        packets,
    )

    assert result is report


def test_empty_content_is_rejected():
    report = make_report()
    packets = make_context_packets()

    report.history_of_actions = (
        GeneratedSection(
            section_id="history_of_actions",
            title="History of Actions",
            content="   ",
            evidence_ids=[
                "history_of_actions_evidence"
            ],
            context_version="1.0",
            prompt_version="1.0",
        )
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="empty content",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_inconsistent_context_version_is_rejected():
    report = make_report()
    packets = make_context_packets()

    report.history_of_actions = (
        GeneratedSection(
            section_id="history_of_actions",
            title="History of Actions",
            content="Valid content.",
            evidence_ids=[
                "history_of_actions_evidence"
            ],
            context_version="2.0",
            prompt_version="1.0",
        )
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="inconsistent context versions",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_inconsistent_prompt_version_is_rejected():
    report = make_report()
    packets = make_context_packets()

    report.history_of_actions = (
        GeneratedSection(
            section_id="history_of_actions",
            title="History of Actions",
            content="Valid content.",
            evidence_ids=[
                "history_of_actions_evidence"
            ],
            context_version="1.0",
            prompt_version="2.0",
        )
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="inconsistent prompt versions",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )


def test_all_eight_sections_are_checked():
    report = make_report()
    packets = make_context_packets()

    report.case_index_listing = (
        GeneratedSection(
            section_id="case_index_listing",
            title="Case Index / Listing",
            content=(
                "The drug caused the reported event."
            ),
            evidence_ids=[
                "case_index_listing_evidence"
            ],
            context_version="1.0",
            prompt_version="1.0",
        )
    )

    with pytest.raises(
        InvalidPADERReportError,
        match="safety validation failed",
    ):
        ReportSafetyGate().validate(
            report,
            packets,
        )
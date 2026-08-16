from __future__ import annotations

import json

from app.context.models import (
    ContextEvidence,
    ContextPacket,
    ContextReasoning,
)
from app.reporting.models import GeneratedSection
from app.reporting.report_generator import ReportGenerator
from app.reporting.report_validator import ReportSafetyGate
from app.reporting.section_generator import SectionGenerator
from app.reporting.sections import REPORT_SECTIONS


def _extract_context_packet_from_prompt(prompt: str) -> dict:
    """Extract the JSON payload from the generation prompt."""
    marker = "CONTROLLED GENERATION CONTRACT:\n"
    start = prompt.rfind(marker)

    if start == -1:
        raise ValueError(
            "Prompt does not contain the controlled generation contract."
        )

    payload_start = prompt.find("{", start + len(marker))
    if payload_start == -1:
        raise ValueError(
            "Prompt does not contain a JSON payload after the contract."
        )

    payload = json.loads(prompt[payload_start:])
    return payload["context_packet"]


class FakeProvider:
    """
    Deterministic provider used for the complete offline
    Phase 6 gate.
    """

    def __init__(self):
        self.calls = []

    def generate(self, prompt: str) -> GeneratedSection:
        self.calls.append(prompt)

        packet = _extract_context_packet_from_prompt(prompt)
        section_id = packet["section_id"]

        section = next(
            item
            for item in REPORT_SECTIONS
            if item.section_id == section_id
        )

        evidence_ids = [
            item["evidence_id"]
            for item in packet["evidence"]
        ]

        return GeneratedSection(
            section_id=section_id,
            title=section.title,
            content=(
                f"{section.title} was generated "
                "from the supplied evidence."
            ),
            evidence_ids=evidence_ids,
            context_version="1.0",
            prompt_version="1.0",
        )


def make_packet(section_id: str) -> ContextPacket:
    return ContextPacket(
        context_version="1.0",
        prompt_version="1.0",
        section_config_version="1.0",
        section_id=section_id,
        requirements=[
            "Use supplied evidence only.",
            "Maintain neutral regulatory tone.",
            "Do not infer causality.",
        ],
        evidence=[
            ContextEvidence(
                evidence_id=f"{section_id}_evidence",
                analysis_id="case_count",
                subject=section_id,
                value=10,
                denominator=100,
            )
        ],
        reasoning=ContextReasoning(
            observations=[],
            interpretations=[],
            limitations=[],
            review_flags=[],
        ),
    )


def test_complete_phase6_generation_gate():
    packets = {
        section.section_id: make_packet(
            section.section_id
        )
        for section in REPORT_SECTIONS
    }

    provider = FakeProvider()

    generator = SectionGenerator(provider)

    generated_sections = [
        generator.generate(
            packets[section.section_id]
        )
        for section in REPORT_SECTIONS
    ]

    assert len(generated_sections) == 8
    assert len(provider.calls) == 8

    report = ReportGenerator().generate(
        generated_sections,
        report_id="pader-e2e-test",
    )

    validated_report = ReportSafetyGate().validate(
        report,
        packets,
    )

    assert (
        validated_report.report_id
        == "pader-e2e-test"
    )

    assert (
        validated_report.reporting_period.section_id
        == "reporting_period"
    )

    assert (
        validated_report.narrative_summary_analysis.section_id
        == "narrative_summary_analysis"
    )

    assert (
        validated_report.summary_analysis_cases.section_id
        == "summary_analysis_cases"
    )

    assert (
        validated_report.reaction_adverse_event_analysis.section_id
        == "reaction_adverse_event_analysis"
    )

    assert (
        validated_report.serious_cases_15_day_alerts.section_id
        == "serious_cases_15_day_alerts"
    )

    assert (
        validated_report.trends_important_observations.section_id
        == "trends_important_observations"
    )

    assert (
        validated_report.history_of_actions.section_id
        == "history_of_actions"
    )

    assert (
        validated_report.case_index_listing.section_id
        == "case_index_listing"
    )


def test_all_generated_sections_are_traceable():
    packets = {
        section.section_id: make_packet(
            section.section_id
        )
        for section in REPORT_SECTIONS
    }

    provider = FakeProvider()

    section_generator = SectionGenerator(
        provider
    )

    sections = [
        section_generator.generate(
            packets[section.section_id]
        )
        for section in REPORT_SECTIONS
    ]

    report = ReportGenerator().generate(
        sections,
        report_id="traceability-test",
    )

    validated = ReportSafetyGate().validate(
        report,
        packets,
    )

    all_sections = (
        validated.reporting_period,
        validated.narrative_summary_analysis,
        validated.summary_analysis_cases,
        validated.reaction_adverse_event_analysis,
        validated.serious_cases_15_day_alerts,
        validated.trends_important_observations,
        validated.history_of_actions,
        validated.case_index_listing,
    )

    for section in all_sections:
        packet = packets[
            section.section_id
        ]

        allowed = {
            evidence.evidence_id
            for evidence in packet.evidence
        }

        assert set(
            section.evidence_ids
        ).issubset(allowed)


def test_complete_report_contains_non_empty_content():
    packets = {
        section.section_id: make_packet(
            section.section_id
        )
        for section in REPORT_SECTIONS
    }

    provider = FakeProvider()

    generator = SectionGenerator(provider)

    sections = [
        generator.generate(
            packets[section.section_id]
        )
        for section in REPORT_SECTIONS
    ]

    report = ReportGenerator().generate(
        sections,
        report_id="content-test",
    )

    ReportSafetyGate().validate(
        report,
        packets,
    )

    all_sections = (
        report.reporting_period,
        report.narrative_summary_analysis,
        report.summary_analysis_cases,
        report.reaction_adverse_event_analysis,
        report.serious_cases_15_day_alerts,
        report.trends_important_observations,
        report.history_of_actions,
        report.case_index_listing,
    )

    assert all(
        section.content.strip()
        for section in all_sections
    )
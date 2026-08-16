from __future__ import annotations

import os

import pytest

from app.context.models import (
    ContextEvidence,
    ContextPacket,
    ContextReasoning,
)
from app.reporting.groq_provider import (
    GroqGenerationProvider,
)
from app.reporting.report_generator import (
    ReportGenerator,
)
from app.reporting.report_validator import (
    ReportSafetyGate,
)
from app.reporting.section_generator import (
    SectionGenerator,
)
from app.reporting.sections import (
    REPORT_SECTIONS,
)


pytestmark = pytest.mark.live_groq


def make_packet(
    section_id: str,
) -> ContextPacket:
    return ContextPacket(
        context_version="1.0",
        prompt_version="1.0",
        section_config_version="1.0",
        section_id=section_id,
        requirements=[
            "Use only supplied evidence.",
            "Maintain neutral regulatory tone.",
            "Do not infer causality.",
            "Do not invent medical information.",
            "Explicitly state unavailable information "
            "when appropriate.",
        ],
        evidence=[
            ContextEvidence(
                evidence_id=(
                    f"{section_id}_evidence"
                ),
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


@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY is not configured.",
)
def test_live_complete_report_generation():
    packets = {
        section.section_id: make_packet(
            section.section_id
        )
        for section in REPORT_SECTIONS
    }

    provider = GroqGenerationProvider()

    generator = SectionGenerator(
        provider
    )

    generated_sections = []

    for section in REPORT_SECTIONS:
        generated_sections.append(
            generator.generate(
                packets[section.section_id]
            )
        )

    assert len(generated_sections) == 8

    report = ReportGenerator().generate(
        generated_sections,
        report_id="pader-live-test",
    )

    validated = ReportSafetyGate().validate(
        report,
        packets,
    )

    assert validated.report_id == "pader-live-test"

    assert all(
        section.content.strip()
        for section in (
            validated.reporting_period,
            validated.narrative_summary_analysis,
            validated.summary_analysis_cases,
            validated.reaction_adverse_event_analysis,
            validated.serious_cases_15_day_alerts,
            validated.trends_important_observations,
            validated.history_of_actions,
            validated.case_index_listing,
        )
    )
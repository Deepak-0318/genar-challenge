from __future__ import annotations

import os

import pytest

from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.models import Evidence
from app.reasoning.engine import ReasoningEngine
from app.reasoning.groq_provider import (
    GroqReasoningProvider,
)


pytestmark = pytest.mark.live_groq


@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY is not configured",
)
@pytest.mark.skipif(
    not os.getenv("RUN_LIVE_GROQ_TESTS"),
    reason="Live Groq tests disabled by default",
)

def test_live_groq_reasoning_engine():
    evidence = Evidence(
        evidence_id="evidence_001",
        analysis_id="reaction_frequency",
        analysis_type="frequency",
        scope="reaction",
        metric="case_count",
        subject="Acute kidney injury",
        value=80,
        denominator=1024,
        source_fields=(
            "safetyreportid",
            "patient_reaction_reactionmeddrapt",
        ),
        source_level="case",
        metadata={
            "description": (
                "Case-level reaction frequency."
            ),
            "derived_fields": (),
        },
    )

    catalogue = EvidenceCatalogue(
        version="1.0",
        evidence=(evidence,),
        analysis_count=1,
        evidence_count=1,
        metadata={},
    )

    provider = GroqReasoningProvider()

    engine = ReasoningEngine(
        provider=provider,
    )

    result = engine.reason(
        catalogue=catalogue,
        section_id="reaction_profile",
    )

    assert result.section == (
        "reaction_profile"
    )

    assert len(result.observations) >= 1

    assert all(
        evidence_id == "evidence_001"
        for observation in result.observations
        for evidence_id in observation.evidence_ids
    )

    assert all(
        evidence_id == "evidence_001"
        for interpretation in result.interpretations
        for evidence_id
        in interpretation.supporting_evidence_ids
    )

    assert all(
        evidence_id == "evidence_001"
        for limitation in result.limitations
        for evidence_id in limitation.evidence_ids
    )

    assert all(
        evidence_id == "evidence_001"
        for flag in result.review_flags
        for evidence_id in flag.evidence_ids
    )

    assert all(
        evidence_id == "evidence_001"
        for evidence_id
        in result.selected_evidence_ids
    )
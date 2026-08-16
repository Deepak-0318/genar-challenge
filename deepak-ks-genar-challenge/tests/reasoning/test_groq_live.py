from __future__ import annotations

import os

import pytest

from app.reasoning.groq_provider import (
    GroqReasoningProvider,
)
from app.reasoning.models import (
    Confidence,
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
def test_live_groq_reasoning_provider():
    provider = GroqReasoningProvider()

    prompt = """
You are testing a pharmacovigilance reasoning pipeline.

Return ONLY the requested JSON structure.

Section:
reaction_profile

Evidence:

evidence_001:
- analysis_id: reaction_frequency
- analysis_type: frequency
- scope: reaction
- metric: case_count
- subject: Acute kidney injury
- value: 80
- denominator: 1024
- source_level: case

Rules:
- Use only evidence_001.
- Do not infer causality.
- Do not infer incidence or prevalence.
- State one factual observation.
- Select evidence_001.
- If an interpretation is not justified, leave interpretations empty.
- Return valid ReasoningResult JSON.
"""

    result = provider.generate(prompt)

    assert result.section == (
        "reaction_profile"
    )

    assert len(result.observations) >= 1

    assert all(
        observation.confidence
        in Confidence
        for observation
        in result.observations
    )

    assert (
        "evidence_001"
        in result.selected_evidence_ids
    )
from __future__ import annotations

import pytest

from app.context.models import (
    ContextEvidence,
    ContextReasoning,
    ContextPacket,
)
from app.reporting.models import GeneratedSection
from app.reporting.validator import (
    InvalidGeneratedReportError,
    validate_generated_section,
)


def make_packet():
    return ContextPacket(
        context_version="1.0",
        prompt_version="1.0",
        section_config_version="1.0",
        section_id="reaction_adverse_event_analysis",
        requirements=[
            "Use supplied evidence only."
        ],
        evidence=[
            ContextEvidence(
                evidence_id="evidence_001",
                analysis_id="reaction_frequency",
                subject="acute_kidney_injury",
                value=80,
                denominator=500,
            )
        ],
        reasoning=ContextReasoning(
            observations=[],
            interpretations=[],
            limitations=[],
            review_flags=[],
        ),
    )


def make_section(
    content="Acute kidney injury was reported.",
    evidence_ids=None,
    section_id="reaction_adverse_event_analysis",
    context_version="1.0",
):
    if evidence_ids is None:
        evidence_ids = ["evidence_001"]

    return GeneratedSection(
        section_id=section_id,
        title="Reaction / Adverse Event Analysis",
        content=content,
        evidence_ids=evidence_ids,
        context_version=context_version,
        prompt_version="1.0",
    )


def test_valid_section_is_accepted():
    packet = make_packet()
    section = make_section()

    result = validate_generated_section(
        section,
        packet,
    )

    assert result is section


def test_wrong_section_id_is_rejected():
    packet = make_packet()

    section = make_section(
        section_id="reporting_period"
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="section ID",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_wrong_context_version_is_rejected():
    packet = make_packet()

    section = make_section(
        context_version="2.0"
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="context version",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_unknown_evidence_id_is_rejected():
    packet = make_packet()

    section = make_section(
        evidence_ids=["evidence_999"]
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="outside the supplied context",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_causal_claim_is_rejected():
    packet = make_packet()

    section = make_section(
        content=(
            "The drug caused acute kidney injury."
        )
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="causality",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_causal_limitation_is_allowed():
    packet = make_packet()

    section = make_section(
        content=(
            "The available data do not establish "
            "causality."
        )
    )

    result = validate_generated_section(
        section,
        packet,
    )

    assert result is section


def test_incidence_claim_is_rejected():
    packet = make_packet()

    section = make_section(
        content=(
            "The incidence of acute kidney injury "
            "was high."
        )
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="incidence",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_incidence_limitation_is_allowed():
    packet = make_packet()

    section = make_section(
        content=(
            "The reported cases do not establish "
            "incidence."
        )
    )

    result = validate_generated_section(
        section,
        packet,
    )

    assert result is section


def test_prevalence_claim_is_rejected():
    packet = make_packet()

    section = make_section(
        content=(
            "The prevalence of the reaction "
            "was substantial."
        )
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="incidence",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_unsupported_risk_claim_is_rejected():
    packet = make_packet()

    section = make_section(
        content=(
            "The treatment was associated with "
            "an increased risk of the reaction."
        )
    )

    with pytest.raises(
        InvalidGeneratedReportError,
        match="unsupported risk",
    ):
        validate_generated_section(
            section,
            packet,
        )


def test_unavailable_information_is_allowed():
    packet = make_packet()

    section = make_section(
        content=(
            "Information regarding regulatory "
            "actions was not available in the "
            "supplied data."
        ),
        evidence_ids=[],
    )

    result = validate_generated_section(
        section,
        packet,
    )

    assert result is section


def test_neutral_factual_statement_is_allowed():
    packet = make_packet()

    section = make_section(
        content=(
            "Acute kidney injury was reported "
            "in 80 cases."
        )
    )

    result = validate_generated_section(
        section,
        packet,
    )

    assert result is section
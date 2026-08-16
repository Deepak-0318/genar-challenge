from __future__ import annotations

import pytest

from app.context.packet import (
    CONTEXT_VERSION,
    generate_context_packet,
)
from app.evidence.models import Evidence
from app.reasoning.models import (
    Confidence,
    InferenceLevel,
    Interpretation,
    Limitation,
    Observation,
    ReasoningResult,
    ReviewFlag,
    ReviewSeverity,
)


REACTION_EVIDENCE = (
    "reaction_frequency:reaction:"
    "case_count:acute_kidney_injury"
)


def make_evidence() -> Evidence:
    return Evidence(
        evidence_id=REACTION_EVIDENCE,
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
        metadata={},
    )


def make_reasoning() -> ReasoningResult:
    return ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_001",
                statement=(
                    "Acute kidney injury was "
                    "reported in 80 cases."
                ),
                evidence_ids=[
                    REACTION_EVIDENCE
                ],
                confidence=Confidence.HIGH,
            )
        ],
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "Acute kidney injury was among "
                    "the reported reactions."
                ),
                supporting_evidence_ids=[
                    REACTION_EVIDENCE
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ],
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement=(
                    "The reported cases do not "
                    "establish incidence."
                ),
                evidence_ids=[
                    REACTION_EVIDENCE
                ],
            )
        ],
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason=(
                    "Human review may be appropriate."
                ),
                severity=ReviewSeverity.INFO,
                evidence_ids=[
                    REACTION_EVIDENCE
                ],
            )
        ],
        selected_evidence_ids=[
            REACTION_EVIDENCE
        ],
    )


def test_generate_context_packet():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
    )

    assert packet.section_id == (
        "reaction_profile"
    )

    assert packet.context_version == (
        CONTEXT_VERSION
    )

    assert packet.prompt_version == "1.0"
    assert packet.section_config_version == "1.0"


def test_packet_contains_section_requirements():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
    )

    assert packet.requirements == [
        "reaction_frequency",
        "serious_reaction_frequency",
    ]


def test_packet_contains_only_supplied_evidence():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
    )

    assert len(packet.evidence) == 1

    assert (
        packet.evidence[0].evidence_id
        == REACTION_EVIDENCE
    )


def test_packet_contains_reasoning():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
    )

    assert len(
        packet.reasoning.observations
    ) == 1

    assert len(
        packet.reasoning.interpretations
    ) == 1

    assert len(
        packet.reasoning.limitations
    ) == 1

    assert len(
        packet.reasoning.review_flags
    ) == 1


def test_packet_excludes_reasoning_from_other_sections():
    reasoning = make_reasoning()

    other_reasoning = ReasoningResult(
        section="geographic_distribution",
        observations=[],
        interpretations=[],
        limitations=[],
        review_flags=[],
        selected_evidence_ids=[],
    )

    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(
            reasoning,
            other_reasoning,
        ),
    )

    assert packet.metadata[
        "reasoning_result_count"
    ] == 1

    assert (
        packet.reasoning.observations[0]
        .observation_id
        == "obs_001"
    )


def test_packet_does_not_retrieve_extra_evidence():
    unrelated = Evidence(
        evidence_id="country_001",
        analysis_id="country_distribution",
        analysis_type="distribution",
        scope="country",
        metric="count",
        subject="United States",
        value=300,
        denominator=1024,
        source_fields=(
            "safetyreportid",
            "occurcountry",
        ),
        source_level="case",
        metadata={},
    )

    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
    )

    assert all(
        item.evidence_id
        != unrelated.evidence_id
        for item in packet.evidence
    )


def test_packet_is_deterministic():
    evidence = (make_evidence(),)
    reasoning = (make_reasoning(),)

    first = generate_context_packet(
        section_id="reaction_profile",
        evidence=evidence,
        reasoning_results=reasoning,
    )

    second = generate_context_packet(
        section_id="reaction_profile",
        evidence=evidence,
        reasoning_results=reasoning,
    )

    assert first == second


def test_packet_metadata_counts():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
    )

    assert packet.metadata == {
        "evidence_count": 1,
        "reasoning_result_count": 1,
    }


def test_packet_supports_empty_reasoning():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(),
    )

    assert packet.reasoning.observations == []
    assert packet.reasoning.interpretations == []
    assert packet.reasoning.limitations == []
    assert packet.reasoning.review_flags == []


def test_unknown_section_is_rejected():
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        generate_context_packet(
            section_id="does_not_exist",
            evidence=(),
            reasoning_results=(),
        )


def test_context_version_can_be_overridden():
    packet = generate_context_packet(
        section_id="reaction_profile",
        evidence=(make_evidence(),),
        reasoning_results=(make_reasoning(),),
        context_version="1.1",
    )

    assert packet.context_version == "1.1"
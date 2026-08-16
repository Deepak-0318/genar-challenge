import pytest
from app.evidence.catalogue import EvidenceCatalogue
from app.evidence.models import Evidence
from app.reasoning.engine import ReasoningEngine

from app.reasoning.validator import (
    InvalidEvidenceReferenceError,
)
from app.reasoning.inference_guard import (
    UnsupportedInferenceError,
)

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

from app.reasoning.review_validator import (
    InvalidReviewFlagError,
)

from app.reasoning.selected_evidence_validator import (
    InvalidSelectedEvidenceError,
)


class FakeReasoningProvider:
    def __init__(self, result: ReasoningResult):
        self.result = result
        self.last_prompt = None

    def generate(self, prompt: str) -> ReasoningResult:
        self.last_prompt = prompt
        return self.result


def make_evidence(
    evidence_id: str,
    analysis_id: str,
    subject: str,
    value: int,
) -> Evidence:
    return Evidence(
        evidence_id=evidence_id,
        analysis_id=analysis_id,
        analysis_type="frequency",
        scope="reaction",
        metric="case_count",
        subject=subject,
        value=value,
        denominator=1024,
        source_fields=(
            "safetyreportid",
            "patient_reaction_reactionmeddrapt",
        ),
        source_level="case",
        metadata={},
    )


def make_catalogue(
    *evidence: Evidence,
) -> EvidenceCatalogue:
    return EvidenceCatalogue(
        version="1.0",
        evidence=tuple(evidence),
        analysis_count=len(
            {item.analysis_id for item in evidence}
        ),
        evidence_count=len(evidence),
        metadata={},
    )


def test_reasoning_engine_calls_provider():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = make_evidence(
        evidence_id,
        "reaction_frequency",
        "Acute kidney injury",
        80,
    )

    catalogue = make_catalogue(evidence)

    reasoning = ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_001",
                statement=(
                    "Acute kidney injury was reported "
                    "in 80 cases."
                ),
                evidence_ids=[evidence_id],
                confidence=Confidence.HIGH,
            )
        ],
        selected_evidence_ids=[evidence_id],
    )

    provider = FakeReasoningProvider(reasoning)

    engine = ReasoningEngine(provider)

    result = engine.reason(
        catalogue,
        "reaction_profile",
    )

    assert result == reasoning
    assert provider.last_prompt is not None


def test_reasoning_engine_uses_section_specific_evidence():
    reaction = make_evidence(
        "reaction_frequency:reaction:case_count:a",
        "reaction_frequency",
        "Reaction A",
        80,
    )

    country = make_evidence(
        "country_distribution:country:case_count:france",
        "country_distribution",
        "france",
        100,
    )

    catalogue = make_catalogue(
        reaction,
        country,
    )

    reasoning = ReasoningResult(
        section="reaction_profile",
    )

    provider = FakeReasoningProvider(reasoning)

    engine = ReasoningEngine(provider)

    engine.reason(
        catalogue,
        "reaction_profile",
    )

    assert "reaction_frequency" in provider.last_prompt
    assert (
        "country_distribution"
        not in provider.last_prompt
    )
    
def test_reasoning_engine_rejects_invalid_evidence_reference():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = make_evidence(
        evidence_id,
        "reaction_frequency",
        "Acute kidney injury",
        80,
    )

    catalogue = make_catalogue(evidence)

    invalid_evidence_id = "fake_evidence_999"

    reasoning = ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_invalid",
                statement=(
                    "This finding is supported by evidence."
                ),
                evidence_ids=[
                    invalid_evidence_id
                ],
                confidence=Confidence.HIGH,
            )
        ],
        selected_evidence_ids=[
            invalid_evidence_id
        ],
    )

    provider = FakeReasoningProvider(
        reasoning
    )

    engine = ReasoningEngine(provider)

    with pytest.raises(
        InvalidEvidenceReferenceError,
        match="fake_evidence_999",
    ):
        engine.reason(
            catalogue,
            "reaction_profile",
        )


def test_reasoning_engine_validates_against_selected_evidence_only():
    reaction_evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "reaction_a"
    )

    country_evidence_id = (
        "country_distribution:country:case_count:"
        "france"
    )

    reaction = make_evidence(
        reaction_evidence_id,
        "reaction_frequency",
        "Reaction A",
        80,
    )

    country = make_evidence(
        country_evidence_id,
        "country_distribution",
        "france",
        100,
    )

    catalogue = make_catalogue(
        reaction,
        country,
    )

    reasoning = ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_001",
                statement="Reaction A was reported.",
                evidence_ids=[
                    reaction_evidence_id
                ],
                confidence=Confidence.HIGH,
            )
        ],
        selected_evidence_ids=[
            reaction_evidence_id
        ],
    )

    provider = FakeReasoningProvider(
        reasoning
    )

    engine = ReasoningEngine(provider)

    result = engine.reason(
        catalogue,
        "reaction_profile",
    )

    assert result is reasoning
    assert (
        result.selected_evidence_ids
        == [reaction_evidence_id]
    )
    
def test_reasoning_engine_runs_complete_validation_pipeline():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = make_evidence(
        evidence_id,
        "reaction_frequency",
        "Acute kidney injury",
        80,
    )

    catalogue = make_catalogue(
        evidence,
    )

    reasoning = ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_001",
                statement=(
                    "Acute kidney injury was reported "
                    "in 80 cases."
                ),
                evidence_ids=[
                    evidence_id,
                ],
                confidence=Confidence.HIGH,
            )
        ],
        limitations=[
            Limitation(
                limitation_id="lim_001",
                statement=(
                    "The reported cases do not establish "
                    "incidence."
                ),
                evidence_ids=[
                    evidence_id,
                ],
            )
        ],
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason=(
                    "The finding warrants human review."
                ),
                severity=ReviewSeverity.WARNING,
                evidence_ids=[
                    evidence_id,
                ],
            )
        ],
        selected_evidence_ids=[
            evidence_id,
        ],
    )

    provider = FakeReasoningProvider(
        reasoning
    )

    engine = ReasoningEngine(
        provider
    )

    result = engine.reason(
        catalogue,
        "reaction_profile",
    )

    assert result is reasoning

    assert result.observations[0].evidence_ids == [
        evidence_id
    ]

    assert result.review_flags[0].evidence_ids == [
        evidence_id
    ]

    assert result.selected_evidence_ids == [
        evidence_id
    ]


def test_reasoning_engine_rejects_invalid_selected_evidence():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = make_evidence(
        evidence_id,
        "reaction_frequency",
        "Acute kidney injury",
        80,
    )

    catalogue = make_catalogue(
        evidence,
    )

    reasoning = ReasoningResult(
        section="reaction_profile",
        observations=[
            Observation(
                observation_id="obs_001",
                statement=(
                    "Acute kidney injury was reported."
                ),
                evidence_ids=[
                    evidence_id,
                ],
                confidence=Confidence.HIGH,
            )
        ],
        selected_evidence_ids=[
            "fake_selected_evidence",
        ],
    )

    provider = FakeReasoningProvider(
        reasoning
    )

    engine = ReasoningEngine(
        provider
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
    ):
        engine.reason(
            catalogue,
            "reaction_profile",
        )


def test_reasoning_engine_rejects_invalid_review_flag():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = make_evidence(
        evidence_id,
        "reaction_frequency",
        "Acute kidney injury",
        80,
    )

    catalogue = make_catalogue(
        evidence,
    )

    reasoning = ReasoningResult(
        section="reaction_profile",
        review_flags=[
            ReviewFlag(
                flag_id="review_001",
                reason="Human review is required.",
                severity=ReviewSeverity.HIGH,
                evidence_ids=[
                    "fake_review_evidence",
                ],
            )
        ],
    )

    provider = FakeReasoningProvider(
        reasoning
    )

    engine = ReasoningEngine(
        provider
    )

    with pytest.raises(
        InvalidEvidenceReferenceError,
    ):
        engine.reason(
            catalogue,
            "reaction_profile",
        )


def test_reasoning_engine_rejects_unsupported_causal_inference():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = make_evidence(
        evidence_id,
        "reaction_frequency",
        "Acute kidney injury",
        80,
    )

    catalogue = make_catalogue(
        evidence,
    )

    reasoning = ReasoningResult(
        section="reaction_profile",
        interpretations=[
            Interpretation(
                interpretation_id="int_001",
                statement=(
                    "The drug caused acute kidney injury."
                ),
                supporting_evidence_ids=[
                    evidence_id,
                ],
                inference_level=(
                    InferenceLevel.INTERPRETATION
                ),
            )
        ],
        selected_evidence_ids=[
            evidence_id,
        ],
    )

    provider = FakeReasoningProvider(
        reasoning
    )

    engine = ReasoningEngine(
        provider
    )

    with pytest.raises(
        UnsupportedInferenceError,
    ):
        engine.reason(
            catalogue,
            "reaction_profile",
        )
from app.evidence.models import Evidence
from app.reasoning.prompts import (
    SYSTEM_INSTRUCTIONS,
    build_reasoning_prompt,
)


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


def test_system_instructions_are_present():
    assert "ONLY from the deterministic evidence" in (
        SYSTEM_INSTRUCTIONS
    )

    assert "Do not infer causality" in SYSTEM_INSTRUCTIONS
    assert "Do not infer incidence" in SYSTEM_INSTRUCTIONS
    assert "Never create an evidence ID" in SYSTEM_INSTRUCTIONS


def test_prompt_contains_section():
    evidence = (
        make_evidence(
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    assert "reaction_profile" in prompt
    assert "Reported reaction profile." in prompt


def test_prompt_contains_evidence_id():
    evidence_id = (
        "reaction_frequency:reaction:case_count:"
        "acute_kidney_injury"
    )

    evidence = (
        make_evidence(
            evidence_id,
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    assert evidence_id in prompt


def test_prompt_contains_exact_evidence_value():
    evidence = (
        make_evidence(
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    assert '"value": 80' in prompt
    assert '"denominator": 1024' in prompt


def test_prompt_contains_section_instructions():
    evidence = (
        make_evidence(
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    assert (
        "Do not infer causality or incidence."
        in prompt
    )


def test_prompt_contains_required_output_contract():
    evidence = (
        make_evidence(
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    assert '"observations"' in prompt
    assert '"interpretations"' in prompt
    assert '"limitations"' in prompt
    assert '"review_flags"' in prompt
    assert '"selected_evidence_ids"' in prompt


def test_prompt_is_deterministic():
    evidence = (
        make_evidence(
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt_1 = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    prompt_2 = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    assert prompt_1 == prompt_2


def test_empty_evidence_is_explicitly_supported():
    prompt = build_reasoning_prompt(
        "reaction_profile",
        (),
    )

    assert '"candidate_evidence": []' in prompt


def test_prompt_requires_all_fields_and_empty_arrays_when_unused():
    evidence = (
        make_evidence(
            "reaction_frequency:reaction:case_count:"
            "acute_kidney_injury",
            "reaction_frequency",
            "Acute kidney injury",
            80,
        ),
    )

    prompt = build_reasoning_prompt(
        "reaction_profile",
        evidence,
    )

    for field_name in (
        "observations",
        "interpretations",
        "limitations",
        "review_flags",
        "selected_evidence_ids",
    ):
        assert f'"{field_name}"' in prompt

    assert "MUST be returned as an empty array []" in prompt
    assert "When a field has no applicable items" in prompt
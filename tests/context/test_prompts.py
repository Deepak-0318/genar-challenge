from __future__ import annotations

import pytest

from app.context.prompts import (
    BASE_SYSTEM_PROMPT,
    SYSTEM_PROMPT_VERSION,
    build_system_prompt,
)


def test_system_prompt_has_version():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert (
        f"PROMPT VERSION: {SYSTEM_PROMPT_VERSION}"
        in prompt
    )


def test_system_prompt_contains_section():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert "reaction_profile" in prompt
    assert "Reaction Profile" in prompt


def test_system_prompt_contains_section_requirements():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert "reaction_frequency" in prompt
    assert "serious_reaction_frequency" in prompt


def test_system_prompt_contains_grounding_rules():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert (
        "Use only supplied evidence and reasoning."
        in prompt
    )

    assert (
        "Do not introduce facts"
        in prompt
    )


def test_system_prompt_contains_causality_rule():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert (
        "Do not infer causality"
        in prompt
    )


def test_system_prompt_contains_incidence_rule():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert (
        "incidence, prevalence"
        in prompt
    )


def test_system_prompt_contains_no_catalogue_rule():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert (
        "full evidence catalogue"
        in prompt.lower()
    )


def test_system_prompt_is_deterministic():
    first = build_system_prompt(
        "reaction_profile"
    )

    second = build_system_prompt(
        "reaction_profile"
    )

    assert first == second


def test_base_prompt_is_present():
    prompt = build_system_prompt(
        "reaction_profile"
    )

    assert BASE_SYSTEM_PROMPT in prompt


def test_unknown_section_is_rejected():
    with pytest.raises(
        KeyError,
        match="Unknown report section",
    ):
        build_system_prompt(
            "does_not_exist"
        )
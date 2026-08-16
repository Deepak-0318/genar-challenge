from app.reporting.requirements import (
    get_generation_requirements,
)


def test_requirements_use_requested_section():
    requirements = get_generation_requirements(
        "reaction_adverse_event_analysis"
    )

    assert (
        requirements.section_id
        == "reaction_adverse_event_analysis"
    )


def test_generation_uses_neutral_regulatory_tone():
    requirements = get_generation_requirements(
        "reporting_period"
    )

    assert (
        requirements.required_tone
        == "neutral regulatory"
    )


def test_causal_claims_are_forbidden():
    requirements = get_generation_requirements(
        "reaction_adverse_event_analysis"
    )

    assert requirements.allow_causal_claims is False


def test_unreferenced_numbers_are_forbidden():
    requirements = get_generation_requirements(
        "summary_analysis_cases"
    )

    assert (
        requirements.allow_unreferenced_numbers
        is False
    )


def test_invented_medical_information_is_forbidden():
    requirements = get_generation_requirements(
        "reaction_adverse_event_analysis"
    )

    assert (
        requirements.allow_invented_medical_information
        is False
    )


def test_unsupported_regulatory_conclusions_are_forbidden():
    requirements = get_generation_requirements(
        "history_of_actions"
    )

    assert (
        requirements.allow_unsupported_regulatory_conclusions
        is False
    )


def test_unavailable_information_statements_are_allowed():
    requirements = get_generation_requirements(
        "history_of_actions"
    )

    assert (
        requirements.allow_unavailable_statements
        is True
    )


def test_evidence_traceability_is_required():
    requirements = get_generation_requirements(
        "case_index_listing"
    )

    assert (
        requirements.require_evidence_traceability
        is True
    )


def test_neutral_language_is_required():
    requirements = get_generation_requirements(
        "trends_important_observations"
    )

    assert (
        requirements.require_neutral_regulatory_language
        is True
    )
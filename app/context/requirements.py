from __future__ import annotations

from app.context.models import SectionRequirement
from app.context.sections import get_section_config


def get_section_requirements(
    section_id: str,
) -> tuple[SectionRequirement, ...]:
    """
    Return all requirements configured for a report section.
    """

    config = get_section_config(section_id)

    return tuple(config.requirements)


def get_required_requirements(
    section_id: str,
) -> tuple[SectionRequirement, ...]:
    """
    Return only requirements explicitly marked as required.
    """

    return tuple(
        requirement
        for requirement in get_section_requirements(
            section_id
        )
        if requirement.required
    )


def get_required_analysis_ids(
    section_id: str,
) -> tuple[str, ...]:
    """
    Return unique analysis IDs required by a section.

    Ordering follows the section configuration.
    """

    analysis_ids: list[str] = []

    for requirement in get_section_requirements(
        section_id
    ):
        for analysis_id in requirement.analysis_ids:
            if analysis_id not in analysis_ids:
                analysis_ids.append(analysis_id)

    return tuple(analysis_ids)


def get_allowed_evidence_scopes(
    section_id: str,
) -> tuple[str, ...]:
    """
    Return unique evidence scopes allowed by a section.

    Ordering follows the section configuration.
    """

    scopes: list[str] = []

    for requirement in get_section_requirements(
        section_id
    ):
        for scope in requirement.evidence_scopes:
            if scope not in scopes:
                scopes.append(scope)

    return tuple(scopes)


def get_allowed_reasoning_types(
    section_id: str,
) -> tuple[str, ...]:
    """
    Return unique reasoning types allowed by a section.

    Ordering follows the section configuration.
    """

    reasoning_types: list[str] = []

    for requirement in get_section_requirements(
        section_id
    ):
        for reasoning_type in requirement.reasoning_types:
            if reasoning_type not in reasoning_types:
                reasoning_types.append(
                    reasoning_type
                )

    return tuple(reasoning_types)


def get_requirement(
    section_id: str,
    requirement_id: str,
) -> SectionRequirement:
    """
    Return one specific requirement from a section.
    """

    requirements = get_section_requirements(
        section_id
    )

    for requirement in requirements:
        if requirement.requirement_id == requirement_id:
            return requirement

    raise KeyError(
        f"Unknown requirement '{requirement_id}' "
        f"for section '{section_id}'"
    )
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GenerationRequirements:
    """
    Generation contract for one report section.
    """

    section_id: str

    required_tone: str

    allow_causal_claims: bool

    allow_unreferenced_numbers: bool

    allow_invented_medical_information: bool

    allow_unsupported_regulatory_conclusions: bool

    allow_unavailable_statements: bool

    require_evidence_traceability: bool

    require_neutral_regulatory_language: bool


def get_generation_requirements(
    section_id: str,
) -> GenerationRequirements:
    """
    Return the controlled generation contract.

    All report sections use the same safety baseline.
    Section-specific differences can be introduced later
    without changing the generation pipeline.
    """

    return GenerationRequirements(
        section_id=section_id,
        required_tone="neutral regulatory",
        allow_causal_claims=False,
        allow_unreferenced_numbers=False,
        allow_invented_medical_information=False,
        allow_unsupported_regulatory_conclusions=False,
        allow_unavailable_statements=True,
        require_evidence_traceability=True,
        require_neutral_regulatory_language=True,
    )
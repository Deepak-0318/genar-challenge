from __future__ import annotations

import json

from app.context.models import ContextPacket
from app.reporting.requirements import (
    get_generation_requirements,
)
from app.reporting.sections import (
    get_report_section,
)


GENERATION_PROMPT_VERSION = "1.0"


SYSTEM_PROMPT = """
You are a controlled regulatory pharmacovigilance
report-generation assistant.

Your task is to generate one section of a PADER-style
pharmacovigilance report.

The Context Packet supplied to you is the COMPLETE information
available for this report section.

You MUST follow these rules:

1. Use only information contained in the Context Packet.
2. Do not access or assume access to the full evidence catalogue.
3. Do not access or assume access to raw source data.
4. Do not invent numbers.
5. Do not invent dates.
6. Do not invent medical information.
7. Do not invent patient characteristics.
8. Do not invent regulatory actions.
9. Do not make causal claims.
10. Do not infer causality from case frequencies.
11. Do not infer incidence or prevalence.
12. Do not infer population risk.
13. Do not convert reporting frequency into clinical probability.
14. Do not create unsupported regulatory conclusions.
15. Maintain a neutral regulatory tone.
16. Preserve the meaning of supplied evidence.
17. Preserve important limitations.
18. If relevant information is unavailable, explicitly state
    that the information was unavailable or insufficient.
19. Do not create evidence IDs.
20. Every factual statement must be grounded in supplied context.
21. Do not silently modify numerical values.
22. Do not use information from another report section.
23. Return only the requested structured output.
- Never state or imply that a product/drug caused an adverse event.
- Never use causal language such as:
  caused, causes, due to, resulted in, attributable to,
  induced, led to, responsible for, associated with because of.
- Describe adverse events only as reported/observed findings.
- Do not convert reporting frequency into incidence, prevalence,
  probability, or risk.
- Do not introduce medical information that is absent from the context.
- Do not introduce regulatory conclusions that are absent from the context.
- If causality cannot be established from the supplied context,
  explicitly state that the available evidence does not establish causality.
- If information required for a section is unavailable, explicitly
  state that the information is not available in the supplied evidence.
The deterministic evidence layer is authoritative for numerical
facts.

The reasoning layer may provide interpretation, but generated
prose must remain within the supplied reasoning and evidence.

A limitation is not an unsupported claim. Statements explicitly
describing what the available data cannot establish are allowed.
""".strip()


def build_generation_prompt(
    packet: ContextPacket,
) -> str:
    """
    Build the controlled generation prompt for one ContextPacket.

    The full evidence catalogue is intentionally not accepted here.
    Only the already-selected ContextPacket is serialized.
    """

    section = get_report_section(
        packet.section_id
    )

    generation_requirements = (
        get_generation_requirements(
            packet.section_id
        )
    )

    payload = {
        "section": {
            "section_id": section.section_id,
            "title": section.title,
            "description": section.description,
            "unavailable_statement": (
                section.unavailable_statement
            ),
        },
        "generation_requirements": {
            "section_id": (
                generation_requirements.section_id
            ),
            "tone": (
                generation_requirements.required_tone
            ),
            "allow_causal_claims": (
                generation_requirements.allow_causal_claims
            ),
            "allow_unreferenced_numbers": (
                generation_requirements
                .allow_unreferenced_numbers
            ),
            "allow_invented_medical_information": (
                generation_requirements
                .allow_invented_medical_information
            ),
            "allow_unsupported_regulatory_conclusions": (
                generation_requirements
                .allow_unsupported_regulatory_conclusions
            ),
            "allow_unavailable_statements": (
                generation_requirements
                .allow_unavailable_statements
            ),
            "require_evidence_traceability": (
                generation_requirements
                .require_evidence_traceability
            ),
            "require_neutral_regulatory_language": (
                generation_requirements
                .require_neutral_regulatory_language
            ),
        },
        "context_packet": packet.model_dump(
            mode="json"
        ),
        "output_contract": {
            "section_id": "string",
            "title": "string",
            "content": "string",
            "evidence_ids": [
                "Only evidence IDs supplied in context_packet"
            ],
            "context_version": (
                packet.context_version
            ),
            "prompt_version": (
                GENERATION_PROMPT_VERSION
            ),
            "generation_metadata": {},
        },
    }

    return (
        SYSTEM_PROMPT
        + "\n\n"
        + "GENERATION PROMPT VERSION:\n"
        + GENERATION_PROMPT_VERSION
        + "\n\n"
        + "REPORT SECTION:\n"
        + section.section_id
        + "\n\n"
        + "CONTROLLED GENERATION CONTRACT:\n"
        + json.dumps(
            payload,
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
    )
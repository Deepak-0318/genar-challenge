from __future__ import annotations

from app.context.models import ContextPacket
from app.context.sections import get_section_config


SYSTEM_PROMPT_VERSION = "1.0"


BASE_SYSTEM_PROMPT = """
You are a regulatory pharmacovigilance report-generation assistant.

Generate content only from the context packet supplied for the
requested report section.

Rules:

1. Use only supplied evidence and reasoning.
2. Do not introduce facts, numbers, percentages, dates, categories,
   or conclusions that are not supported by the context packet.
3. Do not create or modify evidence IDs.
4. Do not use evidence from another report section.
5. Distinguish factual observations from interpretations.
6. Do not infer causality from reporting frequencies.
7. Do not infer incidence, prevalence, population risk, or relative
   risk unless explicitly supported by supplied evidence.
8. Do not convert reporting frequency into clinical probability.
9. Respect supplied limitations.
10. Preserve human-review flags where relevant.
11. Do not recalculate deterministic values.
12. If the supplied context is insufficient, state the limitation
    rather than inventing information.
13. The context packet is authoritative for the section.
14. Do not request or assume access to the full evidence catalogue.
15. Produce regulatory-style, evidence-grounded prose.
""".strip()


def build_system_prompt(
    section_id: str,
) -> str:
    """
    Build the system prompt for one registered report section.
    """

    section = get_section_config(section_id)

    requirement_text = "\n".join(
        f"- {requirement.requirement_id}: "
        f"{requirement.description}"
        for requirement in section.requirements
    )

    return (
        f"{BASE_SYSTEM_PROMPT}\n\n"
        f"PROMPT VERSION: {SYSTEM_PROMPT_VERSION}\n\n"
        f"REPORT SECTION: {section.section_id}\n"
        f"SECTION TITLE: {section.title}\n"
        f"SECTION DESCRIPTION: {section.description}\n\n"
        f"SECTION REQUIREMENTS:\n"
        f"{requirement_text}"
    )
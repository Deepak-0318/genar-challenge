from __future__ import annotations

import json

from app.evidence.models import Evidence
from app.reasoning.sections import get_reasoning_section


SYSTEM_INSTRUCTIONS = """
You are a regulatory pharmacovigilance reasoning assistant.

Your responsibility is to reason ONLY from the deterministic evidence
provided in the user prompt.

You MUST follow these rules:

1. Use only the supplied evidence.
2. Never invent facts, numbers, percentages, dates, categories,
   evidence IDs, or source fields.
3. Every factual observation must be supported by one or more
   supplied evidence IDs.
4. Every interpretation must reference the evidence supporting it.
5. Distinguish direct observations from interpretations.
6. Do not infer causality from reported case frequencies.
7. Do not infer incidence, prevalence, population risk, or relative risk
   from this dataset unless explicitly supported by the evidence.
8. Do not convert reporting frequency into clinical probability.
9. Do not assume that an association is causal.
10. Explicitly identify limitations when the evidence does not support
    a stronger conclusion.
11. Identify findings that may require human review.
12. Never create an evidence ID that was not supplied.
13. Do not silently modify evidence values.
14. If there is insufficient evidence for an interpretation, state the
    limitation rather than speculating.
15. Return only the requested structured reasoning object.
16. The output object MUST include every required top-level field:
    section, observations, interpretations, limitations, review_flags,
    selected_evidence_ids.
17. When a field has no applicable items, it MUST be returned as an
    empty array [] rather than omitted.
18. selected_evidence_ids MUST contain only evidence IDs supplied in the
    prompt and must never include invented IDs.
19. review_flags MUST use the schema and evidence-grounding rules from the
    contract and must not be omitted when empty.

The deterministic evidence layer is authoritative for numerical facts.
The reasoning layer must not recalculate or alter those facts.
""".strip()


def build_reasoning_prompt(
    section_id: str,
    evidence: tuple[Evidence, ...],
) -> str:
    """
    Build the user-facing reasoning prompt for one report section.

    The prompt contains:
    - section-specific reasoning instructions
    - candidate deterministic evidence
    - exact evidence IDs
    """

    section = get_reasoning_section(section_id)

    evidence_payload = [
        {
            "evidence_id": item.evidence_id,
            "analysis_id": item.analysis_id,
            "analysis_type": item.analysis_type,
            "scope": item.scope,
            "metric": item.metric,
            "subject": item.subject,
            "value": item.value,
            "denominator": item.denominator,
            "source_fields": list(item.source_fields),
            "source_level": item.source_level,
            "metadata": item.metadata,
        }
        for item in evidence
    ]

    payload = {
        "section": {
            "section_id": section.section_id,
            "description": section.description,
            "reasoning_instructions": list(
                section.reasoning_instructions
            ),
        },
        "candidate_evidence": evidence_payload,
        "required_output": {
            "section": "string",
            "observations": [
                {
                    "observation_id": "string",
                    "statement": "string",
                    "evidence_ids": ["valid evidence ID"],
                    "confidence": "low | medium | high",
                }
            ],
            "interpretations": [
                {
                    "interpretation_id": "string",
                    "statement": "string",
                    "supporting_evidence_ids": [
                        "valid evidence ID"
                    ],
                    "inference_level": (
                        "observation | interpretation"
                    ),
                }
            ],
            "limitations": [
                {
                    "limitation_id": "string",
                    "statement": "string",
                    "evidence_ids": [
                        "valid evidence ID"
                    ],
                }
            ],
            "review_flags": [
                {
                    "flag_id": "string",
                    "reason": "string",
                    "severity": (
                        "info | warning | high"
                    ),
                    "evidence_ids": [
                        "valid evidence ID"
                    ],
                }
            ],
            "selected_evidence_ids": [
                "valid evidence ID"
            ],
        },
        "hard_requirements": {
            "must_include_all_top_level_fields": [
                "section",
                "observations",
                "interpretations",
                "limitations",
                "review_flags",
                "selected_evidence_ids",
            ],
            "empty_array_rule": (
                "When a field has no applicable items, it MUST be returned "
                "as an empty array [] rather than omitted."
            ),
            "selected_evidence_ids_rule": (
                "selected_evidence_ids must contain only evidence IDs supplied "
                "in candidate_evidence and must never include invented IDs."
            ),
            "review_flags_rule": (
                "review_flags must follow the existing schema and evidence-"
                "grounding rules; if empty it must be [] rather than omitted."
            ),
        },
    }

    return (
        SYSTEM_INSTRUCTIONS
        + "\n\n"
        + "REPORT SECTION:\n"
        + section.section_id
        + "\n\n"
        + "INPUT AND OUTPUT CONTRACT:\n"
        + json.dumps(
            payload,
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
    )
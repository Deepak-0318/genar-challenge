from __future__ import annotations

import json

from app.context.models import ContextPacket
from app.context.prompts import build_system_prompt


TEMPLATE_VERSION = "1.0"


def _packet_payload(
    packet: ContextPacket,
) -> dict:
    return {
        "context_version": packet.context_version,
        "prompt_version": packet.prompt_version,
        "section_config_version": (
            packet.section_config_version
        ),
        "section_id": packet.section_id,
        "requirements": packet.requirements,
        "evidence": [
            evidence.model_dump()
            for evidence in packet.evidence
        ],
        "reasoning": (
            packet.reasoning.model_dump()
        ),
        "metadata": packet.metadata,
    }


def build_context_prompt(
    packet: ContextPacket,
) -> str:
    """
    Build the complete LLM-facing context from one
    already-filtered ContextPacket.

    The function has no access to the full evidence catalogue.
    """

    system_prompt = build_system_prompt(
        packet.section_id
    )

    payload = _packet_payload(packet)

    return (
        system_prompt
        + "\n\n"
        + f"CONTEXT TEMPLATE VERSION: "
        + TEMPLATE_VERSION
        + "\n\n"
        + "SECTION CONTEXT PACKET:\n"
        + json.dumps(
            payload,
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n\n"
        + "Generate the requested section using only "
          "the supplied context packet."
    )


def build_context_messages(
    packet: ContextPacket,
) -> list[dict[str, str]]:
    """
    Return messages suitable for an LLM chat-completion call.
    """

    return [
        {
            "role": "system",
            "content": build_system_prompt(
                packet.section_id
            ),
        },
        {
            "role": "user",
            "content": build_context_prompt(
                packet
            ),
        },
    ]
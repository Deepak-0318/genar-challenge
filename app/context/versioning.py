from __future__ import annotations

import hashlib

from app.context.models import ContextPacket


def build_context_fingerprint(
    packet: ContextPacket,
) -> str:
    """
    Build a deterministic fingerprint for a context packet.

    The fingerprint changes whenever the serialized context changes.
    """

    payload = packet.model_dump_json(
        exclude_none=False,
        by_alias=True,
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


def get_context_versions(
    packet: ContextPacket,
) -> dict[str, str]:
    """
    Return all version metadata associated with a context packet.
    """

    return {
        "context_version": packet.context_version,
        "prompt_version": packet.prompt_version,
        "section_config_version": (
            packet.section_config_version
        ),
    }
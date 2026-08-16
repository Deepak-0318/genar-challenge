from __future__ import annotations

from app.context.models import ContextPacket
from app.reporting.models import GeneratedSection
from app.reporting.prompts import build_generation_prompt


class SectionGenerationError(ValueError):
    """Raised when a generated section violates the generation contract."""


class SectionGenerator:
    """
    Generates exactly one report section from one controlled
    ContextPacket.

    This component does not:
    - access raw data
    - access the full evidence catalogue
    - select evidence
    - perform reasoning
    - validate unsupported claims

    Those responsibilities belong to earlier/later layers.
    """

    def __init__(self, provider) -> None:
        self.provider = provider

    def generate(
        self,
        packet: ContextPacket,
    ) -> GeneratedSection:
        """
        Generate one report section from its controlled context.
        """

        prompt = build_generation_prompt(packet)

        result = self.provider.generate(prompt)

        if result.section_id != packet.section_id:
            raise SectionGenerationError(
                "Generated section ID does not match "
                "the requested context section: "
                f"expected={packet.section_id}; "
                f"received={result.section_id}"
            )

        if result.context_version != packet.context_version:
            raise SectionGenerationError(
                "Generated section context version does not "
                "match the supplied context packet: "
                f"expected={packet.context_version}; "
                f"received={result.context_version}"
            )

        allowed_evidence_ids = {
            evidence.evidence_id
            for evidence in packet.evidence
        }

        invalid_evidence_ids = (
            set(result.evidence_ids)
            - allowed_evidence_ids
        )

        if invalid_evidence_ids:
            raise SectionGenerationError(
                "Generated section references evidence "
                "outside the supplied context packet: "
                f"{sorted(invalid_evidence_ids)}"
            )

        return result
from __future__ import annotations

from typing import Protocol

from app.evidence.catalogue import EvidenceCatalogue
from app.reasoning.evidence_selector import (
    select_evidence_for_section,
)
from app.reasoning.inference_guard import (
    UnsupportedInferenceGuard,
)
from app.reasoning.models import ReasoningResult
from app.reasoning.prompts import build_reasoning_prompt
from app.reasoning.review_validator import (
    ReviewFlagValidator,
)
from app.reasoning.selected_evidence_validator import (
    SelectedEvidenceValidator,
)
from app.reasoning.validator import (
    validate_reasoning_evidence,
)


class ReasoningProvider(Protocol):
    """
    Provider contract for structured reasoning.

    Implementations may use an LLM or a deterministic test provider.
    """

    def generate(
        self,
        prompt: str,
    ) -> ReasoningResult:
        ...


class ReasoningEngine:
    """
    Orchestrates the complete reasoning pipeline.

    Flow:

        Evidence Catalogue
            ↓
        Evidence Selection
            ↓
        Prompt Construction
            ↓
        Reasoning Provider
            ↓
        Evidence-ID Validation
            ↓
        Selected-Evidence Validation
            ↓
        Review-Flag Validation
            ↓
        Unsupported-Inference Guard
            ↓
        Validated ReasoningResult
    """

    def __init__(
        self,
        provider: ReasoningProvider,
    ) -> None:
        self.provider = provider

        self.review_validator = (
            ReviewFlagValidator()
        )

        self.selected_evidence_validator = (
            SelectedEvidenceValidator()
        )

        self.inference_guard = (
            UnsupportedInferenceGuard()
        )

    def reason(
        self,
        catalogue: EvidenceCatalogue,
        section_id: str,
    ) -> ReasoningResult:

        # ---------------------------------------------------------
        # 1. Select only evidence relevant to this report section
        # ---------------------------------------------------------
        evidence = select_evidence_for_section(
            catalogue,
            section_id,
        )

        # ---------------------------------------------------------
        # 2. Build section-specific reasoning prompt
        # ---------------------------------------------------------
        prompt = build_reasoning_prompt(
            section_id,
            evidence,
        )

        # ---------------------------------------------------------
        # 3. Generate structured reasoning
        # ---------------------------------------------------------
        result = self.provider.generate(
            prompt
        )

        # ---------------------------------------------------------
        # 4. Candidate evidence IDs
        # ---------------------------------------------------------
        allowed_evidence_ids = {
            item.evidence_id
            for item in evidence
        }

        # ---------------------------------------------------------
        # 5. Validate ALL evidence references
        #
        # Covers:
        #   observations
        #   interpretations
        #   limitations
        #   review flags
        #   selected evidence
        # ---------------------------------------------------------
        result = validate_reasoning_evidence(
            result,
            allowed_evidence_ids,
        )

        # ---------------------------------------------------------
        # 6. Explicit selected-evidence validation
        # ---------------------------------------------------------
        result = (
            self.selected_evidence_validator.validate(
                result,
                allowed_evidence_ids,
            )
        )

        # ---------------------------------------------------------
        # 7. Validate human-review flags
        # ---------------------------------------------------------
        result = (
            self.review_validator.validate(
                result,
                allowed_evidence_ids,
            )
        )

        # ---------------------------------------------------------
        # 8. Prevent unsupported inference
        # ---------------------------------------------------------
        result = self.inference_guard.validate(
            result
        )

        # ---------------------------------------------------------
        # 9. Return validated reasoning
        # ---------------------------------------------------------
        return result
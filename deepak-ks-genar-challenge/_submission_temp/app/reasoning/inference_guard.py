from __future__ import annotations

import re

from app.reasoning.models import ReasoningResult


class UnsupportedInferenceError(ValueError):
    """
    Raised when reasoning contains an inference that cannot be
    supported by the deterministic evidence layer.
    """


class UnsupportedInferenceGuard:
    """
    Deterministic guard against unsupported regulatory/pharmacovigilance
    inferences.

    This guard does not decide whether a clinical statement is true.
    It prevents descriptive case-report evidence from being converted
    into unsupported causal, epidemiological, or comparative claims.
    """

    _RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
        (
            "causality",
            (
                r"\bcaused\b",
                r"\bcaused by\b",
                r"\bcauses\b",
                r"\bcausing\b",
                r"\bcause\b",
                r"\bcausal relationship\b",
                r"\bcausally related\b",
                r"\bdue to\b",
                r"\bresulted from\b",
                r"\bresulting from\b",
            ),
        ),
        (
            "incidence",
            (
                r"\bincidence\b",
                r"\bincidence rate\b",
            ),
        ),
        (
            "prevalence",
            (
                r"\bprevalence\b",
                r"\bprevalence rate\b",
            ),
        ),
        (
            "population risk",
            (
                r"\bpopulation risk\b",
                r"\brisk in the population\b",
                r"\bhigher risk\b",
                r"\blower risk\b",
                r"\bincreased risk\b",
                r"\bdecreased risk\b",
            ),
        ),
        (
            "relative risk",
            (
                r"\brelative risk\b",
                r"\brisk ratio\b",
                r"\bodds ratio\b",
                r"\bhazard ratio\b",
            ),
        ),
    )

    # Phrases that explicitly LIMIT or DENY an unsupported inference.
    #
    # These are allowed because they do not assert the inference.
    _ALLOWED_NEGATIVE_PATTERNS: tuple[str, ...] = (
        # Causality
        r"\bdoes\s+not\s+establish\s+causality\b",
        r"\bdo\s+not\s+establish\s+causality\b",
        r"\bcannot\s+establish\s+causality\b",
        r"\bcausality\s+cannot\s+be\s+established\b",
        r"\bno\s+causal\s+relationship\s+can\s+be\s+established\b",
        r"\bcausal\s+relationship\s+cannot\s+be\s+established\b",

        # Incidence
        r"\bdoes\s+not\s+establish\s+incidence\b",
        r"\bdo\s+not\s+establish\s+incidence\b",
        r"\bcannot\s+establish\s+incidence\b",
        r"\bincidence\s+cannot\s+be\s+established\b",

        # Prevalence
        r"\bdoes\s+not\s+establish\s+prevalence\b",
        r"\bdo\s+not\s+establish\s+prevalence\b",
        r"\bcannot\s+establish\s+prevalence\b",
        r"\bprevalence\s+cannot\s+be\s+established\b",

        # Risk
        r"\bdoes\s+not\s+establish\s+risk\b",
        r"\bdo\s+not\s+establish\s+risk\b",
        r"\bcannot\s+establish\s+risk\b",
        r"\brisk\s+cannot\s+be\s+established\b",

        # Relative risk
        r"\bdoes\s+not\s+establish\s+relative\s+risk\b",
        r"\bdo\s+not\s+establish\s+relative\s+risk\b",
        r"\bcannot\s+establish\s+relative\s+risk\b",
        r"\brelative\s+risk\s+cannot\s+be\s+established\b",

        # Cannot be used to infer / determine
        r"\bcannot\s+be\s+used\s+to\s+infer\s+causality\b",
        r"\bcannot\s+be\s+used\s+to\s+infer\s+incidence\b",
        r"\bcannot\s+be\s+used\s+to\s+infer\s+prevalence\b",
        r"\bcannot\s+be\s+used\s+to\s+infer\s+risk\b",
        r"\bcannot\s+be\s+used\s+to\s+infer\s+relative\s+risk\b",

        r"\bdoes\s+not\s+allow\s+inference\s+of\s+causality\b",
        r"\bdoes\s+not\s+allow\s+inference\s+of\s+incidence\b",
        r"\bdoes\s+not\s+allow\s+inference\s+of\s+prevalence\b",
        r"\bdoes\s+not\s+allow\s+inference\s+of\s+risk\b",
        r"\bdoes\s+not\s+allow\s+inference\s+of\s+relative\s+risk\b",

        r"\bdo\s+not\s+allow\s+inference\s+of\s+causality\b",
        r"\bdo\s+not\s+allow\s+inference\s+of\s+incidence\b",
        r"\bdo\s+not\s+allow\s+inference\s+of\s+prevalence\b",
        r"\bdo\s+not\s+allow\s+inference\s+of\s+risk\b",
        r"\bdo\s+not\s+allow\s+inference\s+of\s+relative\s+risk\b",

        # Broader case-report limitations
        r"\bcase[-\s]+report\s+data\b.*\bcannot\b.*\binfer\b",
        r"\bcase[-\s]+level\s+reports?\b.*\bcannot\b.*\binfer\b",
        r"\bcase[-\s]+level\s+data\b.*\bcannot\b.*\binfer\b",
        r"\breported\s+cases?\b.*\bcannot\b.*\binfer\b",
    )

    def validate(
        self,
        reasoning: ReasoningResult,
    ) -> ReasoningResult:
        """
        Validate a complete reasoning result.

        Returns the original object when validation succeeds.
        """

        self._validate_observations(reasoning)
        self._validate_interpretations(reasoning)
        self._validate_limitations(reasoning)
        self._validate_review_flags(reasoning)

        return reasoning

    def _validate_observations(
        self,
        reasoning: ReasoningResult,
    ) -> None:
        for observation in reasoning.observations:
            self._validate_text(
                observation.statement,
                f"observation:{observation.observation_id}",
            )

    def _validate_interpretations(
        self,
        reasoning: ReasoningResult,
    ) -> None:
        for interpretation in reasoning.interpretations:
            self._validate_text(
                interpretation.statement,
                (
                    "interpretation:"
                    f"{interpretation.interpretation_id}"
                ),
            )

    def _validate_limitations(
        self,
        reasoning: ReasoningResult,
    ) -> None:
        for limitation in reasoning.limitations:
            self._validate_text(
                limitation.statement,
                f"limitation:{limitation.limitation_id}",
            )

    def _validate_review_flags(
        self,
        reasoning: ReasoningResult,
    ) -> None:
        for review_flag in reasoning.review_flags:
            self._validate_text(
                review_flag.reason,
                f"review_flag:{review_flag.flag_id}",
            )

    def _validate_text(
        self,
        text: str,
        location: str,
    ) -> None:
        normalized = re.sub(
            r"\s+",
            " ",
            text.lower().strip(),
        )

        # Explicit statements that LIMIT an inference are allowed.
        #
        # Example:
        # "The data cannot be used to infer incidence."
        #
        # This mentions incidence but does not claim incidence.
        if self._is_explicit_limitation(normalized):
            return

        for category, patterns in self._RULES:
            for pattern in patterns:
                if re.search(
                    pattern,
                    normalized,
                ):
                    raise UnsupportedInferenceError(
                        "Unsupported inference detected:"
                        f"category={category}; "
                        f"location={location}; "
                        f"text={text}"
                    )

    @classmethod
    def _is_explicit_limitation(
        cls,
        text: str,
    ) -> bool:
        """
        Return True when the text explicitly denies or limits
        the unsupported inference rather than asserting it.
        """

        return any(
            re.search(pattern, text)
            for pattern in cls._ALLOWED_NEGATIVE_PATTERNS
        )
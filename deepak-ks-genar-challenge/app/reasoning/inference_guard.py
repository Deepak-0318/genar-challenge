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
    # The limitation framing is checked before prohibited-claim detection,
    # but an embedded positive assertion still fails if the sentence claims
    # the unsupported result rather than merely stating the evidence cannot
    # support it.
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
        r"\b(?:the\s+)?available\s+data\s+do\s+not\s+permit\s+estimation\s+of\s+incidence\b",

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
        r"\b(?:it\s+is\s+not\s+possible\s+to\s+infer|cannot\s+infer)\s+population\s+risk\b",

        # Relative risk
        r"\bdoes\s+not\s+establish\s+relative\s+risk\b",
        r"\bdo\s+not\s+establish\s+relative\s+risk\b",
        r"\bcannot\s+establish\s+relative\s+risk\b",
        r"\brelative\s+risk\s+cannot\s+be\s+established\b",
        r"\b(?:available\s+evidence\s+is\s+insufficient\s+to\s+determine|insufficient\s+to\s+determine)\s+relative\s+risk\b",

        # Generic limitation framing: evidence does not permit / allow / support
        # determination, estimation, assessment, or inference of the prohibited
        # claim. These are allowed when they are explicitly limiting the claim.
        r"\b(?:does|do)\s+not\s+(?:permit|allow|support)\s+(?:any\s+)?(?:determination|estimation|inference|assessment)\s+of\s+(?:causality|causal\s+associations|incidence|prevalence|population\s+risk|relative\s+risk)\b",
        r"\b(?:cannot|can\s+not|unable\s+to)\s+(?:determine|establish|infer|assess|estimate|evaluate|quantify)\s+(?:causality|causal\s+associations|incidence|prevalence|population\s+risk|relative\s+risk)\b",
        r"\b(?:prevent|preclude|prevents|precluding|precluded|precludes)\s+(?:any\s+)?(?:determination|estimation|inference|assessment)\s+of\s+(?:causality|causal\s+associations|incidence|prevalence|population\s+risk|relative\s+risk)\b",
        r"\b(?:does|do)\s+not\s+(?:permit|allow)\s+determination\s+of\s+(?:incidence|prevalence|population\s+risk|causal\s+associations|causality)\b",
        r"\b(?:does|do)\s+not\s+(?:permit|allow)\s+estimation\s+of\s+(?:incidence|prevalence|relative\s+risk)\b",
        r"\b(?:the\s+)?(?:available\s+)?(?:data|evidence|dataset)\s+(?:do\s+not|does\s+not)\s+(?:permit|allow|support)\s+(?:estimation|determination|inference)\s+of\s+(?:incidence|prevalence|population\s+risk|relative\s+risk|causality)\b",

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
        r"\b(?:the\s+)?data\s+do\s+not\s+establish\s+causality\b",

        r"\b(?:lack|lacks|lacked|lacking|missing|insufficient)\b.*\b(?:data|information|evidence|denominator)\b.*\b(?:cannot|can\s+not|unable\s+to|does\s+not\s+permit|does\s+not\s+allow|prevents?)\b",
        r"\b(?:does|do)\s+not\s+contain\s+sufficient\s+information\s+to\s+determine\b",
        r"\b(?:insufficient|not\s+enough)\s+(?:data|information|evidence)\s+to\s+(?:assess|determine|establish|infer|estimate)\b",
        r"\b(?:it\s+is\s+not\s+possible\s+to|not\s+possible\s+to)\s+(?:infer|determine|estimate|establish)\b.*\b(?:incidence|prevalence|population\s+risk|relative\s+risk|causality)\b",
        r"\b(?:the\s+)?available\s+data\s+(?:cannot|can\s+not|are\s+insufficient)\s+(?:establish|determine|infer|estimate)\b",

        # Broader case-report limitations
        r"\bcase[-\s]+report\s+data\b.*\bcannot\b.*\binfer\b",
        r"\bcase[-\s]+level\s+reports?\b.*\bcannot\b.*\binfer\b",
        r"\bcase[-\s]+level\s+data\b.*\bcannot\b.*\binfer\b",
        r"\breported\s+cases?\b.*\bcannot\b.*\binfer\b",
    )

    _POSITIVE_ASSERTION_PATTERNS: tuple[str, ...] = (
        r"\b(?:incidence|prevalence|population\s+risk|relative\s+risk|risk)\s+(?:was|is|were|are|remained|became)\s+(?:higher|lower|greater|lesser|increased|decreased|elevated|reduced|\d)\b",
        r"\b(?:incidence|prevalence|population\s+risk|relative\s+risk|risk)\s+(?:was|is|were|are)\s+\d",
        r"\b(?:patients|population|subjects)\s+(?:had|has|have)\s+(?:an\s+)?(?:increased|decreased|higher|lower|elevated|reduced)\s+risk\b",
        r"\b(?:the\s+)?(?:drug|treatment|therapy|medication|exposure)\s+(?:caused|causes|resulted\s+in|resulting\s+in|led\s+to|leads\s+to)\b",
        r"\b(?:caused|causes|causing|causal\s+relationship|associated\s+with)\b",
        r"\b(?:incidence|prevalence|risk|relative\s+risk)\s+was\s+higher\b",
        r"\b(?:incidence|prevalence|risk|relative\s+risk)\s+was\s+lower\b",
        r"\b(?:incidence|prevalence|risk|relative\s+risk)\s+was\s+\d+\%?\b",
        r"\b(?:causal\s+association|causal\s+associations)\b",
        r"\b(?:the\s+)?(?:drug|treatment|therapy|exposure)\s+caused\b",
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
        # Limitations are intentionally allowed to reference unsupported
        # epidemiologic or causal concepts because their function is to
        # describe what the available evidence cannot establish.
        #
        # They are still validated structurally by the Pydantic models and by
        # the evidence-reference validators elsewhere in the reasoning pipeline.
        for limitation in reasoning.limitations:
            _ = limitation.statement
            _ = limitation.limitation_id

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
        Return True when the text explicitly denies or limits a prohibited
        epidemiologic or causal inference rather than asserting it.

        Limitation framing must be present, and the sentence must not contain
        an embedded positive assertion of the same unsupported claim.
        """
        if not any(
            re.search(pattern, text)
            for pattern in cls._ALLOWED_NEGATIVE_PATTERNS
        ):
            return False

        return not any(
            re.search(pattern, text)
            for pattern in cls._POSITIVE_ASSERTION_PATTERNS
        )
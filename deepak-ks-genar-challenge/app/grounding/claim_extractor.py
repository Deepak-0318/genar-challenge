from __future__ import annotations

import re

from app.grounding.models import (
    Claim,
    ClaimType,
)
from app.reporting.models import (
    GeneratedSection,
    PADERReport,
)


# Matches integers and decimal numbers.
_NUMBER_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\b"
)

# Matches percentages such as 12%, 12.5%, 0.5%.
_PERCENTAGE_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*%"
)

# Matches common ISO-style dates and common textual dates.
_DATE_PATTERNS = (
    re.compile(
        r"\b\d{4}-\d{2}-\d{2}\b"
    ),
    re.compile(
        r"\b\d{1,2}/\d{1,2}/\d{4}\b"
    ),
    re.compile(
        r"\b(?:January|February|March|April|May|June|"
        r"July|August|September|October|November|December)"
        r"\s+\d{1,2},\s+\d{4}\b",
        re.IGNORECASE,
    ),
)

# Common country names expected in pharmacovigilance reports.
_COUNTRIES = {
    "Australia",
    "Austria",
    "Belgium",
    "Brazil",
    "Canada",
    "China",
    "France",
    "Germany",
    "India",
    "Ireland",
    "Italy",
    "Japan",
    "Mexico",
    "Netherlands",
    "New Zealand",
    "Norway",
    "Poland",
    "Portugal",
    "Singapore",
    "South Africa",
    "South Korea",
    "Spain",
    "Sweden",
    "Switzerland",
    "United Kingdom",
    "United States",
}

# Common adverse-event/reaction terms that may occur in the
# supplied report. The extractor does not invent reactions;
# it only recognizes these terms when present in generated text.
_REACTION_TERMS = {
    "acute kidney injury",
    "anaphylaxis",
    "anemia",
    "arrhythmia",
    "cardiac arrest",
    "chest pain",
    "constipation",
    "diarrhea",
    "dizziness",
    "dyspnea",
    "fatigue",
    "headache",
    "hepatic failure",
    "hypertension",
    "hypotension",
    "infection",
    "insomnia",
    "liver failure",
    "myocardial infarction",
    "nausea",
    "pneumonia",
    "rash",
    "renal failure",
    "seizure",
    "vomiting",
}


class ClaimExtractor:
    """
    Deterministically extracts factual claims from a generated
    PADER-style report.

    No LLM or external model is used.

    The extractor identifies claims based only on the generated
    report text and the evidence IDs already attached to each
    GeneratedSection.
    """

    def extract(
        self,
        report: PADERReport,
    ) -> list[Claim]:
        """
        Extract claims from every generated report section.

        Claims are returned in deterministic section order and
        deterministic text order.
        """

        sections = [
            report.reporting_period,
            report.narrative_summary_analysis,
            report.summary_analysis_cases,
            report.reaction_adverse_event_analysis,
            report.serious_cases_15_day_alerts,
            report.trends_important_observations,
            report.history_of_actions,
            report.case_index_listing,
        ]

        claims: list[Claim] = []

        for section in sections:
            claims.extend(
                self.extract_from_section(section)
            )

        return claims

    def extract_from_section(
        self,
        section: GeneratedSection,
    ) -> list[Claim]:
        """
        Extract claims from one generated report section.
        """

        text = section.content.strip()

        if not text:
            return []

        claims: list[Claim] = []

        sentences = self._split_sentences(text)

        for index, sentence in enumerate(sentences, start=1):
            sentence = sentence.strip()

            if not sentence:
                continue

            claim_types = self._detect_claim_types(
                sentence
            )
            if not claim_types:
                claim_types = [
                    ClaimType.GENERAL_FACT
                ]

            for claim_index, claim_type in enumerate(
                claim_types,
                start=1,
            ):
                claim_id = (
                    f"{section.section_id}:"
                    f"claim:{index}:"
                    f"{claim_index}"
                )
                value = self._extract_value(
                    sentence,
                    claim_type,
                )
                evidence_ids = (
                    self._select_evidence_ids(
                        section,
                        claim_type,
                    )
                )
                claims.append(
                    Claim(
                        claim_id=claim_id,
                        section_id=section.section_id,
                        text=sentence,
                        claim_type=claim_type,
                        value=value,
                        evidence_ids=evidence_ids,
                    )
                )

        return claims

    @staticmethod
    def _split_sentences(
        text: str,
    ) -> list[str]:
        """
        Deterministically split report prose into sentences.

        This intentionally uses a conservative splitter rather
        than NLP so extraction remains reproducible.
        """

        return [
            sentence.strip()
            for sentence in re.split(
                r"(?<=[.!?])\s+",
                text,
            )
            if sentence.strip()
        ]

    def _detect_claim_types(
        self,
        sentence: str,
    ) -> list[ClaimType]:
        """
        Determine all applicable claim types for a sentence.

        Date components are not treated as independent numeric claims.
        """

        claim_types: list[ClaimType] = []

        has_date = self._contains_date(sentence)

        if _PERCENTAGE_PATTERN.search(sentence):
            claim_types.append(
                ClaimType.PERCENTAGE
            )

        if self._contains_case_count(sentence):
            claim_types.append(
                ClaimType.CASE_COUNT
            )

        if (
            _NUMBER_PATTERN.search(sentence)
            and ClaimType.CASE_COUNT not in claim_types
            and ClaimType.PERCENTAGE not in claim_types
            and not has_date
        ):
            claim_types.append(
                ClaimType.NUMBER
            )

        if self._contains_reaction(sentence):
            claim_types.append(
                ClaimType.REACTION
            )

        if self._contains_country(sentence):
            claim_types.append(
                ClaimType.COUNTRY
            )

        if has_date:
            claim_types.append(
                ClaimType.DATE
            )

        if self._contains_evidence_id(sentence):
            claim_types.append(
                ClaimType.EVIDENCE_ID
            )

        return claim_types

    @staticmethod
    def _contains_case_count(
        sentence: str,
    ) -> bool:
        """
        Detect common case-count language.
        """

        lowered = sentence.lower()

        patterns = (
            r"\b\d+(?:\.\d+)?\s+cases?\b",
            r"\b\d+(?:\.\d+)?\s+reports?\b",
            r"\b\d+(?:\.\d+)?\s+patients?\b",
            r"\bcase\s+count\b",
        )

        return any(
            re.search(
                pattern,
                lowered,
            )
            for pattern in patterns
        )

    @staticmethod
    def _contains_reaction(
        sentence: str,
    ) -> bool:
        lowered = sentence.lower()

        return any(
            reaction in lowered
            for reaction in _REACTION_TERMS
        )

    @staticmethod
    def _contains_country(
        sentence: str,
    ) -> bool:
        return any(
            re.search(
                rf"\b{re.escape(country)}\b",
                sentence,
                re.IGNORECASE,
            )
            for country in _COUNTRIES
        )

    @staticmethod
    def _contains_date(
        sentence: str,
    ) -> bool:
        return any(
            pattern.search(sentence)
            for pattern in _DATE_PATTERNS
        )

    @staticmethod
    def _contains_evidence_id(
        sentence: str,
    ) -> bool:
        """
        Evidence IDs in this project use colon-separated
        identifiers such as:

        reaction_frequency:reaction:case_count:acute_kidney_injury
        """

        return bool(
            re.search(
                r"\b[\w-]+(?::[\w-]+)+\b",
                sentence,
            )
        )

    @staticmethod
    def _extract_value(
        sentence: str,
        claim_type: ClaimType,
    ) -> str | int | float | None:
        """
        Extract the primary value associated with a claim.

        For Phase 7.2 this is intentionally conservative.
        Detailed evidence matching belongs to later validators.
        """

        if claim_type == ClaimType.PERCENTAGE:
            match = _PERCENTAGE_PATTERN.search(
                sentence
            )

            if match:
                return match.group(0).replace(
                    " ",
                    "",
                )

        if claim_type in (
            ClaimType.NUMBER,
            ClaimType.CASE_COUNT,
        ):
            match = _NUMBER_PATTERN.search(
                sentence
            )

            if match:
                raw = match.group(0)

                if "." in raw:
                    return float(raw)

                return int(raw)

        if claim_type == ClaimType.DATE:
            for pattern in _DATE_PATTERNS:
                match = pattern.search(sentence)

                if match:
                    return match.group(0)

        if claim_type == ClaimType.EVIDENCE_ID:
            match = re.search(
                r"\b[\w-]+(?::[\w-]+)+\b",
                sentence,
            )

            if match:
                return match.group(0)

        if claim_type == ClaimType.COUNTRY:
            for country in sorted(
                _COUNTRIES,
                key=len,
                reverse=True,
            ):
                if re.search(
                    rf"\b{re.escape(country)}\b",
                    sentence,
                    re.IGNORECASE,
                ):
                    return country

        if claim_type == ClaimType.REACTION:
            lowered = sentence.lower()

            for reaction in sorted(
                _REACTION_TERMS,
                key=len,
                reverse=True,
            ):
                if reaction in lowered:
                    return reaction

        return None
    
    @staticmethod
    def _select_evidence_ids(
        section: GeneratedSection,
        claim_type: ClaimType,
    ) -> list[str]:
        """
        Select evidence IDs relevant to the claim type.
        Semantic evidence IDs are filtered by claim type.
        Generic evidence IDs are preserved unchanged.
        """
        evidence_ids = list(section.evidence_ids)
        if not evidence_ids:
            return []
        if claim_type == ClaimType.EVIDENCE_ID:
            return evidence_ids
        keywords = {
            ClaimType.NUMBER: (
                "number",
                "count",
            ),
            ClaimType.PERCENTAGE: (
                "percentage",
                "percent",
            ),
            ClaimType.CASE_COUNT: (
                "case_count",
                "cases",
                "case",
            ),
            ClaimType.REACTION: (
                "reaction",
            ),
            ClaimType.COUNTRY: (
                "country",
            ),
            ClaimType.DATE: (
                "date",
            ),
        }
        candidates = keywords.get(
            claim_type,
            (),
        )
        # Generic IDs such as evidence_001 cannot be
        # semantically classified. Preserve them.
        if not candidates:
            return evidence_ids
        semantic_ids = [
            evidence_id
            for evidence_id in evidence_ids
            if any(
                keyword in evidence_id.lower()
                for keyword in candidates
            )
        ]
        # If none of the IDs contain semantic information,
        # preserve the original IDs.
        if not semantic_ids:
            return evidence_ids
        return semantic_ids
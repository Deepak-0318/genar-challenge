from __future__ import annotations

from app.grounding.case_count_validator import CaseCountValidator
from app.grounding.claim_extractor import ClaimExtractor
from app.grounding.contradiction_validator import ContradictionValidator
from app.grounding.country_validator import CountryValidator
from app.grounding.date_validator import DateValidator
from app.grounding.evidence_consistency_validator import (
    EvidenceConsistencyValidator,
)
from app.grounding.evidence_id_validator import EvidenceIDValidator
from app.grounding.evidence_index import EvidenceIndex
from app.grounding.models import (
    Claim,
    ClaimType,
    ClaimValidationResult,
    ClaimValidationStatus,
    ValidationReport,
)
from app.grounding.number_validator import NumberValidator
from app.grounding.percentage_validator import PercentageValidator
from app.grounding.reaction_validator import ReactionValidator
from app.grounding.unsupported_claim_validator import (
    UnsupportedClaimValidator,
)
from app.reporting.models import PADERReport


class GroundingEngine:
    """
    Coordinate deterministic grounding validation over a report.

    Validators are routed according to their responsibility.
    Validators that operate on a specific ClaimType are never
    called for unrelated claim types.
    """

    def __init__(
        self,
        claim_extractor: ClaimExtractor | None = None,
        evidence_id_validator: EvidenceIDValidator | None = None,
        number_validator: NumberValidator | None = None,
        percentage_validator: PercentageValidator | None = None,
        case_count_validator: CaseCountValidator | None = None,
        reaction_validator: ReactionValidator | None = None,
        country_validator: CountryValidator | None = None,
        date_validator: DateValidator | None = None,
        unsupported_claim_validator: UnsupportedClaimValidator | None = None,
        contradiction_validator: ContradictionValidator | None = None,
        consistency_validator: EvidenceConsistencyValidator | None = None,
    ) -> None:
        self.claim_extractor = (
            claim_extractor
            or ClaimExtractor()
        )

        self.evidence_id_validator = (
            evidence_id_validator
            or EvidenceIDValidator()
        )

        self.number_validator = (
            number_validator
            or NumberValidator()
        )

        self.percentage_validator = (
            percentage_validator
            or PercentageValidator()
        )

        self.case_count_validator = (
            case_count_validator
            or CaseCountValidator()
        )

        self.reaction_validator = (
            reaction_validator
            or ReactionValidator()
        )

        self.country_validator = (
            country_validator
            or CountryValidator()
        )

        self.date_validator = (
            date_validator
            or DateValidator()
        )

        self.unsupported_claim_validator = (
            unsupported_claim_validator
            or UnsupportedClaimValidator()
        )

        self.contradiction_validator = (
            contradiction_validator
            or ContradictionValidator()
        )

        self.consistency_validator = (
            consistency_validator
            or EvidenceConsistencyValidator()
        )

    def validate(
        self,
        report: PADERReport,
        evidence: list,
    ) -> ValidationReport:
        claims = self.claim_extractor.extract(
            report
        )

        evidence_index = EvidenceIndex(
            evidence
        )

        claim_results: dict[
            str,
            list[ClaimValidationResult],
        ] = {}

        for claim in claims:
            claim_results.setdefault(
                claim.claim_id,
                [],
            )

            self._validate_evidence_ids(
                claim,
                evidence_index,
                claim_results,
            )

            self._validate_typed_claim(
                claim,
                evidence_index,
                claim_results,
            )

            self._validate_unsupported_claim(
                claim,
                evidence_index,
                claim_results,
            )

            self._validate_contradiction(
                claim,
                evidence_index,
                claim_results,
            )

        consistency_results = (
            self.consistency_validator.validate_many(
                claims,
                evidence_index,
            )
        )

        for result in consistency_results:
            claim_results.setdefault(
                result.claim_id,
                [],
            ).append(result)

        return self._build_report(
            claims,
            claim_results,
        )

    def _validate_evidence_ids(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
        claim_results: dict[
            str,
            list[ClaimValidationResult],
        ],
    ) -> None:
        """
        Evidence references belong to every claim, regardless
        of ClaimType.
        """

        result = (
            self.evidence_id_validator.validate(
                claim,
                evidence_index,
            )
        )

        claim_results[
            claim.claim_id
        ].append(result)

    def _validate_typed_claim(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
        claim_results: dict[
            str,
            list[ClaimValidationResult],
        ],
    ) -> None:
        validator = {
            ClaimType.NUMBER: self.number_validator,
            ClaimType.PERCENTAGE: (
                self.percentage_validator
            ),
            ClaimType.CASE_COUNT: (
                self.case_count_validator
            ),
            ClaimType.REACTION: (
                self.reaction_validator
            ),
            ClaimType.COUNTRY: (
                self.country_validator
            ),
            ClaimType.DATE: self.date_validator,
        }.get(claim.claim_type)

        if validator is None:
            return

        result = validator.validate(
            claim,
            evidence_index,
        )

        claim_results[
            claim.claim_id
        ].append(result)

    def _validate_unsupported_claim(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
        claim_results: dict[
            str,
            list[ClaimValidationResult],
        ],
    ) -> None:
        result = (
            self.unsupported_claim_validator.validate(
                claim,
                evidence_index,
            )
        )

        claim_results[
            claim.claim_id
        ].append(result)

    def _validate_contradiction(
        self,
        claim: Claim,
        evidence_index: EvidenceIndex,
        claim_results: dict[
            str,
            list[ClaimValidationResult],
        ],
    ) -> None:
        result = (
            self.contradiction_validator.validate(
                claim,
                evidence_index,
            )
        )

        claim_results[
            claim.claim_id
        ].append(result)

    @staticmethod
    def _build_report(
        claims: list[Claim],
        claim_results: dict[
            str,
            list[ClaimValidationResult],
        ],
    ) -> ValidationReport:
        results: list[
            ClaimValidationResult
        ] = []

        for claim_id in sorted(
            claim_results
        ):
            results.extend(
                claim_results[claim_id]
            )

        passed_claim_ids = {
            claim_id
            for claim_id, item_results
            in claim_results.items()
            if item_results
            and all(
                result.status
                == ClaimValidationStatus.PASS
                for result in item_results
            )
        }

        flagged_claim_ids = {
            claim_id
            for claim_id, item_results
            in claim_results.items()
            if any(
                result.status
                == ClaimValidationStatus.FLAG
                for result in item_results
            )
        }

        flagged_details = [
            result
            for claim_id in sorted(
                flagged_claim_ids
            )
            for result in claim_results[
                claim_id
            ]
            if result.status
            == ClaimValidationStatus.FLAG
        ]

        overall_status = (
            ClaimValidationStatus.PASS
            if not flagged_claim_ids
            else ClaimValidationStatus.FLAG
        )

        return ValidationReport(
            status=overall_status,
            total_claims=len(claims),
            passed_claims=len(
                passed_claim_ids
            ),
            flagged_claims=len(
                flagged_claim_ids
            ),
            results=results,
            flagged_claim_details=flagged_details,
        )
from __future__ import annotations

from app.grounding.models import ClaimValidationStatus
from app.review.errors import ReviewValidationError
from app.review.models import ReviewPackage
from app.review.statuses import ReviewStatus


class ReviewPackageValidator:
    """Validate a package produced by the human review workflow."""

    def validate(self, package: ReviewPackage) -> ReviewPackage:
        if package.review_status == ReviewStatus.HUMAN_REVIEW:
            raise ReviewValidationError("A package must be finalized before validation.")

        if package.validation_result.status == ClaimValidationStatus.FLAG:
            if package.review_status != ReviewStatus.FLAGGED:
                raise ReviewValidationError(
                    "Flagged validation results must lead to a FLAGGED review package."
                )
            if not package.comments:
                raise ReviewValidationError(
                    "Flagged packages must include at least one reviewer comment."
                )
            return package

        if package.review_status == ReviewStatus.FLAGGED:
            raise ReviewValidationError(
                "A package cannot be FLAGGED when the validation result passes."
            )

        if package.review_status != ReviewStatus.APPROVED:
            raise ReviewValidationError(
                "A passed review package must be APPROVED."
            )

        return package

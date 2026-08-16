from __future__ import annotations


class ReviewValidationError(ValueError):
    """Raised when a review record or package violates workflow rules."""


class InvalidTransitionError(ReviewValidationError):
    """Raised when a state transition is not valid for the workflow."""


class MissingReviewDataError(ReviewValidationError):
    """Raised when required review metadata is absent."""

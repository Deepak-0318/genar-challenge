from __future__ import annotations

from enum import Enum


class ReviewStatus(str, Enum):
    DRAFT = "DRAFT"
    AI_GENERATED = "AI_GENERATED"
    VALIDATED = "VALIDATED"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    APPROVED = "APPROVED"
    FLAGGED = "FLAGGED"


class ReviewerDecision(str, Enum):
    APPROVED = "APPROVED"
    FLAGGED = "FLAGGED"

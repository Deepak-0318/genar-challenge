from app.review.statuses import ReviewStatus, ReviewerDecision


def test_review_status_values_are_expected():
    assert [status.value for status in ReviewStatus] == [
        "DRAFT",
        "AI_GENERATED",
        "VALIDATED",
        "HUMAN_REVIEW",
        "APPROVED",
        "FLAGGED",
    ]


def test_reviewer_decision_values_are_expected():
    assert [decision.value for decision in ReviewerDecision] == [
        "APPROVED",
        "FLAGGED",
    ]

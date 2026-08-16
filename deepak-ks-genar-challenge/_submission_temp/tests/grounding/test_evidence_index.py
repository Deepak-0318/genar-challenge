import pytest

from app.grounding.evidence_index import (
    DuplicateEvidenceIDError,
    EvidenceIndex,
    EvidenceNotFoundError,
)


def make_evidence(
    evidence_id: str,
    value=80,
    analysis_id="reaction_frequency",
):
    return {
        "evidence_id": evidence_id,
        "analysis_id": analysis_id,
        "subject": "acute kidney injury",
        "value": value,
    }


def test_index_builds_from_evidence_records():
    evidence = [
        make_evidence("evidence_001"),
        make_evidence("evidence_002"),
    ]

    index = EvidenceIndex(evidence)

    assert len(index) == 2


def test_contains_returns_true_for_existing_id():
    index = EvidenceIndex(
        [
            make_evidence("evidence_001"),
        ]
    )

    assert index.contains(
        "evidence_001"
    )


def test_contains_returns_false_for_missing_id():
    index = EvidenceIndex(
        [
            make_evidence("evidence_001"),
        ]
    )

    assert not index.contains(
        "evidence_999"
    )


def test_get_returns_original_record():
    record = make_evidence(
        "evidence_001",
        value=80,
    )

    index = EvidenceIndex([record])

    result = index.get(
        "evidence_001"
    )

    assert result is record
    assert result["value"] == 80


def test_get_missing_id_raises():
    index = EvidenceIndex(
        [
            make_evidence("evidence_001"),
        ]
    )

    with pytest.raises(
        EvidenceNotFoundError,
        match="evidence_999",
    ):
        index.get(
            "evidence_999"
        )


def test_get_many_preserves_requested_order():
    first = make_evidence(
        "evidence_001"
    )
    second = make_evidence(
        "evidence_002"
    )
    third = make_evidence(
        "evidence_003"
    )

    index = EvidenceIndex(
        [first, second, third]
    )

    result = index.get_many(
        [
            "evidence_003",
            "evidence_001",
            "evidence_002",
        ]
    )

    assert result == [
        third,
        first,
        second,
    ]


def test_missing_ids_returns_sorted_unique_ids():
    index = EvidenceIndex(
        [
            make_evidence("evidence_001"),
        ]
    )

    result = index.missing_ids(
        [
            "evidence_003",
            "evidence_002",
            "evidence_003",
            "evidence_001",
        ]
    )

    assert result == [
        "evidence_002",
        "evidence_003",
    ]


def test_ids_are_deterministically_sorted():
    index = EvidenceIndex(
        [
            make_evidence("evidence_003"),
            make_evidence("evidence_001"),
            make_evidence("evidence_002"),
        ]
    )

    assert index.ids() == [
        "evidence_001",
        "evidence_002",
        "evidence_003",
    ]


def test_duplicate_evidence_ids_are_rejected():
    with pytest.raises(
        DuplicateEvidenceIDError,
        match="Duplicate evidence ID",
    ):
        EvidenceIndex(
            [
                make_evidence("evidence_001"),
                make_evidence("evidence_001"),
            ]
        )


def test_empty_evidence_id_is_rejected():
    with pytest.raises(
        ValueError,
        match="non-empty evidence_id",
    ):
        EvidenceIndex(
            [
                make_evidence(""),
            ]
        )


def test_missing_evidence_id_is_rejected():
    with pytest.raises(
        ValueError,
        match="non-empty evidence_id",
    ):
        EvidenceIndex(
            [
                {
                    "analysis_id": "reaction_frequency",
                    "value": 80,
                }
            ]
        )


def test_index_supports_pydantic_like_records():
    class EvidenceRecord:
        def __init__(self):
            self.evidence_id = "evidence_001"
            self.value = 80

    record = EvidenceRecord()

    index = EvidenceIndex([record])

    assert index.contains(
        "evidence_001"
    )

    assert index.get(
        "evidence_001"
    ) is record
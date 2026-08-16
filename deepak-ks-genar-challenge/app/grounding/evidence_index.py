from __future__ import annotations

from collections.abc import Iterable
from typing import Any


class DuplicateEvidenceIDError(ValueError):
    """
    Raised when the supplied evidence catalogue contains
    duplicate evidence IDs.
    """


class EvidenceNotFoundError(KeyError):
    """
    Raised when an evidence ID is not present in the
    supplied evidence index.
    """


class EvidenceIndex:
    """
    Deterministic lookup index over the evidence supplied to
    the grounding-validation stage.

    The index is intentionally scoped to the supplied evidence
    catalogue. It does not access the global evidence catalogue.
    """

    def __init__(
        self,
        evidence: Iterable[Any],
    ) -> None:
        self._records: dict[str, Any] = {}

        for record in evidence:
            evidence_id = self._get_evidence_id(
                record
            )

            if evidence_id in self._records:
                raise DuplicateEvidenceIDError(
                    "Duplicate evidence ID: "
                    f"{evidence_id}"
                )

            self._records[evidence_id] = record

    @staticmethod
    def _get_evidence_id(
        record: Any,
    ) -> str:
        """
        Extract and validate an evidence ID from an evidence
        record.

        Supports Pydantic models and dictionary records.
        """

        if isinstance(record, dict):
            evidence_id = record.get(
                "evidence_id"
            )
        else:
            evidence_id = getattr(
                record,
                "evidence_id",
                None,
            )

        if not isinstance(
            evidence_id,
            str,
        ) or not evidence_id.strip():
            raise ValueError(
                "Evidence record must contain a "
                "non-empty evidence_id."
            )

        return evidence_id.strip()

    def contains(
        self,
        evidence_id: str,
    ) -> bool:
        """
        Return True when the evidence ID exists.
        """

        return evidence_id in self._records

    def get(
        self,
        evidence_id: str,
    ) -> Any:
        """
        Return one evidence record.

        Raises:
            EvidenceNotFoundError:
                If the evidence ID is not indexed.
        """

        if evidence_id not in self._records:
            raise EvidenceNotFoundError(
                f"Evidence ID not found: {evidence_id}"
            )

        return self._records[evidence_id]

    def get_many(
        self,
        evidence_ids: Iterable[str],
    ) -> list[Any]:
        """
        Return evidence records in the same order as the
        requested evidence IDs.
        """

        return [
            self.get(evidence_id)
            for evidence_id in evidence_ids
        ]

    def missing_ids(
        self,
        evidence_ids: Iterable[str],
    ) -> list[str]:
        """
        Return evidence IDs that are not present.

        The result is deterministic and duplicate-free.
        """

        missing = {
            evidence_id
            for evidence_id in evidence_ids
            if evidence_id not in self._records
        }

        return sorted(missing)

    def ids(self) -> list[str]:
        """
        Return indexed evidence IDs in deterministic order.
        """

        return sorted(
            self._records.keys()
        )

    def __len__(self) -> int:
        return len(self._records)
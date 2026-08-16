from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Evidence:
    """
    A traceable machine-readable fact derived from a deterministic
    analysis result.

    Evidence contains facts only.
    Interpretation belongs to the LLM reasoning layer.
    """

    evidence_id: str

    analysis_id: str
    analysis_type: str

    scope: str
    metric: str

    subject: str | None
    value: Any

    denominator: int | None

    source_fields: tuple[str, ...]

    source_level: str

    metadata: dict[str, Any]
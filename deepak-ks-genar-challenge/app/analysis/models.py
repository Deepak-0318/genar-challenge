from __future__ import annotations

from dataclasses import dataclass
from typing import Any , Protocol
import pandas as pd


@dataclass(frozen=True)
class AnalysisResult:
    """
    Deterministic result produced by one analysis.

    The result contains facts only.
    Interpretation belongs to later pipeline stages.
    """

    analysis_id: str
    analysis_type: str
    level: str
    metric: str
    result: Any
    denominator: int | None = None
    evidence_ids: tuple[str, ...] = ()

class DeterministicAnalysis(Protocol):
    """Contract for reusable deterministic analyses."""

    analysis_id: str

    def run(self, dataframe: pd.DataFrame) -> AnalysisResult:
        ...
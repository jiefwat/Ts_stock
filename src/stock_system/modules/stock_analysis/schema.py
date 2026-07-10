from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.stock import StockSummary
from stock_system.shared.contracts.workspace import HoldingSnapshot, WorkspaceSnapshot


class DimensionEvidence(BaseModel):
    key: str
    title: str
    score: int
    max_score: int
    status: Literal["positive", "neutral", "negative"]
    evidence: list[str] = Field(default_factory=list)


class StockAnalysisResult(BaseResult):
    summary: StockSummary
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)


__all__ = [
    "DimensionEvidence",
    "HoldingSnapshot",
    "ModuleStatus",
    "StockAnalysisResult",
    "StockSummary",
    "WorkspaceSnapshot",
]

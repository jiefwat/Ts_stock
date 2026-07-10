from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.market import MarketSummary
from stock_system.shared.contracts.workspace import (
    BreadthSnapshot,
    HoldingSnapshot,
    ThemeSnapshot,
    WorkspaceSnapshot,
)


class MarketAction(BaseModel):
    text: str


class MarketAnalysisResult(BaseResult):
    summary: MarketSummary
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)


__all__ = [
    "BreadthSnapshot",
    "HoldingSnapshot",
    "MarketAction",
    "MarketAnalysisResult",
    "ModuleStatus",
    "ThemeSnapshot",
    "WorkspaceSnapshot",
]

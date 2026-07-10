from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from stock_system.modules.market_analysis.schema import MarketAnalysisResult
from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.portfolio import HoldingAction, PortfolioSummary
from stock_system.shared.contracts.workspace import HoldingSnapshot, WorkspaceSnapshot


class HoldingReview(BaseModel):
    code: str
    name: str
    sector: str | None = None
    shares: int
    cost_price: float
    last_price: float
    pnl_pct: float
    theme_alignment: str
    action_label: str
    priority: int


class PortfolioAnalysisResult(BaseResult):
    summary: PortfolioSummary
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)


__all__ = [
    "HoldingAction",
    "HoldingReview",
    "HoldingSnapshot",
    "MarketAnalysisResult",
    "ModuleStatus",
    "PortfolioAnalysisResult",
    "PortfolioSummary",
    "WorkspaceSnapshot",
]

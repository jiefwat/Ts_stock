from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.market import MarketSummary


class MarketSection(BaseModel):
    key: str
    title: str
    details: dict[str, Any] = Field(default_factory=dict)


class MarketAction(BaseModel):
    text: str


class MarketAnalysisResult(BaseResult):
    summary: MarketSummary
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)


__all__ = [
    "MarketAction",
    "MarketAnalysisResult",
    "MarketSection",
    "ModuleStatus",
]

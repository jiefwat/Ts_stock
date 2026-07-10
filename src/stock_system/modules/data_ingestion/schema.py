from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from stock_system.shared.contracts.base import BaseResult, ModuleStatus


class HoldingRow(BaseModel):
    code: str
    name: str
    shares: int | None = None
    cost_price: float | None = None
    sector: str | None = None


class WorkspacePayload(BaseModel):
    trade_date: str
    as_of: str
    breadth: dict[str, int]
    themes: list[dict[str, Any]] = Field(default_factory=list)
    prices: dict[str, float] = Field(default_factory=dict)
    holdings: list[HoldingRow] = Field(default_factory=list)


class DataIngestionResult(BaseResult):
    payload: dict[str, Any] = Field(default_factory=dict)


__all__ = [
    "DataIngestionResult",
    "HoldingRow",
    "ModuleStatus",
    "WorkspacePayload",
]

from __future__ import annotations

from pydantic import BaseModel


class HoldingSnapshot(BaseModel):
    code: str
    name: str
    shares: int | None = None
    cost_price: float | None = None
    sector: str | None = None


class BreadthSnapshot(BaseModel):
    up: int
    down: int
    limit_up: int
    limit_down: int


class ThemeSnapshot(BaseModel):
    name: str
    direction: str
    heat: int


class WorkspaceSnapshot(BaseModel):
    trade_date: str
    as_of: str
    breadth: BreadthSnapshot
    themes: list[ThemeSnapshot]
    prices: dict[str, float]
    holdings: list[HoldingSnapshot]

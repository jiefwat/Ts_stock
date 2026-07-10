from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class StockSummary(BaseModel):
    headline: str
    composite_score: int
    risk_level: Literal["low", "medium", "high"]
    trigger_price: float
    invalidation_price: float
    completeness_score: int
    stock_code: str
    stock_name: str

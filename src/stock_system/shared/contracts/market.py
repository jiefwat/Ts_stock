from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class MarketSummary(BaseModel):
    headline: str
    score: int
    risk_level: Literal["low", "medium", "high"]

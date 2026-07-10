from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class PortfolioSummary(BaseModel):
    headline: str
    score: int
    risk_level: Literal["low", "medium", "high"]
    focus_action_count: int


class HoldingAction(BaseModel):
    holding_code: str
    label: str
    priority: int
    reason: str

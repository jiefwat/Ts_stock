from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class OpportunitySummary(BaseModel):
    headline: str
    score: int
    risk_level: Literal["low", "medium", "high"]
    candidate_count: int
    exclusion_count: int


class CandidateAction(BaseModel):
    stock_code: str
    label: str
    priority: int
    href: str


class ScoreBreakdown(BaseModel):
    theme_alignment: int = Field(default=0)
    momentum_setup: int = Field(default=0)
    price_location: int = Field(default=0)

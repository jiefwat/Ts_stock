from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from stock_system.modules.market_analysis.schema import MarketAnalysisResult
from stock_system.shared.contracts.base import BaseResult, ModuleStatus
from stock_system.shared.contracts.opportunity import CandidateAction, OpportunitySummary, ScoreBreakdown
from stock_system.shared.contracts.workspace import WorkspaceSnapshot


class OpportunityCandidate(BaseModel):
    code: str
    name: str
    sector: str
    last_price: float
    confidence_score: int
    reasoning: str
    trigger_condition: str
    invalidation_condition: str
    weight_breakdown: ScoreBreakdown


class ExclusionRecord(BaseModel):
    code: str
    name: str
    reason: str


class OpportunityAnalysisResult(BaseResult):
    summary: OpportunitySummary
    sections: list[dict[str, Any]] = Field(default_factory=list)
    actions: list[dict[str, Any]] = Field(default_factory=list)


__all__ = [
    "CandidateAction",
    "ExclusionRecord",
    "MarketAnalysisResult",
    "ModuleStatus",
    "OpportunityAnalysisResult",
    "OpportunityCandidate",
    "OpportunitySummary",
    "ScoreBreakdown",
    "WorkspaceSnapshot",
]

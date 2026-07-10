from __future__ import annotations

from typing import Any

from stock_system.modules.opportunity_analysis.schema import (
    ExclusionRecord,
    OpportunityCandidate,
)
from stock_system.shared.contracts.opportunity import CandidateAction, OpportunitySummary, ScoreBreakdown
from stock_system.shared.contracts.workspace import WorkspaceSnapshot
from stock_system.modules.market_analysis.schema import MarketAnalysisResult


def analyze_opportunities(
    snapshot: WorkspaceSnapshot,
    market_result: MarketAnalysisResult,
    module_config: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    weights = dict(module_config.get("weights", {}))
    holdings = {holding.code for holding in snapshot.holdings}
    leaders = set(_leader_themes(market_result))

    candidates: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []
    actions: list[dict[str, Any]] = []

    for item in module_config.get("candidates", []):
        code = str(item["code"])
        name = str(item["name"])
        sector = str(item["sector"])
        if code in holdings:
            exclusions.append(
                ExclusionRecord(
                    code=code,
                    name=name,
                    reason="already_in_holdings",
                ).model_dump(mode="json")
            )
            continue

        price = snapshot.prices.get(code)
        if price is None:
            exclusions.append(
                ExclusionRecord(code=code, name=name, reason="price_missing").model_dump(mode="json")
            )
            continue

        breakdown = _score_breakdown(
            sector=sector,
            leaders=leaders,
            last_price=float(price),
            trigger_price=float(item["trigger_price"]),
            weights=weights,
        )
        confidence_score = (
            int(item["baseline_score"])
            + sum(breakdown.model_dump(mode="json").values())
            - 20
        )
        candidate = OpportunityCandidate(
            code=code,
            name=name,
            sector=sector,
            last_price=float(price),
            confidence_score=min(confidence_score, 99),
            reasoning=str(item["reasoning"]),
            trigger_condition=f"放量站上 {float(item['trigger_price']):.2f}",
            invalidation_condition=f"跌破 {float(item['invalidation_price']):.2f}",
            weight_breakdown=breakdown,
        )
        candidates.append(candidate.model_dump(mode="json"))
        actions.append(
            CandidateAction(
                stock_code=code,
                label="转到个股分析复核",
                priority=1 if sector in leaders else 2,
                href=f"/stock-analysis?stock_code={code}",
            ).model_dump(mode="json")
        )

    candidates.sort(key=lambda item: (-item["confidence_score"], item["code"]))
    actions.sort(key=lambda item: (item["priority"], item["stock_code"]))

    summary = OpportunitySummary(
        headline="先看强主线候选，再看非主线反抽观察",
        score=candidates[0]["confidence_score"] if candidates else market_result.summary.score,
        risk_level=market_result.summary.risk_level,
        candidate_count=len(candidates),
        exclusion_count=len(exclusions),
    )
    sections = [
        {
            "key": "filters",
            "title": "机会过滤条件",
            "weights": weights,
            "market_risk_level": market_result.summary.risk_level,
        },
        {
            "key": "candidates",
            "title": "候选池",
            "rows": candidates,
        },
        {
            "key": "exclusions",
            "title": "排除记录",
            "rows": exclusions,
        },
    ]
    return summary.model_dump(mode="json"), sections, actions, []


def _leader_themes(market_result: MarketAnalysisResult) -> list[str]:
    for section in market_result.sections:
        if section.get("key") == "themes":
            return [str(item) for item in section.get("leaders", [])]
    return []


def _score_breakdown(
    *,
    sector: str,
    leaders: set[str],
    last_price: float,
    trigger_price: float,
    weights: dict[str, Any],
) -> ScoreBreakdown:
    theme_alignment = int(weights.get("theme_alignment", 40)) // (2 if sector in leaders else 5)
    momentum_setup = int(weights.get("momentum_setup", 35)) // (2 if last_price < trigger_price else 3)
    price_location = int(weights.get("price_location", 25)) // (2 if last_price <= trigger_price else 4)
    return ScoreBreakdown(
        theme_alignment=theme_alignment,
        momentum_setup=momentum_setup,
        price_location=price_location,
    )

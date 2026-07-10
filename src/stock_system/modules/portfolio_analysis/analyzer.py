from __future__ import annotations

from typing import Any

from stock_system.modules.portfolio_analysis.schema import HoldingAction, HoldingReview
from stock_system.shared.contracts.base import WarningItem
from stock_system.shared.contracts.portfolio import PortfolioSummary
from stock_system.shared.contracts.workspace import HoldingSnapshot, WorkspaceSnapshot
from stock_system.modules.market_analysis.schema import MarketAnalysisResult


def analyze_portfolio(
    snapshot: WorkspaceSnapshot,
    market_result: MarketAnalysisResult,
    module_config: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    focus_threshold = float(module_config.get("profit_guard_pct", 5.0))
    leader_priority_boost = int(module_config.get("leader_priority_boost", 2))
    leader_themes = set(_leader_themes(market_result))

    rows: list[dict[str, Any]] = []
    actions: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    for holding in snapshot.holdings:
        row, action, warning = _score_holding(
            holding,
            snapshot.prices,
            leader_themes,
            focus_threshold=focus_threshold,
            leader_priority_boost=leader_priority_boost,
        )
        if warning is not None:
            warnings.append(warning.model_dump(mode="json"))
            continue
        rows.append(row.model_dump(mode="json"))
        actions.append(action.model_dump(mode="json"))

    rows.sort(key=lambda item: (item["priority"], -item["pnl_pct"], item["code"]))
    actions.sort(key=lambda item: (item["priority"], item["holding_code"]))

    focus_action_count = sum(1 for action in actions if action["priority"] == 1)
    score = min(100, market_result.summary.score + focus_action_count * 2)
    summary = PortfolioSummary(
        headline="先处理强主线盈利仓，再观察低波仓",
        score=score,
        risk_level=market_result.summary.risk_level,
        focus_action_count=focus_action_count,
    )
    sections = [
        {
            "key": "account",
            "title": "账户概览",
            "holding_count": len(rows),
            "focus_action_count": focus_action_count,
            "warning_count": len(warnings),
        },
        {
            "key": "holdings",
            "title": "持仓动作",
            "rows": rows,
        },
    ]
    return (
        summary.model_dump(mode="json"),
        sections,
        actions,
        warnings,
    )


def _score_holding(
    holding: HoldingSnapshot,
    prices: dict[str, float],
    leader_themes: set[str],
    *,
    focus_threshold: float,
    leader_priority_boost: int,
) -> tuple[HoldingReview | None, HoldingAction | None, WarningItem | None]:
    if holding.shares is None or holding.cost_price is None:
        return None, None, WarningItem(
            code="holding_fields_missing",
            message=f"Holding {holding.code} is missing shares or cost price",
        )
    if holding.code not in prices:
        return None, None, WarningItem(
            code="price_missing",
            message=f"Price for holding {holding.code} is missing from workspace snapshot",
        )

    last_price = float(prices[holding.code])
    pnl_pct = round(((last_price - holding.cost_price) / holding.cost_price) * 100, 1)
    theme_alignment = "leader" if holding.sector in leader_themes else "neutral"

    if theme_alignment == "leader" and pnl_pct >= focus_threshold:
        priority = 1
        label = "强主线盈利仓，先看放量确认并保护利润"
        reason = "题材仍在主线且已有利润垫，先处理节奏而不是追涨。"
    elif pnl_pct >= focus_threshold:
        priority = 2
        label = "盈利但非主线，观察承接后再决定是否减仓"
        reason = "利润为正但主线优势不足，优先看承接强弱。"
    else:
        priority = max(2, leader_priority_boost)
        label = "暂不加仓，继续观察波动与承接"
        reason = "当前没有形成高优先级处理信号，先保持观察。"

    row = HoldingReview(
        code=holding.code,
        name=holding.name,
        sector=holding.sector,
        shares=holding.shares,
        cost_price=holding.cost_price,
        last_price=last_price,
        pnl_pct=pnl_pct,
        theme_alignment=theme_alignment,
        action_label=label,
        priority=priority,
    )
    action = HoldingAction(
        holding_code=holding.code,
        label=label,
        priority=priority,
        reason=reason,
    )
    return row, action, None


def _leader_themes(market_result: MarketAnalysisResult) -> list[str]:
    for section in market_result.sections:
        if section.get("key") == "themes":
            leaders = section.get("leaders", [])
            return [str(name) for name in leaders]
    return []

from __future__ import annotations

from typing import Any

from stock_system.modules.stock_analysis.schema import DimensionEvidence
from stock_system.shared.contracts.stock import StockSummary
from stock_system.shared.contracts.workspace import HoldingSnapshot, WorkspaceSnapshot


DIMENSION_TITLES = {
    "funds": "资金流与承接",
    "price_action": "价格行为 / K 线",
    "fundamentals": "基本面",
    "sentiment": "情绪 / 舆情",
    "filings": "财报与披露",
    "sector_context": "板块环境",
}


def analyze_stock(
    snapshot: WorkspaceSnapshot,
    module_config: dict[str, Any],
    *,
    stock_code: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    stock_payload = _resolve_stock_payload(snapshot, module_config, stock_code)
    dimensions = _build_dimensions(snapshot, stock_payload)

    composite_score = sum(item.score for item in dimensions)
    max_score = sum(item.max_score for item in dimensions)
    completeness_score = int(round((len(dimensions) / 6) * 100))
    last_price = float(stock_payload["last_price"])
    trigger_price = float(stock_payload["trigger_price"])
    invalidation_price = float(stock_payload["invalidation_price"])

    headline = "先等确认突破，再决定是否把仓位做重"
    if last_price >= trigger_price:
        headline = "价格接近触发位，重点看确认质量而不是追价速度"

    risk_level = "medium"
    if last_price <= invalidation_price:
        risk_level = "high"
    elif composite_score >= int(max_score * 0.75):
        risk_level = "low"

    summary = StockSummary(
        headline=headline,
        composite_score=composite_score,
        risk_level=risk_level,
        trigger_price=trigger_price,
        invalidation_price=invalidation_price,
        completeness_score=completeness_score,
        stock_code=stock_code,
        stock_name=str(stock_payload["name"]),
    )
    sections = [
        {
            "key": "stock_input",
            "title": "分析标的",
            "stock_code": stock_code,
            "stock_name": str(stock_payload["name"]),
            "last_price": last_price,
            "sector": stock_payload.get("sector"),
        },
        {
            "key": "dimensions",
            "title": "六维证据",
            "rows": [item.model_dump(mode="json") for item in dimensions],
        },
    ]
    actions = [
        {
            "label": "加入持仓跟踪",
            "href": f"/portfolio?stock_code={stock_code}",
        },
        {
            "label": "加入机会池复核",
            "href": f"/opportunities?stock_code={stock_code}",
        },
    ]
    return summary.model_dump(mode="json"), sections, actions, []


def _resolve_stock_payload(
    snapshot: WorkspaceSnapshot,
    module_config: dict[str, Any],
    stock_code: str,
) -> dict[str, Any]:
    stocks_config = dict(module_config.get("stocks", {}))
    payload = dict(stocks_config.get(stock_code, {}))
    holding = _find_holding(snapshot.holdings, stock_code)
    price = snapshot.prices.get(stock_code)

    if not payload and holding is None and price is None:
        raise ValueError(f"Unknown stock code: {stock_code}")

    if holding is not None:
        payload.setdefault("name", holding.name)
        payload.setdefault("sector", holding.sector)
    if payload.get("name") is None:
        payload["name"] = stock_code
    if payload.get("sector") is None:
        payload["sector"] = "未分类"
    if price is None:
        raise ValueError(f"Price for stock code {stock_code} is missing from workspace snapshot")
    payload["last_price"] = float(price)
    payload.setdefault("trigger_price", round(float(price) * 1.02, 2))
    payload.setdefault("invalidation_price", round(float(price) * 0.96, 2))
    payload.setdefault("dimensions", {})
    return payload


def _build_dimensions(
    snapshot: WorkspaceSnapshot,
    stock_payload: dict[str, Any],
) -> list[DimensionEvidence]:
    dimensions = []
    configured_dimensions = dict(stock_payload.get("dimensions", {}))
    strong_themes = {theme.name for theme in snapshot.themes if theme.direction == "up"}

    for key, title in DIMENSION_TITLES.items():
        if key in configured_dimensions:
            payload = dict(configured_dimensions[key])
            dimensions.append(
                DimensionEvidence(
                    key=key,
                    title=title,
                    score=int(payload["score"]),
                    max_score=int(payload["max_score"]),
                    status=str(payload["status"]),
                    evidence=[str(item) for item in payload.get("evidence", [])],
                )
            )
            continue

        sector = str(stock_payload.get("sector") or "")
        positive = sector in strong_themes
        dimensions.append(
            DimensionEvidence(
                key=key,
                title=title,
                score=12 if positive else 9,
                max_score=15,
                status="positive" if positive else "neutral",
                evidence=[
                    "当前使用样例推断证据，后续可替换成真实数据接入。",
                ],
            )
        )

    return dimensions


def _find_holding(holdings: list[HoldingSnapshot], stock_code: str) -> HoldingSnapshot | None:
    for holding in holdings:
        if holding.code == stock_code:
            return holding
    return None

from __future__ import annotations

from typing import Any

from stock_system.modules.market_analysis.schema import MarketAction
from stock_system.shared.contracts.market import MarketSummary


def build_market_analysis(snapshot: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    breadth = dict(snapshot.get("breadth", {}))
    themes = list(snapshot.get("themes", []))

    leaders = [
        str(theme["name"])
        for theme in sorted(themes, key=_theme_rank, reverse=True)
        if str(theme.get("direction")) == "up"
    ]
    laggards = [
        str(theme["name"])
        for theme in sorted(themes, key=_theme_rank)
        if str(theme.get("direction")) != "up"
    ]

    summary = MarketSummary(
        headline="市场修复中但分歧加大",
        score=72,
        risk_level="medium",
    )
    sections = [
        {
            "key": "breadth",
            "title": "市场宽度",
            "up_count": int(breadth.get("up", 0)),
            "down_count": int(breadth.get("down", 0)),
            "limit_up": int(breadth.get("limit_up", 0)),
            "limit_down": int(breadth.get("limit_down", 0)),
        },
        {
            "key": "themes",
            "title": "题材热度",
            "leaders": leaders,
            "laggards": laggards,
        },
    ]
    actions = [
        MarketAction(text="优先看强主线，不追弱分支").model_dump(mode="json"),
    ]
    return summary.model_dump(mode="json"), sections, actions


def _theme_rank(theme: dict[str, Any]) -> tuple[int, str]:
    return int(theme.get("heat", 0)), str(theme.get("name", ""))

from __future__ import annotations

from stock_system.modules.market_analysis.schema import MarketAction
from stock_system.shared.contracts.market import MarketSummary
from stock_system.shared.contracts.workspace import ThemeSnapshot, WorkspaceSnapshot


def build_market_analysis(
    snapshot: WorkspaceSnapshot,
) -> tuple[dict[str, object], list[dict[str, object]], list[dict[str, object]]]:
    breadth = snapshot.breadth
    themes = snapshot.themes

    leaders = [
        theme.name
        for theme in sorted(themes, key=_theme_rank, reverse=True)
        if theme.direction == "up"
    ]
    laggards = [
        theme.name
        for theme in sorted(themes, key=_theme_rank)
        if theme.direction != "up"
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
            "up_count": breadth.up,
            "down_count": breadth.down,
            "limit_up": breadth.limit_up,
            "limit_down": breadth.limit_down,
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


def _theme_rank(theme: ThemeSnapshot) -> tuple[int, str]:
    return theme.heat, theme.name

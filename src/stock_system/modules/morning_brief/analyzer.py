from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from stock_system.shared.contracts.base import WarningItem
from stock_system.shared.contracts.brief import BriefSummary


def build_morning_brief(
    module_results: dict[str, dict[str, Any]],
    missing_modules: list[str],
    *,
    mode: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], str, str]:
    market = module_results["market_analysis"]
    portfolio = module_results["portfolio_analysis"]
    opportunities = module_results["opportunity_analysis"]
    stock = module_results.get("stock_analysis")

    warnings = [
        WarningItem(
            code="module_missing",
            message=f"{module_name} output is missing; brief should be treated as draft-only.",
            details={"module": module_name},
        ).model_dump(mode="json")
        for module_name in missing_modules
    ]
    dry_run_status = "ready" if mode != "send" else "prepared"
    send_status = "not_sent" if mode != "send" else "send_skipped_sample_mode"

    headline = "盘前先看主线，再按持仓动作和机会池顺序执行"
    summary = BriefSummary(
        headline=headline,
        score=int(market["summary"]["score"]),
        risk_level=str(market["summary"]["risk_level"]),
        send_status=send_status,
        dry_run_status=dry_run_status,
        missing_data_count=len(missing_modules),
    )
    sections = [
        {
            "key": "market",
            "title": "大盘结论",
            "headline": market["summary"]["headline"],
        },
        {
            "key": "portfolio",
            "title": "持仓动作",
            "actions": portfolio["actions"][:3],
        },
        {
            "key": "opportunities",
            "title": "机会池优先级",
            "candidates": _candidate_rows(opportunities)[:3],
        },
        {
            "key": "stock_focus",
            "title": "个股复核",
            "headline": stock["summary"]["headline"] if stock else "缺少个股分析产物，需补跑后再确认重点票。",
        },
    ]
    actions = [
        {"label": "生成正式预览", "mode": "generate"},
        {"label": "执行 dry-run", "mode": "dry-run"},
        {"label": "模拟发送", "mode": "send"},
    ]
    markdown = _render_markdown(summary.model_dump(mode="json"), sections, warnings)
    html_preview = _render_html_preview(markdown)
    return (
        summary.model_dump(mode="json"),
        sections,
        actions,
        warnings,
        markdown,
        html_preview,
    )


def load_public_result(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _candidate_rows(opportunities: dict[str, Any]) -> list[dict[str, Any]]:
    for section in opportunities.get("sections", []):
        if section.get("key") == "candidates":
            return list(section.get("rows", []))
    return []


def _render_markdown(
    summary: dict[str, Any],
    sections: list[dict[str, Any]],
    warnings: list[dict[str, Any]],
) -> str:
    lines = [
        f"# {summary['headline']}",
        "",
        f"- risk_level: {summary['risk_level']}",
        f"- send_status: {summary['send_status']}",
        f"- dry_run_status: {summary['dry_run_status']}",
        "",
        "## 今日执行顺序",
        "1. 先看大盘主线是否延续。",
        "2. 再按持仓动作优先级处理已有仓位。",
        "3. 最后再去机会池找新增观察目标。",
        "",
    ]
    for section in sections:
        lines.append(f"## {section['title']}")
        if section["key"] == "market":
            lines.append(f"- {section['headline']}")
        elif section["key"] == "portfolio":
            for action in section["actions"]:
                lines.append(f"- {action['holding_code']}: {action['label']}")
        elif section["key"] == "opportunities":
            for candidate in section["candidates"]:
                lines.append(f"- {candidate['code']}: {candidate['reasoning']}")
        else:
            lines.append(f"- {section['headline']}")
        lines.append("")

    if warnings:
        lines.append("## 降级说明")
        for warning in warnings:
            lines.append(f"- {warning['message']}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def _render_html_preview(markdown: str) -> str:
    body = "".join(f"<p>{line}</p>" for line in markdown.splitlines() if line)
    return f"<html><body>{body}</body></html>\n"

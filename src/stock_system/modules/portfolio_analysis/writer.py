from __future__ import annotations

from pathlib import Path

from stock_system.modules.portfolio_analysis.schema import PortfolioAnalysisResult, ModuleStatus
from stock_system.shared.utils.files import write_json_atomic, write_text_atomic


def write_outputs(
    artifact_dir: Path | str,
    *,
    result: PortfolioAnalysisResult,
    status: ModuleStatus,
) -> None:
    target_dir = Path(artifact_dir)
    write_text_atomic(target_dir / "summary.md", build_summary_markdown(result))
    write_json_atomic(target_dir / "result.json", result.model_dump(mode="json"))
    write_json_atomic(target_dir / "status.json", status.model_dump(mode="json"))


def build_summary_markdown(result: PortfolioAnalysisResult) -> str:
    lines = [
        f"# {result.summary.headline}",
        "",
        f"- score: {result.summary.score}",
        f"- risk_level: {result.summary.risk_level}",
        f"- focus_action_count: {result.summary.focus_action_count}",
    ]

    for action in result.actions:
        lines.append(f"- {action['holding_code']}: {action['label']}")

    return "\n".join(lines) + "\n"

from __future__ import annotations

from pathlib import Path

from stock_system.modules.market_analysis.schema import MarketAnalysisResult, ModuleStatus
from stock_system.shared.utils.files import write_json_atomic, write_text_atomic


def write_outputs(
    artifact_dir: Path | str,
    *,
    result: MarketAnalysisResult,
    status: ModuleStatus,
) -> None:
    target_dir = Path(artifact_dir)
    write_text_atomic(target_dir / "summary.md", build_summary_markdown(result))
    write_json_atomic(target_dir / "result.json", result.model_dump(mode="json"))
    write_json_atomic(target_dir / "status.json", status.model_dump(mode="json"))


def build_summary_markdown(result: MarketAnalysisResult) -> str:
    headline = result.summary.headline
    score = result.summary.score
    risk_level = result.summary.risk_level
    lines = [
        f"# {headline}",
        "",
        f"- score: {score}",
        f"- risk_level: {risk_level}",
    ]
    return "\n".join(lines) + "\n"

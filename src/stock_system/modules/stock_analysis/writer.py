from __future__ import annotations

from pathlib import Path

from stock_system.modules.stock_analysis.schema import ModuleStatus, StockAnalysisResult
from stock_system.shared.utils.files import write_json_atomic, write_text_atomic


def write_outputs(
    artifact_dir: Path | str,
    *,
    result: StockAnalysisResult,
    status: ModuleStatus,
) -> None:
    target_dir = Path(artifact_dir)
    write_text_atomic(target_dir / "summary.md", build_summary_markdown(result))
    write_json_atomic(target_dir / "result.json", result.model_dump(mode="json"))
    write_json_atomic(target_dir / "status.json", status.model_dump(mode="json"))


def build_summary_markdown(result: StockAnalysisResult) -> str:
    lines = [
        f"# {result.summary.stock_code} {result.summary.stock_name}",
        "",
        f"- headline: {result.summary.headline}",
        f"- composite_score: {result.summary.composite_score}",
        f"- trigger_price: {result.summary.trigger_price}",
        f"- invalidation_price: {result.summary.invalidation_price}",
        f"- completeness_score: {result.summary.completeness_score}",
    ]
    return "\n".join(lines) + "\n"

from __future__ import annotations

from pathlib import Path

from stock_system.modules.opportunity_analysis.schema import ModuleStatus, OpportunityAnalysisResult
from stock_system.shared.utils.files import write_json_atomic, write_text_atomic


def write_outputs(
    artifact_dir: Path | str,
    *,
    result: OpportunityAnalysisResult,
    status: ModuleStatus,
) -> None:
    target_dir = Path(artifact_dir)
    write_text_atomic(target_dir / "summary.md", build_summary_markdown(result))
    write_json_atomic(target_dir / "result.json", result.model_dump(mode="json"))
    write_json_atomic(target_dir / "status.json", status.model_dump(mode="json"))


def build_summary_markdown(result: OpportunityAnalysisResult) -> str:
    lines = [
        f"# {result.summary.headline}",
        "",
        f"- candidate_count: {result.summary.candidate_count}",
        f"- exclusion_count: {result.summary.exclusion_count}",
        f"- risk_level: {result.summary.risk_level}",
    ]
    for action in result.actions:
        lines.append(f"- {action['stock_code']}: {action['label']}")
    return "\n".join(lines) + "\n"

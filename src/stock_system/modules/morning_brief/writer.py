from __future__ import annotations

from pathlib import Path

from stock_system.modules.morning_brief.schema import ModuleStatus, MorningBriefResult
from stock_system.shared.utils.files import write_json_atomic, write_text_atomic


def write_outputs(
    artifact_dir: Path | str,
    *,
    result: MorningBriefResult,
    status: ModuleStatus,
    markdown: str,
    html_preview: str,
) -> None:
    target_dir = Path(artifact_dir)
    write_text_atomic(target_dir / "brief.md", markdown)
    write_text_atomic(target_dir / "preview.html", html_preview)
    write_json_atomic(target_dir / "result.json", result.model_dump(mode="json"))
    write_json_atomic(target_dir / "status.json", status.model_dump(mode="json"))

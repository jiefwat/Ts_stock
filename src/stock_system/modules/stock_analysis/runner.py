from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from stock_system.modules.stock_analysis.analyzer import analyze_stock
from stock_system.modules.stock_analysis.inputs import load_workspace_snapshot, resolve_runtime_paths
from stock_system.modules.stock_analysis.schema import ModuleStatus, StockAnalysisResult
from stock_system.modules.stock_analysis.writer import write_outputs
from stock_system.shared.utils.time import iso_now


MODULE_NAME = "stock_analysis"


def run_module(
    profile: str,
    base_dir: Path | str,
    *,
    stock_code: str | None = None,
) -> dict[str, object]:
    started_at = iso_now()
    _, module_config, workspace_path, outputs_dir = resolve_runtime_paths(base_dir, profile)

    snapshot = load_workspace_snapshot(workspace_path)
    resolved_stock_code = stock_code or str(module_config["default_stock_code"])
    summary, sections, actions, warnings = analyze_stock(
        snapshot,
        module_config,
        stock_code=resolved_stock_code,
    )

    run_id = f"{resolved_stock_code}-run-{uuid4().hex[:10]}"
    artifact_dir = outputs_dir / MODULE_NAME / run_id
    summary_path = artifact_dir / "summary.md"
    ended_at = iso_now()
    duration_ms = _duration_ms(started_at, ended_at)

    status = ModuleStatus(
        module=MODULE_NAME,
        run_id=run_id,
        status="degraded" if warnings else "success",
        started_at=started_at,
        ended_at=ended_at,
        duration_ms=duration_ms,
        data_freshness=snapshot.trade_date,
    )
    result = StockAnalysisResult(
        module=MODULE_NAME,
        run_id=run_id,
        trade_date=snapshot.trade_date,
        as_of=snapshot.as_of,
        inputs={
            "profile": profile,
            "workspace_snapshot": str(workspace_path),
            "stock_code": resolved_stock_code,
        },
        summary=summary,
        sections=sections,
        actions=actions,
        warnings=warnings,
        artifacts={
            "workspace_snapshot": str(workspace_path),
            "summary_md": str(summary_path),
        },
    )

    write_outputs(artifact_dir, result=result, status=status)

    return {
        "module": MODULE_NAME,
        "run_id": run_id,
        "artifact_dir": str(artifact_dir),
        "status": status.model_dump(mode="json"),
        "result": result.model_dump(mode="json"),
    }


def _duration_ms(started_at: str, ended_at: str) -> int:
    start = datetime.fromisoformat(started_at)
    end = datetime.fromisoformat(ended_at)
    return int((end - start).total_seconds() * 1000)

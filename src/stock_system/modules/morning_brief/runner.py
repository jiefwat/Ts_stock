from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from stock_system.modules.morning_brief.analyzer import build_morning_brief, load_public_result
from stock_system.modules.morning_brief.inputs import resolve_latest_result_path, resolve_runtime_paths
from stock_system.modules.morning_brief.schema import ModuleStatus, MorningBriefResult
from stock_system.modules.morning_brief.writer import write_outputs
from stock_system.shared.utils.time import iso_now


MODULE_NAME = "morning_brief"
REQUIRED_MODULES = ["market_analysis", "portfolio_analysis", "opportunity_analysis"]
OPTIONAL_MODULES = ["stock_analysis"]


def run_module(
    profile: str,
    base_dir: Path | str,
    *,
    mode: str = "generate",
) -> dict[str, object]:
    started_at = iso_now()
    _, _, outputs_dir = resolve_runtime_paths(base_dir, profile)

    module_results: dict[str, dict[str, object]] = {}
    missing_modules: list[str] = []
    trade_date = None
    as_of = None

    for module_name in REQUIRED_MODULES + OPTIONAL_MODULES:
        module_output_dir = outputs_dir / module_name
        try:
            result_path = resolve_latest_result_path(module_output_dir)
        except FileNotFoundError:
            if module_name in REQUIRED_MODULES or module_name in OPTIONAL_MODULES:
                missing_modules.append(module_name)
            continue
        payload = load_public_result(result_path)
        module_results[module_name] = payload
        trade_date = trade_date or str(payload["trade_date"])
        as_of = as_of or str(payload["as_of"])

    if not all(module in module_results for module in REQUIRED_MODULES):
        missing_required = [module for module in REQUIRED_MODULES if module not in module_results]
        raise FileNotFoundError(f"Missing required module outputs for morning_brief: {', '.join(missing_required)}")

    summary, sections, actions, warnings, markdown, html_preview = build_morning_brief(
        module_results,
        missing_modules,
        mode=mode,
    )

    run_id = f"run-{uuid4().hex[:12]}"
    artifact_dir = outputs_dir / MODULE_NAME / run_id
    ended_at = iso_now()
    duration_ms = _duration_ms(started_at, ended_at)
    brief_path = artifact_dir / "brief.md"
    preview_path = artifact_dir / "preview.html"

    status = ModuleStatus(
        module=MODULE_NAME,
        run_id=run_id,
        status="degraded" if warnings else "success",
        started_at=started_at,
        ended_at=ended_at,
        duration_ms=duration_ms,
        data_freshness=trade_date,
    )
    result = MorningBriefResult(
        module=MODULE_NAME,
        run_id=run_id,
        trade_date=trade_date or "",
        as_of=as_of or "",
        inputs={
            "profile": profile,
            "mode": mode,
            "required_modules": REQUIRED_MODULES,
        },
        summary=summary,
        sections=sections,
        actions=actions,
        warnings=warnings,
        artifacts={
            "brief_md": str(brief_path),
            "preview_html": str(preview_path),
        },
    )

    write_outputs(
        artifact_dir,
        result=result,
        status=status,
        markdown=markdown,
        html_preview=html_preview,
    )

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

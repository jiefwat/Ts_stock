from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from stock_system.modules.data_ingestion.analyzer import build_workspace_payload
from stock_system.modules.data_ingestion.inputs import (
    load_holdings_rows,
    load_market_snapshot,
    resolve_runtime_paths,
)
from stock_system.modules.data_ingestion.schema import DataIngestionResult, ModuleStatus
from stock_system.modules.data_ingestion.writer import write_workspace
from stock_system.shared.utils.files import write_json_atomic
from stock_system.shared.utils.time import iso_now


MODULE_NAME = "data_ingestion"


def run_module(profile: str, base_dir: Path | str) -> dict[str, object]:
    started_at = iso_now()
    _, _, market_path, holdings_path, workspace_dir, outputs_dir = resolve_runtime_paths(base_dir, profile)

    raw_market = load_market_snapshot(market_path)
    holdings_rows = load_holdings_rows(holdings_path)
    payload = build_workspace_payload(raw_market, holdings_rows)
    workspace_path = write_workspace(workspace_dir, payload)

    run_id = f"run-{uuid4().hex[:12]}"
    artifact_dir = outputs_dir / MODULE_NAME / run_id
    ended_at = iso_now()
    duration_ms = _duration_ms(started_at, ended_at)

    status = ModuleStatus(
        module=MODULE_NAME,
        run_id=run_id,
        status="success",
        started_at=started_at,
        ended_at=ended_at,
        duration_ms=duration_ms,
        data_freshness=payload["trade_date"],
    )
    result = DataIngestionResult(
        module=MODULE_NAME,
        run_id=run_id,
        trade_date=payload["trade_date"],
        as_of=payload["as_of"],
        inputs={
            "profile": profile,
            "market_snapshot": str(market_path),
            "holdings_snapshot": str(holdings_path),
        },
        summary={
            "holding_count": len(payload["holdings"]),
            "theme_count": len(payload["themes"]),
            "workspace_snapshot": str(workspace_path),
        },
        artifacts={
            "workspace_snapshot": str(workspace_path),
        },
        payload=payload,
    )

    write_json_atomic(artifact_dir / "result.json", result.model_dump(mode="json"))
    write_json_atomic(artifact_dir / "status.json", status.model_dump(mode="json"))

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

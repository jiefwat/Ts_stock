from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from stock_system.orchestrator.state_store import StateStore


def latest_run_dir(base_dir: Path | str, module: str) -> Path:
    resolved_base_dir = Path(base_dir)
    latest_success = StateStore(resolved_base_dir).read_latest_success(module)
    if latest_success is not None:
        artifact_dir = latest_success.get("artifact_dir")
        if artifact_dir:
            return Path(str(artifact_dir))

    module_dir = resolved_base_dir / "data" / "outputs" / module
    candidates = [path for path in module_dir.iterdir() if path.is_dir()]
    if not candidates:
        raise FileNotFoundError(f"No run artifacts found for {module}")
    return max(candidates, key=lambda path: path.stat().st_mtime_ns)


def read_latest_result(base_dir: Path | str, module: str) -> dict[str, Any]:
    return _read_json(latest_run_dir(base_dir, module) / "result.json")


def read_latest_status(base_dir: Path | str, module: str) -> dict[str, Any]:
    latest_success = StateStore(base_dir).read_latest_success(module)
    if latest_success is not None:
        run_id = latest_success.get("run_id")
        if run_id:
            status_path = Path(base_dir) / "state" / module / "runs" / str(run_id) / "status.json"
            if status_path.exists():
                return _read_json(status_path)

    return _read_json(latest_run_dir(base_dir, module) / "status.json")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))

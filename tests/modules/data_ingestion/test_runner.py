from __future__ import annotations

import json
from pathlib import Path


def test_run_module_generates_workspace_snapshot_and_status_artifacts(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module

    result = run_module(profile="local", base_dir=tmp_path)

    workspace_snapshot = tmp_path / "workspace" / "latest-market-snapshot.json"
    artifact_dir = Path(result["artifact_dir"])
    status_path = artifact_dir / "status.json"
    result_path = artifact_dir / "result.json"

    assert workspace_snapshot.exists()
    assert status_path.exists()
    assert result_path.exists()

    status_payload = json.loads(status_path.read_text(encoding="utf-8"))
    assert status_payload["run_id"] == result["status"]["run_id"]
    assert status_payload["status"] == "success"
    assert result["module"] == "data_ingestion"

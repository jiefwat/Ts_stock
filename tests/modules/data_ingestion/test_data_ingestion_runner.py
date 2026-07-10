from __future__ import annotations

import json
from pathlib import Path

from conftest import seed_sample_raw


def test_run_module_generates_config_scoped_artifacts_and_normalized_payload(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module

    seed_sample_raw(tmp_path)

    result = run_module(profile="local", base_dir=tmp_path)

    run_id = result["run_id"]
    workspace_snapshot = tmp_path / "data" / "workspace" / "latest-market-snapshot.json"
    artifact_dir = tmp_path / "data" / "outputs" / "data_ingestion" / run_id
    status_path = artifact_dir / "status.json"
    result_path = artifact_dir / "result.json"

    assert Path(result["artifact_dir"]) == artifact_dir
    assert workspace_snapshot.exists()
    assert status_path.exists()
    assert result_path.exists()

    workspace_payload = json.loads(workspace_snapshot.read_text(encoding="utf-8"))
    assert workspace_payload["trade_date"] == "2026-07-10"
    assert workspace_payload["as_of"] == "2026-07-10T09:31:00+08:00"
    assert workspace_payload["breadth"] == {
        "up": 2100,
        "down": 2900,
        "limit_up": 61,
        "limit_down": 7,
    }
    assert workspace_payload["themes"] == [
        {"name": "机器人", "direction": "up", "heat": 91},
        {"name": "算力", "direction": "up", "heat": 87},
        {"name": "新能源", "direction": "watch", "heat": 78},
    ]
    assert workspace_payload["prices"] == {
        "000001": 10.81,
        "300308": 128.4,
        "603019": 52.6,
        "002594": 248.3,
    }
    assert workspace_payload["holdings"] == [
        {
            "code": "000001",
            "name": "平安银行",
            "shares": 1200,
            "cost_price": 10.25,
            "sector": "银行",
        },
        {
            "code": "300308",
            "name": "中际旭创",
            "shares": 300,
            "cost_price": 118.6,
            "sector": "算力",
        },
    ]

    status_payload = json.loads(status_path.read_text(encoding="utf-8"))
    assert status_payload["run_id"] == run_id
    assert status_payload["status"] == "success"
    assert status_payload["module"] == "data_ingestion"
    assert status_payload["data_freshness"] == "2026-07-10"

    persisted_result = json.loads(result_path.read_text(encoding="utf-8"))
    assert persisted_result["run_id"] == run_id
    assert persisted_result["module"] == "data_ingestion"
    assert persisted_result["payload"] == workspace_payload
    assert persisted_result["artifacts"]["workspace_snapshot"] == str(workspace_snapshot)
    assert persisted_result["inputs"] == {
        "profile": "local",
        "market_snapshot": str(tmp_path / "data" / "raw" / "sample" / "market_snapshot.json"),
        "holdings_snapshot": str(tmp_path / "data" / "raw" / "sample" / "holdings.csv"),
    }

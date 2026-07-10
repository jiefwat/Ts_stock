from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from conftest import seed_sample_raw


def test_workspace_snapshot_contract_is_shared_between_task4_and_task5() -> None:
    from stock_system.modules.data_ingestion.schema import WorkspacePayload
    from stock_system.modules.market_analysis.schema import WorkspaceSnapshot

    assert WorkspacePayload is WorkspaceSnapshot


def test_run_module_generates_market_summary_from_normalized_workspace(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis

    seed_sample_raw(tmp_path)

    run_data_ingestion(profile="local", base_dir=tmp_path)
    result = run_market_analysis(profile="local", base_dir=tmp_path)

    artifact_dir = tmp_path / "data" / "outputs" / "market_analysis" / result["run_id"]
    result_path = artifact_dir / "result.json"
    summary_path = artifact_dir / "summary.md"

    assert Path(result["artifact_dir"]) == artifact_dir
    assert result_path.exists()
    assert summary_path.exists()

    persisted_result = json.loads(result_path.read_text(encoding="utf-8"))
    assert persisted_result["summary"]["headline"] == "市场修复中但分歧加大"
    assert persisted_result["artifacts"]["summary_md"] == str(summary_path)
    summary_text = summary_path.read_text(encoding="utf-8")
    assert "# 市场修复中但分歧加大" in summary_text
    assert "- score: 72" in summary_text
    assert "- risk_level: medium" in summary_text

    breadth_section = next(
        section for section in persisted_result["sections"] if section["key"] == "breadth"
    )
    assert breadth_section["up_count"] == 2100

    themes_section = next(
        section for section in persisted_result["sections"] if section["key"] == "themes"
    )
    assert themes_section["leaders"] == ["机器人", "算力"]
    assert themes_section["laggards"] == ["新能源"]


def test_run_module_fails_fast_when_workspace_snapshot_breaks_task4_contract(tmp_path: Path) -> None:
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis

    workspace_dir = tmp_path / "data" / "workspace"
    workspace_dir.mkdir(parents=True, exist_ok=True)
    (workspace_dir / "latest-market-snapshot.json").write_text(
        json.dumps(
            {
                "trade_date": "2026-07-10",
                "as_of": "2026-07-10T09:31:00+08:00",
                "themes": [{"name": "机器人", "direction": "up", "heat": 91}],
                "prices": {"000001": 10.81},
                "holdings": [],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    with pytest.raises(ValidationError):
        run_market_analysis(profile="local", base_dir=tmp_path)


@pytest.mark.parametrize("missing_field", ["themes", "prices", "holdings"])
def test_run_module_fails_fast_when_workspace_snapshot_omits_required_collections(
    tmp_path: Path,
    missing_field: str,
) -> None:
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis

    workspace_dir = tmp_path / "data" / "workspace"
    workspace_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "trade_date": "2026-07-10",
        "as_of": "2026-07-10T09:31:00+08:00",
        "breadth": {
            "up": 2100,
            "down": 1400,
            "limit_up": 52,
            "limit_down": 7,
        },
        "themes": [{"name": "机器人", "direction": "up", "heat": 91}],
        "prices": {"000001": 10.81},
        "holdings": [],
    }
    payload.pop(missing_field)
    (workspace_dir / "latest-market-snapshot.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(ValidationError):
        run_market_analysis(profile="local", base_dir=tmp_path)

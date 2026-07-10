from __future__ import annotations

import json
from pathlib import Path

from conftest import seed_sample_raw


def test_run_module_generates_market_summary_from_normalized_workspace(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis

    seed_sample_raw(tmp_path)

    run_data_ingestion(profile="local", base_dir=tmp_path)
    result = run_market_analysis(profile="local", base_dir=tmp_path)

    artifact_dir = tmp_path / "data" / "outputs" / "market_analysis" / result["run_id"]
    result_path = artifact_dir / "result.json"

    assert Path(result["artifact_dir"]) == artifact_dir
    assert result_path.exists()

    persisted_result = json.loads(result_path.read_text(encoding="utf-8"))
    assert persisted_result["summary"]["headline"] == "市场修复中但分歧加大"

    breadth_section = next(
        section for section in persisted_result["sections"] if section["key"] == "breadth"
    )
    assert breadth_section["up_count"] == 2100

    themes_section = next(
        section for section in persisted_result["sections"] if section["key"] == "themes"
    )
    assert themes_section["leaders"] == ["机器人", "算力"]
    assert themes_section["laggards"] == ["新能源"]

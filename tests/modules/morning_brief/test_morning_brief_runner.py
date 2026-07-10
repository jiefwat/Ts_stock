from __future__ import annotations

import json
from pathlib import Path

from conftest import seed_sample_raw


def test_morning_brief_generates_preview_and_degrades_when_stock_analysis_missing(
    tmp_path: Path,
) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis
    from stock_system.modules.portfolio_analysis.runner import run_module as run_portfolio_analysis
    from stock_system.modules.opportunity_analysis.runner import run_module as run_opportunity_analysis
    from stock_system.modules.morning_brief.runner import run_module as run_morning_brief

    seed_sample_raw(tmp_path)
    run_data_ingestion(profile="local", base_dir=tmp_path)
    run_market_analysis(profile="local", base_dir=tmp_path)
    run_portfolio_analysis(profile="local", base_dir=tmp_path)
    run_opportunity_analysis(profile="local", base_dir=tmp_path)
    result = run_morning_brief(profile="local", base_dir=tmp_path, mode="dry-run")

    artifact_dir = tmp_path / "data" / "outputs" / "morning_brief" / result["run_id"]
    payload = json.loads((artifact_dir / "result.json").read_text(encoding="utf-8"))
    brief_path = artifact_dir / "brief.md"
    preview_path = artifact_dir / "preview.html"

    assert result["status"]["status"] == "degraded"
    assert payload["summary"]["dry_run_status"] == "ready"
    assert payload["summary"]["missing_data_count"] == 1
    assert payload["warnings"][0]["details"]["module"] == "stock_analysis"
    assert brief_path.exists()
    assert preview_path.exists()
    assert "盘前先看主线" in brief_path.read_text(encoding="utf-8")

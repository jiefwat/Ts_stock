from __future__ import annotations

import json
from pathlib import Path

from conftest import seed_sample_raw


def test_portfolio_analysis_builds_action_first_output(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis
    from stock_system.modules.portfolio_analysis.runner import run_module as run_portfolio_analysis

    seed_sample_raw(tmp_path)
    run_data_ingestion(profile="local", base_dir=tmp_path)
    run_market_analysis(profile="local", base_dir=tmp_path)
    result = run_portfolio_analysis(profile="local", base_dir=tmp_path)

    artifact_dir = tmp_path / "data" / "outputs" / "portfolio_analysis" / result["run_id"]
    result_path = artifact_dir / "result.json"
    summary_path = artifact_dir / "summary.md"

    payload = json.loads(result_path.read_text(encoding="utf-8"))

    assert Path(result["artifact_dir"]) == artifact_dir
    assert result["status"]["status"] == "success"
    assert payload["summary"]["headline"] == "先处理强主线盈利仓，再观察低波仓"
    assert payload["summary"]["score"] == 74
    assert payload["summary"]["focus_action_count"] == 1
    assert payload["actions"][0]["holding_code"] == "300308"
    assert payload["actions"][0]["priority"] == 1
    assert payload["sections"][1]["key"] == "holdings"
    assert payload["sections"][1]["rows"][0]["theme_alignment"] == "leader"
    assert payload["artifacts"]["summary_md"] == str(summary_path)
    assert summary_path.exists()
    assert "300308" in summary_path.read_text(encoding="utf-8")

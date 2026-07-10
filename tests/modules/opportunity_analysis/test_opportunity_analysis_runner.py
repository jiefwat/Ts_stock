from __future__ import annotations

import json
from pathlib import Path

from conftest import seed_sample_raw


def test_opportunity_analysis_builds_ranked_candidates_and_exclusions(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.market_analysis.runner import run_module as run_market_analysis
    from stock_system.modules.opportunity_analysis.runner import run_module as run_opportunity_analysis

    seed_sample_raw(tmp_path)
    run_data_ingestion(profile="local", base_dir=tmp_path)
    run_market_analysis(profile="local", base_dir=tmp_path)
    result = run_opportunity_analysis(profile="local", base_dir=tmp_path)

    artifact_dir = tmp_path / "data" / "outputs" / "opportunity_analysis" / result["run_id"]
    payload = json.loads((artifact_dir / "result.json").read_text(encoding="utf-8"))
    summary_path = artifact_dir / "summary.md"

    assert Path(result["artifact_dir"]) == artifact_dir
    assert payload["summary"]["headline"] == "先看强主线候选，再看非主线反抽观察"
    assert payload["summary"]["candidate_count"] == 2
    assert payload["summary"]["exclusion_count"] == 1
    assert payload["sections"][1]["rows"][0]["code"] == "603019"
    assert payload["sections"][2]["rows"][0]["code"] == "300308"
    assert payload["actions"][0]["href"] == "/stock-analysis?stock_code=603019"
    assert summary_path.exists()
    assert "603019" in summary_path.read_text(encoding="utf-8")

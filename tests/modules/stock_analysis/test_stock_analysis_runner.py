from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import seed_sample_raw


def test_stock_analysis_supports_ad_hoc_single_stock_run(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.stock_analysis.runner import run_module as run_stock_analysis

    seed_sample_raw(tmp_path)
    run_data_ingestion(profile="local", base_dir=tmp_path)
    result = run_stock_analysis(profile="local", base_dir=tmp_path, stock_code="300308")

    artifact_dir = tmp_path / "data" / "outputs" / "stock_analysis" / result["run_id"]
    payload = json.loads((artifact_dir / "result.json").read_text(encoding="utf-8"))
    summary_path = artifact_dir / "summary.md"

    assert Path(result["artifact_dir"]) == artifact_dir
    assert result["status"]["status"] == "success"
    assert payload["summary"]["stock_code"] == "300308"
    assert payload["summary"]["stock_name"] == "中际旭创"
    assert payload["summary"]["composite_score"] == 77
    assert payload["summary"]["completeness_score"] == 100
    assert payload["summary"]["trigger_price"] == 129.5
    assert payload["sections"][1]["key"] == "dimensions"
    assert len(payload["sections"][1]["rows"]) == 6
    assert payload["actions"][0]["href"] == "/portfolio?stock_code=300308"
    assert summary_path.exists()
    assert "300308 中际旭创" in summary_path.read_text(encoding="utf-8")


def test_stock_analysis_rejects_unknown_stock_code(tmp_path: Path) -> None:
    from stock_system.modules.data_ingestion.runner import run_module as run_data_ingestion
    from stock_system.modules.stock_analysis.runner import run_module as run_stock_analysis

    seed_sample_raw(tmp_path)
    run_data_ingestion(profile="local", base_dir=tmp_path)

    with pytest.raises(ValueError, match="Unknown stock code"):
        run_stock_analysis(profile="local", base_dir=tmp_path, stock_code="999999")

from __future__ import annotations

import json
import sys
import types
from pathlib import Path
from typing import Any

import pytest

from conftest import seed_sample_raw, seed_sample_run_outputs
from stock_system.app.api_facade.service import read_latest_result
from stock_system.orchestrator.registry import MODULE_REGISTRY
from stock_system.orchestrator.runner import resolve_runner, run_full_pipeline, run_module, run_pipeline_until
from stock_system.orchestrator.scheduler import FULL_RUN_ORDER, resolve_execution_path
from stock_system.orchestrator.state_store import StateStore


def _module_result(
    *,
    run_id: str,
    status: str,
    artifact_dir: str = "outputs/market_analysis/run-001",
    profile: str = "paper",
) -> dict[str, Any]:
    return {
        "module": "market_analysis",
        "profile": profile,
        "artifact_dir": artifact_dir,
        "status": {
            "run_id": run_id,
            "status": status,
        },
    }


@pytest.mark.parametrize(
    ("module_name", "import_path"),
    [
        (
            "data_ingestion",
            "stock_system.modules.data_ingestion.runner:run_module",
        ),
        (
            "market_analysis",
            "stock_system.modules.market_analysis.runner:run_module",
        ),
        (
            "portfolio_analysis",
            "stock_system.modules.portfolio_analysis.runner:run_module",
        ),
        (
            "stock_analysis",
            "stock_system.modules.stock_analysis.runner:run_module",
        ),
        (
            "opportunity_analysis",
            "stock_system.modules.opportunity_analysis.runner:run_module",
        ),
        (
            "morning_brief",
            "stock_system.modules.morning_brief.runner:run_module",
        ),
    ],
)
def test_module_registry_contains_foundation_modules(module_name: str, import_path: str) -> None:
    assert MODULE_REGISTRY[module_name] == import_path


def test_full_run_order_matches_registry_contract() -> None:
    assert FULL_RUN_ORDER == [
        "data_ingestion",
        "market_analysis",
        "stock_analysis",
        "opportunity_analysis",
        "portfolio_analysis",
        "morning_brief",
    ]


def test_resolve_execution_path_respects_independent_module_dependencies() -> None:
    assert resolve_execution_path("stock_analysis") == ["data_ingestion", "stock_analysis"]
    assert resolve_execution_path("portfolio_analysis") == [
        "data_ingestion",
        "market_analysis",
        "portfolio_analysis",
    ]


def test_state_store_round_trips_latest_success_payload(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    payload = {
        "module": "market_analysis",
        "run_id": "run-001",
        "status": "success",
        "artifact_dir": "outputs/market_analysis/run-001",
    }

    store.write_latest_success("market_analysis", payload)

    assert store.read_latest_success("market_analysis") == payload


def test_state_store_preserves_latest_success_when_failed_rerun_is_recorded(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    payload = {
        "module": "market_analysis",
        "run_id": "run-001",
        "status": "success",
        "artifact_dir": "outputs/market_analysis/run-001",
    }

    store.write_latest_success("market_analysis", payload)
    store.write_run_status(
        "market_analysis",
        "run-002",
        {"module": "market_analysis", "run_id": "run-002", "status": "failed"},
    )

    assert store.read_latest_success("market_analysis") == payload


def test_resolve_runner_imports_callable_from_registry(monkeypatch: pytest.MonkeyPatch) -> None:
    module_name = "stock_system.modules.market_analysis.runner"
    fake_module = types.ModuleType(module_name)

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, Any]:
        return _module_result(run_id="run-001", status="success", profile=profile, artifact_dir=str(base_dir))

    fake_module.run_module = fake_runner
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    assert resolve_runner("market_analysis") is fake_runner


@pytest.mark.parametrize("status", ["success", "degraded"])
def test_run_module_updates_latest_success_for_successful_statuses(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    status: str,
) -> None:
    module_name = "stock_system.modules.market_analysis.runner"
    fake_module = types.ModuleType(module_name)

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, Any]:
        return _module_result(
            run_id=f"run-{status}",
            status=status,
            profile=profile,
            artifact_dir=str(base_dir / f"outputs/market_analysis/run-{status}"),
        )

    fake_module.run_module = fake_runner
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    result = run_module("market_analysis", profile="paper", base_dir=tmp_path)
    latest_success = StateStore(tmp_path).read_latest_success("market_analysis")

    assert result["status"]["status"] == status
    assert latest_success == {
        "module": "market_analysis",
        "run_id": f"run-{status}",
        "status": status,
        "artifact_dir": str(tmp_path / f"outputs/market_analysis/run-{status}"),
    }


def test_run_module_with_top_level_module_and_minimal_nested_status_persists_expected_state(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module_name = "stock_system.modules.market_analysis.runner"
    fake_module = types.ModuleType(module_name)

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, Any]:
        return _module_result(
            run_id="run-001",
            status="success",
            profile=profile,
            artifact_dir=str(base_dir / "outputs/market_analysis/run-001"),
        )

    fake_module.run_module = fake_runner
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    run_module("market_analysis", profile="paper", base_dir=tmp_path)

    status_path = tmp_path / "state" / "market_analysis" / "runs" / "run-001" / "status.json"
    assert json.loads(status_path.read_text(encoding="utf-8")) == {
        "module": "market_analysis",
        "run_id": "run-001",
        "status": "success",
    }


def test_run_module_does_not_replace_latest_success_on_failed_rerun(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module_name = "stock_system.modules.market_analysis.runner"
    fake_module = types.ModuleType(module_name)
    responses = iter(
        [
            _module_result(
                run_id="run-001",
                status="success",
                artifact_dir=str(tmp_path / "outputs/market_analysis/run-001"),
            ),
            _module_result(
                run_id="run-002",
                status="failed",
                artifact_dir=str(tmp_path / "outputs/market_analysis/run-002"),
            ),
        ]
    )

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, Any]:
        return next(responses)

    fake_module.run_module = fake_runner
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    first_result = run_module("market_analysis", profile="paper", base_dir=tmp_path)
    second_result = run_module("market_analysis", profile="paper", base_dir=tmp_path)

    assert first_result["status"]["status"] == "success"
    assert second_result["status"]["status"] == "failed"
    assert StateStore(tmp_path).read_latest_success("market_analysis") == {
        "module": "market_analysis",
        "run_id": "run-001",
        "status": "success",
        "artifact_dir": str(tmp_path / "outputs/market_analysis/run-001"),
    }


def test_run_full_pipeline_executes_foundation_modules(tmp_path: Path) -> None:
    seed_sample_raw(tmp_path)

    records = run_full_pipeline(profile="local", base_dir=tmp_path)

    assert [record["module"] for record in records] == FULL_RUN_ORDER
    assert (tmp_path / "data" / "outputs" / "morning_brief").exists()


def test_run_pipeline_until_executes_upstream_modules(tmp_path: Path) -> None:
    seed_sample_raw(tmp_path)

    records = run_pipeline_until("market_analysis", profile="local", base_dir=tmp_path)

    assert [record["module"] for record in records] == ["data_ingestion", "market_analysis"]


def test_run_pipeline_until_supports_stock_specific_kwargs(tmp_path: Path) -> None:
    seed_sample_raw(tmp_path)

    records = run_pipeline_until(
        "stock_analysis",
        profile="local",
        base_dir=tmp_path,
        stock_code="300308",
    )

    assert [record["module"] for record in records] == ["data_ingestion", "stock_analysis"]
    assert records[-1]["result"]["summary"]["stock_code"] == "300308"


def test_read_latest_result_reads_result_json(tmp_path: Path) -> None:
    seed_sample_run_outputs(tmp_path)

    payload = read_latest_result(tmp_path, "market_analysis")

    assert payload["module"] == "market_analysis"
    assert payload["summary"]["headline"] == "市场修复中但分歧加大"

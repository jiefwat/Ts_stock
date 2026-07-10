from __future__ import annotations

import sys
import types
from pathlib import Path

import pytest

from stock_system.orchestrator.registry import MODULE_REGISTRY
from stock_system.orchestrator.runner import resolve_runner, run_module
from stock_system.orchestrator.scheduler import FULL_RUN_ORDER
from stock_system.orchestrator.state_store import StateStore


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
    ],
)
def test_module_registry_contains_foundation_modules(module_name: str, import_path: str) -> None:
    assert MODULE_REGISTRY[module_name] == import_path


def test_full_run_order_matches_registry_contract() -> None:
    assert FULL_RUN_ORDER == [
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
        "artifacts": {"result": "outputs/market_analysis/run-001/result.json"},
    }

    store.write_latest_success("market_analysis", payload)

    assert store.read_latest_success("market_analysis") == payload


def test_state_store_preserves_latest_success_when_failed_rerun_is_recorded(tmp_path: Path) -> None:
    store = StateStore(tmp_path)
    payload = {"module": "market_analysis", "run_id": "run-001", "status": "success"}

    store.write_latest_success("market_analysis", payload)
    store.write_run_status("market_analysis", "run-002", {"status": "failed"})

    assert store.read_latest_success("market_analysis") == payload


def test_resolve_runner_imports_callable_from_registry(monkeypatch: pytest.MonkeyPatch) -> None:
    module_name = "stock_system.modules.market_analysis.runner"
    fake_module = types.ModuleType(module_name)

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, str]:
        return {"status": "success", "profile": profile, "base_dir": str(base_dir)}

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

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, str]:
        return {
            "module": "market_analysis",
            "run_id": f"run-{status}",
            "status": status,
            "profile": profile,
            "base_dir": str(base_dir),
        }

    fake_module.run_module = fake_runner
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    result = run_module("market_analysis", profile="paper", base_dir=tmp_path)

    assert result["status"] == status
    assert StateStore(tmp_path).read_latest_success("market_analysis") == result


def test_run_module_does_not_replace_latest_success_on_failed_rerun(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module_name = "stock_system.modules.market_analysis.runner"
    fake_module = types.ModuleType(module_name)
    responses = iter(
        [
            {"module": "market_analysis", "run_id": "run-001", "status": "success"},
            {"module": "market_analysis", "run_id": "run-002", "status": "failed"},
        ]
    )

    def fake_runner(*, profile: str, base_dir: Path) -> dict[str, str]:
        return next(responses)

    fake_module.run_module = fake_runner
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    first_result = run_module("market_analysis", profile="paper", base_dir=tmp_path)
    second_result = run_module("market_analysis", profile="paper", base_dir=tmp_path)

    assert first_result["status"] == "success"
    assert second_result["status"] == "failed"
    assert StateStore(tmp_path).read_latest_success("market_analysis") == first_result

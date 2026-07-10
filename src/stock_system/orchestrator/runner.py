from __future__ import annotations

import importlib
import shutil
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from stock_system.config import ROOT
from stock_system.orchestrator.registry import MODULE_REGISTRY
from stock_system.orchestrator.scheduler import FULL_RUN_ORDER
from stock_system.orchestrator.state_store import StateStore


RunnerCallable = Callable[..., dict[str, Any]]
_LATEST_SUCCESS_STATUSES = {"success", "degraded"}


def resolve_runner(module_name: str) -> RunnerCallable:
    import_path = MODULE_REGISTRY[module_name]
    module_path, callable_name = import_path.split(":", maxsplit=1)
    module = importlib.import_module(module_path)
    runner = getattr(module, callable_name)
    return runner


def run_module(module_name: str, profile: str, base_dir: Path | str) -> dict[str, Any]:
    resolved_base_dir = Path(base_dir)
    if module_name == "data_ingestion":
        ensure_sample_raw_present(resolved_base_dir)

    runner = resolve_runner(module_name)
    result = runner(profile=profile, base_dir=resolved_base_dir)

    status_payload = _status_payload(result)
    persisted_status = _persisted_status_payload(result, status_payload)
    run_id = persisted_status.get("run_id")

    store = StateStore(resolved_base_dir)
    if run_id:
        store.write_run_status(module_name, str(run_id), persisted_status)

    if status_payload.get("status") in _LATEST_SUCCESS_STATUSES:
        store.write_latest_success(module_name, _latest_success_pointer(result, persisted_status))

    return result


def run_pipeline_until(module_name: str, profile: str, base_dir: Path | str) -> list[dict[str, Any]]:
    resolved_base_dir = Path(base_dir)
    records: list[dict[str, Any]] = []
    for current_module in _pipeline_prefix(module_name):
        records.append(run_module(current_module, profile=profile, base_dir=resolved_base_dir))
    return records


def run_full_pipeline(profile: str, base_dir: Path | str) -> list[dict[str, Any]]:
    resolved_base_dir = Path(base_dir)
    ensure_sample_raw_present(resolved_base_dir)
    records: list[dict[str, Any]] = []
    for module_name in FULL_RUN_ORDER:
        records.append(run_module(module_name, profile=profile, base_dir=resolved_base_dir))
    return records


def _status_payload(result: Mapping[str, Any]) -> dict[str, Any]:
    status_payload = result.get("status", {})
    if not isinstance(status_payload, Mapping):
        raise TypeError("runner result must include a nested status mapping")
    return dict(status_payload)


def _latest_success_pointer(
    result: Mapping[str, Any],
    status_payload: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "module": result.get("module", status_payload.get("module")),
        "run_id": status_payload.get("run_id"),
        "status": status_payload.get("status"),
        "artifact_dir": result.get("artifact_dir"),
    }


def _persisted_status_payload(
    result: Mapping[str, Any],
    status_payload: Mapping[str, Any],
) -> dict[str, Any]:
    persisted = dict(status_payload)
    persisted.setdefault("module", result.get("module"))
    return persisted


def ensure_sample_raw_present(base_dir: Path | str) -> None:
    resolved_base_dir = Path(base_dir)
    target = resolved_base_dir / "data" / "raw" / "sample"
    if target.exists():
        return

    source = ROOT / "data" / "raw" / "sample"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target, dirs_exist_ok=True)


def _pipeline_prefix(module_name: str) -> list[str]:
    if module_name not in FULL_RUN_ORDER:
        raise KeyError(module_name)
    stop_index = FULL_RUN_ORDER.index(module_name) + 1
    return FULL_RUN_ORDER[:stop_index]

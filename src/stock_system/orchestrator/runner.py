from __future__ import annotations

import importlib
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from stock_system.orchestrator.registry import MODULE_REGISTRY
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

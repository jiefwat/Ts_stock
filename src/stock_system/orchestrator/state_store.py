from __future__ import annotations

from pathlib import Path
from typing import Any

import json

from stock_system.shared.utils.files import write_json_atomic


class StateStore:
    def __init__(self, base_dir: Path | str) -> None:
        self.base_dir = Path(base_dir)

    def read_latest_success(self, module_name: str) -> dict[str, Any] | None:
        path = self._latest_success_path(module_name)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def write_latest_success(self, module_name: str, payload: dict[str, Any]) -> Path:
        path = self._latest_success_path(module_name)
        write_json_atomic(path, payload)
        return path

    def write_run_status(self, module_name: str, run_id: str, payload: dict[str, Any]) -> Path:
        path = self._run_status_path(module_name, run_id)
        write_json_atomic(path, payload)
        return path

    def _latest_success_path(self, module_name: str) -> Path:
        return self.base_dir / "state" / module_name / "latest-success.json"

    def _run_status_path(self, module_name: str, run_id: str) -> Path:
        return self.base_dir / "state" / module_name / "runs" / run_id / "status.json"

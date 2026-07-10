from __future__ import annotations

from pathlib import Path
from typing import Any

from stock_system.shared.utils.files import write_json_atomic


def write_workspace(base_dir: Path | str, payload: dict[str, Any]) -> Path:
    path = Path(base_dir) / "workspace" / "latest-market-snapshot.json"
    write_json_atomic(path, payload)
    return path

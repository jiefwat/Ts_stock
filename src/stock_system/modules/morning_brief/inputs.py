from __future__ import annotations

from pathlib import Path
from typing import Any

from stock_system.config import load_module_config, load_profile_config


MODULE_NAME = "morning_brief"


def resolve_runtime_paths(
    base_dir: Path | str,
    profile: str,
) -> tuple[dict[str, Any], dict[str, Any], Path]:
    profile_config = load_profile_config(profile)
    module_config = load_module_config(MODULE_NAME)
    runtime_base_dir = Path(base_dir)
    outputs_dir = runtime_base_dir / str(profile_config["outputs_dir"])
    return profile_config, module_config, outputs_dir


def resolve_latest_result_path(module_output_dir: Path) -> Path:
    candidates = [
        path / "result.json"
        for path in module_output_dir.iterdir()
        if path.is_dir() and (path / "result.json").exists()
    ]
    if not candidates:
        raise FileNotFoundError(f"No result.json found under {module_output_dir}")
    return max(candidates, key=lambda path: path.stat().st_mtime_ns)

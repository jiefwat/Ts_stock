from __future__ import annotations

from pathlib import Path
from typing import Any

from stock_system.config import load_module_config, load_profile_config
from stock_system.shared.contracts.workspace import WorkspaceSnapshot


MODULE_NAME = "stock_analysis"


def load_workspace_snapshot(path: Path) -> WorkspaceSnapshot:
    return WorkspaceSnapshot.model_validate_json(path.read_text(encoding="utf-8"))


def resolve_runtime_paths(
    base_dir: Path | str,
    profile: str,
) -> tuple[dict[str, Any], dict[str, Any], Path, Path]:
    profile_config = load_profile_config(profile)
    module_config = load_module_config(MODULE_NAME)
    runtime_base_dir = Path(base_dir)
    workspace_dir = runtime_base_dir / str(profile_config["workspace_dir"])
    outputs_dir = runtime_base_dir / str(profile_config["outputs_dir"])
    workspace_path = workspace_dir / str(module_config["workspace_snapshot"])
    return profile_config, module_config, workspace_path, outputs_dir

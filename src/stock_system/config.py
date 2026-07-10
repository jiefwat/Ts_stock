from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[2]


def load_yaml(path: Path | str) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    payload = yaml.safe_load(text)
    if payload is None:
        return {}
    if not isinstance(payload, Mapping):
        raise ValueError(f"YAML at {Path(path)} must be a mapping")
    return dict(payload)


def load_profile_config(profile: str) -> dict[str, Any]:
    return load_yaml(ROOT / "configs" / "profiles" / f"{profile}.yaml")


def load_module_config(module_name: str) -> dict[str, Any]:
    return load_yaml(ROOT / "configs" / "modules" / f"{module_name}.yaml")

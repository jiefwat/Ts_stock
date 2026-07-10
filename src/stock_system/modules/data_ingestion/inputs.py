from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from stock_system.config import ROOT, load_yaml


def load_profile(profile: str) -> dict[str, Any]:
    return load_yaml(ROOT / "configs" / "profiles" / f"{profile}.yaml")


def load_module_config(module_name: str) -> dict[str, Any]:
    return load_yaml(ROOT / "configs" / "modules" / f"{module_name}.yaml")


def load_market_snapshot(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_holdings_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def resolve_raw_inputs(profile: str) -> tuple[dict[str, Any], dict[str, Any], Path, Path]:
    profile_config = load_profile(profile)
    module_config = load_module_config("data_ingestion")
    raw_data_dir = ROOT / profile_config["raw_data_dir"]
    market_path = raw_data_dir / module_config["market_snapshot"]
    holdings_path = raw_data_dir / module_config["holdings_snapshot"]
    return profile_config, module_config, market_path, holdings_path

from __future__ import annotations

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def load_yaml(path: Path | str) -> object:
    text = Path(path).read_text(encoding="utf-8")
    return yaml.safe_load(text)

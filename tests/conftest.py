from __future__ import annotations

import shutil
import sys
from pathlib import Path

import json


SRC = Path(__file__).resolve().parents[1] / "src"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def seed_sample_raw(base_dir: Path) -> Path:
    source = Path(__file__).resolve().parents[1] / "data" / "raw" / "sample"
    target = base_dir / "data" / "raw" / "sample"
    shutil.copytree(source, target, dirs_exist_ok=True)
    return target


def seed_sample_run_outputs(base_dir: Path) -> Path:
    run_dir = base_dir / "data" / "outputs" / "market_analysis" / "sample-run"
    run_dir.mkdir(parents=True, exist_ok=True)

    (run_dir / "result.json").write_text(
        json.dumps(
            {
                "module": "market_analysis",
                "run_id": "sample-run",
                "summary": {
                    "headline": "市场修复中但分歧加大",
                    "score": 72,
                    "risk_level": "medium",
                },
                "sections": [
                    {
                        "key": "breadth",
                        "up_count": 2100,
                        "down_count": 2900,
                        "limit_up": 61,
                        "limit_down": 7,
                    }
                ],
                "actions": [],
                "warnings": [],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (run_dir / "status.json").write_text(
        json.dumps(
            {
                "module": "market_analysis",
                "run_id": "sample-run",
                "status": "success",
                "latest_success_run_id": "sample-run",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return run_dir

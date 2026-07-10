from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from stock_system.orchestrator.runner import run_full_pipeline, run_pipeline_until


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stock-system",
        description="Run modular stock analysis workflows and targeted reruns.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    full_run = subparsers.add_parser(
        "full-run",
        help="Run the full foundation pipeline.",
    )
    full_run.add_argument("--profile", default="local")
    full_run.add_argument("--base-dir", default=".")

    rerun = subparsers.add_parser(
        "rerun-module",
        help="Run a module together with the upstream prerequisites it depends on.",
    )
    rerun.add_argument("module")
    rerun.add_argument("--profile", default="local")
    rerun.add_argument("--base-dir", default=".")
    rerun.add_argument("--stock-code")
    rerun.add_argument("--mode", choices=["generate", "dry-run", "send"])

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    base_dir = Path(args.base_dir).resolve()

    if args.command == "full-run":
        records = run_full_pipeline(profile=args.profile, base_dir=base_dir)
        print(json.dumps({"records": records}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "rerun-module":
        runner_kwargs = {
            key: value
            for key, value in {
                "stock_code": args.stock_code,
                "mode": args.mode,
            }.items()
            if value is not None
        }
        records = run_pipeline_until(
            args.module,
            profile=args.profile,
            base_dir=base_dir,
            **runner_kwargs,
        )
        print(json.dumps({"records": records}, ensure_ascii=False, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

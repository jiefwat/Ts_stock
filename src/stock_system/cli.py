from __future__ import annotations

import argparse
from typing import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="stock-system")
    subparsers = parser.add_subparsers(dest="command")

    full_run = subparsers.add_parser("full-run", help="Run the stock system pipeline")
    full_run.add_argument("--profile", default="local")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "full-run":
        print(f"full-run profile={args.profile}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

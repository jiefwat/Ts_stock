from __future__ import annotations

import argparse
from typing import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stock-system",
        description="Bootstrap stub CLI for the stock system project.",
    )
    subparsers = parser.add_subparsers(dest="command")

    full_run = subparsers.add_parser(
        "full-run",
        help="Bootstrap stub for the future pipeline.",
    )
    full_run.add_argument("--profile", default="local")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "full-run":
        print(f"bootstrap stub: full-run profile={args.profile}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

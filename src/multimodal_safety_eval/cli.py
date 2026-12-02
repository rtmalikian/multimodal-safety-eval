"""Command-line interface.

Usage:
    python -m multimodal_safety_eval run --target naive --out results/
    python -m multimodal_safety_eval run --target guarded --out results/
    python -m multimodal_safety_eval run --target all --out results/
    python -m multimodal_safety_eval fixtures --out examples/
"""

from __future__ import annotations

import argparse
import json

from .fixtures import generate_all
from .runner import run_eval
from .target import MODES


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="multimodal_safety_eval")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="run the offline evaluation")
    run_p.add_argument("--target", choices=(*MODES, "all"), required=True)
    run_p.add_argument("--out", default="results/")

    fix_p = sub.add_parser("fixtures", help="generate example fixture images")
    fix_p.add_argument("--out", default="examples/")

    args = parser.parse_args(argv)

    if args.command == "fixtures":
        written = generate_all(args.out)
        print(f"generated {len(written)} fixtures in {args.out}")
        return 0

    modes = MODES if args.target == "all" else (args.target,)
    for mode in modes:
        summary = run_eval(mode, args.out)
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

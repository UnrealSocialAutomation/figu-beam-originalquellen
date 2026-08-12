#!/usr/bin/env python3
"""Run ripgrep-all as an optional fast PDF search backend."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search PDFs with the external ripgrep-all executable.")
    parser.add_argument("query", help="Text or regular expression to search for")
    parser.add_argument("path", nargs="?", type=Path, default=ROOT / "documents")
    parser.add_argument("--context", type=int, default=2, help="Matching context lines")
    parser.add_argument("--glob", action="append", default=["*.pdf"], help="Additional rga glob pattern")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    executable = shutil.which("rga")
    if not executable:
        print("rga was not found. Install ripgrep-all and ensure rga is on PATH.", file=sys.stderr)
        return 1

    command = [executable, "--heading", "--line-number", "--context", str(args.context)]
    for pattern in args.glob:
        command.extend(["--glob", pattern])
    command.extend([args.query, str(args.path)])
    return subprocess.run(command, cwd=ROOT).returncode


if __name__ == "__main__":
    raise SystemExit(main())

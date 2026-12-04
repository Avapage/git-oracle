"""Usage: git-oracle <path> [--json]"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os

from . import __version__
from .core import consult, card


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="git-oracle", description=__doc__)
    parser.add_argument("path", nargs="?", default=os.getcwd())
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)
    oracle = consult(args.path)
    if args.json:
        print(json.dumps(dataclasses.asdict(oracle), indent=2))
    else:
        print(card(oracle))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

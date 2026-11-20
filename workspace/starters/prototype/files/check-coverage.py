#!/usr/bin/env python3
"""Check that the prototype covers every screen and operation in the schematic.

Usage: check-coverage.py --schematic PATH_OR_URL --coverage coverage.json

coverage.json says what the prototype has: {"screens": ["S-orders", ...],
"operations": ["OP-open", ...]}. The mock API layer's coverage() writes it
from what a walk through the prototype showed and performed, or the
prototype can write it from its route table. The check fails if the
schematic has a screen or operation that coverage.json lacks, or if
coverage.json names one that the schematic doesn't have. Every use case is
in the prototype when this check passes, because the schematic links each
use-case step to a screen or operation.
"""
import argparse
import json
import sys
import urllib.request

import yaml


def read_source(source):
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=15) as response:
            return response.read().decode("utf-8")
    with open(source, encoding="utf-8") as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--schematic", required=True, help="a path or an http(s) URL")
    ap.add_argument("--coverage", required=True)
    args = ap.parse_args()

    schematic = yaml.safe_load(read_source(args.schematic)) or {}
    with open(args.coverage, encoding="utf-8") as f:
        coverage = json.load(f)

    screens = {s["id"] for s in schematic.get("screens") or []}
    operations = {op["id"] for s in schematic.get("screens") or [] for op in s.get("operations") or []}
    have_screens, have_ops = set(coverage.get("screens") or []), set(coverage.get("operations") or [])

    problems = []
    problems += [f"screen {s} isn't in the prototype" for s in sorted(screens - have_screens)]
    problems += [f"operation {o} isn't in the prototype" for o in sorted(operations - have_ops)]
    problems += [f"the prototype has screen {s}, which isn't in the schematic" for s in sorted(have_screens - screens)]
    problems += [f"the prototype has operation {o}, which isn't in the schematic" for o in sorted(have_ops - operations)]
    for p in problems:
        print(f"   ! {p}")
    print(f"   - prototype coverage: {len(problems)} problem(s), {len(screens)} screen(s), {len(operations)} operation(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

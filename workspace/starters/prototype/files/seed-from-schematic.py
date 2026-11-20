#!/usr/bin/env python3
"""Seed the prototype's JSON data stores from the UI schematic.

Usage: seed-from-schematic.py --schematic PATH_OR_URL --out DIR [--rows N]

The schematic is read from the architecture documentation, never from a hand
copy: give a URL on the raw endpoint, such as
http://architecting-toolkit-raw:8001/ui/schematic.yaml, or a path in a
checkout of the architecture repository. The script writes:

  DIR/schematic.json         the schematic as JSON, for the prototype's
                             navigation and mock API layer
  DIR/data/<Entity>.json     N sample rows (default 3) for each entity, each
                             with an id and every field that a screen shows
                             for that entity

The sample values are invented and deterministic, so a rerun gives the same
files. Needs PyYAML.
"""
import argparse
import json
import os
import sys
import urllib.request

import yaml


def read_source(source):
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=15) as response:
            return response.read().decode("utf-8")
    with open(source, encoding="utf-8") as f:
        return f.read()


def entity_fields(schematic):
    """For each entity, the fields that screens show, in the order first seen."""
    fields = {e["name"]: [] for e in schematic.get("entities") or []}
    for screen in schematic.get("screens") or []:
        for shown in screen.get("shows") or []:
            known = fields.setdefault(shown["entity"], [])
            for field in shown.get("fields") or []:
                if field not in known:
                    known.append(field)
    return fields


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--schematic", required=True, help="a path or an http(s) URL")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rows", type=int, default=3)
    args = ap.parse_args()

    schematic = yaml.safe_load(read_source(args.schematic)) or {}
    write_json(os.path.join(args.out, "schematic.json"), schematic)
    fields = entity_fields(schematic)
    for entity, names in fields.items():
        rows = []
        for n in range(1, args.rows + 1):
            row = {"id": str(n)}
            for name in names:
                if name != "id":
                    row[name] = f"{name} {n}"
            rows.append(row)
        write_json(os.path.join(args.out, "data", f"{entity}.json"), rows)
    print(f"   - schematic.json and {len(fields)} entity file(s) in {args.out}")


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check that a branch changes only the files its spec allows.

Usage: check-allowed-paths.py [--base REF] [--head REF] [--spec PATH] [--config FILE]

Compares the files changed on the branch with the `paths` in the spec's
front matter, plus the spec file itself and `always_allowed` in
verify.config.yaml. Exit status is 1 if any other file is changed.
"""
import argparse
import sys

import speclib


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--spec")
    ap.add_argument("--config")
    args = ap.parse_args()
    config = speclib.load_config(args.config)
    base = args.base or config["base"]
    spec = speclib.find_spec(config, base, args.head, args.spec)
    paths = speclib.front_matter(speclib.show(args.head, spec)).get("paths") or []
    allowed = [*paths, *config["always_allowed"], spec]
    files = speclib.changed_files(base, args.head)
    problems = [f"{f} isn't in the spec's paths" for f in files if not speclib.matches_any(f, allowed)]
    sys.exit(speclib.report("allowed paths", problems, f"{len(files)} file(s) changed"))


if __name__ == "__main__":
    main()

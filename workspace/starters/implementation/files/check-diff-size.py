#!/usr/bin/env python3
"""Check that a branch stays within the diff size limit.

Usage: check-diff-size.py [--base REF] [--head REF] [--config FILE]

Counts the added and deleted lines in the files that match
`implementation_code` in verify.config.yaml, and fails if the total is over
`diff_size_limit`. Tests, specs and documentation aren't counted unless the
patterns include them.
"""
import argparse
import sys

import speclib


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--spec", help="accepted so that every check takes the same arguments; not used")
    ap.add_argument("--config")
    args = ap.parse_args()
    config = speclib.load_config(args.config)
    base = args.base or config["base"]
    total = 0
    for line in speclib.git("diff", "--numstat", f"{base}...{args.head}").splitlines():
        added, deleted, path = line.split("\t", 2)
        if added == "-" or not speclib.matches_any(path, config["implementation_code"]):
            continue
        total += int(added) + int(deleted)
    limit = config["diff_size_limit"]
    problems = [f"{total} changed lines of implementation code, over the limit of {limit}"] if total > limit else []
    sys.exit(speclib.report("diff size", problems, f"{total} of {limit} lines"))


if __name__ == "__main__":
    main()

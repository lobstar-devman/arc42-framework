#!/usr/bin/env python3
"""Check that nothing touches the spec or its tests after the coder starts.

Usage: check-history.py [--base REF] [--head REF] [--spec PATH] [--config FILE]

A task uses one branch: the test writer's commits first, then the coder's
on top. A commit says which role made it with a trailer, `Role: test-writer`
or `Role: coder` (the trailer name is `role_trailer` in
verify.config.yaml). The first commit with `Role: coder` starts the coder's
work. From that commit on, no commit may change the spec file, or a test
file that the earlier commits changed (files under `test_paths`).
"""
import argparse
import sys

import speclib


def commits(base, head):
    out = speclib.git("rev-list", "--reverse", f"{base}..{head}")
    return [c for c in out.splitlines() if c]


def role(commit, trailer):
    out = speclib.git("log", "-1", f"--format=%(trailers:key={trailer},valueonly)", commit)
    return out.strip().lower()


def files(commit):
    return [f for f in speclib.git("show", "--name-only", "--format=", commit).splitlines() if f]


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
    protected = {spec}
    coder_started = False
    problems = []
    seen = 0
    for commit in commits(base, args.head):
        seen += 1
        if not coder_started and role(commit, config["role_trailer"]) == "coder":
            coder_started = True
        changed = files(commit)
        if coder_started:
            for f in changed:
                if f in protected:
                    problems.append(f"commit {commit[:8]} changes {f} after the coder's first commit")
        else:
            protected.update(f for f in changed if speclib.matches_any(f, config["test_paths"]))
    detail = f"{seen} commit(s), coder {'started' if coder_started else 'not started'}"
    sys.exit(speclib.report("history", problems, detail))


if __name__ == "__main__":
    main()

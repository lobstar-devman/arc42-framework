#!/usr/bin/env python3
"""Check that a branch changes one module only.

Usage: check-one-module.py [--base REF] [--head REF] [--spec PATH] [--config FILE]

Sorts the files changed on the branch into the modules listed in
verify.config.yaml. Files under `shared` and `always_allowed`, and the spec
file, belong to no module. The check fails if the branch changes more than
one module, if a file belongs to no module, or if the module isn't the one
named in the spec's front matter.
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
    module = speclib.front_matter(speclib.show(args.head, spec)).get("module")
    problems = []
    if not config["modules"]:
        sys.exit(speclib.report("one module", ["no modules are configured in verify.config.yaml"]))
    exempt = [*config["shared"], *config["always_allowed"], spec]
    owners = {}
    for f in speclib.changed_files(base, args.head):
        if speclib.matches_any(f, exempt):
            continue
        names = [m["name"] for m in config["modules"] if speclib.matches_any(f, m["paths"])]
        if not names:
            problems.append(f"{f} belongs to no module")
        for name in names:
            owners.setdefault(name, []).append(f)
    if len(owners) > 1:
        problems.append("the branch changes more than one module: " + ", ".join(sorted(owners)))
    elif owners and module not in owners:
        problems.append(f"the branch changes {next(iter(owners))}, but the spec's module is {module}")
    sys.exit(speclib.report("one module", problems, ", ".join(sorted(owners)) or "no module files"))


if __name__ == "__main__":
    main()

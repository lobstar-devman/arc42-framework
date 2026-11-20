#!/usr/bin/env python3
"""Lint a task spec before it is sent to the test writer.

Usage: lint-spec.py SPEC.md [--implementation DIR] [--config FILE]

The architect runs this in the toolkit container, with the implementation
repository mounted read-only, so the checks need no host tooling:

  docker compose run --rm -v <path to implementation>:/implementation:ro \\
      architecting-toolkit python3 scripts/lint-spec.py /implementation/specs/SPEC-1-x.md \\
      --implementation /implementation

It checks:
  - the front matter against specs/spec.schema.json, and that the file name
    starts with the spec's id;
  - that the body has the nine sections, in order, each with content;
  - that each design reference resolves: an id (US-3.2, UC-4.2, A-clerk,
    S-orders, OP-open, ADR-012, QS-33) or a path in the architecture
    workspace, with an optional #anchor;
  - that each quality scenario exists in chapter 10 or Delivery Quality
    Requirements, and each revised spec is in the same folder;
  - with --implementation: that each path exists, or is new under a folder
    that exists;
  - with modules in specs/lint.config.yaml: that the paths belong to the
    spec's one module, or to a shared prefix.

It warns, without failing, when the existing files that the paths name
already total more lines than the diff size limit, since a task that
rewrote them couldn't fit in one pull request. It prints the spec's hash,
which names the spec in a handoff. Exit status is 1 if any check fails.
"""
import argparse
import glob
import hashlib
import importlib.util
import json
import os
import re
import sys

import yaml

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None
from markdown.extensions.toc import slugify

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SECTIONS = [
    "Goal",
    "Design references",
    "Decisions already made",
    "Interface",
    "Behaviour",
    "Invariants",
    "Non-goals",
    "Examples",
    "Done when",
]


def read_text(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def split_spec(text):
    """Return (front matter dict or None, body)."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, text
    data = yaml.safe_load(text[4:end])
    return (data if isinstance(data, dict) else {}), text[end + 5 :]


def load_requirements():
    """Reuse the requirements loaders of check-requirement-links.py."""
    path = os.path.join(ROOT, "scripts", "check-requirement-links.py")
    spec = importlib.util.spec_from_file_location("check_requirement_links", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    checker = module.Checker("design")
    actors = checker.load_actors()
    clauses = checker.load_stories(actors)
    parts, _ = checker.load_use_cases(actors, clauses)
    return actors, set(clauses), set(parts), {p.split(".")[0] for p in parts}


def schematic_ids():
    path = os.path.join(ROOT, "ui", "schematic.yaml")
    ids = set()
    if os.path.exists(path):
        data = yaml.safe_load(read_text(path)) or {}
        for screen in data.get("screens") or []:
            ids.add(screen["id"])
            ids.update(op["id"] for op in screen.get("operations") or [])
    return ids


def adr_ids():
    ids = set()
    for name in ("decisions/index.md", "delivery/decisions.md"):
        path = os.path.join(ROOT, "docs", name)
        if os.path.exists(path):
            ids.update(re.findall(r"^### (ADR-\d+):", read_text(path), re.M))
    return ids


def qs_ids():
    ids = set()
    for name in ("arc42/10-quality-requirements.md", "delivery/quality.md"):
        path = os.path.join(ROOT, "docs", name)
        if os.path.exists(path):
            ids.update(re.findall(r"^\|\s*(QS-\d+)\s*\|", read_text(path), re.M))
    return ids


def anchors(path):
    """The heading anchors of a Markdown file, as MkDocs makes them."""
    found = set()
    for heading in re.findall(r"^#{1,6}\s+(.*?)\s*#*\s*$", read_text(path), re.M):
        heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        heading = re.sub(r"[`*_]", "", heading)
        found.add(slugify(heading, "-"))
    return found


def glob_prefix(path):
    cuts = [i for i in (path.find("*"), path.find("?"), path.find("[")) if i >= 0]
    return path[: min(cuts)] if cuts else path


class Linter:
    def __init__(self, spec_path, implementation, config):
        self.spec_path = spec_path
        self.implementation = implementation
        self.config = config
        self.problems = []
        self.warnings = []

    def problem(self, message):
        self.problems.append(message)

    def check_front_matter(self, fm):
        if fm is None:
            self.problem("no YAML front matter")
            return False
        schema_path = os.path.join(ROOT, "specs", "spec.schema.json")
        if not jsonschema:
            self.problem("the jsonschema package isn't installed, so the schema can't be checked")
            return False
        schema = json.loads(read_text(schema_path))
        errors = sorted(jsonschema.Draft7Validator(schema).iter_errors(fm), key=lambda e: list(e.path))
        for error in errors:
            where = "/".join(str(p) for p in error.path) or "(front matter)"
            self.problem(f"front matter {where}: {error.message}")
        if not errors:
            stem = os.path.basename(self.spec_path)
            sid = fm["id"]
            if not (stem == f"{sid}.md" or stem.startswith(f"{sid}-")):
                self.problem(f"file name {stem} should start with {sid}")
        return not errors

    def check_body(self, body):
        text = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), body, flags=re.S)
        headings = [(m.group(1).strip(), m.start(), m.end()) for m in re.finditer(r"^## (.+)$", text, re.M)]
        names = [h[0] for h in headings]
        if names != SECTIONS:
            self.problem("the sections should be, in order: " + ", ".join(SECTIONS) + "; found: " + (", ".join(names) or "none"))
            return
        for i, (name, _, end) in enumerate(headings):
            nxt = headings[i + 1][1] if i + 1 < len(headings) else len(text)
            if not text[end:nxt].strip():
                self.problem(f"section {name} is empty")

    def resolve_refs(self, refs):
        actors, clauses, parts, ucs = load_requirements()
        stories = {c.split(".")[0] for c in clauses}
        screens = schematic_ids()
        adrs = adr_ids()
        qss = qs_ids()
        for ref in refs:
            target, _, frag = ref.partition("#")
            if re.fullmatch(r"A-[a-z0-9-]+", ref):
                ok = ref in actors
            elif re.fullmatch(r"US-\d+", ref):
                ok = ref in stories
            elif re.fullmatch(r"US-\d+\.\d+", ref):
                ok = ref in clauses
            elif re.fullmatch(r"UC-\d+", ref):
                ok = ref in ucs
            elif re.fullmatch(r"UC-\d+\.\d+[a-z]?", ref):
                ok = ref in parts
            elif re.fullmatch(r"(S|OP)-[a-z0-9-]+", ref):
                ok = ref in screens
            elif re.fullmatch(r"ADR-\d+", ref):
                ok = ref in adrs
            elif re.fullmatch(r"QS-\d+", ref):
                ok = ref in qss
            elif "/" in target or "." in target:
                path = os.path.join(ROOT, target)
                ok = os.path.isfile(path)
                if ok and frag:
                    ok = target.endswith(".md") and frag in anchors(path)
                    if not ok:
                        self.problem(f"design reference {ref}: no such heading in {target}")
                        continue
            else:
                self.problem(f"design reference {ref} is neither an id nor a path")
                continue
            if not ok:
                self.problem(f"design reference {ref} doesn't resolve")

    def check_scenarios_and_revises(self, fm):
        known = qs_ids()
        for qs in fm["quality_scenarios"]:
            if qs not in known:
                self.problem(f"quality scenario {qs} isn't in chapter 10 or Delivery Quality Requirements")
        folder = os.path.dirname(os.path.abspath(self.spec_path))
        for rev in fm["revises"]:
            if rev == fm["id"]:
                self.problem(f"revises {rev}, which is this spec")
            elif not glob.glob(os.path.join(folder, f"{rev}.md")) and not glob.glob(os.path.join(folder, f"{rev}-*.md")):
                self.problem(f"revises {rev}, which isn't in {folder}")

    def check_paths(self, fm):
        paths = fm["paths"]
        modules = self.config.get("modules") or []
        shared = self.config.get("shared") or []

        if self.implementation:
            total = 0
            for path in paths:
                pre = glob_prefix(path)
                if pre != path:  # a glob: its folder must exist
                    folder = pre.rstrip("/") if pre.endswith("/") else os.path.dirname(pre)
                    if folder and not os.path.isdir(os.path.join(self.implementation, folder)):
                        self.problem(f"path {path}: folder {folder} doesn't exist in the implementation")
                    continue
                full = os.path.join(self.implementation, path)
                if os.path.isfile(full):
                    total += len(read_text(full).splitlines())
                elif os.path.isdir(full):
                    continue
                elif not os.path.isdir(os.path.dirname(full)):
                    self.problem(f"path {path}: neither exists nor is new under a folder that exists")
            limit = self.config.get("diff_size_limit")
            if limit and total > limit:
                self.warnings.append(
                    f"the existing files in paths total {total} lines, over the diff size limit of {limit}: "
                    "check that the task changes only part of them, or split it"
                )
        else:
            self.warnings.append("paths not checked against the implementation: pass --implementation")

        if not modules:
            self.warnings.append("modules aren't configured in specs/lint.config.yaml, so the one-module rule isn't checked")
            return
        names = {m["name"] for m in modules}
        if fm["module"] not in names:
            self.problem(f"module {fm['module']} isn't in specs/lint.config.yaml")
        owners = set()
        for path in paths:
            pre = glob_prefix(path)
            owning = {
                m["name"]
                for m in modules
                for root in m["paths"]
                if pre.startswith(root) or (pre and root.startswith(pre))
            }
            if owning:
                owners |= owning
            elif not any(pre.startswith(s) for s in shared):
                self.problem(f"path {path} belongs to no module and isn't a shared path")
        if len(owners) > 1:
            self.problem("the paths span more than one module: " + ", ".join(sorted(owners)))
        elif owners and fm["module"] not in owners and fm["module"] in names:
            self.problem(f"the paths belong to {sorted(owners)[0]}, not to the spec's module {fm['module']}")

    def run(self):
        text = read_text(self.spec_path)
        fm, body = split_spec(text)
        if self.check_front_matter(fm):
            self.check_scenarios_and_revises(fm)
            self.resolve_refs(fm["design_refs"])
            self.check_paths(fm)
        self.check_body(body)
        return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--implementation", help="the implementation repository's folder, to check paths against")
    ap.add_argument("--config", default=os.path.join(ROOT, "specs", "lint.config.yaml"))
    args = ap.parse_args()
    config = yaml.safe_load(read_text(args.config)) if os.path.exists(args.config) else {}
    linter = Linter(args.spec, args.implementation, config or {})
    digest = linter.run()
    for w in linter.warnings:
        print(f"   ? {w}")
    for p in linter.problems:
        print(f"   ! {p}")
    print(f"   - {os.path.basename(args.spec)}: {len(linter.problems)} problem(s), spec hash sha256:{digest}")
    sys.exit(1 if linter.problems else 0)


if __name__ == "__main__":
    main()

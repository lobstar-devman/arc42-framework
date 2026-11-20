#!/usr/bin/env python3
"""Check the links between requirements documents, the UI schematic and the design.

The links run from a story clause, to a use-case step or extension, to a
screen or operation in ui/schematic.yaml. Each record is a Markdown file with
YAML front matter, so this script reads ids and links without parsing prose.

What it checks depends on the phase (docs/delivery/phases.md):

  design        the requirements documents: front matter, ids, actors, and
                that every story clause is cited by a use-case step or
                extension
  prototype     adds the UI schematic: its schema, that every use-case step
                and extension has a screen or operation, that every screen
                and operation cites a step, entities and building blocks,
                and that every screen can be reached from the start
  development   adds that each create, update, delete or run operation names
                an API operation that exists (staging and production check
                the same)

The phase comes from `--phase`, or from the `current_phase` front matter of
docs/delivery/phases.md, or defaults to design. Exit status is 1 if any
problem is found, unless --report-only is given, as generate-docs.sh does so
that the docs still build while a phase is in progress.
"""
import argparse
import glob
import json
import os
import re
import sys

import yaml

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

PHASES = ["design", "prototype", "development", "staging", "production"]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

RE_ACTOR = re.compile(r"^A-[a-z0-9-]+$")
RE_STORY = re.compile(r"^US-(\d+)$")
RE_CLAUSE = re.compile(r"^US-(\d+)\.\d+$")
RE_UC = re.compile(r"^UC-(\d+)$")
RE_STEP = re.compile(r"^UC-(\d+)\.(\d+)$")
RE_EXT = re.compile(r"^UC-(\d+)\.(\d+)[a-z]$")


def read_text(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def front_matter(path):
    """The YAML front matter of a Markdown file as a dict, or None if it has none."""
    text = read_text(path).replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else {}


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


class Checker:
    def __init__(self, phase):
        self.phase = phase
        self.problems = []

    def problem(self, where, message):
        self.problems.append(f"{where}: {message}")

    def reached(self, phase):
        return PHASES.index(self.phase) >= PHASES.index(phase)

    # ---- requirements documents ------------------------------------------

    def load_actors(self):
        path = os.path.join(ROOT, "docs", "requirements", "actors.md")
        actors = set()
        if not os.path.exists(path):
            return actors
        fm = front_matter(path)
        if fm is None:
            self.problem(rel(path), "no YAML front matter")
            return actors
        for item in fm.get("actors") or []:
            aid = item.get("id") if isinstance(item, dict) else None
            if not isinstance(aid, str) or not RE_ACTOR.match(aid):
                self.problem(rel(path), f"actor id {aid!r} doesn't match A-<name>")
                continue
            if aid in actors:
                self.problem(rel(path), f"duplicate actor id {aid}")
            actors.add(aid)
            for key in ("name", "organisation"):
                if not item.get(key):
                    self.problem(rel(path), f"actor {aid} has no {key}")
        return actors

    def record_files(self, folder):
        pattern = os.path.join(ROOT, "docs", "requirements", folder, "*.md")
        return sorted(p for p in glob.glob(pattern) if os.path.basename(p) != "index.md")

    def load_stories(self, actors):
        clauses = {}  # clause id -> story id
        for path in self.record_files("stories"):
            where = rel(path)
            fm = front_matter(path)
            if fm is None:
                self.problem(where, "no YAML front matter")
                continue
            sid = fm.get("id")
            m = RE_STORY.match(sid) if isinstance(sid, str) else None
            if not m:
                self.problem(where, f"story id {sid!r} doesn't match US-<N>")
                continue
            if os.path.basename(path) != f"{sid}.md":
                self.problem(where, f"file name should be {sid}.md")
            for aid in fm.get("actors") or []:
                if aid not in actors:
                    self.problem(where, f"names actor {aid}, which isn't in actors.md")
            if not fm.get("actors"):
                self.problem(where, "names no actors")
            for clause in fm.get("clauses") or []:
                cid = clause.get("id") if isinstance(clause, dict) else None
                cm = RE_CLAUSE.match(cid) if isinstance(cid, str) else None
                if not cm or cm.group(1) != m.group(1):
                    self.problem(where, f"clause id {cid!r} doesn't match {sid}.<n>")
                    continue
                if cid in clauses:
                    self.problem(where, f"duplicate clause id {cid}")
                clauses[cid] = sid
            if not fm.get("clauses"):
                self.problem(where, "has no clauses")
        return clauses

    def load_use_cases(self, actors, clauses):
        """Return {step or extension id: file} and the set of cited clause ids."""
        parts = {}
        cited = set()
        for path in self.record_files("use-cases"):
            where = rel(path)
            fm = front_matter(path)
            if fm is None:
                self.problem(where, "no YAML front matter")
                continue
            uid = fm.get("id")
            m = RE_UC.match(uid) if isinstance(uid, str) else None
            if not m:
                self.problem(where, f"use case id {uid!r} doesn't match UC-<N>")
                continue
            if os.path.basename(path) != f"{uid}.md":
                self.problem(where, f"file name should be {uid}.md")
            named = [fm.get("primary_actor")] + list(fm.get("other_actors") or [])
            if not fm.get("primary_actor"):
                self.problem(where, "has no primary_actor")
            for aid in [a for a in named if a]:
                if aid not in actors:
                    self.problem(where, f"names actor {aid}, which isn't in actors.md")
            steps = set()
            for step in fm.get("steps") or []:
                sid = step.get("id") if isinstance(step, dict) else None
                sm = RE_STEP.match(sid) if isinstance(sid, str) else None
                if not sm or sm.group(1) != m.group(1):
                    self.problem(where, f"step id {sid!r} doesn't match {uid}.<n>")
                    continue
                if sid in parts:
                    self.problem(where, f"duplicate id {sid}")
                steps.add(sid)
                parts[sid] = path
                self.cite(where, sid, step.get("serves"), clauses, cited)
            if not fm.get("steps"):
                self.problem(where, "has no steps")
            for ext in fm.get("extensions") or []:
                eid = ext.get("id") if isinstance(ext, dict) else None
                em = RE_EXT.match(eid) if isinstance(eid, str) else None
                if not em or em.group(1) != m.group(1):
                    self.problem(where, f"extension id {eid!r} doesn't match {uid}.<n><letter>")
                    continue
                if eid in parts:
                    self.problem(where, f"duplicate id {eid}")
                if ext.get("at") not in steps:
                    self.problem(where, f"extension {eid} is at {ext.get('at')!r}, which isn't a step of {uid}")
                parts[eid] = path
                self.cite(where, eid, ext.get("serves"), clauses, cited)
        return parts, cited

    def cite(self, where, item, serves, clauses, cited):
        if not serves:
            self.problem(where, f"{item} serves no story clause")
            return
        for cid in serves:
            if cid not in clauses:
                self.problem(where, f"{item} cites {cid}, which doesn't exist")
            cited.add(cid)

    # ---- UI schematic ----------------------------------------------------

    def domain_entities(self):
        """Entity names in the Mermaid erDiagram files, lower-cased."""
        names = set()
        for path in glob.glob(os.path.join(ROOT, "data-model", "*.mmd")):
            text = read_text(path)
            names.update(re.findall(r"^\s*([A-Za-z_][\w-]*)\s*\{", text, re.M))
            for left, right in re.findall(
                r"^\s*([A-Za-z_][\w-]*)\s+[|}][o|](?:--|\.\.)[o|][|{]\s*([A-Za-z_][\w-]*)", text, re.M
            ):
                names.update((left, right))
        return {n.lower() for n in names}

    def building_blocks_known(self):
        text = ""
        for name in (os.path.join("docs", "arc42", "05-building-block-view.md"),
                     os.path.join("architecture", "workspace.dsl")):
            path = os.path.join(ROOT, name)
            if os.path.exists(path):
                text += read_text(path) + "\n"
        return text

    def api_operation_ids(self):
        ids = set()
        for path in glob.glob(os.path.join(ROOT, "apis", "*.openapi.yaml")):
            spec = yaml.safe_load(read_text(path)) or {}
            for methods in (spec.get("paths") or {}).values():
                for op in (methods or {}).values():
                    if isinstance(op, dict) and op.get("operationId"):
                        ids.add(op["operationId"])
        return ids

    def check_schematic(self, parts):
        path = os.path.join(ROOT, "ui", "schematic.yaml")
        schema_path = os.path.join(ROOT, "ui", "schematic.schema.json")
        where = rel(path)
        if not os.path.exists(path):
            return
        data = yaml.safe_load(read_text(path)) or {}
        if jsonschema and os.path.exists(schema_path):
            schema = json.loads(read_text(schema_path))
            for error in sorted(jsonschema.Draft7Validator(schema).iter_errors(data), key=lambda e: list(e.path)):
                loc = "/".join(str(p) for p in error.path) or "(top level)"
                self.problem(where, f"{loc}: {error.message}")
            if self.problems and any(p.startswith(where) for p in self.problems):
                return  # the checks below assume a valid shape
        elif not jsonschema:
            self.problem(where, "the jsonschema package isn't installed, so the schema can't be checked")

        entities = {e["name"]: e for e in data.get("entities") or []}
        screens = data.get("screens") or []
        ids = [s["id"] for s in screens]
        for dup in sorted({i for i in ids if ids.count(i) > 1}):
            self.problem(where, f"duplicate screen id {dup}")
        screen_ids = set(ids)
        if screens and data.get("start") not in screen_ids:
            self.problem(where, f"start {data.get('start')!r} isn't a screen")

        domain = self.domain_entities()
        blocks_text = self.building_blocks_known()
        for name, entity in entities.items():
            if domain and name.lower() not in domain:
                self.problem(where, f"entity {name} isn't in the domain model (data-model/*.mmd)")
            if not domain:
                self.problem(where, f"entity {name} can't be checked: there is no domain model in data-model/*.mmd")
            if entity["building_block"] not in blocks_text:
                self.problem(where, f"building block {entity['building_block']} for {name} isn't named in chapter 5 or architecture/workspace.dsl")

        served = set()
        op_ids = []
        graph = {}
        api_ids = self.api_operation_ids() if self.reached("prototype") else set()
        for screen in screens:
            graph[screen["id"]] = set()
            for ref in screen["use_cases"]:
                served.add(ref)
                if ref not in parts:
                    self.problem(where, f"screen {screen['id']} cites {ref}, which isn't a use-case step or extension")
            for shown in screen.get("shows") or []:
                if shown["entity"] not in entities:
                    self.problem(where, f"screen {screen['id']} shows {shown['entity']}, which isn't in entities")
            for op in screen.get("operations") or []:
                op_ids.append(op["id"])
                for ref in op["use_cases"]:
                    served.add(ref)
                    if ref not in parts:
                        self.problem(where, f"operation {op['id']} cites {ref}, which isn't a use-case step or extension")
                if op.get("acts_on") and op["acts_on"] not in entities:
                    self.problem(where, f"operation {op['id']} acts on {op['acts_on']}, which isn't in entities")
                if op["kind"] != "navigate" and not op.get("acts_on"):
                    self.problem(where, f"operation {op['id']} ({op['kind']}) acts on no entity")
                target = op.get("goes_to")
                if target:
                    if target not in screen_ids:
                        self.problem(where, f"operation {op['id']} goes to {target}, which isn't a screen")
                    else:
                        graph[screen["id"]].add(target)
                if op["kind"] == "navigate" and not target:
                    self.problem(where, f"navigate operation {op['id']} has no goes_to")
                api = op.get("api_operation")
                if api and api not in api_ids:
                    self.problem(where, f"operation {op['id']} names API operation {api}, which isn't in apis/*.openapi.yaml")
                if self.reached("development") and op["kind"] != "navigate" and not api:
                    self.problem(where, f"operation {op['id']} ({op['kind']}) has no api_operation")
        for dup in sorted({i for i in op_ids if op_ids.count(i) > 1}):
            self.problem(where, f"duplicate operation id {dup}")

        for part, file in sorted(parts.items()):
            if part not in served:
                self.problem(rel(file), f"{part} has no screen or operation")

        if screens and data.get("start") in screen_ids:
            seen, todo = set(), [data["start"]]
            while todo:
                cur = todo.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                todo.extend(graph.get(cur, ()))
            for sid in sorted(screen_ids - seen):
                self.problem(where, f"screen {sid} can't be reached from {data['start']}")

    # ---- run -------------------------------------------------------------

    def run(self):
        actors = self.load_actors()
        clauses = self.load_stories(actors)
        parts, cited = self.load_use_cases(actors, clauses)
        for cid in sorted(set(clauses) - cited):
            self.problem(f"docs/requirements/stories/{clauses[cid]}.md", f"clause {cid} isn't cited by any use-case step or extension")
        if self.reached("prototype"):
            self.check_schematic(parts)
        return self.problems


def current_phase():
    path = os.path.join(ROOT, "docs", "delivery", "phases.md")
    fm = front_matter(path) if os.path.exists(path) else None
    phase = (fm or {}).get("current_phase")
    return phase if phase in PHASES else "design"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--phase", choices=PHASES, help="default: current_phase in docs/delivery/phases.md, else design")
    ap.add_argument("--report-only", action="store_true", help="print problems but exit 0")
    args = ap.parse_args()
    phase = args.phase or current_phase()
    problems = Checker(phase).run()
    for p in problems:
        print(f"   ! {p}")
    print(f"   - requirement links, {phase} phase: {len(problems)} problem(s)")
    if problems and not args.report_only:
        sys.exit(1)


if __name__ == "__main__":
    main()

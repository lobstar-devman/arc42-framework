#!/usr/bin/env python3
"""Render the UI schematic into the Screens page.

Reads ui/schematic.yaml and writes docs/requirements/screens.md: a Mermaid
flowchart of the screens and how they connect, then a section for each
screen with the entities it shows and the operations performed on it. The
page is generated; edit the schematic, never the page. The file is written
only when its content changes, so a watcher that reruns this script doesn't
retrigger itself.
"""
import os
import re

import yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SOURCE = os.path.join(ROOT, "ui", "schematic.yaml")
TARGET = os.path.join(ROOT, "docs", "requirements", "screens.md")
USE_CASES = os.path.join(ROOT, "docs", "requirements", "use-cases")

HEADER = """# Screens

> **Status:** generated from `ui/schematic.yaml` by
> `scripts/render-schematic.py`. Don't edit it by hand. The format is in
> [UI Schematic](../sources-of-truth/ui-schematic.md).

This page lists the screens of the system, the operations performed on each,
and the use-case steps that each one serves.
"""


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def node_id(screen_id):
    return re.sub(r"[^A-Za-z0-9]", "_", screen_id)


def label(text):
    return str(text).replace('"', "'")


def use_case_links(refs):
    """Link each step or extension to its use-case page when that page exists."""
    out = []
    for ref in refs:
        uc = ref.split(".")[0]
        if os.path.exists(os.path.join(USE_CASES, f"{uc}.md")):
            out.append(f"[{ref}](use-cases/{uc}.md)")
        else:
            out.append(ref)
    return ", ".join(out)


def cell(text):
    return str(text).replace("|", "\\|") if text else ""


def render(data):
    screens = data.get("screens") or []
    out = [HEADER]
    if not screens:
        out.append("No screens are defined.\n")
        return "\n".join(out)

    titles = {s["id"]: s["title"] for s in screens}
    out.append("## Screen flow\n")
    out.append("```mermaid\nflowchart LR")
    for s in screens:
        out.append(f'    {node_id(s["id"])}["{label(s["title"])}<br/>{label(s["address"])}"]')
    start = data.get("start")
    if start in titles:
        out.append(f'    START(( )) --> {node_id(start)}')
    for s in screens:
        for op in s.get("operations") or []:
            target = op.get("goes_to")
            if target in titles:
                out.append(f'    {node_id(s["id"])} -->|"{label(op["label"])}"| {node_id(target)}')
    out.append("```\n")

    out.append("## Screens\n")
    for s in screens:
        out.append(f'### {s["id"]}: {s["title"]}\n')
        out.append(f'**Address:** `{s["address"]}`  ')
        out.append(f'**Use cases:** {use_case_links(s["use_cases"])}\n')
        shows = s.get("shows") or []
        if shows:
            out.append("| Shows | Fields |\n|---|---|")
            for item in shows:
                out.append(f'| {cell(item["entity"])} | {cell(", ".join(item.get("fields") or []))} |')
            out.append("")
        ops = s.get("operations") or []
        if ops:
            out.append("| Operation | Label | Kind | Acts on | Goes to | Use cases | API operation |\n|---|---|---|---|---|---|---|")
            for op in ops:
                out.append(
                    f'| {op["id"]} | {cell(op["label"])} | {op["kind"]} | {cell(op.get("acts_on"))} '
                    f'| {cell(op.get("goes_to"))} | {use_case_links(op["use_cases"])} | {cell(op.get("api_operation"))} |'
                )
            out.append("")
    return "\n".join(out)


def main():
    data = (yaml.safe_load(read(SOURCE)) if os.path.exists(SOURCE) else None) or {}
    text = render(data).rstrip("\n") + "\n"
    current = read(TARGET) if os.path.exists(TARGET) else None
    if text != current:
        with open(TARGET, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print(f"   - {len(data.get('screens') or [])} screen(s)")


if __name__ == "__main__":
    main()

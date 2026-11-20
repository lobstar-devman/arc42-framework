#!/usr/bin/env python3
"""Make a bpmn-to-image SVG identical on every render.

Usage: stabilise-svg.py FILE.svg   (rewrites in place)

bpmn-js gives each arrowhead <marker> a random id on every render, such as
marker-34saalghibjaj9o3b9j6ao96a, and each connection refers to it. The
random ids are the only thing that differs between two renders of the same
BPMN file, so a regenerated diagram looks changed when its source isn't.
This renames the markers marker-1, marker-2, ... in order of first appearance
and updates every reference to them, so a changed SVG means its source or a
renderer changed.

A file with no <marker id="marker-..."> is left alone, and so is a file that
has already been stabilised, so it is safe to run twice.
"""
import re
import sys


def stabilise(text):
    ids = []
    for m in re.finditer(r'<marker\b[^>]*?\bid="(marker-[^"]+)"', text):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    # Two passes through a placeholder, so that a renamed id can't be renamed again.
    for n, old in enumerate(ids, 1):
        text = text.replace(old, f"\0marker-{n}\0")
    return text.replace("\0", ""), len(ids)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    with open(path, encoding="utf-8", newline="") as f:
        original = f.read()
    text, count = stabilise(original)
    if text != original:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print(f"   {path}: {count} marker id(s)")


if __name__ == "__main__":
    main()

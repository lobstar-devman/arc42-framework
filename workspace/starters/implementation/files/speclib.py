"""Shared helpers for the implementation starter's checks.

Reads a task spec's front matter, the one configuration file, and git. It
contains no project paths or module names: every project setting comes from
the spec's front matter or from verify.config.yaml.
"""
import fnmatch
import hashlib
import os
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG = os.path.join(HERE, "verify.config.yaml")


def load_config(path=None):
    with open(path or DEFAULT_CONFIG, encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}
    config.setdefault("base", "origin/main")
    config.setdefault("spec_dir", "specs/")
    config.setdefault("role_trailer", "Role")
    config.setdefault("test_paths", [])
    config.setdefault("always_allowed", [])
    config.setdefault("shared", [])
    config.setdefault("modules", [])
    config.setdefault("implementation_code", [])
    config.setdefault("diff_size_limit", 800)
    config.setdefault("fast_tier", "")
    return config


def git(*args, check=True):
    """Run git in the current directory and return stdout."""
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def show(ref, path):
    """A file's text at a git ref."""
    return git("show", f"{ref}:{path}")


def front_matter(text):
    """The YAML front matter of a spec as a dict."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else {}


def spec_hash(text):
    """The hash that names a spec in a handoff: sha256 of the text with LF line endings."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def changed_files(base, head):
    """Files changed on head since it left base, as repository-relative paths."""
    out = git("diff", "--name-only", f"{base}...{head}")
    return [line for line in out.splitlines() if line]


def matches(path, pattern):
    """True if path is the pattern, is under a folder pattern (ending in /), or matches a glob."""
    if pattern.endswith("/"):
        return path.startswith(pattern)
    if any(c in pattern for c in "*?["):
        return fnmatch.fnmatch(path, pattern)
    return path == pattern or path.startswith(pattern + "/")


def matches_any(path, patterns):
    return any(matches(path, p) for p in patterns)


def find_spec(config, base, head, given=None):
    """The one spec that head adds or changes, or the path given."""
    if given:
        return given
    spec_dir = config["spec_dir"]
    found = [f for f in changed_files(base, head) if f.startswith(spec_dir) and f.endswith(".md")]
    if len(found) != 1:
        sys.exit(f"expected exactly one spec changed under {spec_dir}, found {len(found)}: {found}")
    return found[0]


def report(name, problems, detail=""):
    """Print a check's problems and its one-line result, and return the exit status."""
    for p in problems:
        print(f"   ! {p}")
    print(f"   - {name}: {len(problems)} problem(s){(' (' + detail + ')') if detail else ''}")
    return 1 if problems else 0

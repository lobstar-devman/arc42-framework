"""pytest plugin: status-driven expected failures for a spec's tests.

A test says which spec it proves with a marker, `@pytest.mark.spec("SPEC-12")`.
The plugin reads that spec's `status` from its front matter and sets what the
test is expected to do:

  draft, ready   the spec's tests aren't written yet, so they are skipped
  tested         the tests are proved but the code isn't merged: each test is
                 expected to fail, and a test that passes fails the run
                 (strict xfail), because it proves nothing about missing code
  done           the code is merged: each test must pass
  superseded     as done, until a later spec changes the tests

A test marked with a spec id that has no spec file is an error.

Enable it in conftest.py with `pytest_plugins = ["pytest_spec_status"]`, with
this file on the path. The folder of specs is `specs/` under the repository
root, or the SPEC_DIR environment variable. Needs PyYAML.
"""
import os

import pytest
import yaml


def _front_matter(path):
    with open(path, encoding="utf-8") as f:
        text = f.read().replace("\r\n", "\n")
    end = text.find("\n---\n", 4)
    if not text.startswith("---\n") or end < 0:
        return {}
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else {}


def _statuses(spec_dir):
    found = {}
    for name in sorted(os.listdir(spec_dir)) if os.path.isdir(spec_dir) else []:
        if name.endswith(".md"):
            fm = _front_matter(os.path.join(spec_dir, name))
            if fm.get("id"):
                found[fm["id"]] = fm.get("status")
    return found


def pytest_configure(config):
    config.addinivalue_line("markers", "spec(id): the spec that this test proves")


def pytest_collection_modifyitems(config, items):
    spec_dir = os.environ.get("SPEC_DIR") or os.path.join(str(config.rootpath), "specs")
    statuses = _statuses(spec_dir)
    for item in items:
        for marker in item.iter_markers("spec"):
            spec_id = marker.args[0]
            if spec_id not in statuses:
                raise pytest.UsageError(f"{item.nodeid}: no spec {spec_id} in {spec_dir}")
            status = statuses[spec_id]
            if status in ("draft", "ready"):
                item.add_marker(pytest.mark.skip(reason=f"{spec_id} is {status}"))
            elif status == "tested":
                item.add_marker(
                    pytest.mark.xfail(strict=True, reason=f"{spec_id} is tested: its code isn't merged")
                )

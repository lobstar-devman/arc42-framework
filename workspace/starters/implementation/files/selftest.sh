#!/usr/bin/env bash
# Self-test for the checks in this folder. It builds throwaway git repositories
# and runs verify-branch.sh against branches that break one rule at a time, to
# prove that each check passes a good branch and fails a bad one. Run it after
# adapting the scripts to the project: it uses its own configuration, so it
# tests the scripts, not the project's settings.
#
# Usage: selftest.sh        Needs git, python3 and PyYAML. Exit status is 1 if
#                           any case fails.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
pass=0; fail=0

cat > "$WORK/config.yaml" <<'YAML'
base: main
spec_dir: specs/
role_trailer: Role
test_paths: [tests/]
always_allowed: [specs/]
diff_size_limit: 10
implementation_code: [src/**]
modules:
  - name: orders
    paths: [src/orders/, tests/orders/]
  - name: billing
    paths: [src/billing/, tests/billing/]
shared: [contracts/]
fast_tier: ""
YAML

SPEC_TEXT='---
id: SPEC-1
module: orders
design_commit: abc1234
status: ready
revises: []
quality_scenarios: []
design_refs: [US-1.1]
paths:
  - src/orders/
  - tests/orders/
---

## Goal
x
'

new_repo() {  # new_repo DIR -> a repository on main with one file in each module
  mkdir -p "$1" && cd "$1" || exit 2
  git init -q -b main . && git config user.email t@example.com && git config user.name t
  mkdir -p src/orders src/billing tests/orders contracts specs
  echo "a = 1" > src/orders/a.py; echo "b = 1" > src/billing/b.py
  echo "def test_a(): pass" > tests/orders/test_a.py; echo "{}" > contracts/c.json; : > specs/.keep
  git add -A && git commit -q -m base
}
commit() {  # commit ROLE MESSAGE
  git add -A && git commit -q -m "$2" -m "Role: $1"
}
verify() {  # verify [args] -> runs verify-branch.sh on the current branch
  bash "$HERE/verify-branch.sh" HEAD --config "$WORK/config.yaml" --base main "$@" 2>&1
}
case_() {  # case_ NAME EXPECT(PASS|FAIL) OUTPUT-FRAGMENT COMMAND...
  local name="$1" want="$2" fragment="$3"; shift 3
  local out; out="$("$@")"; local status=$?
  local got=PASS; [ $status -ne 0 ] && got=FAIL
  if [ "$got" = "$want" ] && printf '%s' "$out" | grep -q -- "$fragment"; then
    pass=$((pass + 1)); echo "PASS $name"
  else
    fail=$((fail + 1)); echo "FAIL $name (wanted $want with '$fragment', got $got)"; printf '%s\n' "$out" | sed 's/^/     /'
  fi
}
branch() {  # branch NAME -> a fresh repository with the spec and a test-writer commit
  new_repo "$WORK/$1"
  git checkout -q -b task
  printf '%s' "$SPEC_TEXT" > specs/SPEC-1-x.md
  echo "def test_b(): assert True" >> tests/orders/test_a.py
  commit test-writer "spec and tests"
}
spec_hash() {
  python3 - "$HERE" specs/SPEC-1-x.md <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import speclib
print(speclib.spec_hash(open(sys.argv[2], encoding="utf-8").read()))
PY
}

branch good
echo "a = 2" > src/orders/a.py; commit coder "code"
HASH="$(spec_hash)"
case_ "a good branch passes" PASS "result: PASS" verify --hash "$HASH"
case_ "the hash may be a prefix with sha256:" PASS "result: PASS" verify --hash "sha256:${HASH:0:16}"
case_ "no hash is reported as not run" PASS "not run: spec hash" verify
case_ "a wrong hash fails" FAIL "spec hash" verify --hash "0000000000000000"

branch outside
echo "b = 2" > src/billing/b.py; commit coder "touches billing"
case_ "a file outside the spec's paths fails" FAIL "src/billing/b.py isn't in the spec's paths" verify
case_ "two modules fail the one-module check" FAIL "more than one module" verify

branch unowned
echo "x" > README.md; commit coder "touches an unowned file"
case_ "a file in no module fails" FAIL "README.md" verify

branch shared
echo "a = 2" > src/orders/a.py; echo '{"v": 1}' > contracts/c.json; commit coder "touches a shared file"
case_ "a shared path belongs to no module, but isn't in the spec's paths" FAIL "contracts/c.json isn't in the spec's paths" verify

branch tests-after
echo "a = 2" > src/orders/a.py; commit coder "code"
echo "def test_c(): assert False" >> tests/orders/test_a.py; commit coder "weakens a test"
case_ "the coder changing a test fails the history check" FAIL "changes tests/orders/test_a.py after the coder" verify

branch spec-after
echo "a = 2" > src/orders/a.py; commit coder "code"
echo "extra" >> specs/SPEC-1-x.md; commit coder "edits the spec"
case_ "the coder changing the spec fails the history check" FAIL "changes specs/SPEC-1-x.md after the coder" verify

branch test-writer-late
echo "def test_d(): assert True" >> tests/orders/test_a.py; commit test-writer "more tests"
echo "a = 2" > src/orders/a.py; commit coder "code"
case_ "test-writer commits before the coder are fine" PASS "result: PASS" verify

branch big
python3 -c 'print("\n".join(f"x{i} = {i}" for i in range(30)))' > src/orders/a.py; commit coder "a big change"
case_ "a change over the diff size limit fails" FAIL "over the limit of 10" verify

branch fast-pass
echo "a = 2" > src/orders/a.py; commit coder "code"
sed -i 's|^fast_tier: ""|fast_tier: "test -f src/orders/a.py"|' "$WORK/config.yaml"
case_ "a passing fast tier is reported" PASS "\[PASS\] fast tier" verify
sed -i 's|^fast_tier: .*|fast_tier: "echo broken; false"|' "$WORK/config.yaml"
case_ "a failing fast tier fails the branch" FAIL "\[FAIL\] fast tier" verify

branch no-modules
python3 -c 'import sys, yaml; c = yaml.safe_load(open(sys.argv[1])); c["modules"] = []; c["fast_tier"] = ""; yaml.safe_dump(c, open(sys.argv[2], "w"))' \
  "$WORK/config.yaml" "$WORK/config-no-modules.yaml"
case_ "no configured modules is reported, not ignored" FAIL "no modules are configured" verify --config "$WORK/config-no-modules.yaml"

echo
echo "selftest: $pass passed, $fail failed"
[ $fail -eq 0 ]

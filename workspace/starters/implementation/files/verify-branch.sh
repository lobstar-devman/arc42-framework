#!/usr/bin/env bash
# Verifies a task's branch and prints one summary.
#
# Usage: verify-branch.sh <branch> [--spec PATH] [--hash SHA256] [--base REF] [--config FILE]
#
# The architect runs this in the implementation's container, never with ad
# hoc commands on the host. It checks, in order:
#
#   spec hash      the spec on the branch has the hash named in the handoff
#                  (skipped if --hash isn't given)
#   allowed paths  the branch changes only files that the spec's paths allow
#   one module     the branch changes one module only
#   history        nothing touches the spec or its tests from the coder's
#                  first commit on
#   diff size      the branch is within the diff size limit
#   fast tier      the fast_tier command in verify.config.yaml passes in a
#                  clean worktree of the branch (skipped if it is empty)
#
# Checks that were skipped are listed as "not run". The exit status is 1 if
# any check that ran failed. Run it from inside the repository. Settings come
# from verify.config.yaml next to this script, or from --config. Needs git,
# python3 and PyYAML.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BRANCH=""; SPEC=""; HASH=""; BASE=""; CONFIG="$HERE/verify.config.yaml"
while [ $# -gt 0 ]; do
  case "$1" in
    --spec) SPEC="$2"; shift 2 ;;
    --hash) HASH="${2#sha256:}"; shift 2 ;;
    --base) BASE="$2"; shift 2 ;;
    --config) CONFIG="$2"; shift 2 ;;
    -*) echo "unknown option $1" >&2; exit 2 ;;
    *) BRANCH="$1"; shift ;;
  esac
done
[ -n "$BRANCH" ] || { sed -n '2,3p' "$0" >&2; exit 2; }

cfg() {  # cfg KEY -> the config value, empty if unset
  python3 - "$CONFIG" "$1" <<'PY'
import sys, yaml
value = (yaml.safe_load(open(sys.argv[1], encoding="utf-8")) or {}).get(sys.argv[2], "")
print("" if value is None else value)
PY
}

[ -n "$BASE" ] || BASE="$(cfg base)"
CHECKS=(--base "$BASE" --head "$BRANCH" --config "$CONFIG")
[ -n "$SPEC" ] && CHECKS+=(--spec "$SPEC")

SHA="$(git rev-parse --short=12 "$BRANCH")" || exit 2
if [ -z "$SPEC" ]; then
  SPEC="$(PYTHONPATH="$HERE" python3 - "$BASE" "$BRANCH" "$CONFIG" <<'PY'
import sys
import speclib
config = speclib.load_config(sys.argv[3])
print(speclib.find_spec(config, sys.argv[1], sys.argv[2]))
PY
)" || exit 2
  CHECKS+=(--spec "$SPEC")
fi

results=(); not_run=(); failures=0
record() {  # record NAME STATUS DETAIL
  results+=("$(printf '[%s] %-14s %s' "$2" "$1" "$3")")
  [ "$2" = "FAIL" ] && failures=$((failures + 1))
}
run_check() {  # run_check NAME SCRIPT
  local out
  out="$(python3 "$HERE/$2" "${CHECKS[@]}" 2>&1)"
  local status=$?
  details="$(printf '%s\n' "$out" | tail -n 1 | sed 's/^ *- [a-z ]*: //')"
  if [ $status -eq 0 ]; then record "$1" PASS "$details"; else record "$1" FAIL "$details"; printf '%s\n' "$out" | grep '^   !' ; fi
}

# 1. spec hash
if [ -n "$HASH" ]; then
  actual="$(PYTHONPATH="$HERE" python3 - "$BRANCH" "$SPEC" <<'PY'
import sys
import speclib
print(speclib.spec_hash(speclib.show(sys.argv[1], sys.argv[2])))
PY
)"
  case "$actual" in
    "$HASH"*) record "spec hash" PASS "sha256:${actual:0:16}" ;;
    *) record "spec hash" FAIL "branch has sha256:${actual:0:16}, handoff named sha256:${HASH:0:16}" ;;
  esac
else
  not_run+=("spec hash (no --hash given)")
fi

run_check "allowed paths" check-allowed-paths.py
run_check "one module" check-one-module.py
run_check "history" check-history.py
run_check "diff size" check-diff-size.py

# 6. fast tier, in a clean worktree of the branch
FAST="$(cfg fast_tier)"
if [ -n "$FAST" ]; then
  tmp="$(mktemp -d)"
  git worktree add --detach "$tmp/wt" "$BRANCH" >/dev/null 2>&1
  if (cd "$tmp/wt" && bash -c "$FAST" >"$tmp/fast.log" 2>&1); then
    record "fast tier" PASS "$FAST"
  else
    record "fast tier" FAIL "$FAST (last lines follow)"; tail -n 15 "$tmp/fast.log" | sed 's/^/   | /'
  fi
  git worktree remove --force "$tmp/wt" >/dev/null 2>&1; rm -rf "$tmp"
else
  not_run+=("fast tier (fast_tier isn't set in verify.config.yaml)")
fi
not_run+=("slow tier")

echo
echo "verify-branch: $BRANCH @ $SHA"
echo "spec: $SPEC"
printf '%s\n' "${results[@]}"
if [ ${#not_run[@]} -gt 0 ]; then echo "not run: $(IFS=';'; echo "${not_run[*]}" | sed 's/;/; /g')"; fi
if [ $failures -gt 0 ]; then echo "result: FAIL ($failures check(s) failed)"; exit 1; fi
echo "result: PASS"

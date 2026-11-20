# Implementation Starter

> **Status:** template. Read it in place. Copy the files in `files/` into the
> project's implementation repository, and adapt them to the project's stack.

This is an arc42 description of the delivery machinery for a project's
implementation repository. If you are an agent starting with no earlier
context, read this file first, then the project's own arc42 documentation
(chapters 1 to 5, 8 and 10, and `docs/delivery/`), its requirements documents
and its UI schematic, all served by the raw endpoint. Build the machinery
described here in the implementation repository: copy each reference file,
adapt it, and stop when the acceptance checks in section 10 pass.

## 1. Introduction and Goals

### Requirements overview

The machinery holds each task in the development phase to its spec. For one
task, on one branch, it checks that:

- the spec on the branch is the spec that the handoff named, by hash;
- the branch changes only the files that the spec allows;
- the branch changes one module only;
- nothing touches the spec or its tests from the coder's first commit on;
- the branch is within the diff size limit;
- the project's own fast checks pass.

It also runs the checks in two tiers of continuous integration, and makes a
spec's tests fail or pass according to the spec's status.

### Quality goals

| Priority | Goal | Meaning here |
|---|---|---|
| 1 | Change safety | A change can't weaken a rule, a safeguard or a contract without a check failing |
| 2 | Human accountability | A person approves every change that reaches the main branch |
| 3 | Plain evidence | Each check prints what it found and what it didn't run, so a report is never a guess |

### Stakeholders

| Role | Expects |
|---|---|
| Architect | One command that verifies a branch and prints one summary |
| Test writer | Tests that are expected to fail until the code lands, and then must pass |
| Coder | A clear list of the files and the one module that a task may change |
| Person | A pull request that has already passed every check that a machine can run |

## 2. Constraints

- **The reference files are generic.** They take their settings from a spec's
  front matter and one file, `verify.config.yaml`. No project's paths or module
  names are built into them, and none may be added to them.
- **Adapt the files to the project's stack.** The pytest and Vitest hooks are
  examples. A project on another stack writes its own hook to the same rules
  (section 8), and acceptance check AC-9 tests it.
- **Machines read front matter, never prose.** A check never parses a spec's
  prose.
- **The checks run in the implementation's container.** They need git,
  python3 and PyYAML. The architect runs them there, never with ad hoc commands
  on the host.
- **The implementation is self-contained.** It lives in its own repository or
  folder, with no references outside it. It pins its contracts to a commit of
  the architecture repository.
- **Record where the copy came from.** Write the commit that the starter
  came from to a file, `STARTER_COMMIT`, in the implementation repository. The
  commit is in `starters/TEMPLATE_COMMIT` in a project that was created from the
  template. Comparing it with the Starter's current files shows what has
  improved since.

## 5. Building Block View

The implementation repository is laid out as the project's building block
view: one container for each container in `architecture/workspace.dsl`, one
folder for each module under the container's source root, and each module owns
its tables and its tests. Put the reference files in `scripts/`, the workflows
in `.github/workflows/` (or the CI platform's equivalent), and the hooks next
to the tests.

| File | Does | Settings | Adapt |
|---|---|---|---|
| `files/verify-branch.sh` | Runs every check on a branch and prints one summary, with what wasn't run | `verify.config.yaml` | The fast tier's command |
| `files/verify.config.yaml` | The one configuration file | | Every value |
| `files/speclib.py` | Reads a spec's front matter, the config and git for the checks | | Nothing |
| `files/check-allowed-paths.py` | Fails if the branch changes a file outside the spec's `paths` | `always_allowed` | Nothing |
| `files/check-one-module.py` | Fails if the branch changes more than one module, or not the spec's module | `modules`, `shared` | Nothing |
| `files/check-history.py` | Fails if a commit touches the spec or its tests from the coder's first commit on | `role_trailer`, `test_paths` | Nothing |
| `files/check-diff-size.py` | Fails if the branch is over the diff size limit | `diff_size_limit`, `implementation_code` | Nothing |
| `files/ci/fast.yml` | The fast tier: runs `verify-branch.sh` on every pull request | | CI platform, dependency install |
| `files/ci/slow.yml` | The slow tier: the deployment build, end-to-end tests, mutation testing, dependency audit and full test suite, started by hand | | Each command |
| `files/hooks/pytest_spec_status.py` | Makes a spec's pytest tests fail or pass by the spec's status | `SPEC_DIR` | Test runner |
| `files/hooks/vitest-spec-status.ts` | The same for Vitest | `SPEC_DIR` | Test runner |
| `files/selftest.sh` | Proves that the checks pass a good branch and fail a bad one | | Nothing |

The checks that need a spec find it themselves: the one spec that the branch
adds or changes under `spec_dir`.

## 8. Cross-cutting Concepts

- **Roles are named in commits.** A commit has a trailer, `Role: test-writer`
  or `Role: coder`. The first commit with `Role: coder` starts the coder's work.
- **One branch for each task.** The test writer's commits come first, then the
  coder's on top. A task that changes a module's interface keeps two pull
  requests.
- **A spec is named by its path and hash.** `scripts/lint-spec.py` in the
  architecture workspace prints the hash. `verify-branch.sh --hash` compares it.
- **A spec's status sets what its tests are expected to do.**

  | Status | Tests are expected to |
  |---|---|
  | `draft`, `ready` | Be skipped, because they aren't written yet |
  | `tested` | Fail. A test that passes fails the run, because it proves nothing about missing code |
  | `done` | Pass |
  | `superseded` | Pass, until a later spec changes them |

  A test names its spec by id. A test that names a spec with no spec file is an
  error.
- **Two tiers of continuous integration.** The fast tier runs on every pull
  request, in minutes, and holds the checks in this starter plus lint, type
  checks, import rules and the changed module's tests. The slow tier runs when
  the architect declares a step feature-complete, and before staging.
- **A report states what it did and didn't run.** `verify-branch.sh` ends with
  one summary and a "not run" line. A report from an agent gives the commit, the
  files, the counts, what wasn't run, and anything that can't be done as
  written.
- **Never run `docker compose down -v`** against a deployment on a
  maintainer's machine. The rules are in the project's Environments page.

## 10. Quality Requirements

Each scenario below is an acceptance check. You have finished when all of
them pass in the implementation repository.

| ID | Check | Passes when |
|---|---|---|
| AC-1 | Run `scripts/selftest.sh` | Every case passes |
| AC-2 | Verify a branch that changes a file outside the spec's `paths` | The check fails, and names the file |
| AC-3 | Verify a branch that changes two modules | The check fails, and names both modules |
| AC-4 | Verify a branch where a commit after the coder's first changes the spec or a test | The check fails, and names the commit and the file |
| AC-5 | Verify a branch over the diff size limit | The check fails, and gives the count and the limit |
| AC-6 | Verify a branch with `--hash` set to a different hash | The check fails |
| AC-7 | Open a pull request, then start the slow tier by hand | The fast tier runs on the pull request and the slow tier doesn't. The slow tier runs only when started |
| AC-8 | Run the tests with specs in the statuses `tested`, `done` and `ready` | A passing test of a `tested` spec fails the run, a failing test of a `done` spec fails the run, and a test of a `ready` spec is skipped |
| AC-9 | If the project's test runner isn't pytest or Vitest, repeat AC-8 with the project's own hook | The same results |
| AC-10 | Run `scripts/verify-branch.sh` on a good branch | It prints one summary and a "not run" line, and exits 0 |
| AC-11 | Search the scripts for a module name or path of this project | Nothing is found: every project setting is in `verify.config.yaml` |
| AC-12 | Read `STARTER_COMMIT` | It holds the commit that the starter came from |

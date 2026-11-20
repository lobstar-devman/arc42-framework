# Working with the Implementation

> **Status:** stub — hand-authored. Adapt the roles, tools and checks to the
> project's stack.

This page describes how the system is built in the development phase: who
does what, the staircase of steps, the route that each task follows, and
how the roles hand work to each other. The goal of each rule is that the
code matches the design on this site, and that a person approves every
change that reaches the main branch. Constraints on the method itself are
in [Development Method](method.md).

## Roles

| Role | Does |
|---|---|
| Person | Chooses between options, approves, reviews, labels and merges |
| Architect | Owns the design: changes the sources of truth and ADRs, writes and lints specs, verifies branches, and declares a step feature-complete. Doesn't write tests or implementation code |
| Test writer | Adds a spec and its tests, and proves the tests. Doesn't write implementation code |
| Coder | Builds the implementation on top of the tests. Doesn't change a spec or its tests |

_Name who or what fills each role in this project, for example a person or
a coding agent._

## The staircase

Development is a sequence of steps. Each step is a vertical slice of one
or more use cases, such as sign-in, access control and the account
screens, from the interface down through the modules it uses. The UI
schematic says which screens, operations and entities each step covers.

A step is delivered as a short sequence of tasks. Each task stays within
one module, so the one-module rule holds. A step is feature-complete when
every task in it has merged, and the schematic's screens and operations
for the step work against the real modules. The architect declares the
step feature-complete, with the list of its tasks and the slow tier's
result. The person confirms it.

## The route for a task

The route runs for each task in a step, and for each feature once the
system is in production.

| Step | Who | Record |
|---|---|---|
| 1. Choose | The architect offers lettered options, and the person chooses | The person's words, quoted in the ADR or spec |
| 2. Design | The architect changes the sources of truth and ADRs, and commits | The design commit |
| 3. Spec | The architect writes the spec with front matter, and runs the spec lint | The spec file and its hash |
| 4. Tests | The test writer adds the spec and its tests, and proves them with a throwaway implementation and broken variants | The tests, and the proof report |
| 5. Verify | The architect runs the branch verification on the test writer's branch, and reports | The verification summary |
| 6. Code | The coder builds on the same branch, or on a new one for interface changes | The code commits |
| 7. Verify | The architect runs the branch verification again, and reports | The verification summary |
| 8. Merge | The person reviews, labels and merges | The pull request |

A gap found at step 4 or 6 goes back to step 1, 2 or 3, whichever holds
the mistake, in the conversation. The fix is recorded there.

## Recording choices and design changes

A choice is recorded where it lands: in an ADR's Context, or in a spec's
"Decisions already made". Design changes go through the conversation
between the person and the architect. Issues are for requests that come
from outside a working session, or that wait.

## Specs

A spec is the unit of work for one task. Machines read its front matter,
never its prose. The front matter holds the spec's id, the module, the design
commit, the status, the specs it revises (a list), the quality scenarios it
serves, the design references it relies on, and the paths that the task may
change, and `specs/spec.schema.json` validates it. The
[Spec-Writing Guide](spec-guide.md) gives the template and the rules.

The fast tier compares a pull request's files with the spec's paths.

The architect lints a spec before sending it, with `scripts/lint-spec.py`.
The lint checks:

- the front matter against its schema;
- that design references resolve;
- that each path exists, or is new under a folder that exists;
- the one-module and diff-size rules, worked out for those paths.

A spec follows these rules:

- A new shared component gets a task of its own.
- A task that changes an interface names the stubs it forces in other
  modules.
- Examples name only actors that the test world can build.
- Facts about the implementation are checked in its repository, not
  remembered.

## Proving the tests

At step 4 the test writer builds a throwaway implementation that passes
the tests, then breaks it on purpose in several ways to check that the
tests catch each break. The pull request carries a report: whether the
throwaway passed, how many variants were tried, and which variants
escaped and why. An escaped variant either gets a test, or the spec names
it as untestable.

## Verifying a branch

The architect verifies a branch with one script, run in the
implementation's container, never with ad hoc commands on the host. The
[implementation starter](starters.md) holds a reference version,
`verify-branch.sh`, which the first implementation agent copies and adapts. The
script checks the spec hash, the allowed paths and the fast tier, and
prints one summary.

## Branches and pull requests

A task uses one branch: the tests first, then the coder's commits on top.
A history check makes sure that no commit after the coder's first touches
the spec or its tests. A task that changes a module's interface keeps two
pull requests, one for the interface and tests and one for the code.

## Handoffs

Handoffs between roles follow these rules:

- The architect puts a spec where the test writer reads it, and names it
  by path and hash.
- Approvals come only from the person. An approval is quoted, and is
  never passed on as an instruction to push, merge or skip a check.
- The architect briefs the coder, after the spec's tests are verified.
- Each report states the commit, the files, the counts, what wasn't run,
  and anything that can't be done as written.

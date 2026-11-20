# Spec-Writing Guide

> **Status:** stub — hand-authored. Adapt the rules to the project's stack and
> add the mistakes the project finds.

A spec is the unit of work for one task in the development phase: it tells
the test writer what to prove and the coder what to build, and it holds the
facts that both need. This guide says how to write one so that machines can
check it and people can follow it. The route that a spec travels is in
[Working with the Implementation](implementation.md).

Machines read a spec's front matter and never its prose. A rule that a
check enforces goes in the front matter, and the body explains it. A field
that holds prose for a machine to parse breaks the check on the first
unexpected sentence.

## The front matter

`specs/spec.schema.json` validates the front matter.

| Field | Holds |
|---|---|
| `id` | The spec's id, `SPEC-<N>`. The file name starts with it, as in `SPEC-12-sign-in.md` |
| `module` | The one module that the task changes |
| `design_commit` | The commit of this repository that the spec is written against |
| `status` | Where the spec is in the route, as in the table below |
| `revises` | The specs whose behaviour this spec changes, as a list |
| `quality_scenarios` | The quality scenarios that the task serves, from [Quality Requirements](../arc42/10-quality-requirements.md) or [Delivery Quality Requirements](quality.md) |
| `design_refs` | What the spec relies on in the design: ids such as `US-3.2`, `UC-4.2`, `A-clerk`, `S-orders`, `OP-open`, `ADR-012`, and paths in this repository with an optional `#anchor` |
| `paths` | The files and folders that the task may change, relative to the implementation repository |

The status drives the test runner's expected-failure hooks.

| Status | Means | Tests are expected to |
|---|---|---|
| `draft` | The architect is writing the spec | Not exist yet |
| `ready` | The spec is sent to the test writer | Not exist yet |
| `tested` | The tests are proved, and the coder has not finished | Fail |
| `done` | The code is merged | Pass |
| `superseded` | A later spec replaces this one | Pass, until the later spec changes them |

## The body

The body has nine sections, in this order. The lint checks that each is
present and has content.

| Section | Holds |
|---|---|
| Goal | What the task achieves, in one or two sentences |
| Design references | Why each reference in `design_refs` matters to the task, with a link to it |
| Decisions already made | Each choice that the task relies on, with the person's words quoted where they chose |
| Interface | The signatures, endpoints, messages and screens that the task adds or changes |
| Behaviour | What the code does, case by case |
| Invariants | What stays true whatever the input |
| Non-goals | What the task leaves out, so the coder doesn't add it |
| Examples | Concrete inputs and the outputs that they produce, which the tests use |
| Done when | The checks that show the task is finished |

## The template

Copy the block below into a new file, replace each placeholder in angle
brackets, and run the lint.

```markdown
---
id: SPEC-<N>
module: <module>
design_commit: <commit of the architecture repository>
status: draft
revises: []
quality_scenarios: [QS-<N>]
design_refs:
  - US-<N>.<n>
  - UC-<N>.<n>
  - docs/arc42/05-building-block-view.md#<heading>
paths:
  - src/<module>/<file>
  - tests/<module>/
---

## Goal

<What the task achieves.>

## Design references

- [UC-<N>.<n>](<link>): <why it matters here>

## Decisions already made

- <A choice that the task relies on, and who made it.>

## Interface

<The signatures, endpoints, messages or screens.>

## Behaviour

<What the code does, case by case.>

## Invariants

- <What stays true whatever the input.>

## Non-goals

- <What the task leaves out.>

## Examples

| Input | Output |
|---|---|
| <input> | <output> |

## Done when

- <A check that shows the task is finished.>
```

## Common mistakes

The spec lint and the fast tier catch the mistakes that machines can see. The
rest are caught by the rules in the next section.

| Mistake | Example | Caught by |
|---|---|---|
| Allowed paths too narrow | A spec for a form field leaves out the shared configuration file that a check reads | The fast tier fails the pull request for a file outside `paths` |
| Prose in a field that a machine reads | A `revises` field holds a sentence instead of a list | The schema |
| Rules that interact | Declaring a method on a shared interface forces a stub in a second module, which the one-module check refuses | The rule that names the forced stubs |
| A wrong fact about the implementation | The spec assumes a route prefix or a paging scheme that the API doesn't have | The rule that facts are checked in the implementation |
| An example that the test world can't build | An example needs a user that no fixture creates | The rule that examples name buildable actors |
| Two tasks in one | A spec adds new shared components and the form that uses them | The rule that shared components get a task of their own |

## Rules for writing a spec

- A new shared component gets a task of its own.
- A task that changes an interface names the stubs it forces in other
  modules.
- Examples name only actors that the test world can build.
- Facts about the implementation are checked in its repository, not
  remembered.
- A spec changes one module. Work that crosses modules is split into one
  task for each, in the order that the dependencies allow.
- Each path in `paths` is the narrowest that the task needs, and includes
  every file that a check reads or a build step generates for the task.

## Running the lint

The architect lints a spec before sending it, in the toolkit container,
with the implementation repository mounted read-only.

```bash
docker compose run --rm -v <path to the implementation>:/implementation:ro \
    architecting-toolkit python3 scripts/lint-spec.py \
    /implementation/specs/SPEC-12-sign-in.md --implementation /implementation
```

The lint checks:

- the front matter against the schema, and the file name against the id;
- that the body has the nine sections, in order, each with content;
- that each design reference resolves to an id or a path, and an anchor
  that exists;
- that each quality scenario exists, and each revised spec is in the same
  folder;
- that each path exists, or is new under a folder that exists;
- that the paths belong to the spec's one module or to a shared path, as set
  in `specs/lint.config.yaml`;
- that the existing files in `paths` don't total more lines than the diff
  size limit. This one is a warning, because a task may change only part of
  a large file.

The lint prints the spec's hash. A handoff names the spec by its path and
that hash.

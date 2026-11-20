# Starters

> **Status:** stub — hand-authored. Adapt the starters, not this page, to the
> project's stack, and note any improvement that belongs in the template.

A starter is an arc42 description of a piece of delivery machinery, with a
folder of generic reference files. An agent with no earlier context is
pointed at a starter, builds the machinery in a repository of its own, and
stops when the description's acceptance checks pass. The starters keep the
prototype and implementation phases from each being reinvented, and keep the
checks that this documentation describes the same from project to project.

There are two starters, in the `starters/` folder of the workspace. The raw
endpoint serves them, like every other folder outside `docs/`.

| Starter | Phase | The agent builds | Reference files |
|---|---|---|---|
| `starters/prototype/` | [Prototype](phases.md#prototype) | A throwaway prototype that shows every screen in the UI schematic against invented data | A wireframe style sheet, a data store, a mock API layer, a seed script, and a coverage check |
| `starters/implementation/` | [Development](phases.md#development) | The delivery machinery for the implementation repository: branch checks, two tiers of continuous integration, and test hooks driven by a spec's status | `verify-branch.sh`, the allowed-paths, one-module, history and diff-size checks, the two CI workflows, hooks for pytest and Vitest, and a self-test |

## Using a starter

1. Point the agent at the starter's `README.md`, the project's own arc42
   documentation, and the [UI schematic](../sources-of-truth/ui-schematic.md),
   all through the raw endpoint, for example
   `http://architecting-toolkit-raw:8001/starters/prototype/README.md`.
2. The agent reads the description, then copies the reference files into its
   repository and adapts them to the project's stack. The description's
   building block view names each file and says what to adapt.
3. The description's quality requirements are acceptance checks. The agent has
   finished when they all pass, as a spec's "Done when" says for a task.
4. The agent records the commit that its copy came from in a
   `STARTER_COMMIT` file.

The descriptions are read in place and never copied. The reference files are
copied into the project. They are generic: a file takes its settings from a
spec's front matter and one configuration file, and no project's paths or
module names are built into it.

## Keeping a copy in step

A project created from the template has `starters/TEMPLATE_COMMIT`, the
commit of the template that its starters came from. The new-project skill
writes it, because the new repository shares no git history with the
template. A project's `STARTER_COMMIT` holds that commit for the copy it made.

Comparing the commit with the template's current starter files shows what has
improved since the copy. A fix found in a project flows back the same way: it
goes into the template's starter as a change that a person reviews, and other
projects see it by comparing commits.

## Test runners

The implementation starter has hooks for pytest and Vitest. They are examples.
A project on another stack writes its own hook to the same rules, which are in
the starter's description, and the description's acceptance checks test it.

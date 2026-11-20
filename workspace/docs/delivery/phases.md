---
current_phase: design
---

# Phases

> **Status:** stub — hand-authored. Adapt each phase's constraints and exit
> criteria to the project.

A system moves through five phases on its way to production: design,
prototype, development, staging and production. Each phase has its own
goal, constraints, records, checks and exit criteria, because the right
standard of evidence differs between a system nobody has seen yet and one
in production. The project moves to the next phase when the exit criteria
of the current one are met, and records the move by changing
`current_phase` in this page's front matter, which the checks read. [ADR-003](decisions.md#adr-003-work-in-phases-with-a-throwaway-prototype-before-development)
records the decision.

| Phase | Goal | Continuous integration | ADRs |
|---|---|---|---|
| Design | Describe who uses the system, what they need, and the system that serves them | Documentation checks | Production log |
| Prototype | Let stakeholders use the screens before any production code exists | None | None |
| Development | Build the system that the building block view describes | Two tiers: fast and slow | Production log, and Development and Delivery log |
| Staging | Build and test the infrastructure, and bring it together with the code | Both tiers | Mostly production log |
| Production | Run the system, and change it one feature at a time | Both tiers | Production log, and Development and Delivery log |

## Design

**Goal:** describe who uses the system and what they need from it,
describe the system that serves them, and have the people named in
chapter 1.3 accept both.

**Constraints:** chapters 1 to 5 of the architecture are written in full.
Chapters 6 to 12 can stay as outlines until the prototype has been
reviewed.

**Records:** the [requirements documents](../requirements/index.md)
(actors, user stories and use cases), the arc42 chapters, and the
production decision log.

**Checks:** the documentation build, and a check that each user story
clause is cited by a use case.

**Exit, which is also the prototype's entry:**

- the requirements documents are complete;
- the roles named in chapter 1.3 have accepted the stories and use cases;
- every story clause is cited by at least one use-case step or extension,
  and every actor named in a story or use case is listed as an actor;
- the building block view names the modules that the use cases touch.

## Prototype

**Goal:** let stakeholders use the system's screens and journeys before
any production code is written, and feed what they say back into the
design.

**Constraints:** almost none, on purpose.

- The prototype uses a wireframe style sheet and JSON data stores, and
  mocks every operation that the interface performs.
- The code doesn't follow the building block view. Its only job is to fill
  the screens and move between them.
- The code isn't carried forward. It lives in its own repository or
  folder, named as a prototype, so it can't become the product.
- There is no continuous integration, no ADR and no protected path.
- One agent does the analysis and the coding.
- The agent builds it from the [prototype starter](starters.md).

**Records:** the UI schematic, which lists each screen, the operations
performed on it, the entities those operations act on, and the use-case
steps each one serves. The schematic is kept after the prototype is
thrown away.

**The prototype review** has an owner and a record. The reviewers named in
chapter 1.3 use the prototype, and their feedback is recorded against the
use cases and the schematic. The architect turns the feedback into
changes to the actors, stories, use cases and schematic, and to the arc42
chapters where the prototype exposed a design decision that is missing or
inconsistent. Those decisions become ADRs in the production log, because
they change what the system is in production. The prototype's own coding
choices aren't recorded as ADRs.

**Exit:**

- every use case is in the prototype;
- nothing is unlinked between story clauses, use-case steps and screens;
- the review's changes are in the requirements documents and the design.

## Development

**Goal:** build the system that the building block view describes, as a
Docker stack, with the architect, test writer and coder roles in
[Working with the Implementation](implementation.md). The first
implementation agent builds the delivery machinery from the
[implementation starter](starters.md).

**Constraints:** development proceeds as a staircase of steps. Each step
is a vertical slice of one or more use cases, delivered as a short
sequence of tasks that each stay within one module.

**Records:** specs, the Development and Delivery decision log, and the
production decision log for choices that change the system in production.

**Checks:** two tiers of continuous integration.

| Tier | Runs | Holds |
|---|---|---|
| Fast | On every commit and pull request, in minutes | Lint, type checks, import rules, the changed module's own tests, and the spec and allowed-paths checks |
| Slow | When the architect declares a step feature-complete, and before staging | The deployment build, end-to-end tests, mutation testing, dependency audits, and the full test suite |

A security advisory costs a fast-tier pull request. The slow tier picks
the change up at the next step.

**Exit:** every step in the staircase is complete, and the slow tier
passes on the main branch.

## Staging

**Goal:** build and test the infrastructure that the deployment view
describes, and bring it together with the development code.

**Records:** ADRs recorded in this phase are mostly production ones: the
decisions that the prototype and development exposed, settled once the
infrastructure is real.

**Exit:** the quality scenarios in chapter 10 that apply before release
pass in staging.

## Production

**Goal:** move the documentation and the system to production status.

The documentation is the deliverable from here on. Later work is handled
one feature at a time, through the route in
[Working with the Implementation](implementation.md).

## Where records live

| What | Where | From phase |
|---|---|---|
| What the system is and does in production | The production decision log, the arc42 chapters, and the API, message and data sources of truth | Design |
| How the system is built, checked and run outside production | The [Development and Delivery decision log](decisions.md) | Development |
| Who uses the system, what they need, and how they interact with it | The [requirements documents](../requirements/index.md) | Design |
| Screens, operations and entities, linked to use-case steps | The UI schematic | Prototype |
| One task's choices | The spec's "Decisions already made" | Development |
| Discarded work, assumptions and what was learned | The [History](history/index.md) records, one per phase | Every phase |

The two decision logs follow the rule in
[How This Documentation Is Organised](../about/structure.md). The history
records are kept apart from both: they describe how the project reached
its first release, and aren't part of the deliverable.

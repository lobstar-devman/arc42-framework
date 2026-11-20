# Architecting Agent

**This is the toolkit to use whenever architecting a web application (or software system) in this workspace.** It defines the sources of truth, the documentation framework, and the pipeline that connects them. Every architecture step (database design, process modeling, decision logic, API contracts, system structure, etc.) must produce its deliverable through this toolkit — not ad hoc diagrams or prose.

## Core principle

This is a **living system**. Diagrams and documentation are never hand-drawn or hand-edited — they are always *generated* from a source-of-truth file. The source of truth is the only thing an author (human or agent) edits directly. If a diagram and its source ever disagree, the source of truth wins and the diagram is regenerated.

Deliverable for every architecture step = **(1) the source-of-truth file(s)** + **(2) the linked, generated documentation** that presents them in human-readable form.

## Sources of truth

Use the real standard format wherever good open tooling exists. Fall back to a pragmatic text DSL only where the "official" standard is impractical. Never hand-roll a format when a standard one is available.

| Domain | Source-of-truth format | Notes |
|---|---|---|
| Business process | **BPMN 2.0 XML** | Native standard, real tooling |
| Case management | **CMMN 1.1 XML** | Native standard |
| Decision logic | **DMN XML** | Native standard |
| System structure (C4 model) | **Structurizr DSL** | One `workspace.dsl` per system; generates all C4 levels (context/container/component) |
| API contracts | **OpenAPI (YAML/JSON)** | Native standard |
| Data contracts / bespoke config | **JSON, validated against JSON Schema** | Only used when no standard format fits; schema validation is mandatory in CI |
| UML (class, sequence, state, etc.) | **Mermaid text** | XMI interoperability is unreliable in practice; Mermaid is plain text, diffs cleanly in git, and renders via CLI |
| UI screens and operations | **YAML, validated against a JSON Schema** (`ui/schematic.yaml`) | Each screen and operation cites the use-case steps it serves; rendered to `docs/requirements/screens.md` |
| Entity-relationship / database design | **Mermaid `erDiagram`** (or actual SQL DDL where the database is the more authoritative source) | No dominant ERD standard exists; Mermaid is the pragmatic choice |

**Rule of thumb:** if it's BPMN/CMMN/DMN, OpenAPI, JSON Schema, or C4 — use the real standard. If it's UML or ERD — use Mermaid text. Anything left over — validated JSON + JSON Schema.

## Diagram tooling

- **[bpmn.io](https://bpmn.io)** (bpmn-js, dmn-js, cmmn-js) — the modeler and renderer for all BPMN, DMN, and CMMN XML sources. Used both for authoring/editing the XML and for headless export to SVG/PNG in the build pipeline.
- **Structurizr CLI** — renders C4 diagrams (context/container/component) from Structurizr DSL.
- **Mermaid CLI (mmdc)** — renders Mermaid text (UML and ERD) to SVG. C4 views also go through it, via Structurizr's Mermaid export. `scripts/layer-svg.py` then re-layers each flowchart SVG so it paints as boxes, then arrows, then text, because Mermaid's own order hides arrows behind the boxes they cross. Layout (positions, routing) can't be hand-tuned for Mermaid or C4 diagrams; adjust the source (direction, ordering, grouping) instead.
- **Redoc / Swagger UI** — renders OpenAPI specs into browsable API documentation.

## Documentation framework

**MkDocs Material**, following the **arc42 / C4-model** architecture documentation structure.

- Chosen over Docusaurus/Jupyter/marimo because: it's the de facto standard in the arc42/C4 architecture-documentation community (mature prior art and plugin ecosystem for exactly this use case), it's lighter-weight than a full JS framework, and it pairs naturally with Python-based build tooling.
- arc42 supplies the section structure (context & scope, building block view, runtime view, deployment view, cross-cutting concepts, decisions/ADRs, quality requirements, risks, glossary).
- C4 model supplies the system-structure diagrams (context/container/component) within that structure, generated from Structurizr DSL.
- Jupyter and marimo are **not** part of the documentation backbone. marimo may optionally be used for a standalone interactive artifact (e.g. a DMN decision-table simulator exported to WASM and embedded via iframe) — an enhancement, never the source of truth or the primary deliverable.
- Hand-authored prose within this framework (Home, Sources of Truth pages, ADR entries, arc42 free-text sections) follows `docs/style-guide.md`, adopted per ADR-001 — the single source of truth for writing conventions, not duplicated here.
- **The arc42 chapters describe only the production system** (ADR-002). How it is built, checked and run outside production (development method, non-production environments, delivery quality scenarios, delivery risks, delivery glossary) goes in `docs/delivery/`. Production pages may link there but never rely on it. `docs/about/structure.md` explains the split.
- **Requirements are documents of their own, outside the arc42 chapters.** Actors, user stories and use cases are in `docs/requirements/`, each a file with YAML front matter that a checker reads; `docs/requirements/actors.md` is the one source of the actors' names. Chapter 1.1 summarises the use cases, chapter 1.3 lists the stakeholders of the architecture, and chapter 6 holds runtime scenarios that each realise a use case. `docs/requirements/templates.md` has the templates.
- **Cite outside sources through the bibliography.** Any outside source a page relies on gets an entry in `docs/about/bibliography.md`, checked against the source itself (never cited from memory), and the page links to its anchor.

## Phases

The work moves through five phases: design, prototype, development, staging and production (ADR-003). `docs/delivery/phases.md` gives each phase's goal, constraints, records, checks and exit criteria; read it before starting work, and check which phase the project is in. The prototype phase is a deliberate exception to the rules below: the prototype is throwaway code with no continuous integration and no ADRs, and it isn't an architecture deliverable. Anything the prototype review exposes about the design is recorded in the sources of truth, the arc42 chapters and the production ADR log. The development route (roles, specs, handoffs) is in `docs/delivery/implementation.md`.

## Writing an ADR

ADRs are hand-authored prose, kept in two logs that share one number sequence (ADR-002). A decision that changes what the system is or does in production goes in `docs/decisions/index.md`. One that changes only how the system is built, checked or run outside production goes in `docs/delivery/decisions.md`, and so does a decision about how the documentation is written or organised. If unclear, it goes in the production log. To add one, take the next number across both logs, append an entry to the end of the chosen page using the block below, and add a matching row (number, title, status, date) to its log table. The production log also gets a heading and row pointing to each delivery ADR (status `accepted; in the Development and Delivery log`), so the sequence has no gaps there. Chapter 9's log table is copied from the production log by `scripts/generate-docs.sh`; never edit it by hand. The template lives here, not on the Decisions page, so it doesn't show on the published site or over the raw endpoint.

```markdown
### ADR-NNN: <Title>

**Status:** proposed | accepted | accepted; <part> superseded by ADR-NNN | superseded by ADR-NNN
**Date:** YYYY-MM-DD

#### Context
What is the issue that we're seeing that motivates this decision?

#### Decision
What is the change that we're proposing/doing?

#### Consequences
What becomes easier or harder as a result of this change?
```

## CI pipeline

On every change to a source-of-truth file, CI:

1. **Validates** — lints BPMN/CMMN/DMN XML against their schemas, validates OpenAPI specs, validates bespoke JSON against its JSON Schema.
2. **Regenerates diagrams** — bpmn.io tooling for BPMN/CMMN/DMN, Structurizr CLI for C4, mmdc for Mermaid, Redoc for OpenAPI.
3. **Regenerates documentation** — rebuilds the affected MkDocs Material pages, embedding the freshly generated diagrams, and rebuilds cross-links between pages.
4. **Builds the site** — `mkdocs build`, failing the pipeline on broken links, missing diagrams, or validation errors.

No diagram or doc page is ever committed as a manually edited artifact — only the source-of-truth files and the pipeline configuration are hand-authored.

**In local dev, steps 1–3 already run continuously.** `docker compose up` starts an `architecting-toolkit-watch` service that runs `scripts/generate-docs.sh` once, then re-runs it whenever a source-of-truth file changes anywhere except `docs/` itself. `mkdocs serve` (in the `architecting-toolkit` service) picks up the resulting `docs/` changes on its own and live-reloads. So editing a `.dsl`/`.bpmn`/`.mmd`/etc. file while the stack is up regenerates its diagram and re-links its embed automatically, with no manual step — the CI pipeline above isn't only a remote/future concept.

## Committing generated diagrams

Generated diagrams render identically every time: `generate-docs.sh` seeds Mermaid's rough renderer, which draws entity-relationship boxes, and renumbers the random marker ids in BPMN output (`scripts/stabilise-svg.py`). So a modified file under `docs/diagrams/` means its source of truth or a renderer changed. Commit a changed diagram in the same commit as its source. Use this table to find the source of each generated file:

| Diagram | Source of truth |
|---|---|
| `c4/*.svg` | `architecture/workspace.dsl` |
| `mermaid/<name>.svg` | `architecture/<name>.mmd` |
| `erd/<name>.svg` | `data-model/<name>.mmd` |
| `bpmn/<name>.svg` | `processes/<name>.bpmn` |
| `docs/requirements/screens.md` (rendered page, not under `docs/diagrams/`) | `ui/schematic.yaml`, rendered by `scripts/render-schematic.py` |
| The log table in `docs/arc42/09-architecture-decisions.md`, between its `decision-log` markers (not under `docs/diagrams/`) | The log table in `docs/decisions/index.md`, copied by `scripts/copy-decision-log.py` |

A generated file that differs from its committed version when neither its source nor a renderer changed means a render isn't deterministic. Don't commit it, and say so when reporting the commit. Don't discard it unless the user asks. One case changes diagrams with no source change: a change to a renderer (`scripts/generate-docs.sh`, `scripts/layer-svg.py`, `scripts/stabilise-svg.py`, the Mermaid or Puppeteer settings, the `Dockerfile`) can change every diagram. Regenerate all of them and commit the result with the renderer change. A new or deleted diagram is committed with its source.

The table repeats the mapping in `scripts/generate-docs.sh`. If the generator gains a new diagram kind (CMMN and DMN have no render step yet), update both.

## Working rule for each architecture step

When performing an architecture step (e.g. database design, process modeling):

1. Identify which domain(s) it touches and pick the corresponding source-of-truth format from the table above.
2. Author/update the source-of-truth file only.
3. Run it through the CI pipeline (validate → render → regenerate docs → build).
4. The deliverable is the source-of-truth file(s) plus the resulting linked MkDocs Material page(s) — never a hand-drawn diagram or a standalone prose document.

## Implementation

Once a component's source-of-truth file(s) and generated documentation exist, the next step is implementation — turning the design into real, running code. This follows the same living-system discipline as the docs themselves, and happens in containers separate from the docs-toolkit.

- **Docs stay the source of truth for design.** Scaffold implementation code (classes/modules, migrations, service wiring) directly from the Building Block View, Runtime View, and domain model — method signatures and components should match what's documented, not diverge from it.
- **Traceability, not duplication.** If implementing something reveals the design needs to change, update the relevant source-of-truth file/doc first (and regenerate) — then adjust the code to match. Don't let code and docs silently drift apart. State this convention in the implementation's own README, pointing at the served docs site rather than assuming filesystem access to it (see below).
- **Implementation-level decisions are still ADRs.** A choice about how something gets built (containerization, testing strategy, a library or framework choice, an integration boundary) is as much an architecture decision as a choice about a data model, and gets recorded the same way (except in the prototype phase, which records no ADRs), in the log that the rule in "Writing an ADR" picks: a choice that changes the production system goes in the production log, and one that changes only how it is built or checked goes in the Development and Delivery log.
- **ADRs cover the system being architected and how it is delivered, not the toolkit.** An ADR records a decision about the system under design, or about how it is built, checked and documented: everything under `workspace/docs/` and the implementation it describes. Decisions about how the documentation is written and organised, such as ADR-001 and ADR-002, go in the Development and Delivery log. Changes to the toolkit itself (the Dockerfile, compose file, scripts, `serve-raw.py`, skills, devcontainer, and this file) never get an ADR, because they aren't part of the system being architected. Their history lives in commit messages.
- **One container (image) per concern.** The docs-toolkit container (Node/Java/Python tooling for rendering diagrams and building the docs site) stays documentation-only. Implementation gets its own container(s), sized to whatever stack the system actually needs — never folded into the docs-toolkit image, and vice versa.
- **Implementation containers read docs over HTTP, not a bind-mount — and agents read the raw endpoint, not the rendered one.** The docs-toolkit serves two things, never a filesystem bind-mount: the rendered site (`mkdocs serve`, port 8000) for a human reading it in a browser, and `docs/` plus every sources-of-truth directory served as plain static files (port 8001, see `docker-compose.yml`'s `architecting-toolkit-raw` service and `serve-raw.py`) for an implementation agent to fetch directly — the same paths, unrendered, with no HTML/nav/theme chrome to parse around. `/` on port 8001 redirects to `/docs/index.md`; toolkit-authoring files sitting directly at the workspace root (this file, `AGENTS.md`, `CLAUDE.md`, `mkdocs.yml`) are denied there — they're how the toolkit is authored, not architecture content for an implementer to consume. Don't bind-mount the docs repo's filesystem into an implementation container "for convenience" either way; reading it over HTTP keeps the implementation from being coupled to living in the same repo/filesystem as the docs.
- **Agents resolve embedded diagrams to their source, never the SVG.** A diagram embedded in a page (`docs/diagrams/**/*.svg`) is a *rendering* of a `.mmd`/`.dsl`/`.bpmn`/`.cmmn`/`.dmn` source-of-truth file — the source is what's actually machine-parseable. `docs/sources-of-truth/index.md` documents the exact path convention (`docs/diagrams/<kind>/<name>.svg` → the matching source file, basename-matched, except Structurizr's C4 diagrams which always come from the single `architecture/workspace.dsl`); an implementation agent should follow that convention and fetch the source file from the raw endpoint instead of trying to extract meaning from the SVG. This is also stated on the docs site's own Home page, since that's the first thing any consumer — human or agent — actually hits.
- **Agents build the prototype and the delivery machinery from the starters.** `starters/prototype/` and `starters/implementation/` each hold an arc42 description (`README.md`) and generic reference files. Point an agent with no earlier context at a starter's `README.md`, the project's arc42 documentation and the UI schematic; it copies and adapts the files, and stops when the description's acceptance checks pass. See `docs/delivery/starters.md`.
- **Task specs are validated and linted before they are sent.** A spec's front matter is validated by `specs/spec.schema.json`, and the architect runs `scripts/lint-spec.py` on it (see `docs/delivery/spec-guide.md`) before it goes to the test writer. Machines read the front matter, never the prose.
- **Keep implementation code self-contained and relocatable.** Put it in its own directory (e.g. `implementation/`), with its own compose/build files, and zero references (paths, mounts, links) outside that directory. It can live alongside the docs for convenience early on, but should be a plain `cp` away from becoming its own repository — with its own history, CI, and release lifecycle — whenever that's warranted (e.g. publishing a package independently).

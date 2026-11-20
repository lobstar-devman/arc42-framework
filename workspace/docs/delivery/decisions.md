# Development and Delivery Decisions

Decisions about how the system is built, checked and run outside production. Decisions about the production system itself are in [Decisions (ADRs)](../decisions/index.md). Both logs share one number sequence: a number is used once, in one log.

## Log

| # | Title | Status | Date |
|---|---|---|---|
| [ADR-001](#adr-001-adopt-mdns-technical-writing-guidance-as-the-documentation-style-guide) | Adopt MDN's technical writing guidance as the documentation style guide | accepted | 2026-09-08 |
| [ADR-002](#adr-002-keep-development-and-delivery-apart-from-the-production-architecture) | Keep development and delivery apart from the production architecture | accepted | 2026-11-08 |
| [ADR-003](#adr-003-work-in-phases-with-a-throwaway-prototype-before-development) | Work in phases, with a throwaway prototype before development | accepted | 2026-11-20 |

### ADR-001: Adopt MDN's technical writing guidance as the documentation style guide

**Status:** accepted
**Date:** 2026-09-08

#### Context

Hand-authored prose on this site — the Home page, the Sources of Truth
overviews, ADR entries, and free-text cross-cutting sections — had no
shared writing convention. As more pages accumulate from different
authors, human and agent, tone, terminology, and structure risk drifting
apart, which makes the site slower to read and harder to trust.

#### Decision

Adopt the guidance from MDN's
[technical writing blog post](https://developer.mozilla.org/en-US/blog/technical-writing/)
as this project's documentation style guide, captured in
[style-guide.md](../style-guide.md). It covers clarity, conciseness, and
consistency; page structure (introduction, then what → why → how);
worked examples; list, link, and image formatting; inclusive language;
and a proofreading pass before publishing. The guide applies only to
hand-authored prose — generated content (BPMN/CMMN/DMN labels, OpenAPI
descriptions, Structurizr DSL element names, Mermaid node text) follows
its own source-of-truth format's conventions instead.

#### Consequences

Hand-authored pages gain a consistent voice and structure, and authors
spend less time deciding how to phrase a page from scratch. The
trade-off is one more document to keep current if MDN revises its
guidance, and a small upfront cost for new contributors to read the
guide before writing their first prose page.

### ADR-002: Keep development and delivery apart from the production architecture

**Status:** accepted
**Date:** 2026-11-08

#### Context

A documentation set covers two subjects: the production system, and how
it is built, checked and run outside production. Decisions about the
second, such as coding rules, review, CI and test environments, could go
another way without changing the product. When both subjects share the
arc42 chapters and one decision log, the decisions that shape the
product are harder to find.

Practitioner guidance supports keeping them apart:

- **arc42** keeps its decisions section for significant decisions
  ([arc42 FAQ C-9-1](../about/bibliography.md#arc42-faq-c-9-1)), suggests splitting a large
  documentation set into linked parts
  ([arc42 FAQ J-1](../about/bibliography.md#arc42-faq-j-1)), and groups development concepts
  apart from the others ([arc42 FAQ C-8-2](../about/bibliography.md#arc42-faq-c-8-2)).
- **Views by stakeholder concern:** the architecture description
  standard organises views this way
  ([ISO/IEC/IEEE 42010:2022](../about/bibliography.md#iso-42010-2022)). Developers' concerns
  have a view of their own in the 4+1 model
  ([Kruchten, 1995](../about/bibliography.md#kruchten-1995)) and in the Development
  viewpoint ([Rozanski and Woods, 2011](../about/bibliography.md#rozanski-woods-2011)).
- **The Software Guidebook** describes the development environment in
  its own section
  ([Brown](../about/bibliography.md#brown-software-guidebook)).

arc42 and Nygard count construction techniques as architecturally
significant ([Nygard, 2011](../about/bibliography.md#nygard-2011)), so those decisions are
recorded, but in a log of their own.

#### Decision

- **The production architecture covers only the production system.**
  arc42 chapters 1 to 12 and the production decision log describe what
  the system is and does.
- **Development and Delivery is a section of its own,** with the
  development method, non-production environments, delivery quality
  requirements, delivery risks and technical debt, a glossary, and its
  own decision log.
- **The rule for where a decision goes:** one that changes what the
  system is or does in production goes in the production log; one that
  changes only how it's built, checked or run outside production goes
  in the Development and Delivery log; if unclear, the production log.
- **Decisions about how the documentation is written and organised go in
  the Development and Delivery log,** because they change nothing about
  the system in production.
- **One number sequence across both logs.** A number is used once, in
  one log. Each Development and Delivery ADR has a heading and a row in
  the production log that point to it, so the sequence has no gaps there
  and links to its anchor resolve.
- **Production chapters may link to Development and Delivery,** but
  never rely on it.
- **Outside sources are cited through the
  [Bibliography](../about/bibliography.md).**
  [How This Documentation Is Organised](../about/structure.md) describes
  the structure.

#### Consequences

A reader of the production architecture sees only the system, and its
decision log holds only decisions about it.

The trade-offs are listed below.

- **There are two logs to look in.** The shared sequence and the
  pointers in the production log keep every number findable.
- **The pointers must be kept** for as long as anything links to the
  old anchors.
- **Some topics sit on the line,** such as quality scenarios about
  change safety. Each is placed by the rule, and moved later if the rule
  places it differently.

### ADR-003: Work in phases, with a throwaway prototype before development

**Status:** accepted
**Date:** 2026-11-20

#### Context

A system that nobody has seen yet gets its first useful feedback when
stakeholders can use it. The checks that suit a mature production system,
such as an ADR for every choice, separate spec, test and code sessions,
protected paths and full continuous integration on every pull request,
cost time that a design still under review can't repay. Each check also
holds the work to the standard of the finished system before the design is
known to be right.

A requirement written as architecture reaches stakeholders in a form they
can't easily judge. A story says who needs what, and why. A use case says
how a person and the system interact, step by step, with a path for each
alternative and failure. A screen shows the same interaction in a form that
stakeholders can try.

#### Decision

- **The work moves through five phases:** design, prototype, development,
  staging and production. Each has a goal, constraints, records, checks and
  exit criteria, set out in [Phases](phases.md).
- **Requirements are documents of their own,** outside the arc42 chapters:
  actors, user stories and use cases, with each use-case step citing the
  story clauses it serves. Chapter 1.1 summarises the use cases, and
  chapter 1.3 lists only the stakeholders of the architecture.
- **A throwaway prototype comes before development,** with no continuous
  integration, no ADRs and no protected paths. Its code isn't carried
  forward. Decisions that the prototype review exposes become ADRs in the
  production log.
- **A UI schematic is kept,** linking each screen and operation to the
  use-case steps it serves, so a checker can follow every story clause
  through to a screen.
- **Development proceeds as a staircase of use-case slices,** each delivered
  as tasks within one module, under two tiers of continuous integration.
  The architect declares a step feature-complete, and the person confirms
  it.
- **A history record per phase** keeps discarded work and what was
  learned, apart from the deliverable.
- **The production/delivery split stays,** as set out in
  [ADR-002](#adr-002-keep-development-and-delivery-apart-from-the-production-architecture).

#### Consequences

The first release is shaped by stakeholders' use of the screens rather than
by the architecture alone, and the checks that cost the most apply once the
design has settled.

The trade-offs are listed below.

- **There are more records to keep linked.** The link checker reports a
  story clause, use-case step or screen that nothing cites.
- **The prototype is paid for and thrown away.** Its cost is accepted
  against the cost of building the wrong system.
- **A security fix waits for the slow tier to run** at the next step, and
  passes through the fast tier on its own pull request in the meantime.
- **The phase boundaries are judgement calls.** A project that skips a phase
  records the reason in its history record.

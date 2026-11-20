# Requirements

> **Status:** stub — hand-authored. Complete the requirements in the design
> phase. The roles named in
> [Introduction & Goals](../arc42/01-introduction-and-goals.md) accept them
> before the prototype starts.

This section says who uses the system, what they need from it, and how
they interact with it. It sits beside the arc42 chapters rather than
inside them. Chapter 1.1 is a short summary that links here, as arc42
suggests ([arc42 section 1](../about/bibliography.md#arc42-section-1)), and
the use cases are the outside view of the system that chapter 6's runtime
scenarios realise from the inside.

## The records

| Record | Holds | Ids |
|---|---|---|
| [Actors](actors.md) | Each person or system that uses the system in production: a description, and the organisation it belongs to | `A-clerk` |
| [Stories](stories/index.md) | User stories, each with what's needed, who needs it and why, then its clauses: the acceptance criteria that stakeholders agree to | `US-3`, clause `US-3.2` |
| [Use cases](use-cases/index.md) | Use cases in the fully dressed form, each step and extension citing the story clauses it serves | `UC-4`, step `UC-4.2`, extension `UC-4.2a` |

Stories and use cases answer different questions. A story says who needs
what, and why. A use case says how an actor and the system interact to
meet that need, step by step, with an extension for each alternative and
failure. A story such as "a user changes a delivery address" doesn't show
that there's a form, a confirmation, and another path when the address is
invalid. The use case's extensions do. The prototype is built from the
use cases.

A fully dressed use case has the fields below
([Wikipedia](../about/bibliography.md#wikipedia-use-case)).

- its primary actor;
- its scope and level;
- the stakeholders and their interests;
- its preconditions;
- its minimal and success guarantees;
- its trigger;
- its main success scenario;
- its extensions.

## How the records link

Each record is a Markdown file with YAML front matter, so that a checker
can read ids and links without parsing prose. The links run in one
direction:

- a use-case step or extension cites the story clauses it serves;
- a story and a use case name their actors by id;
- a story clause that no use-case step or extension cites is a gap, and so
  is a cited clause that doesn't exist.

[Actors](actors.md) is the one source of the actors' names. Chapter 8 maps
each actor to its roles, and chapter 1.3 lists the stakeholders of the
architecture, which are a different set of people from the actors.

## Writing the records

[Templates](templates.md) holds a template for each record. Each story and
use case is one file, named by its id, in `stories/` or `use-cases/`, and
is listed on that folder's index page. The phase that these records belong
to, and its exit criteria, are in [Phases](../delivery/phases.md#design).

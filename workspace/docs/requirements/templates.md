# Templates

> **Status:** stub — hand-authored. Adapt the templates to the project.

This page holds a template for each requirements record. Copy a template
into a new file, replace each placeholder in angle brackets, and keep the
front matter: a checker reads its ids and links. A story or use case is one
file, named by its id, in `stories/` or `use-cases/`. Ids follow the
patterns in [Requirements](index.md#the-records).

## Actors

[Actors](actors.md) is one file. Its front matter lists every actor, and the
body describes each one.

```markdown
---
actors:
  - id: A-<name>
    name: <Actor name>
    organisation: <The organisation the actor belongs to, or "none">
---

# Actors

## A-<name>: <Actor name>

<Who or what the actor is, and what it does with the system.>
```

## A story

A story names its actors by id. Each clause is an acceptance criterion that
stakeholders agree to, and a use-case step or extension cites it.

```markdown
---
id: US-<N>
title: <Short title>
actors: [A-<name>]
clauses:
  - id: US-<N>.1
    text: <An acceptance criterion>
  - id: US-<N>.2
    text: <Another acceptance criterion>
---

# US-<N>: <Short title>

**As** <actor>, **I need** <what is needed>, **so that** <why>.

## Clauses

1. **US-<N>.1:** <The criterion, in full.>
2. **US-<N>.2:** <The criterion, in full.>
```

## A use case

A use case in the fully dressed form
([Wikipedia](../about/bibliography.md#wikipedia-use-case)). The front matter
lists each step and extension with the story clauses it serves, and the body
gives the text of each.

```markdown
---
id: UC-<N>
title: <A verb phrase that names the actor's goal>
primary_actor: A-<name>
other_actors: []
scope: <The system, or the part of it, that the use case covers>
level: <The level of the goal>
steps:
  - id: UC-<N>.1
    serves: [US-<N>.1]
  - id: UC-<N>.2
    serves: [US-<N>.2]
extensions:
  - id: UC-<N>.1a
    at: UC-<N>.1
    serves: [US-<N>.2]
---

# UC-<N>: <Title>

## Primary actor

<The actor's name, as in Actors.>

## Scope and level

<What the use case covers, and the level of the goal.>

## Stakeholders and interests

- <Stakeholder>: <what they want from the use case>

## Preconditions

- <What must be true before the use case starts.>

## Guarantees

**Minimal:** <What the system guarantees even if the use case fails.>
**Success:** <What the system guarantees when the use case succeeds.>

## Trigger

<The event that starts the use case.>

## Main success scenario

1. **UC-<N>.1:** <The actor or the system does something.>
2. **UC-<N>.2:** <The next step.>

## Extensions

- **UC-<N>.1a:** <An alternative or failure at step 1, and what happens.>
```

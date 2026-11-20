# 8. Cross-cutting Concepts

> **Status:** stub — not yet generated. This page is populated by the CI
> pipeline from the sources of truth listed below when they exist.

## Domain Model
_Entity-relationship view — generated from Mermaid `erDiagram` or the
authoritative SQL DDL._

```
<!-- embed: diagrams/erd/domain-model.svg -->
```

## Business Rules / Decision Logic
_Generated from DMN decision tables via bpmn.io tooling._

## Security, Persistence, and other cross-cutting concerns
_For security, map each actor in [Actors](../requirements/actors.md) to its
roles. The actors file is the one source of the actors' names._

_Free text, hand-authored, linking out to the relevant source-of-truth
diagrams above, and following the [Documentation Style Guide](../style-guide.md)._

**Sources of truth:** `data-model/*.mmd` or `data-model/schema.sql`,
`decisions/*.dmn`.

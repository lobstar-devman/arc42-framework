# UI Schematic

> **Status:** stub — populated during the prototype phase.

The UI schematic is the source of truth for the system's screens. It lists
each screen with its address, the operations performed on it, the entities
those operations act on, and the use-case steps that each one serves. A
checker follows the links from a story clause, through a use-case step, to
a screen or operation, and lists whatever isn't linked. The
[Screens](../requirements/screens.md) page is generated from it, and a
prototype agent reads the schematic from this documentation, never from a
copy, so it has one source of truth.

The schematic is one YAML file, `ui/schematic.yaml`, validated by
`ui/schematic.schema.json`. It is written in the prototype phase and kept
after the prototype is thrown away. In the development phase it also says
which API operation each operation calls, and holds the screens' addresses
and labels, so specs refer to it as they refer to the API contract.

## The format

The example below is an illustration, not part of this project's data.

```yaml
start: S-orders
entities:
  - name: Order               # as in the domain model
    building_block: Orders    # as in chapter 5
screens:
  - id: S-orders
    address: /customers/:customerId/orders
    title: Orders
    use_cases: [UC-4.1]
    shows:
      - entity: Order
        fields: [reference, status]
    operations:
      - id: OP-open-order
        label: Open an order
        kind: navigate        # navigate, create, update, delete or run
        acts_on: Order
        goes_to: S-order
        use_cases: [UC-4.2]
```

| Field | Holds |
|---|---|
| `start` | The screen where a user starts |
| `entities` | Each entity that operations act on, with the building block that owns it |
| `screens[].id`, `address`, `title` | The screen's identity: an id of the form `S-<name>`, its address in the interface, and its title |
| `screens[].use_cases` | The use-case steps and extensions that the screen serves |
| `screens[].shows` | The entities the screen shows, with the fields |
| `operations[]` | What a user does on the screen: an id of the form `OP-<name>`, a label, a kind, the entity it acts on, the screen it leads to, and the use-case steps it serves |
| `operations[].api_operation` | The `operationId` of the API operation that the operation calls |

## What the checker verifies

`scripts/check-requirement-links.py` runs on the requirements documents in
the design phase, and on the schematic too from the prototype phase on. It
reports a problem when:

- a story clause isn't cited by any use-case step or extension;
- a use case cites a clause that doesn't exist;
- a story or use case names an actor that isn't in
  [Actors](../requirements/actors.md);
- a use-case step or extension has no screen or operation (from the
  prototype phase on);
- a screen or operation cites no use-case step;
- an entity isn't in the domain model, or its building block isn't named in
  chapter 5 or `architecture/workspace.dsl`;
- an operation's `goes_to` names no screen;
- a screen can't be reached from `start`;
- an operation's `api_operation` isn't in `apis/*.openapi.yaml`, or is
  missing from a create, update, delete or run operation once development
  starts.

The phase comes from `current_phase` in the front matter of
[Phases](../delivery/phases.md). `generate-docs.sh` runs the checker in
report-only mode, so the documentation builds while a phase is in
progress and problems remain. Run it without `--report-only` in continuous integration, and at
each phase's exit.

## Why YAML

A YAML file can hold a screen's several operations and their links without
prose that a machine has to parse. A Markdown table can't, and a diagram
in Mermaid or draw.io shows the flow but can't hold fields, kinds and
use-case links. The flow diagram on the Screens page is generated from the
schematic for that reason.

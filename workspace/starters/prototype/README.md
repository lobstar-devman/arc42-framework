# Prototype Starter

> **Status:** template. Read it in place. Copy the files in `files/` into the
> prototype, and adapt them to the stack you choose.

This is an arc42 description of a throwaway prototype. If you are an agent
starting with no earlier context, read this file first, then the project's own
arc42 documentation (chapters 1 to 5), its requirements documents and its UI
schematic, all served by the raw endpoint. Build the prototype described here,
copy and adapt the reference files, and stop when the acceptance checks in
section 10 pass.

**The prototype is thrown away.** Its code is never carried forward into the
system. Say so in the prototype's own README.

## 1. Introduction and Goals

### Requirements overview

The prototype lets stakeholders use the system's screens and journeys before
any production code exists. It shows every screen in the UI schematic at its
address, performs every operation against invented data, and moves between
screens along the operations that lead to them. The stakeholders named in
chapter 1.3 use it, and their feedback goes back into the requirements, the
schematic and the design.

### Quality goals

| Priority | Goal | Meaning here |
|---|---|---|
| 1 | Usable | A reviewer can follow each use case's main success scenario and its extensions |
| 2 | Complete | Every screen and operation in the schematic is present |
| 3 | Disposable | The prototype is cheap to build, and can't become the product by accident |

### Stakeholders

| Role | Expects |
|---|---|
| Reviewers named in chapter 1.3 | Screens they can click through, with believable data |
| Architect | Feedback recorded against the use cases and the schematic |
| The agent that builds it | One source for the screens and operations, which is the schematic |

## 2. Constraints

- **Read the UI schematic from the architecture documentation, never from a
  copy.** Fetch it from the raw endpoint, for example
  `http://architecting-toolkit-raw:8001/ui/schematic.yaml`. Don't keep a
  hand-edited copy: if a screen is wrong, the schematic is wrong, and it is
  fixed there.
- **Mock every operation.** No screen calls a real server, and no real data
  appears.
- **The code needn't follow the building block view.** Its only job is to fill
  the screens and move between them.
- **No continuous integration, no ADRs, no protected paths.** One agent does the
  analysis and the coding.
- **Keep the prototype apart.** It lives in its own repository or folder,
  named as a prototype, so it can't become the product.
- **Use a wireframe look.** Reviewers judge content and flow, not finish.
- **Record where the copy came from.** Write the commit that the starter came
  from to a file, `STARTER_COMMIT`, in the prototype. The commit is in
  `starters/TEMPLATE_COMMIT` in a project that was created from the template.

## 5. Building Block View

Choose the stack that fits the project. The reference files are plain
JavaScript and Python, and work with any front end.

| File | Does | Adapt |
|---|---|---|
| `files/wireframe.css` | The wireframe style sheet: grey boxes, system fonts, a banner that says the prototype is thrown away | Add a class only when a screen needs one |
| `files/seed-from-schematic.py` | Reads the schematic and writes `schematic.json` and one JSON file of sample rows for each entity | Nothing |
| `files/data-store.js` | An in-memory data store with list, get, create, update and remove | Nothing |
| `files/mock-api.js` | Performs each operation in the schematic against the store, by its kind, and records which screens and operations were used | Add a handler for each `run` operation |
| `files/check-coverage.py` | Fails if a screen or operation in the schematic is missing from `coverage.json`, or is extra | Nothing |

The navigation is built from the schematic: a link for each screen at its
address, and each operation's `goes_to` as a link between screens. The data
stores are seeded from the schematic's entities.

## 8. Cross-cutting Concepts

- **The schematic is the one source.** Screens, addresses, titles, operations
  and entities come from it. A screen shows the fields that the schematic lists.
- **Each operation does what its kind says.** `navigate` goes to a screen,
  `create`, `update` and `delete` change the data store, and `run` does what its
  handler says.
- **The prototype writes `coverage.json`.** It lists the screens shown and the
  operations performed, so that the coverage check can compare them with the
  schematic.
- **Show the banner on every screen.** It says that the prototype is thrown
  away.

## 10. Quality Requirements

Each scenario below is an acceptance check. You have finished when all of
them pass.

| ID | Check | Passes when |
|---|---|---|
| AC-1 | Open each screen's address | Each shows its title, address and the entities in `shows` |
| AC-2 | Perform each operation | It does what its kind says, against the data stores |
| AC-3 | Run `check-coverage.py` with the prototype's `coverage.json` | No problem is reported |
| AC-4 | Compare the data stores with the schematic's entities | Each entity has a store, seeded by `seed-from-schematic.py` |
| AC-5 | Look at every screen | The banner is present |
| AC-6 | Read the prototype's README | It says the prototype is thrown away, and names the schematic's source |
| AC-7 | A reviewer follows each use case's main success scenario | Every step can be done, and each extension has a path |
| AC-8 | Read `STARTER_COMMIT` | It holds the commit that the starter came from |

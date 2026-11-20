// A mocked API layer for the prototype. Every operation in the UI schematic is
// performed here against the data store, so no screen calls a real server.
//
//   const api = createMockApi({ schematic, store });
//   await api.perform("OP-create-order", { status: "new" });
//
// An operation's kind says what it does:
//
//   navigate  returns the screen it goes to, `goes_to`
//   create    adds a row to the entity it acts on
//   update    changes the row whose id is in the payload
//   delete    removes the row whose id is in the payload
//   run       does whatever handlers[operationId] says, or reports success
//
// The layer records each screen shown and each operation performed, so the
// prototype can write coverage.json for check-coverage.py.

export function createMockApi({ schematic, store, handlers = {}, delayMs = 0 }) {
  const operations = new Map();
  for (const screen of schematic.screens ?? []) {
    for (const op of screen.operations ?? []) operations.set(op.id, { ...op, screen: screen.id });
  }
  const screensShown = new Set();
  const operationsPerformed = new Set();

  const pause = () => (delayMs ? new Promise((resolve) => setTimeout(resolve, delayMs)) : Promise.resolve());

  return {
    // Call when a screen is shown.
    visit(screenId) {
      if (!(schematic.screens ?? []).some((s) => s.id === screenId)) {
        throw new Error(`${screenId} isn't a screen in the schematic`);
      }
      screensShown.add(screenId);
    },

    async perform(operationId, payload = {}) {
      const op = operations.get(operationId);
      if (!op) throw new Error(`${operationId} isn't an operation in the schematic`);
      await pause();
      operationsPerformed.add(operationId);
      switch (op.kind) {
        case "navigate":
          return { goesTo: op.goes_to };
        case "create":
          return { row: store.create(op.acts_on, payload) };
        case "update":
          return { row: store.update(op.acts_on, payload.id, payload) };
        case "delete":
          store.remove(op.acts_on, payload.id);
          return { ok: true };
        case "run": {
          const handler = handlers[operationId];
          return handler ? await handler(payload, store) : { ok: true };
        }
        default:
          throw new Error(`${operationId} has the unknown kind ${op.kind}`);
      }
    },

    // The screens shown and operations performed so far, as check-coverage.py reads them.
    coverage() {
      return { screens: [...screensShown].sort(), operations: [...operationsPerformed].sort() };
    },
  };
}

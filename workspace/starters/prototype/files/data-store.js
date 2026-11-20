// A JSON data store for the prototype, in memory. Entities are named as in the
// UI schematic, and each holds a list of rows, so a screen can list, show,
// create, change and remove rows without a server. Nothing is kept between
// page loads: reloading restores the seed data, which suits a demonstration.
//
//   const store = createStore({ Order: [{ id: "1", status: "open" }] });
//   store.create("Order", { status: "new" });
//
// loadStore fetches the files that seed-from-schematic.py writes.

export function createStore(seed = {}) {
  const data = JSON.parse(JSON.stringify(seed));
  let counter = 1000;

  const rows = (entity) => {
    if (!data[entity]) data[entity] = [];
    return data[entity];
  };

  return {
    list(entity) {
      return rows(entity).map((row) => ({ ...row }));
    },
    get(entity, id) {
      const row = rows(entity).find((r) => r.id === id);
      return row ? { ...row } : undefined;
    },
    create(entity, fields = {}) {
      const row = { id: String(++counter), ...fields };
      rows(entity).push(row);
      return { ...row };
    },
    update(entity, id, fields = {}) {
      const row = rows(entity).find((r) => r.id === id);
      if (!row) throw new Error(`${entity} ${id} doesn't exist`);
      Object.assign(row, fields, { id });
      return { ...row };
    },
    remove(entity, id) {
      const list = rows(entity);
      const at = list.findIndex((r) => r.id === id);
      if (at < 0) throw new Error(`${entity} ${id} doesn't exist`);
      list.splice(at, 1);
    },
    snapshot() {
      return JSON.parse(JSON.stringify(data));
    },
  };
}

// Fetch `${baseUrl}/${entity}.json` for each entity and build a store from them.
export async function loadStore(baseUrl, entities) {
  const seed = {};
  for (const entity of entities) {
    const response = await fetch(`${baseUrl}/${entity}.json`);
    if (!response.ok) throw new Error(`${entity}: ${response.status} from ${baseUrl}`);
    seed[entity] = await response.json();
  }
  return createStore(seed);
}

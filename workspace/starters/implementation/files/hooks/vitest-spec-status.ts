// Vitest helper: status-driven expected failures for a spec's tests.
//
// A test says which spec it proves by using specTest in place of test:
//
//   specTest("SPEC-12", "refuses an empty name", () => { ... });
//
// The helper reads that spec's `status` from its front matter and sets what the
// test is expected to do:
//
//   draft, ready   the spec's tests aren't written yet, so they are skipped
//   tested         the tests are proved but the code isn't merged: each test is
//                  expected to fail, and a test that passes fails the run,
//                  because it proves nothing about missing code
//   done           the code is merged: each test must pass
//   superseded     as done, until a later spec changes the tests
//
// A spec id with no spec file is an error. The folder of specs is `specs/` under
// the directory that Vitest runs in, or the SPEC_DIR environment variable. The
// front matter is read with a small pattern, so this file needs no YAML library.
import fs from "node:fs";
import path from "node:path";
import { test } from "vitest";

type Statuses = Map<string, string>;

function frontMatter(text: string): string | null {
  const normal = text.replace(/\r\n/g, "\n");
  if (!normal.startsWith("---\n")) return null;
  const end = normal.indexOf("\n---\n", 4);
  return end < 0 ? null : normal.slice(4, end);
}

function readStatuses(dir: string): Statuses {
  const found: Statuses = new Map();
  if (!fs.existsSync(dir)) return found;
  for (const name of fs.readdirSync(dir)) {
    if (!name.endsWith(".md")) continue;
    const fm = frontMatter(fs.readFileSync(path.join(dir, name), "utf8"));
    const id = fm?.match(/^id:\s*(\S+)\s*$/m)?.[1];
    const status = fm?.match(/^status:\s*(\S+)\s*$/m)?.[1];
    if (id && status) found.set(id, status);
  }
  return found;
}

const specDir = process.env.SPEC_DIR ?? path.join(process.cwd(), "specs");
let statuses: Statuses | undefined;

export function specTest(specId: string, name: string, fn: () => unknown | Promise<unknown>) {
  statuses ??= readStatuses(specDir);
  const status = statuses.get(specId);
  if (!status) throw new Error(`${name}: no spec ${specId} in ${specDir}`);
  if (status === "draft" || status === "ready") return test.skip(name, fn);
  if (status === "tested") return test.fails(name, fn);
  return test(name, fn);
}

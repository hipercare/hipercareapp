import assert from "node:assert/strict";
import { test } from "node:test";
import { getSyntheticRun, reviewSyntheticRun } from "../src/pipelines.ts";

const id = "00000000-0000-0000-0000-000000000001";
const body = {
  action: "accept",
  statement: "demo_unchecked",
  expected_revision: 2,
  idempotency_key: id,
};

test("review client rejects invalid identifiers and missing CSRF before I/O", () => {
  assert.throws(() => getSyntheticRun("private data"));
  assert.throws(() => reviewSyntheticRun(id, body, ""));
});
test("review client uses same-origin identifier paths and CSRF body commands", async () => {
  const original = globalThis.fetch;
  const calls = [];
  try {
    globalThis.fetch = async (...args) => {
      calls.push(args);
      return new Response("{}", { headers: { "Cache-Control": "no-store" } });
    };
    await reviewSyntheticRun(id, body, "a".repeat(32));
    const [path, options] = calls[0];
    assert.equal(path, `/api/v1/synthetic-pipeline-runs/${id}/review/`);
    assert.equal(options.credentials, "same-origin");
    assert.equal(options.redirect, "error");
    assert.equal(options.cache, "no-store");
    assert.equal(options.headers["X-CSRFToken"], "a".repeat(32));
    assert.deepEqual(JSON.parse(options.body), body);
  } finally {
    globalThis.fetch = original;
  }
});
test("review client denies cacheable responses and sanitizes API failures", async () => {
  const original = globalThis.fetch;
  try {
    globalThis.fetch = async () => new Response("{}");
    await assert.rejects(getSyntheticRun(id), /must not be cached/);
    globalThis.fetch = async () => new Response("secret server failure", { status: 403 });
    await assert.rejects(getSyntheticRun(id), /^Error: Synthetic API request failed \(403\)$/);
  } finally {
    globalThis.fetch = original;
  }
});

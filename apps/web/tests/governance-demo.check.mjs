import assert from "node:assert/strict";
import { test } from "node:test";
import { applyDemo, canViewDemo, demoIntent, initialDemo } from "../src/governance-demo.ts";

await test("synthetic acceptance and revocation preserve independent self preview", () => {
  const pending = applyDemo(initialDemo, "patient", "request", 0, 1000);
  assert.equal(canViewDemo("practitioner", pending, 1000), false);
  const active = applyDemo(pending, "practitioner", "accept", 1, 1001);
  assert.equal(canViewDemo("practitioner", active, 1001), true);
  assert.equal(canViewDemo("outsider", active, 1001), false);
  const revoked = applyDemo(active, "patient", "revoke", 2, 1002);
  assert.equal(canViewDemo("practitioner", revoked, 1002), false);
  assert.equal(canViewDemo("patient", revoked, 1002), true);
  assert.deepEqual(initialDemo.history, []);
});
await test("stale or unauthorized simulated commands cannot change history", () => {
  const pending = applyDemo(initialDemo, "patient", "request", 0, 1000);
  assert.throws(() => applyDemo(pending, "practitioner", "accept", 0), /conflict/);
  assert.throws(() => applyDemo(pending, "outsider", "accept", 1, 1001), /unavailable/);
  assert.equal(pending.status, "pending");
  assert.equal(pending.history.length, 1);
});
await test("expired simulated grants do not permit acceptance or preview", () => {
  const pending = applyDemo(initialDemo, "patient", "request", 0, 1000);
  assert.throws(() => applyDemo(pending, "practitioner", "accept", 1, 3601000), /expired/);
  const active = applyDemo(pending, "practitioner", "accept", 1, 1001);
  assert.equal(canViewDemo("practitioner", active, 3601000), false);
});
await test("simulation uses only the design-only generated grant contract", () => {
  const intent = demoIntent();
  assert.equal(intent.schema_version, "1.0.0");
  assert.equal(intent.purpose, "synthetic-demo");
  assert.deepEqual(intent.resource_types, ["Patient"]);
});

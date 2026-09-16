import assert from "node:assert/strict";
import { test } from "node:test";
import { advancePipelineDemo, initialPipelineDemo } from "../src/pipeline-demo.ts";

test("synthetic generation never decides a review", () => {
  const draft = advancePipelineDemo(initialPipelineDemo(), "run", 1);
  assert.equal(draft.state, "needs_review");
  assert.equal(draft.decision, null);
});
for (const action of ["accept", "edit", "reject"]) {
  test(`explicit ${action} is terminal and revision-bound`, () => {
    const draft = advancePipelineDemo(initialPipelineDemo(), "run", 1);
    const reviewed = advancePipelineDemo(draft, action, 2);
    assert.equal(reviewed.decision, action);
    assert.equal(reviewed.state, "reviewed");
    assert.throws(() => advancePipelineDemo(reviewed, action, 2));
  });
}
test("stale and revoked drafts deny review", () => {
  const draft = advancePipelineDemo(initialPipelineDemo(), "run", 1);
  assert.throws(() => advancePipelineDemo(draft, "accept", 1));
  const revoked = advancePipelineDemo(draft, "revoke", 2);
  assert.throws(() => advancePipelineDemo(revoked, "accept", 3));
});

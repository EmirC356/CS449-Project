// Calibration policy of condition C (demo/app.html, policyAfterRun / offer).   node --test tests/*.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./app_harness.mjs";

// A task in progress: T5 in condition C at the given confidence, with the log captured
function started(confidence, level = 0) {
  const app = loadApp();
  app.run(`S.session = { pid: "P01", mode: "study", plan: planFor("P01"), step: 1 };
    S.task = taskById("T5"); S.cond = "C"; resetTaskState();
    S.active = true; S.t0 = 1000; S.confidence = ${confidence}; S.level = ${level};
    globalThis.__log = []; log = (ev, d = {}) => __log.push({ ev, ...d });
    generateHint = () => {};`);
  return app;
}
// One failed run. A different `got` each time = an edit that changed the output (the usual case)
let n = 0;
function failedRun(app, { code = `edit ${++n}`, got = String(n) } = {}) {
  const r = { error: null, tests: [{ call: "f()", got, passed: false }] };
  app.run(`policyAfterRun(${JSON.stringify(r)}, 0, 1, ${JSON.stringify(code)})`);
}
const offers = (app) => app.json("__log").filter((e) => e.ev === "offer");
const suppressed = (app) => app.json("__log").filter((e) => e.ev === "offer_suppressed");

test("confidence 1 at L2: three changed failing attempts offer L3, even when every result differs", () => {
  // the 3 Dec walkthrough: L2 taken, dial at 1, seven edits with outputs 1..7, and no offer ever came
  const app = started(1, 2);
  failedRun(app); failedRun(app);
  assert.equal(offers(app).length, 0);
  failedRun(app);
  assert.deepEqual(offers(app), [{ ev: "offer", level: 3, rule: "failed_attempts" }]);
});

test("confidence 3 at L1: three changed failing attempts offer L2", () => {
  const app = started(3, 1);
  failedRun(app); failedRun(app); failedRun(app);
  assert.deepEqual(offers(app), [{ ev: "offer", level: 2, rule: "failed_attempts" }]);
});

test("re-running unchanged code still does not count (HE-9)", () => {
  const app = started(2, 1);
  failedRun(app, { code: "same", got: "1" });
  for (let i = 0; i < 10; i++) failedRun(app, { code: "same", got: "1" });
  assert.equal(offers(app).length, 0);
});

test("confidence 4–5 keeps the HE-10 threshold: 5 changed attempts no offer, the 6th offers", () => {
  const app = started(5, 1);
  for (let i = 0; i < 5; i++) failedRun(app);
  assert.equal(offers(app).length, 0);
  failedRun(app);
  assert.deepEqual(offers(app), [{ ev: "offer", level: 2, rule: "stuck_despite_confidence" }]);
});

test("Silence is respected: the offer is suppressed, nothing is shown", () => {
  const app = started(1, 1);
  app.run("S.silenced = true");
  failedRun(app); failedRun(app); failedRun(app);
  assert.equal(offers(app).length, 0);
  assert.equal(suppressed(app)[0].reason, "silenced");
  assert.equal(app.json("S.offer"), null);
});

test("taking the offered hint starts the count again at the new level", () => {
  const app = started(2, 1);
  failedRun(app); failedRun(app); failedRun(app);
  app.run("onRequest()");                                  // takes the L2 offer
  assert.equal(app.json("S.level"), 2);
  failedRun(app); failedRun(app);
  assert.equal(offers(app).length, 1);
  failedRun(app);
  assert.deepEqual(offers(app).map((o) => o.level), [2, 3]);
});

test("L4 is still locked until one run after L3", () => {
  const app = started(1, 3);
  app.run("S.runsSinceL3 = 0");
  failedRun(app); failedRun(app); failedRun(app);
  assert.deepEqual(offers(app), [{ ev: "offer", level: 4, rule: "failed_attempts" }]);
  assert.ok(app.json("S.runsSinceL3") >= 1);
});

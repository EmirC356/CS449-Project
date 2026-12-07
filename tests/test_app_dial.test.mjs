// Dial (potentiometer) readings right after the device says "hello" (demo/app.html, setConfidenceFromDevice).
// In serial mode the firmware sends the dial's resting position ~0.6 s after a (re)boot; that is not an answer.
//   node --test tests/
import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./app_harness.mjs";

// A task in progress, confidence 3, log captured; `msAgo` = how long ago the device sent "hello" (null = never)
function running(msAgo) {
  const app = loadApp();
  app.run(`S.session = { pid: "P01", mode: "study", plan: planFor("P01"), step: 1 };
    S.task = taskById("T5"); S.cond = "C"; resetTaskState(); S.active = true; S.confidence = 3; $("dlgTask").open = false;
    globalThis.__log = []; log = (ev, d = {}) => __log.push({ ev, ...d });
    S.helloAt = ${msAgo === null ? "undefined" : `Date.now() - ${msAgo}`};`);
  return app;
}
const events = (app, ev) => app.json("__log").filter((e) => e.ev === ev);

test("a dial reading within 1.5 s of hello is the resting position: logged, not used", () => {
  const app = running(600);
  app.run(`setConfidenceFromDevice(1)`);
  assert.equal(app.json("S.confidence"), 3);
  assert.deepEqual(events(app, "device_dial_on_connect"), [{ ev: "device_dial_on_connect", value: 1 }]);
  assert.equal(events(app, "confidence").length, 0);
});

test("a dial turn later than that is the participant's answer", () => {
  const app = running(5000);
  app.run(`setConfidenceFromDevice(4)`);
  assert.equal(app.json("S.confidence"), 4);
  assert.equal(events(app, "confidence").length, 1);
  assert.equal(events(app, "device_dial_on_connect").length, 0);
});

test("no hello seen yet (old firmware): every reading counts, as before", () => {
  const app = running(null);
  app.run(`setConfidenceFromDevice(2)`);
  assert.equal(app.json("S.confidence"), 2);
});

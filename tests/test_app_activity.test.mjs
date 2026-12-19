// Activity log of a task: clicks, clipboard, time away, failed runs (docs/APP_METRICS_PLAN.md §9).   node --test tests/*.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./app_harness.mjs";

// Task T5 in condition C, started at t = 1000 ms
function started() {
  const app = loadApp();
  app.run(`S.session = { pid: "P01", mode: "study", plan: planFor("P01"), step: 1 };
    S.task = taskById("T5"); S.cond = "C"; resetTaskState();
    S.active = true; S.t0 = 1000; S.m.lastActivity = 1000;`);
  return app;
}
const records = (app, ev) => app.json(`S.log.filter((r) => r.ev === "${ev}")`);
const summary = (app, t = 60000) => app.json(`metricsSummary(${t})`);

test("a click is logged with what was clicked, where, and the second of the task", () => {
  const app = started();
  app.run(`trackClick({ target: "btnRun", label: "Run tests", area: "task" }, 13500)`);
  const [c] = records(app, "click");
  assert.deepEqual([c.target, c.label, c.area, c.task_s], ["btnRun", "Run tests", "task", 12.5]);
  assert.equal(summary(app).clicks, 1);
});

test("clicks outside an active task (dialogs, settings) are not logged", () => {
  const app = started();
  app.run(`S.active = false; trackClick({ target: "btnSettings", label: "Settings", area: "topbar" }, 2000)`);
  assert.equal(records(app, "click").length, 0);
  assert.equal(summary(app).clicks, 0);
});

test("text copied from the help panel and pasted is logged with its text and source", () => {
  const app = started();
  app.run(`trackClipboard("copy", "return total", "help", 3000); trackClipboard("paste", "return total", "editor", 5000)`);
  const [copy, paste] = records(app, "clipboard");
  assert.deepEqual([copy.action, copy.area, copy.text, copy.chars, copy.task_s], ["copy", "help", "return total", 12, 2]);
  assert.deepEqual([paste.action, paste.source, paste.text, paste.task_s], ["paste", "help", "return total", 4]);
  assert.equal(summary(app).pasted_from_outside_chars, 0);
});

test("pasted text that was never copied inside the app counts as coming from outside", () => {
  const app = started();
  app.run(`trackClipboard("paste", "x = 1", "editor", 5000)`);
  assert.equal(records(app, "clipboard")[0].source, "outside");
  assert.equal(summary(app).pasted_from_outside_chars, 5);
});

test("Windows line endings do not turn a help paste into an outside paste", () => {
  const app = started();
  app.run(`trackClipboard("copy", "a\\nb", "help", 3000); trackClipboard("paste", "a\\r\\nb", "editor", 5000)`);
  assert.equal(records(app, "clipboard")[1].source, "help");
});

test("copies from an earlier task are still recognised as their source", () => {
  const app = started();
  app.run(`trackClipboard("copy", "n + 1", "help", 3000); resetTaskState(); S.active = true; S.t0 = 9000;
    trackClipboard("paste", "n + 1", "editor", 10000)`);
  assert.equal(records(app, "clipboard")[1].source, "help");
});

test("time away from the window is logged and summed", () => {
  const app = started();
  app.run("trackLeave(5000); trackReturn(12000); trackLeave(20000); trackReturn(21500)");
  assert.deepEqual(records(app, "window_away").map((r) => r.seconds), [7, 1.5]);
  assert.equal(summary(app).away_s, 8.5);
});

test("a task that ends while the participant is away counts the time up to the end", () => {
  const app = started();
  app.run("trackLeave(5000)");
  assert.equal(summary(app, 15000).away_s, 10);
});

test("failed runs are counted, and attempts_to_solve is the number of the run that passed", () => {
  const app = started();
  app.run("trackRunResult(false); trackRunResult(false); trackRunResult(true)");
  const m = summary(app);
  assert.deepEqual([m.failed_runs, m.attempts_to_solve], [2, 3]);
});

test("attempts_to_solve is null when no run passed", () => {
  const app = started();
  app.run("trackRunResult(false)");
  assert.deepEqual([summary(app).failed_runs, summary(app).attempts_to_solve], [1, null]);
});

test("runCode feeds the run counters", async () => {
  const app = started();
  app.run("policyAfterRun = () => {}; renderResults = () => {}; runPython = async () => ({ error: null, tests: S.task.tests.map(() => ({ passed: false })) })");
  await app.run("runCode()");
  assert.equal(summary(app).failed_runs, 1);
});

test("task_end carries the activity totals", () => {
  const app = started();
  app.run("finishTask('timeout')");
  const [rec] = records(app, "task_end");
  for (const k of ["failed_runs", "attempts_to_solve", "clicks", "away_s", "pasted_from_outside_chars"]) assert.ok(k in rec, k);
});

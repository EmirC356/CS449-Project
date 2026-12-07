// Behavioural metrics M1–M5 (docs/APP_METRICS_PLAN.md) logged per task by demo/app.html.   node --test tests/*.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./app_harness.mjs";

// A task in progress: T5 (easy, cap 300 s) in condition C, started at t = 1000 ms
function started(cond = "C", task = "T5") {
  const app = loadApp();
  app.run(`S.session = { pid: "P01", mode: "study", plan: planFor("P01"), step: 1 };
    S.task = taskById("${task}"); S.cond = "${cond}"; resetTaskState();
    S.active = true; S.t0 = 1000; S.m.lastActivity = 1000;
    generateHint = () => {};`);   // no LLM in tests: help requests stop at the request
  return app;
}
const edit = (app, change, t) => app.run(`trackEdit(${JSON.stringify(change)}, ${t})`);
const summary = (app, t) => app.json(`metricsSummary(${t})`);

test("programmatic setValue (task load, Reset code) is not counted", () => {
  const app = started();
  edit(app, { origin: "setValue", text: ["def f():", "    pass"], removed: ["old"] }, 2000);
  const m = summary(app, 2000);
  assert.equal(m.typed_chars, 0);
  assert.equal(m.deleted_chars, 0);
});

test("typing and deleting are counted in characters, across lines", () => {
  const app = started();
  edit(app, { origin: "+input", text: ["ab"], removed: [""] }, 2000);
  edit(app, { origin: "+input", text: ["", "    "], removed: [""] }, 2100);   // Enter + auto-indent = 5 chars
  edit(app, { origin: "+delete", text: [""], removed: ["abc"] }, 2200);
  const m = summary(app, 2200);
  assert.equal(m.typed_chars, 7);
  assert.equal(m.deleted_chars, 3);
});

test("paste and drag-and-drop count as pasted, not typed; replaced text counts as deleted", () => {
  const app = started();
  edit(app, { origin: "paste", text: ["hello"], removed: ["xy"] }, 2000);
  edit(app, { origin: "drop", text: ["abc"], removed: [""] }, 2100);
  const m = summary(app, 2100);
  assert.equal(m.pasted_chars, 8);
  assert.equal(m.typed_chars, 0);
  assert.equal(m.deleted_chars, 2);
});

test("undo / redo / cut are ordinary edits (typed or deleted), not pastes", () => {
  const app = started();
  edit(app, { origin: "undo", text: ["x"], removed: ["yz"] }, 2000);
  edit(app, { origin: "cut", text: [""], removed: ["abcd"] }, 2100);
  const m = summary(app, 2100);
  assert.deepEqual([m.typed_chars, m.deleted_chars, m.pasted_chars], [1, 6, 0]);
});

test("edits outside an active task are ignored", () => {
  const app = started();
  app.run("S.active = false");
  edit(app, { origin: "+input", text: ["abc"], removed: [""] }, 2000);
  assert.equal(summary(app, 2000).typed_chars, 0);
});

test("pause_s sums gaps of 10 s or more, including the gap up to the task end", () => {
  const app = started();
  edit(app, { origin: "+input", text: ["a"], removed: [""] }, 13000);   // 12 s gap -> counts
  edit(app, { origin: "+input", text: ["b"], removed: [""] }, 17000);   // 4 s gap -> does not
  assert.equal(summary(app, 30000).pause_s, 25);                         // + final 13 s gap
});

test("no help in the task: first_help_s = the task's cap (censored), source none", () => {
  const app = started("C", "T5");
  const m = summary(app, 50000);
  assert.equal(m.first_help_s, 300);
  assert.equal(m.first_help_source, "none");
});

test("help requested while an offer is shown counts as 'offer'; only the first help counts", () => {
  const app = started("C");
  app.run("Date.now = () => 6000; S.offer = { level: 1, rule: 'same_result_3_runs' }; onRequest();");
  app.run("Date.now = () => 9000; S.level = 1; S.offer = null; onRequest();");
  const m = summary(app, 9000);
  assert.equal(m.first_help_s, 5);
  assert.equal(m.first_help_source, "offer");
});

test("help requested without an offer counts as 'self' (full-answer condition)", () => {
  const app = started("A");
  app.run("Date.now = () => 21000; onRequest();");
  const m = summary(app, 21000);
  assert.deepEqual([m.first_help_s, m.first_help_source], [20, "self"]);
});

test("a rejected request (hint still being written) is an invalid action, not help", () => {
  const app = started("C");
  app.run("S.generating = true; onRequest();");
  const m = summary(app, 5000);
  assert.equal(m.invalid_actions, 1);
  assert.equal(m.first_help_source, "none");
});

test("edited runs after help: only runs after a shown hint whose code changed since the last run", () => {
  const app = started("C");
  const code = app.json("S.task.code");
  app.run(`noteRun(${JSON.stringify(code + "# a\n")})`);                 // changed, but no hint yet
  app.run("S.hints = [{ status: 'done', level: 1 }]");
  app.run(`noteRun(${JSON.stringify(code + "# a\n")})`);                 // unchanged since last run
  app.run(`noteRun(${JSON.stringify(code + "# b\n")})`);                 // changed after help -> 1
  assert.equal(summary(app, 5000).edited_runs_after_help, 1);
});

test("copying text out of the help panel is counted", () => {
  const app = started("A");
  app.run("trackCopyFromHelp(42); trackCopyFromHelp(8);");
  assert.equal(summary(app, 5000).copied_from_help_chars, 50);
});

test("task_end carries difficulty, cap and every metric field", () => {
  const app = started("B", "T8");
  app.run("finishTask('timeout')");
  const rec = app.json("S.log.filter((r) => r.ev === 'task_end').pop()");
  assert.equal(rec.difficulty, "hard");
  assert.equal(rec.cap_s, 600);
  for (const k of ["first_help_s", "first_help_source", "edited_runs_after_help", "pasted_chars", "copied_from_help_chars",
    "typed_chars", "deleted_chars", "pause_s", "invalid_actions"]) assert.ok(k in rec, k);
});

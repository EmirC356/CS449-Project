// Free-demo fallback help (docs/superpowers/specs/2026-12-01-demo-portability-design.md): when the LLM is
// missing or fails, T1 shows pre-written L1–L4 help in Free demo; study mode is unchanged.   node --test tests/
import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./app_harness.mjs";

// T1 in condition C, task running. The harness never runs timers; pre-written help is streamed with
// setTimeout, so here a timer runs its callback at once.
function t1(mode, llmOk) {
  const app = loadApp();
  app.ctx.setTimeout = (f) => { f(); return 0; };
  app.run(`S.session = { pid: "D01", mode: "${mode}", plan: [], step: 0 };
    S.task = taskById("T1"); S.cond = "C"; resetTaskState(); S.active = true;
    S.settings.model = "gpt-oss:20b"; S.llmOk = ${llmOk};`);
  return app;
}
const lastHint = (app) => app.json("S.hints[S.hints.length - 1] || null");
const lastLog = (app, ev) => app.json(`S.log.filter((r) => r.ev === "${ev}").slice(-1)[0] || null`);

test("Free demo, LLM offline: T1 shows its pre-written help, logged as fallback", async () => {
  const app = t1("demo", false);
  await app.run("generateHint(1)");
  const h = lastHint(app);
  assert.equal(h.text, app.json("taskById('T1').fallback[1]"));
  assert.equal(h.status, "done");
  assert.equal(h.source, "fallback");
  const shown = lastLog(app, "hint_shown");
  assert.equal(shown.model, "fallback");
  assert.equal(shown.fallback_reason, "llm_offline");
});

test("Free demo, LLM request fails: the fallback replaces the error", async () => {
  const app = t1("demo", true);   // the harness fetch always rejects
  await app.run("generateHint(2)");
  const h = lastHint(app);
  assert.equal(h.text, app.json("taskById('T1').fallback[2]"));
  assert.equal(h.error, null);
  assert.equal(h.status, "done");
  const shown = lastLog(app, "hint_shown");
  assert.equal(shown.model, "fallback");
  assert.equal(shown.fallback_reason, "llm_error");
  assert.ok(shown.llm_error.length > 0);
});

test("Study mode, LLM offline: still no help (pre-written help never enters study data)", async () => {
  const app = t1("study", false);
  await app.run("generateHint(1)");
  assert.equal(lastHint(app), null);
  assert.equal(app.json("S.log[S.log.length - 1].ev"), "hint_unavailable");
});

test("T1 has pre-written help for every level; L4 holds the fix", () => {
  const app = loadApp();
  const fb = app.json("taskById('T1').fallback");
  for (const lv of [1, 2, 3, 4]) assert.ok(fb[lv] && fb[lv].trim().length > 20, `level ${lv}`);
  assert.match(fb[4], /return max\(best, current\)/);
});

test("the hint card says the help is pre-written", () => {
  const app = t1("demo", false);
  const html = app.run(`hintHtml({ id: 1, level: 1, text: "x", status: "done", source: "fallback", ms: 1200, conf: null, error: null })`);
  assert.match(html, /pre-written \(LLM offline\)/);
});

// Session plan, block structure and logging basics of demo/app.html.   node --test tests/
import test from "node:test";
import assert from "node:assert/strict";
import { loadApp } from "./app_harness.mjs";

const SETS = [["T5", "T1", "T3"], ["T6", "T2", "T8"], ["T7", "T4", "T9"]];

test("plan = practice, then 3 blocks of easy/medium/hard with one condition each", () => {
  const app = loadApp();
  const plan = app.json("planFor('P01')");
  assert.deepEqual(plan[0], { task: "T0", cond: "P", practice: true });
  assert.equal(plan.length, 10);
  const order = app.json("ORDERS[0]");
  SETS.forEach((set, b) => {
    const block = plan.slice(1 + 3 * b, 4 + 3 * b);
    assert.deepEqual(block.map((p) => p.task), set);
    assert.deepEqual(block.map((p) => p.block), [b + 1, b + 1, b + 1]);
    assert.deepEqual(block.map((p) => p.cond), [order[b], order[b], order[b]]);
  });
});

test("every condition meets every task set exactly twice in P01-P06, and P07 repeats P01", () => {
  const app = loadApp();
  const count = {};
  for (let n = 1; n <= 6; n++) {
    for (const p of app.json(`planFor('P0${n}')`).filter((p) => !p.practice)) {
      const key = `${p.cond}:${p.block}`;
      count[key] = (count[key] || 0) + 1;
    }
  }
  for (const c of ["A", "B", "C"]) for (const b of [1, 2, 3]) assert.equal(count[`${c}:${b}`], 6, `${c} in block ${b}`);  // 2 participants x 3 tasks
  assert.deepEqual(app.json("planFor('P07')"), app.json("planFor('P01')"));
});

test("isBlockEnd is true only after the third task of each block", () => {
  const app = loadApp();
  app.run("S.session.plan = planFor('P02')");
  const ends = app.json("S.session.plan.map((_, i) => isBlockEnd(i))");
  assert.deepEqual(ends, [false, false, false, true, false, false, true, false, false, true]);
  assert.deepEqual(app.json("blockTasks(2)"), SETS[1]);
});

test("stepInfo counts 9 measured tasks", () => {
  const app = loadApp();
  app.run("S.session = { pid: 'P03', mode: 'study', plan: planFor('P03'), step: 4 }");
  assert.deepEqual(app.json("stepInfo()"), { n: 4, total: 9, practice: false });
});

test("every log record carries a numeric time stamp t_ms (Week 8: a number, not a date)", () => {
  const app = loadApp();
  app.run("log('unit_test', {})");
  const rec = app.json("S.log[S.log.length - 1]");
  assert.equal(typeof rec.t_ms, "number");
  assert.ok(Math.abs(rec.t_ms - Date.now()) < 5000);
});

test("background items: courses, Python months, Python confidence, AI use, age", () => {
  const app = loadApp();
  assert.deepEqual(app.json("BG_ITEMS.map((b) => b.id)"), ["courses", "python_months", "python_confidence", "ai_use", "age"]);
});

test("Python confidence is a required 1-5 rating that is logged as a number", () => {
  const app = loadApp();
  const item = app.json("BG_ITEMS.find((b) => b.id === 'python_confidence')");
  assert.deepEqual(item.options, ["1", "2", "3", "4", "5"]);
  assert.ok(!item.optional);
  assert.equal(app.json("bgValue(BG_ITEMS.find((b) => b.id === 'python_confidence'), ['3'])"), 3);
  assert.equal(app.json("bgValue(BG_ITEMS.find((b) => b.id === 'python_confidence'), [])"), null);
  assert.equal(app.json("bgValue(BG_ITEMS.find((b) => b.id === 'ai_use'), ['often'])"), "often");
  assert.deepEqual(app.json("bgValue(BG_ITEMS.find((b) => b.id === 'courses'), ['IF100', 'CS201'])"), ["IF100", "CS201"]);
});

test("only the TLX Performance slider carries the direction note; its wording and ends are unchanged", () => {
  const app = loadApp();
  app.run("S.session = { pid: 'P01', mode: 'study', plan: planFor('P01'), step: 3 }; openPost(true);");
  const html = app.run(`$("postTlx").innerHTML`);
  assert.equal(html.split("0 = perfect, 100 = failure").length - 1, 1);
  assert.deepEqual(app.json("TLX_ITEMS[3].slice(0, 4)"),
    ["Performance", "How successful were you in accomplishing what you were asked to do?", "Perfect", "Failure"]);
});

test("each questionnaire shows its source with links that open in a new tab", () => {
  const app = loadApp();
  for (const k of ["lcq", "sus", "tlx"]) {
    const src = app.json(`SCALE_SOURCES.${k}`);
    assert.ok(src.cite && src.cite.length > 10, `${k}: citation`);
    assert.ok(src.links.length >= 1 && src.links.every((l) => /^https:\/\//.test(l.url) && l.label), `${k}: links`);
    const html = app.run(`sourceHtml("${k}")`);
    for (const l of src.links) assert.ok(html.includes(`href="${l.url}" target="_blank" rel="noopener"`), `${k}: ${l.url}`);
  }
  assert.ok(app.json("SCALE_SOURCES.tlx.links").some((l) => l.url.startsWith("https://ntrs.nasa.gov/")), "official NASA source for TLX");
});

test("the block questionnaire renders the three source lines", () => {
  const app = loadApp();
  app.run("S.session = { pid: 'P01', mode: 'study', plan: planFor('P01'), step: 3 }; openPost(true);");
  for (const [id, k] of [["srcAut", "lcq"], ["srcSus", "sus"], ["srcTlx", "tlx"]]) {
    assert.equal(app.run(`$("${id}").innerHTML`), app.run(`sourceHtml("${k}")`));
  }
});

// After each task: explanation -> code question -> (end of a block) questionnaires -> next task
function atStep(app, step) {
  app.run(`S.session = { pid: 'P03', mode: 'study', plan: planFor('P03'), step: ${step} };
    S.task = taskById(S.session.plan[${step}].task); S.cond = S.session.plan[${step}].cond;
    var opened = []; openCheck = ((f) => () => { opened.push("check"); f(); })(openCheck);
    openPost = ((f) => (full) => { opened.push(full ? "questionnaires" : "explanation"); f(full); })(openPost);
    advanceSession = () => opened.push("advance");
    openPost(false); $("postExplain").value = "because"; submitPost();`);
}

test("inside a block: explanation, code question, next task", () => {
  const app = loadApp();
  atStep(app, 1);
  assert.deepEqual(app.json("opened"), ["explanation", "check"]);
  app.run("submitCheck()");
  assert.deepEqual(app.json("opened"), ["explanation", "check"], "an unanswered question is refused");
  app.run("codeQ.pick = S.task.check.answer; submitCheck()");
  assert.deepEqual(app.json("opened"), ["explanation", "check", "advance"]);
  const rec = app.json("S.log.filter((r) => r.ev === 'code_check')");
  assert.equal(rec.length, 1);
  assert.equal(rec[0].correct, 1);
  assert.equal(rec[0].task, "T5");
  assert.equal(rec[0].answer, rec[0].key);
  assert.equal(typeof rec[0].seconds, "number");
});

test("end of a block: the questionnaires come after the code question", () => {
  const app = loadApp();
  atStep(app, 3);
  app.run("codeQ.pick = S.task.check.options.length; submitCheck()");   // "I am not sure"
  assert.deepEqual(app.json("opened"), ["explanation", "check", "questionnaires"]);
  const rec = app.json("S.log.find((r) => r.ev === 'code_check')");
  assert.equal(rec.correct, 0);
  assert.equal(rec.answer, "not_sure");
});

test("the code question shows the original code, not the participant's version", () => {
  const app = loadApp();
  atStep(app, 1);
  assert.equal(app.run(`$("checkCode").textContent`), app.run("taskById('T5').code.trimEnd()"));
});

test("free demo has a New session button that ends the task and reopens the session dialog", () => {
  const app = loadApp();
  app.run(`S.session = { pid: "P01", mode: "demo", plan: [], step: 0 };
    S.task = taskById("T0"); S.cond = "C"; resetTaskState(); S.active = true; S.t0 = Date.now();
    globalThis.__opened = false; $("dlgSession").showModal = () => { globalThis.__opened = true; };`);
  assert.equal(typeof app.run(`$("btnDemoSession").onclick`), "function", "button is wired");
  app.run(`$("btnDemoSession").onclick()`);
  assert.equal(app.run("globalThis.__opened"), true, "session dialog opens");
  assert.equal(app.run("S.active"), false, "running task is ended");
  assert.equal(app.json("S.log.filter((r) => r.ev === 'task_end').pop().outcome"), "ended");
});

function demoTask(app, task) {
  app.run(`S.session = { pid: "P01", mode: "demo", plan: [], step: 0 };
    S.task = taskById("${task}"); S.cond = "C"; resetTaskState(); S.active = true; S.t0 = Date.now();
    globalThis.__opened = false; $("dlgSession").showModal = () => { globalThis.__opened = true; };`);
}

test("free demo: a finished task shows Restart and New session right under Run tests", () => {
  const app = loadApp();
  demoTask(app, "T5");
  app.run(`finishTask("solved")`);
  const html = app.run(`$("endBox").innerHTML`);
  assert.match(html, /Solved in/);
  assert.doesNotMatch(String(app.run(`$("guide").innerHTML`)), /btnEndNew|TASK FINISHED/, "not in the box above the code any more");
  assert.match(html, /id="btnEndNew"/);
  assert.match(html, /id="btnEndRestart"/);
  app.run(`$("btnEndNew").onclick()`);
  assert.equal(app.run("globalThis.__opened"), true, "New session in the box opens the start dialog");
});

test("free demo: the finished-task buttons go away when the next task is prepared", () => {
  const app = loadApp();
  demoTask(app, "T5");
  app.run(`finishTask("ended")`);
  assert.match(app.run(`$("endBox").innerHTML`), /id="btnEndNew"/);
  app.run(`prepareTask("T6", "C")`);
  assert.equal(app.run(`$("endBox").innerHTML`), "");
});

test("study mode never shows the free-demo end buttons", () => {
  const app = loadApp();
  app.run(`S.session = { pid: "P01", mode: "study", plan: planFor("P01"), step: 1 };
    S.task = taskById("T5"); S.cond = "A"; resetTaskState(); S.active = true; S.t0 = Date.now(); finishTask("ended");`);
  assert.equal(app.run(`$("endBox").innerHTML`), "");
});

test("free demo practice offers a Finish the practice button; study practice keeps Continue to the real tasks", () => {
  const app = loadApp();
  demoTask(app, "T0");
  assert.match(app.run(`renderGuide(); $("guide").innerHTML`), /Finish the practice/);
  app.run(`S.session.mode = "study"; renderGuide();`);
  assert.match(app.run(`$("guide").innerHTML`), /Continue to the real tasks/);
});

test("free demo: after the practice has ended, its Finish button is disabled (it would do nothing)", () => {
  const app = loadApp();
  demoTask(app, "T0");
  app.run(`S.practiceSteps.solved = true; finishTask("ended"); renderGuide();`);
  assert.match(app.run(`$("guide").innerHTML`), /<button id="btnPracticeDone"[^>]*disabled/);
});

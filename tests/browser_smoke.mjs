// Real-browser smoke test of the whole study flow in demo/app.html (optional; not part of `node --test`).
// Needs Edge or Chrome and internet (CodeMirror comes from a CDN). No LLM and no device needed.
//   node tests/browser_smoke.mjs            (set BROWSER=path/to/browser to choose one)
// Drives: session -> welcome -> background -> practice -> 9 tasks (3 blocks, breaks) -> debrief -> done,
// and checks dialogs, caps, source links and the logged records (task_end metrics, explanations, questionnaires).
import { spawn } from "node:child_process";
import net from "node:net";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const APP = pathToFileURL(path.join(here, "..", "demo", "app.html")).href;
const exe = [process.env.BROWSER, "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].filter(Boolean).find((b) => fs.existsSync(b));
if (!exe) { console.error("No Edge/Chrome found; set BROWSER."); process.exit(2); }

// A free port each run: with a fixed port, a browser left over from an earlier run would answer instead,
// and its stored log from that run would be counted again.
const PORT = await new Promise((r) => { const s = net.createServer().listen(0, () => { const p = s.address().port; s.close(() => r(p)); }); });
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "cdt-smoke-"));
const proc = spawn(exe, ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, "--no-first-run", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const failures = [], errors = [];
let passes = 0;
const check = (ok, msg) => { if (ok) passes++; else failures.push(msg); };

async function pageSocket() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const p = list.find((t) => t.type === "page");
      if (p) return p.webSocketDebuggerUrl;
    } catch { /* not up yet */ }
    await sleep(250);
  }
  throw new Error("browser did not start");
}

const ws = new WebSocket(await pageSocket());
await new Promise((r) => ws.addEventListener("open", r, { once: true }));
let nextId = 0;
const pending = new Map();
ws.addEventListener("message", (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  else if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
});
const send = (method, params = {}) => new Promise((r) => { const id = ++nextId; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
async function ev(expr) {
  const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result.exceptionDetails) throw new Error(`${expr.slice(0, 90)} -> ${r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text}`);
  return r.result.result.value;
}
async function waitFor(expr, ms = 15000) {
  for (let t = 0; t < ms; t += 200) { try { if (await ev(expr)) return true; } catch { /* page still loading */ } await sleep(200); }
  return false;
}

try {
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: APP });
  check(await waitFor(`typeof planFor === "function" && typeof editor === "object" && document.getElementById("dlgSession").open`), "app loaded, session dialog open");
  const plan = await ev(`planFor("P02")`);
  // Opened as a file, the page cannot fetch demo/hints/ladders.json (study sessions get it from server.py),
  // so hand it the same file; a study session refuses to start without frozen hints for every task.
  const ladders = fs.readFileSync(path.join(here, "..", "demo", "hints", "ladders.json"), "utf8");
  await ev(`S.ladders = ${ladders}; S.laddersErr = null; renderHintSource(); true`);
  check(await ev(`studyBlocker() === null`), "frozen hints for all 9 study tasks present");

  // Free demo -> practice task -> End task -> "New session" must lead back to a full Study session (bug report 1 Dec)
  await ev(`document.querySelector('input[name=mode][value=demo]').click(); $("inPid").value = "P01"; $("btnSessStart").click();`);
  check(await waitFor(`$("dlgTask").open && S.session.mode === "demo"`), "demo session starts");
  await ev(`$("selTask").value = "T0"; $("selTask").onchange();`);
  await ev(`$("preConf").children[2].click(); $("btnPreStart").click();`);
  check(await ev(`S.active && S.task.id === "T0"`), "demo practice running");
  check(await ev(`$("btnPracticeDone").textContent === "Finish the practice"`), "demo practice has its own finish button");
  await ev(`window.confirm = () => true; $("btnEnd").click();`);
  check(await ev(`!S.active && !$("endBox").classList.contains("hidden") && $("endBox").textContent.includes("Task ended after")
    && $("btnRun").getBoundingClientRect().bottom <= $("btnEndNew").getBoundingClientRect().top
    && $("btnEndNew").getBoundingClientRect().top - $("btnRun").getBoundingClientRect().bottom < 80`), "finished-task buttons sit right under Run tests in free demo");
  if (process.env.SMOKE_SHOTS) {
    await ev(`$("endBox").scrollIntoView({ block: "center" })`);
    const shot = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(path.join(process.env.SMOKE_SHOTS, "demo_task_finished.png"), Buffer.from(shot.result.data, "base64"));
  }
  await ev(`$("btnEndNew").click()`);
  check(await ev(`$("dlgSession").open`), "New session (in the box) reopens the start dialog from free demo");
  await ev(`document.querySelector('input[name=mode][value=study]').click();`);

  await ev(`$("inPid").value = "P02"; $("btnSessStart").click();`);
  check(await waitFor(`$("dlgWelcome").open`), "welcome opens");
  await ev(`$("btnWelcomeGo").click()`);
  check(await ev(`$("dlgBackground").open`), "background opens after welcome");
  await ev(`$("btnBgGo").click()`);
  check(await ev(`$("dlgBackground").open && $("bgErr").textContent.length > 0`), "background refuses empty answers");
  await ev(`document.querySelector('input[name=bg_courses][value=IF100]').click(); $("bg_python_months").value = "6";
    document.querySelector('input[name=bg_ai_use][value=sometimes]').click(); $("btnBgGo").click();`);
  check(await ev(`$("dlgTask").open && S.task.id === "T0"`), "practice pre-task dialog after background");
  await ev(`$("preConf").children[2].click(); $("btnPreStart").click();`);
  check(await ev(`S.active && S.task.practice`), "practice running");
  await ev(`finishTask("solved")`);
  check(await ev(`$("dlgTransition").open`), "transition after practice");
  await ev(`$("btnTransGo").click()`);

  for (let k = 0; k < 9; k++) {
    const p = plan[k + 1];
    const cap = { T5: 5, T6: 5, T7: 5, T1: 7, T2: 7, T4: 7, T3: 10, T8: 10, T9: 10 }[p.task];
    check(await waitFor(`$("dlgTask").open`), `task ${k + 1}: pre-task dialog`);
    check(await ev(`$("btnPreStart").textContent`) === `Start task (${cap} min)`, `task ${k + 1}: start button shows ${cap} min`);
    await ev(`$("preConf").children[2].click(); $("btnPreStart").click();`);
    check(await ev(`S.active && S.task.id === "${p.task}" && S.cond === "${p.cond}"`), `task ${k + 1}: ${p.task} in condition ${p.cond}`);
    // real CodeMirror edits: 4 typed characters, 4 pasted characters
    await ev(`editor.replaceRange("# x\\n", {line: 0, ch: 0}, {line: 0, ch: 0}, "+input");
      editor.replaceRange("pass", {line: 0, ch: 0}, {line: 0, ch: 0}, "paste");`);
    await ev(`finishTask("timeout")`);
    const full = k % 3 === 2;
    check(await ev(`$("dlgPost").open && $("fsAut").classList.contains("hidden") === ${!full}`), `task ${k + 1}: post dialog ${full ? "with" : "without"} questionnaires`);
    if (full) {
      const src = await ev(`$("srcTlx").innerHTML + $("srcSus").innerHTML + $("srcAut").innerHTML`);
      check(src.includes("ntrs.nasa.gov") && src.includes("doi.org/10.1201/9781498710411-35") && src.includes("selfdeterminationtheory.org") && src.includes('target="_blank"'), `block ${(k + 1) / 3}: source links shown`);
      await ev(`$("btnPostSubmit").click()`);
      check(await ev(`$("dlgPost").open && $("postErr").textContent.length > 0`), `block ${(k + 1) / 3}: incomplete questionnaire refused`);
      await ev(`document.querySelectorAll("#postAut .scale").forEach((s) => s.children[4].click());
        document.querySelectorAll("#postSus .scale").forEach((s) => s.children[2].click());
        document.querySelectorAll("#postTlx input[type=range]").forEach((r) => { r.value = 40; r.dispatchEvent(new Event("input")); });`);
    }
    await ev(`$("postExplain").value = "smoke test"; $("btnPostSubmit").click();`);
    if (full && k < 8) {
      check(await ev(`$("dlgBreak").open`), `block ${(k + 1) / 3}: break dialog`);
      await ev(`$("btnBreakGo").click()`);
    }
  }
  check(await ev(`$("dlgDebrief").open`), "debrief after the last task");
  await ev(`$("debriefText").value = "fine"; $("btnDebriefGo").click();`);
  check(await ev(`$("dlgDone").open`), "session complete");

  const log = await ev(`S.log.filter((r) => r.pid === "P02")`);
  const count = (e) => log.filter((r) => r.ev === e).length;
  check(count("background") === 1 && count("explanation") === 9 && count("questionnaire") === 3 && count("debrief") === 1, `event counts (bg ${count("background")}, expl ${count("explanation")}, q ${count("questionnaire")})`);
  const ends = log.filter((r) => r.ev === "task_end" && r.cond !== "P");
  check(ends.length === 9, "9 measured task_end records");
  check(ends.every((r) => r.typed_chars === 4 && r.pasted_chars === 4 && r.cap_s > 0 && r.first_help_source === "none" && r.first_help_s === r.cap_s), "metrics in every task_end");
  check(log.every((r) => typeof r.t_ms === "number"), "numeric t_ms on every record");
  check(await ev(`S.log.filter((r) => r.ev === "questionnaire").map((r) => r.tasks.join(",")).join("|")`) === "T5,T1,T3|T6,T2,T8|T7,T4,T9", "questionnaire blocks name their tasks");
} catch (e) {
  failures.push("crashed: " + e.message);
} finally {
  ws.close();
  // Ask the browser itself to quit: Edge on Windows relaunches into a new process, so proc.kill() alone
  // left it running (and still holding its port and stored log) after every run
  try {
    const v = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
    const bws = new WebSocket(v.webSocketDebuggerUrl);
    await new Promise((r) => bws.addEventListener("open", r, { once: true }));
    bws.send(JSON.stringify({ id: 1, method: "Browser.close" }));
  } catch { /* already gone */ }
  proc.kill();
  await sleep(1000);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* browser may still hold files */ }
}
errors.forEach((e) => failures.push("page exception: " + e));
console.log(`${passes} checks passed, ${failures.length} failed`);
failures.forEach((f) => console.log("  FAIL " + f));
process.exit(failures.length ? 1 : 0);

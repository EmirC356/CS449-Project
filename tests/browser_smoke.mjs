// Real-browser smoke test of the whole study flow in demo/app.html (optional; not part of `node --test`).
// Needs Edge or Chrome and internet (CodeMirror comes from a CDN). No LLM and no device needed.
//   node tests/browser_smoke.mjs            (set BROWSER=path/to/browser to choose one)
// Drives: session -> welcome -> background -> practice -> 9 tasks (3 blocks, breaks) -> debrief -> done,
// and checks dialogs, caps, source links and the logged records (task_end metrics, explanations, questionnaires).
import { spawn } from "node:child_process";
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

const PORT = 9333;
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

// Real mouse and keyboard input: the activity log (clicks, clipboard, time away) must see what a participant does
async function activityChecks() {
  const last = (e) => ev(`S.log.filter((r) => r.ev === "${e}").pop() || null`);
  const clickOn = async (expr) => {
    const p = await ev(`(() => { const r = (${expr}).getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
    for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, ...p, button: "left", clickCount: 1 });
  };
  const command = async (key, name) => {
    await send("Input.dispatchKeyEvent", { type: "keyDown", modifiers: 2, key, code: "Key" + key.toUpperCase(), windowsVirtualKeyCode: key.toUpperCase().charCodeAt(0), commands: [name] });
    await send("Input.dispatchKeyEvent", { type: "keyUp", modifiers: 2, key, code: "Key" + key.toUpperCase(), windowsVirtualKeyCode: key.toUpperCase().charCodeAt(0) });
  };
  const undoEdits = await ev(`JSON.stringify(S.m)`);   // the checks below must not change this task's own metrics
  await ev(`S.hints.push({ id: 1, level: 1, text: "look at the loop", status: "done", conf: null, source: "llm" }); renderHints();`);
  await clickOn(`$("taskTitle")`);
  let r = await last("click");
  check(r && r.area === "task" && r.target === null && typeof r.task_s === "number", "click on the task text logged: " + JSON.stringify(r));
  await ev(`(() => { const w = document.createTreeWalker($("hints"), NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode()) && !n.data.includes("look at the loop"));
    const i = n.data.indexOf("look at the loop"); getSelection().setBaseAndExtent(n, i, n, i + 16); })()`);
  await command("c", "copy");
  r = await last("clipboard");
  check(r && r.action === "copy" && r.area === "help" && r.text === "look at the loop", "copy from the help panel logged: " + JSON.stringify(r));
  await clickOn(`document.querySelector(".CodeMirror-line")`);
  r = await last("click");
  check(r && r.area === "editor", "click in the editor logged: " + JSON.stringify(r));
  await command("v", "paste");
  await sleep(200);
  r = await last("clipboard");
  check(r && r.action === "paste" && r.area === "editor" && r.source === "help" && r.text === "look at the loop", "paste into the editor logged with its source: " + JSON.stringify(r));
  await ev(`editor.setCursor(0, 0)`);
  await command("c", "copy");
  r = await last("clipboard");
  check(r && r.action === "copy" && r.area === "editor" && r.text === (await ev(`editor.getLine(0)`)) + "\n", "copy of the current editor line logged: " + JSON.stringify(r));
  await ev(`window.dispatchEvent(new Event("blur"))`);
  await sleep(300);
  await ev(`window.dispatchEvent(new Event("focus"))`);
  r = await last("window_away");
  check(r && r.seconds >= 0.2 && r.seconds < 5, "time away from the window logged: " + JSON.stringify(r));
  await clickOn(`$("btnReq")`);
  r = await last("click");
  check(r && r.target === "btnReq" && r.area === "help_controls" && r.label.startsWith("Request"), "click on Request logged: " + JSON.stringify(r));
  await ev(`S.m = JSON.parse(${JSON.stringify(undoEdits)}); S.hints = []; S.offer = null; renderAll();`);
}

try {
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: APP });
  check(await waitFor(`typeof planFor === "function" && typeof editor === "object" && document.getElementById("dlgSession").open`), "app loaded, session dialog open");
  const plan = await ev(`planFor("P02")`);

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

  // No default ID (P02 was once recorded as P01): a study session needs a valid one
  check(await ev(`$("inPid").value === ""`), "participant ID is empty for a new session");
  const before = await ev(`S.log.filter((r) => r.ev === "session_start").length`);
  for (const bad of ["", "P", "P3", "Ayse", "P00"]) {
    await ev(`$("inPid").value = ${JSON.stringify(bad)}; $("btnSessStart").click();`);
    await sleep(100);
    check(await ev(`$("dlgSession").open && !$("dlgWelcome").open && $("pidErr").textContent.length > 0
      && S.log.filter((r) => r.ev === "session_start").length === ${before}`), `study session refused for ID "${bad}"`);
  }

  await ev(`$("inPid").value = " p02 "; $("btnSessStart").click();`);
  check(await waitFor(`$("dlgWelcome").open`), "welcome opens");
  await ev(`$("btnWelcomeGo").click()`);
  check(await ev(`$("dlgBackground").open`), "background opens after welcome");
  await ev(`$("btnBgGo").click()`);
  check(await ev(`$("dlgBackground").open && $("bgErr").textContent.length > 0`), "background refuses empty answers");
  await ev(`document.querySelector('input[name=bg_courses][value=IF100]').click(); $("bg_python_months").value = "6";
    document.querySelector('input[name=bg_python_confidence][value="2"]').click();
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
    if (k === 0) await activityChecks();
    await ev(`finishTask("timeout")`);
    const full = k % 3 === 2;
    check(await ev(`$("dlgPost").open && $("fsAut").classList.contains("hidden") && !$("fsExplain").classList.contains("hidden")`), `task ${k + 1}: explanation first, without questionnaires`);
    await ev(`$("postExplain").value = "smoke test"; $("btnPostSubmit").click();`);
    check(await ev(`$("dlgCheck").open && !$("dlgPost").open && $("checkCode").textContent === S.task.code.trimEnd()`), `task ${k + 1}: code question with the original code`);
    check(await ev(`getComputedStyle(document.querySelector("main")).visibility`) === "hidden", `task ${k + 1}: editor and help are hidden behind the code question`);
    await ev(`$("btnCheckSubmit").click()`);
    check(await ev(`$("dlgCheck").open && $("checkErr").textContent.length > 0`), `task ${k + 1}: empty code question refused`);
    // even tasks: the right answer, odd tasks: "I am not sure"
    await ev(`document.querySelectorAll("#checkOpts input")[${k % 2 ? 4 : "S.task.check.answer"}].click(); $("btnCheckSubmit").click();`);
    check(await ev(`getComputedStyle(document.querySelector("main")).visibility`) === "visible", `task ${k + 1}: page visible again`);
    if (full) {
      check(await ev(`$("dlgPost").open && !$("fsAut").classList.contains("hidden") && $("fsExplain").classList.contains("hidden")`), `task ${k + 1}: questionnaires after the code question`);
      const src = await ev(`$("srcTlx").innerHTML + $("srcSus").innerHTML + $("srcAut").innerHTML`);
      check(src.includes("ntrs.nasa.gov") && src.includes("doi.org/10.1201/9781498710411-35") && src.includes("selfdeterminationtheory.org") && src.includes('target="_blank"'), `block ${(k + 1) / 3}: source links shown`);
      await ev(`$("btnPostSubmit").click()`);
      check(await ev(`$("dlgPost").open && $("postErr").textContent.length > 0`), `block ${(k + 1) / 3}: incomplete questionnaire refused`);
      await ev(`document.querySelectorAll("#postAut .scale").forEach((s) => s.children[4].click());
        document.querySelectorAll("#postSus .scale").forEach((s) => s.children[2].click());
        document.querySelectorAll("#postTlx input[type=range]").forEach((r) => { r.value = 40; r.dispatchEvent(new Event("input")); }); $("btnPostSubmit").click();`);
    }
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
  const checks = log.filter((r) => r.ev === "code_check");
  check(checks.length === 9 && checks.map((r) => r.correct).join("") === "101010101" && checks[1].answer === "not_sure", "9 scored code questions");
  const ends = log.filter((r) => r.ev === "task_end" && r.cond !== "P");
  check(ends.length === 9, "9 measured task_end records");
  check(ends.every((r) => r.typed_chars === 4 && r.pasted_chars === 4 && r.cap_s > 0 && r.first_help_source === "none" && r.first_help_s === r.cap_s), "metrics in every task_end");
  check(log.every((r) => typeof r.t_ms === "number"), "numeric t_ms on every record");
  check(await ev(`S.log.filter((r) => r.ev === "questionnaire").map((r) => r.tasks.join(",")).join("|")`) === "T5,T1,T3|T6,T2,T8|T7,T4,T9", "questionnaire blocks name their tasks");
} catch (e) {
  failures.push("crashed: " + e.message);
} finally {
  ws.close();
  proc.kill();
  await sleep(500);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* browser may still hold files */ }
}
errors.forEach((e) => failures.push("page exception: " + e));
console.log(`${passes} checks passed, ${failures.length} failed`);
failures.forEach((f) => console.log("  FAIL " + f));
process.exit(failures.length ? 1 : 0);

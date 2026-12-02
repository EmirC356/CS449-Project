# Difficulty Blocks + App Metrics Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 9 measured tasks (3 condition blocks × easy/medium/hard), M1–M5 behavioural metrics logged per task, questionnaire sources with links, course-aligned analysis.

**Architecture:** Everything participant-facing stays in the single-file app `demo/app.html` (CodeMirror 5 editor, Pyodide worker). The app is tested headless by loading its `<script>` into a Node `vm` context with a universal Proxy stub for the DOM (`tests/app_harness.mjs`). The analysis stays in `analysis/analyze.py` (numpy + scipy), tested with pytest on the synthetic log.

**Tech Stack:** HTML/JS (no build), Node 24 `node:test`, Python 3 + numpy/scipy/pytest.

**Spec:** `docs/superpowers/specs/2026-12-01-difficulty-blocks-app-metrics-design.md`, `docs/APP_METRICS_PLAN.md`

## Global Constraints

- Caps: easy 300 s, medium 420 s, hard 600 s. Pause threshold 10 s. Fixed before data collection.
- Sets: S1 = T5, T1, T3 · S2 = T6, T2, T8 · S3 = T7, T4, T9 (easy, medium, hard). Block b uses set b and condition `ORDERS[(n-1) % 6][b]`.
- Questionnaires LCQ-6/SUS/TLX once per block; explanation after every task. Items stay verbatim (Week 8 p.31–32).
- Editor is **CodeMirror 5** (not Monaco): `editor.on("change")`, `change.origin` (`"setValue"` = programmatic, `"paste"` = paste).
- Only counts are logged for editing, never keystroke content.
- Every log record gets a numeric `t_ms` (Date.now()).
- No commits unless the user asks (system rule overrides the skill's commit steps).

## Review Focus

1. Undo/redo, cut and drag in the editor → counted as typed/deleted like any user edit, not as paste. Test in Task 3.
2. Task ends while a hint is still streaming → `first_help_s` still set from the request time. Test in Task 3.
3. Participant never asks for help → `first_help_s = cap_s`, `first_help_source = "none"`. Test in Task 3.
4. Participant who misses one block → excluded listwise per measure, other measures kept. Test in Task 6.
5. Rubric CSV with or without an `agreed` column → agreed used if present, else mean of raters. Test in Task 6.

---

### Task 1: Test harness + new tasks T5–T9

**Files:** Create `tests/app_harness.mjs`, `tests/dump_tasks.mjs`, `tests/test_tasks.py`. Modify `demo/app.html` (TASKS, `STUDY_TASKS` → `SETS`, `DIFF_CAP_S`).

**Interfaces:**
- Produces: `loadApp()` in `tests/app_harness.mjs` → `{ ctx, run(expr) }` where `run` evaluates JS in the app's global scope.
- Produces in app: every task has `difficulty: "easy"|"medium"|"hard"` (practice: none); `const SETS = [["T5","T1","T3"],["T6","T2","T8"],["T7","T4","T9"]]`; `const DIFF_CAP_S = { easy: 300, medium: 420, hard: 600 }`; `capFor(task) -> seconds` (practice: `Infinity`).

- [ ] Step 1: Harness: extract the last `<script>` block from `demo/app.html`, run it in `vm.createContext` with Proxy stubs for `document, window, location, localStorage, WebSocket, Worker, CodeMirror, fetch, navigator, Blob, URL, confirm, alert`. Test `tests/dump_tasks.mjs` prints `JSON.stringify(TASKS)`.
- [ ] Step 2: `tests/test_tasks.py`: for every study task (`not practice`): buggy code fails ≥ 1 and passes ≥ 1 test; the reference fix in `FIXES[id]` passes all; every set has exactly one easy, one medium, one hard; `capFor` matches `DIFF_CAP_S`. Run `pytest tests/test_tasks.py` → FAIL (T5–T9 missing).
- [ ] Step 3: Add T5–T9 (spec table; follow the task design rules in the TASKS comment), `difficulty` on T1–T4, `SETS`, `DIFF_CAP_S`, `capFor`.
- [ ] Step 4: `pytest tests/test_tasks.py` → PASS.

### Task 2: Session plan and flow

**Files:** Modify `demo/app.html` (planFor, prepareTask/startTask/tick/finishTask, dlgPost split, new dlgBreak, dlgBackground, dlgDone question, welcome/transition/session texts, `log()`). Create `tests/test_app_flow.test.mjs`.

**Interfaces:**
- Consumes: `SETS`, `capFor` (Task 1).
- Produces: plan items `{ task, cond, block, practice? }`; `isBlockEnd(step) -> bool`; `log()` adds `t_ms`; events `background`, `explanation {text}`, `questionnaire {block, tasks, autonomy, sus, tlx_raw, ...}`, `debrief {text}`.

- [ ] Step 1: Tests: `planFor("P01")` = T0 then 9 items, block k uses `SETS[k]` in order easy→medium→hard and one condition; over P01–P06 each condition meets each set exactly twice; `isBlockEnd` true only at steps 3, 6, 9; `log()` record has numeric `t_ms`. Run `node --test tests/` → FAIL.
- [ ] Step 2: Implement. Timer uses `capFor(S.task)`; button text "Start task (N min)". After a non-final task of a block: dialog with the explanation only. After the block's third task: explanation + LCQ-6 + SUS + TLX ("about the last three tasks"; LCQ item 3 "this task" → "these tasks"; `SCALE_IDS.version = "2026-12-01"`). Between blocks: break dialog ("take a short break; the help may work differently in the next 3 tasks"). Background dialog (B1–B3 + age number) after welcome, before practice. Closing optional open question before "Session complete". Welcome/transition/session texts say 9 tasks / 3 parts.
- [ ] Step 3: `node --test tests/` → PASS.

### Task 3: Behavioural metrics M1–M5

**Files:** Modify `demo/app.html`. Create `tests/test_app_metrics.test.mjs`.

**Interfaces:**
- Produces: `S.m` counters reset in `resetTaskState`; `trackEdit(change, now)`; `trackCopyFromHelp(nChars)`; `noteHelp(source, now)`; `notePause(now)`; `metricsSummary(now) -> { first_help_s, first_help_source, edited_runs_after_help, pasted_chars, copied_from_help_chars, typed_chars, deleted_chars, pause_s, invalid_actions }` spread into `task_end` together with `difficulty`, `cap_s`.

- [ ] Step 1: Tests: setValue-origin change ignored; `+input` "ab" → typed 2; `+delete` removing 3 → deleted 3; `paste` of 5 chars → pasted 5 and typed 5; undo counts as typed/deleted; gaps of 12 s and 4 s → pause 12; no help → `first_help_s = cap`, source `"none"`; request while `S.offer` set → source `"offer"`, else `"self"`, only the first counts; edited run after a shown hint counts, unchanged run does not; rejected action notices increment `invalid_actions`; final gap to task end added to `pause_s`. Run → FAIL.
- [ ] Step 2: Implement; wire `editor.on("change")`, `$("hints")` `copy` listener, `onRequest` (before `S.offer = null`), `runCode` (code differs from previous run and a hint has been shown), the rejected-action `notice` calls.
- [ ] Step 3: `node --test tests/` → PASS.

### Task 4: Questionnaire sources with links

**Files:** Modify `demo/app.html` (`SCALE_SOURCES`, legends in post dialog). Test in `tests/test_app_flow.test.mjs`.

- [ ] Step 1: Test: `SCALE_SOURCES` has `lcq`, `sus`, `tlx`, each with `cite` and ≥ 1 `https://` link; rendered markup uses `target="_blank" rel="noopener"`. Run → FAIL.
- [ ] Step 2: Verify each URL/DOI resolves to the right work (web fetch), then implement.
- [ ] Step 3: Run → PASS.

### Task 5: Synthetic log

**Files:** Modify `analysis/make_synthetic_log.py`.

- [ ] Step 1: Emit 9 `task_end` per participant (fields of Task 3, `difficulty`, `cap_s`, block structure from `SETS`/`ORDERS`), `explanation` per task, one `questionnaire` per block. Difficulty lowers success and raises time; condition effects as before plus plausible M1–M5 directions from the metrics plan.
- [ ] Step 2: `python analysis/make_synthetic_log.py 24` produces valid JSON (checked by Task 6 tests).

### Task 6: Analysis

**Files:** Modify `analysis/analyze.py`. Create `tests/test_analyze.py`.

**Interfaces:**
- Produces: `build_table(recs) -> {(pid, cond): measures}` with block aggregates; `rmcorr(x, y) -> (r, df, p)`; `normal_all(y) -> bool` (Shapiro-Wilk per condition); `cohen_d_av(a, b)`; `stars(p)`.

- [ ] Step 1: Tests: `rmcorr` on a hand-made 4×3 example equals Pearson r of within-subject-centred values, df = N(k−1)−1; block aggregation (success 2/3, time sum, pause_ratio = Σpause/Σtime, deletion ratio); rubric loader with/without `agreed`; a participant missing a block is dropped only from that measure; end-to-end report on the synthetic log contains every H1–H4 heading, "Supporting metrics", "rmcorr" and "SYNTHETIC". Run `pytest tests/` → FAIL.
- [ ] Step 2: Implement; success goes through the continuous path; time log-transformed when raw fails and log passes; supporting family Holm across omnibus p; condition × difficulty descriptive table; order check by block position; M/SD + d_av + stars in pairwise lines.
- [ ] Step 3: `pytest tests/` → PASS; `python analysis/analyze.py --power` unchanged.

### Task 7: Documents

**Files:** Modify `docs/EVALUATION_PROTOCOL.md` (v3), `docs/QUESTIONNAIRES.md`, `docs/RUBRIC.md` (T5–T9 sections), `docs/APP_METRICS_PLAN.md` (status + CodeMirror correction), `demo/README.md` if it mentions 3 tasks.

- [ ] Step 1: Write. Protocol: design (blocks, sets, caps, order), hypothesis table + app-metric column, §3.1 behaviour rows M1–M5, §4 rules (per-condition Shapiro-Wilk, log time, Holm families, rmcorr, success now 0–3), pilot exclusion and difficulty check, version/date.
- [ ] Step 2: `grep` for stale "3 tasks" / "10 minutes each" / "after each task" in docs and app.

### Task 8: Final verification

- [ ] `node --test tests/` and `pytest tests/` pass; `python analysis/analyze.py <synthetic>` runs; HTML script parses (`node --check` on the extracted script).

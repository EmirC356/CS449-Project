# Design iterations

The handbook requires at least one documented design iteration: *problem → evidence → change → why*. Each entry below names its source, so the report can tell internal testing apart from the expert evaluation.

---

## Iteration 1 · Live LLM hints → frozen, reviewed hint ladders (internal testing, 11–21 Nov)

**Problem.** The prototype generated every hint live with a local LLM (`gpt-oss:20b`). For the study this has two problems:
1. **Comparability.** Two participants in the same condition and task would read different hints, so a difference between conditions could come from the hint text rather than from the feedback policy.
2. **Level violations.** A hint ladder only works if L1 really says *only where to look* and L2 *only which concept*. A model that reveals more at a low level makes the calibrated condition (C) behave like the full-answer condition (A).

**Evidence.**
- In earlier testing of the prototype (the roadmap does not record the model), a live T1 L3 hint told learners to start `best` at 0. That is not the bug, so it was wrong advice on top of a hint (`docs/roadmap.html`, risk table).
- On 21 Nov the app's exact prompts were run once over T1–T4 (`demo/hints/drafts/2026-11-21_huihui_ai-qwen3-abliterated-14b_English.json`; `gpt-oss:20b` was not installed on that machine). **6 of 16 levels were wrong or revealed too much**, and a seventh broke the format:

| Task · level | What went wrong |
|---|---|
| T4 L4 | The "full fix" was the unchanged buggy code; it still fails 2 of 3 tests |
| T2 L2 | Wrong concept ("a variable is reset in a loop"; the cause is that `strip()` returns a new string) |
| T2 L3, T2 L4 | Wrong explanation, although the L4 code itself was right |
| T4 L3 | Claims the code uses `>=`; it does not |
| T4 L1 | Leaks the cause at L1 ("how it handles repeated values") |
| T1 L1 | Not a sentence ("the loop in lines 6 to 11") |

This is one run of one 14B model, so it illustrates the risk rather than measuring a rate.

**Change.**
- Hints for T1–T4 are pre-written per level (`demo/hints/ladders.json`, English and Turkish), drafted from the LLM output and then reviewed and frozen by the team. *Status 27 Nov: drafted, waiting for the P5 review.*
- `demo/hints/check_ladders.py` checks every edit: each L4 fix must pass the task tests plus hidden edge cases; L1–L3 must not contain code, the fixed line or line numbers; sentence limits; L2 must stay general.
- The app shows the frozen text in study mode and logs the source and version of every hint. It **refuses to start a study session on live hints** or with a missing level. Live generation stays available for the free demo.
- `analysis/analyze.py` starts its report with a hint-source check per participant (live hints, mixed versions, unreviewed ladders, failed hints).

**Why this and not a better prompt.** Prompt rules were already strict (`LEVEL_RULES` in `app.html`, with a worked example) and the model still broke them. A frozen ladder makes the hint text a controlled part of the study material, like the buggy programs themselves; only *when* and *how deep* help is given varies between conditions. That is exactly the variable the research question is about.

**Cost / trade-off.** Frozen hints cannot react to the student's current code. If a participant changes the code a lot, an L1/L3 that names a place may fit less well. To limit this, the ladders refer to code structure ("the first loop", "the `elif` line") and never to line numbers. Report it as a limitation.

**Verified.** `python demo/e2e_smoke.py` runs a full study session (practice, 3 tasks, questionnaires) with no LLM reachable and checks that each condition shows the frozen hint at the right level (A → L4, B → L2, C → L1 first), that a session on live hints is refused, and that the exported log passes the analysis.

---

## Iteration 2 · from the TA expert evaluation (Week 9) · *to fill in*

This is the iteration PP2 asks for: *"expert eval results · the design change it caused"*. Fill in after the 3–5 TA sessions (plan: `docs/roadmap.html`, expert evaluation).

| | |
|---|---|
| **Problem** (finding, severity, how many experts) | |
| **Evidence** (quote or observation, expert ID) | |
| **Change** (what exactly changed, file/commit) | |
| **Why this change** (and what we did not change) | |
| **Checked** (how we know it worked) | |

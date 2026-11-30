# Expert Evaluation Record — E3 (Senior CS Student, IF100 grade A)

> **Date:** 30 November 2026 (live session, 32.7 min; findings and fixes documented the same evening)
> **Evaluator ID:** `E3` (logged as `E03` in [`docs/participant_results/experts/E03.json`](../participant_results/experts/E03.json) and [`E03.csv`](../participant_results/experts/E03.csv))
> **Role / Expertise:** 4th-year Computer Science student who completed IF100 with an A (Python / novice-course domain evaluator, independent of Group 18)
> **Scope:** Full end-to-end walkthrough on the boxed ESP32 (`fw 2.0`, USB serial relay on COM11, **post-E2 firmware**: inverted dial fixed, `4×450 ms` burst), **post-E1-fix** `demo/app.html`, local Ollama (`gpt-oss:20b`). Plan: Practice (`T0`) → `B/T1` → `A/T2` → `C/T3` (a third distinct condition order across E1–E3).
> **Source of findings:** E3 gave no separate verbal severity ratings. The findings below come from the timestamped event log; **severity was rated by the team** and is marked as such on the PP2 slides.

---

## 1. Re-verification of earlier fixes

| Earlier finding | What E3's log shows |
|---|---|
| **HE-3** onboarding / dial clarity | First dial input after **74 s** (E1: 2 min 17 s, E2: 62 s) |
| **HE-2** practice → real tasks | Practice solved at 397 s, first real-task input at 410 s: **13 s** (E1: 58 s) |
| **HE-8 / V3** haptic burst `4×450 ms` | **E3 clearly felt the new vibration burst** (first evaluator on the strengthened burst) |
| Hardware stability | 25 / 25 device commands acknowledged in **16.1–26.8 ms** (median **18.3 ms**), 0 disconnects |

## 2. New findings (from the event log)

| ID | Location | Heuristic | Severity (team) | Evidence (`E03.json`) | Fix (30 Nov) & verification |
|---|---|---|---|---|---|
| **HE-9** | Condition C · calibration policy (`same_result_3_runs`) | Policy robustness · "gaming the system" (Baker et al., 2004) | **2 · Minor** | In `T3`, **38 of 39** consecutive runs had **identical code**; 13 runs were clicked within 10 s. Each unchanged run still counted toward the "same result 3 runs" rule, so pressing Run alone could escalate help offers without any debugging effort. | `policyAfterRun()` now ignores runs whose code is unchanged since the previous run (logged as `policy: unchanged_code_run_ignored`) and tells the learner to change something first. **Verified** by replaying E3's real T3 log and 7 synthetic scenarios through the extracted policy code (see §4). |
| **HE-10** | Condition C · offers at confidence 4–5 | **H1** Visibility / calibration (self-report vs behaviour) · converges with **E1 HE-4** | **2 · Minor** | E3 kept the dial at 4–5 while failing **36 runs**; **11 offers were suppressed** (`offer_suppressed … reason: high_confidence`, L2 ×4, L4 ×7). Lowering the dial to 2 produced an offer within 3 s. Same root cause as E1's HE-4 (2 of 3 evaluators). | After `STUCK_ATTEMPTS = 6` failed **edited** attempts at the current level, an offer is made even at confidence 4–5 (`rule: stuck_despite_confidence`). Silence and Defer are **never** overridden. `#confStatus` text explains this. **Verified** as for HE-9. |

## 3. Walkthrough observations across conditions (not statistical; one evaluator)

| Task · Condition | Outcome | Time / runs | Hints | LCQ-6 (1–7) | SUS | Raw TLX | Explain-the-bug answer |
|---|---|---|---|---|---|---|---|
| `T1` · **B** Hint-only | Solved | 227 s · 2 runs | L2 (2 further Requests refused by condition B) | 2.67 | 72.5 | 52.5 | *"there wasnt a comparement part for best and current in the last part."* |
| `T2` · **A** Full answer | Solved | 118 s · 13 runs | L4 (full fix) | **1.50** | 77.5 | 14.2 | *"I did not check the error. I just past the answer."* |
| `T3` · **C** Calibrated | Solved | 455 s · 40 runs | L1 → L2 → L3 → L4 | **5.83** | **87.5** | 61.7 | *"The loop was changing original list."* (correct cause) |

The Condition A answer is the clearest qualitative support for the project's motivation: the full answer solved the task without any understanding of the bug.

## 3b. Verbal feedback and the T3 design decision

- **On Condition C:** E3 said the calibrated mode guides IF100 students very well (translated from Turkish).
- **On T3 (`clean_average`, removing items from a list while iterating over it):** E3 said the task is very hard and that IF100 students would probably not solve it.
- **Converging log evidence (3 / 3 experts):** E1 solved T3 in Condition C only after L4 (547 s, 18 runs); E2 could not solve T3 in Condition B ("I could not do."); E3 solved T3 in Condition C only after L4 (455 s, 40 runs). T1 and T2 were solved in 78–242 s.
- **Team decision (30 Nov): keep T3 unchanged, on purpose.** T3 is the task where learners cannot finish without help, so it is where the hint ladder (scaffolding; Wood, Bruner & Ross, 1976) is actually exercised. Safeguards: the 6-order Latin square spreads T3 evenly over A, B and C; task success and time are also reported per task; the pilot checks whether the 10-minute limit is enough for T3. Expected consequence to state in the report: low success for T3 in Condition B (possible floor effect for that task).

## 4. Verification of the HE-9 / HE-10 fix

`policyAfterRun()`, `offer()` and `offersBlocked()` were extracted from `demo/app.html` and run in Node against E3's logged T3 events (runs, dial changes, hints shown):

| Input | Old code (`HEAD`) | New code |
|---|---|---|
| E3's real T3 session | 2 offers (L1, L4) + 11 suppressed (L2 ×4, L4 ×7), **identical to the real log** | 38 unchanged-code runs ignored, no spam-driven offers |
| Confidence 3, 3 edited same-result runs | Offer L1 | Offer L1 (unchanged) |
| Confidence 3, 1 edit + 5 identical re-runs | 2 offers | No offer (re-runs ignored) |
| Confidence 5, 6 edited failing runs | Suppressed only | Offer L1 (`stuck_despite_confidence`) |
| Confidence 5, 5 edited failing runs | Suppressed | Suppressed (threshold not reached) |
| Confidence 5, 6 edits while **Silenced** / **Deferred** | Suppressed | Still suppressed (learner's choice respected) |
| Confidence 5, at L3, 6 edits | Suppressed | Offer L4 |

Still to do: confirm the new behaviour live in the browser before PP2, and re-check it in the 2–3 student pilot.

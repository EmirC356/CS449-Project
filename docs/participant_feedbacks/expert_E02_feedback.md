# Expert Evaluation Record — E2 (Senior CS / Python Domain Evaluator)

> **Date:** 29 November 2026 (live session, documented & firmware fixes flashed same evening)
> **Evaluator ID:** `E2` (logged as `E02` in [`docs/participant_results/experts/expter02.json`](../participant_results/experts/expter02.json) and [`expter02.csv`](../participant_results/experts/expter02.csv))
> **Role / Expertise:** 4th-Year Computer Science Student (senior Python/debugging domain evaluator — independent of Group 18)
> **Scope:** Full end-to-end walkthrough on boxed ESP32 (`fw 2.0`, USB serial relay, 20 commands acknowledged in **17.0–28.2 ms**, median **19.2 ms**, 0 disconnects), **updated post-E1-fix** `demo/app.html`, local Ollama (`gpt-oss:20b`), completing Practice (`T0`) and all 3 conditions (`A/T1`, `C/T2`, `B/T3`).
> **Note:** Evaluates the **post-E1-fix interface**, physical hardware ergonomics (`H2`, `V3`), and **L1–L4 pedagogical scaffolding** across all three conditions.

---

## 1. Re-Verification of E1 UI/UX Fixes (`HE-1`, `HE-2`, `HE-3`, `HE-4`, `HE-6`)

`E2` tested the updated `demo/app.html` containing all five UI/UX fixes implemented after `E1`:
- **No major or catastrophic UI blockers found** across the full walkthrough (0 × Sev 4, 0 × Sev 3).
- **Onboarding & Dial Clarity (`HE-3`):** Time from `session_start` (`18:51:06`) to first dial input (`18:52:08`) dropped from **2 min 17 s (`E1`)** to **62 s (`E2`)**.
- **Practice Completion Transition (`HE-2`) & Color Alignment (`HE-1`) & Typography (`HE-6`):** `E2` progressed cleanly from `T0` to the real tasks with no confusion over button-color mappings or next-step navigation.

---

## 2. Heuristic & Accessibility Findings (`HE-7` – `HE-8`)

Every finding raised by `E2` was verified directly against the device firmware (`firmware/calibrated_device/calibrated_device.ino`) and session log (`expter02.json`):

| ID | Location / Step | Violated Heuristic | Severity (0–4, E2 Confirmed) | Issue Description & Objective Evidence | Fix Implemented (29 Nov 2026) & Status |
|---|---|---|---|---|---|
| **HE-7** | Physical Confidence Dial (1–5 potentiometer) | **H2** Match w/ Real World (Natural Mapping) | **2 · Minor** | Turning the confidence dial **counter-clockwise increased** the score (`1→5`) while turning **clockwise decreased** it (`5→1`), opposite to natural clockwise-increases mapping. **Root cause:** `calibrated_device.ino` line 434 mapped raw `analogRead(POT)` directly while the left leg was wired to `3V3`. | Inverted ADC mapping in `firmware/calibrated_device/calibrated_device.ino` (`4095 - analogRead(POT)`), re-flashed ESP32 on `COM11` via `arduino-cli`, and **live-verified** clockwise = `1→5`. **FIXED & VERIFIED.** |
| **HE-8** | V3 Haptic / Visual Perception (Boxed ESP32) | **V3** Haptic & Multimodal Accessibility *(converges with `E1`'s `HE-5` — 2/2 evaluators, Mean Sev = 2.0)* | **2 · Minor** | Vibration through the PLA enclosure felt subtle/quiet, particularly for an evaluator with reduced hearing sensitivity. Rated **2 · Minor** (rather than Major) specifically because the **RGB LED visual cue** remained clearly visible and prevented missed signals. *(In `T2` Calibrated, `E2` solved in 3 runs using L1→L2 before proactive offers triggered; haptic output was checked directly via device test.)* | Increased default `vibMs` (`440 → 600 ms`) and extended `PAT_BURST` from `4×220 ms` to **`4×450 ms on / 90 ms off`** in `calibrated_device.ino` so the ERM motor reaches full spin-up torque; re-flashed & **live-verified**. Confirmed multimodal RGB LED + screen redundancy is essential; hardware 5V (`VIN`) rail + rigid wall coupling logged for next enclosure revision. **MITIGATED & DOCUMENTED.** |

*Summary of `E2` confirmed Nielsen severity ratings: **0 Catastrophe (4)**, **0 Major (3)**, **2 Minor (2)**, **0 Cosmetic (1)** — both immediately addressed in ESP32 firmware and verified live on the boxed hardware the same evening.*

---

## 3. Pedagogical & Walkthrough Observations Across Conditions (`expter02.json`)

> Recorded during `E2`'s end-to-end walkthrough of all 3 conditions (expert evaluation — not included in formal user-study statistics):

| Task & Condition | Outcome | Time / Runs | Hints Used (LLM Latency) | Logged Scales (Instrument Check) | E2 Qualitative Assessment |
|---|---|---|---|---|---|
| **T1 · Cond A (Full Answer)** | Solved | 242 s · 5 runs | `L4` (`gpt-oss:20b`, 2626 ms) | LCQ-6: **2.50/7** · SUS: **70.0** · Raw TLX: **25.0** *(Effort = 0)* | Reported **no real learning** — copying the full fix solved the task effortlessly without building understanding. |
| **T2 · Cond C (Calibrated)** | Solved | 108 s · 3 runs | `L1` (735 ms) → `L2` (1413 ms) | LCQ-6: **5.50/7** · SUS: **72.5** · Raw TLX: **57.5** | Strongly praised Calibrated mode (*"calibrated çok iyi"*): L1 localized the line (`strip punctuation`) and L2 explained string immutability cleanly without leaking the code fix. |
| **T3 · Cond B (Hint-only)** | **Ended (unsolved)** | 73 s · 3 runs | `L2` only (1311 ms; 2nd Request `seq 35` blocked by Cond B) | LCQ-6: **1.17/7** · SUS: **50.0** · Raw TLX: **74.2** *(Mental 100, Perf 100, Frustration 85)* | Rated Hint-only poorly: single conceptual L2 hint was insufficient and blocked further help, leaving the user stuck (`"I could not do."`). |

- **Hardware Stability During Full Session:** 0 disconnects, 0 brownout resets, **20/20** ESP32 commands acknowledged in **17.0–28.2 ms** (median **19.2 ms**).
- **Data Hygiene Note Caught During Export:** Browser `localStorage` retained prior `E01` records inside `expter02.json` (246 total records: `E01` + 83 `E02` events). Filtering by `pid` separates sessions cleanly; clearing log storage before each formal study participant is noted for Phase 3 protocol hygiene.

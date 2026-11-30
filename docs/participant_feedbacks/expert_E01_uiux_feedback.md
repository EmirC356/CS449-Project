# Expert Evaluation Record — E1 (UI/UX Specialist)

> **Date:** 28 November 2026 (live session) · 29 November 2026 (documented & fixed)
> **Evaluator ID:** `E1` (logged as `E01` in [`docs/participant_results/experts/E01.json`](../participant_results/experts/E01.json) and [`E01.csv`](../participant_results/experts/E01.csv))
> **Role / Expertise:** UI/UX Evaluator (interface, visual hierarchy, interaction flow & accessibility focus; non-Python-specialist — independent of Group 18)
> **Scope:** Full end-to-end walkthrough on boxed ESP32 (`fw 2.0`, USB serial relay, RTT ~16–20 ms), browser IDE (`demo/app.html`), local Ollama (`gpt-oss:20b`), inspecting Practice (`T0`) and all 3 conditions (`A/T1`, `B/T2`, `C/T3`).
> **Note:** Evaluates **usability, physical–digital consistency, onboarding, status visibility, and multimodal accessibility** (Nielsen H1–H10 + V3). Pedagogical L1–L4 Python audit is covered by Domain Experts `E2` and `E3` (IF100/CS201 experienced).

---

## 1. Heuristic & Accessibility Findings (`HE-1` – `HE-5`)

Every finding raised by `E1` was cross-checked directly against the timestamped event log in `E01.json` and the source code of `demo/app.html`:

| ID | Location / Step | Violated Heuristic | Severity (0–4, E1 Confirmed) | Issue Description & Objective Evidence (`E01.json` / `demo/app.html`) | Fix Implemented (29 Nov 2026) & Status |
|---|---|---|---|---|---|
| **HE-1** | Welcome device diagram, Practice tutorial & control legend | **H4** Consistency & Standards · **H2** Match w/ Real World | **4 · Catastrophe** | On-screen tutorial button colors did not match the physical box. On the real device: **Request = Green**, **Defer = Red**, **Silence = Black**; in `app.html`, Request was teal and Defer/Silence were both grey (`#6b7a8f`). | Updated Welcome device diagram, color legend dots, `PRACTICE_STEPS`, offer banner, and `#deviceHint` in `demo/app.html` to match exact physical colors (**Green / Red / Black**). **FIXED (re-verified with E2–E3).** |
| **HE-2** | Practice (`T0`) completion → transition to real tasks | **H1** Visibility of System Status · **H8** Visual Hierarchy | **3 · Major** | After solving Practice, `E1` could not find how to proceed to the real tasks and missed the top-right *"Continue to the real tasks"* button. **Log evidence (`E01.json` events 42–52):** solved at `16:01:22`, clicked Defer and style toggles searching for the next step, finally advanced **58 seconds later** (`16:02:20`). | Added a prominent green completion CTA card with a large **"Continue to the real tasks →"** button directly inside `#results` (where the user's eyes already look) + highlighted `#btnPracticeDone` with `.ready-cta`. **FIXED (re-verified with E2–E3).** |
| **HE-3** | App opening & pre-task confidence prompt (`dlgWelcome`, `dlgTask`) | **H10** Help & Documentation · **H6** Recognition vs. Recall | **2 · Minor** | On initial launch, `E1` was unsure what steps were coming next and why/how to rate confidence 1–5; requested clearer upfront guidance (*"what you are about to do, your goal, rate your confidence 1–5"*). **Log evidence (`E01.json` events 1–7):** **2 min 17 s** elapsed between `session_start` (`15:55:01`) and first dial input (`15:57:18`). | Rewrote `dlgWelcome` and added an explicit 3-step banner (`1. Read goal → 2. Rate confidence 1–5 on dial or screen → 3. Click Start`) in `dlgTask`. **FIXED (re-verified with E2–E3).** |
| **HE-4** | Condition C (`T3`) · Proactive offer / vibration feedback | **H1** Visibility of System Status (Policy Transparency) | **2 · Minor** | `E1` felt vibration sometimes did not fire when expected in Calibrated mode (*"gelmesi gereken yerde gelmedi"*). **Exact root cause in `E01.json`:** `E1` raised confidence to **4** after L2 (`16:22:25`), then failed Runs 10–12 (`0/3`) → **Event 142: `offer_suppressed {level: 3, rule: "same_result_3_runs", reason: "high_confidence"}`**. Hardware worked (`rtt_ms 15.7–26.2 ms`, L2 offer fired at confidence 3), but `app.html` silently paused offers at confidence ≥ 4 with zero UI feedback. | Added live `#confStatus` banner in the AI Help panel during Condition C showing `Confidence X/5` and explicit offer state (**Active 1–3** / **Paused at 4–5 — lower dial or press Green Request** / **Deferred** / **Silenced**). **FIXED (re-verified with E2–E3).** |
| **HE-5** | V3 Haptic / Visual Perception (Boxed ESP32) | **V3** Haptic & Accessibility | **2 · Minor** | `E1` clearly noticed all RGB LED cues and clearly heard the vibration motor buzz, **but flagged an accessibility concern:** users with hearing impairment might struggle to perceive the vibration if relying on sound rather than stronger tactile feel through the PLA case. | Logged as V3 & Accessibility finding for PP2 / Final Report; RGB LED provides multimodal visual redundancy, and future enclosure revision can mechanically couple the motor to a thinner side wall for stronger tactile feel. **DOCUMENTED.** |
| **HE-6** | Global UI typography (editor, hints, guide bar, dialogs) | **H8** Aesthetic & Readability · **Accessibility** | **1 · Cosmetic** | `E1` noted that interface text across the IDE and instructions felt slightly small and recommended scaling font sizes up for easier scanning during debugging. | Increased base typography (`15px → 16.5px`), code editor (`14px → 16px`), hint cards (`16px`), headings (`20–22px`), test output (`14.5px`), and modal widths (`640px → 700px`) in `demo/app.html`. **FIXED (re-verified with E2–E3).** |

*Summary of `E1` confirmed Nielsen severity ratings: **1 Catastrophe (4)**, **1 Major (3)**, **3 Minor (2)**, **1 Cosmetic (1)** — 5 of 6 fixed immediately in `demo/app.html` before `E2–E3`, 1 documented as multimodal/hardware accessibility limitation.*

---

## 2. Walkthrough Observations Across Conditions (Qualitative UX Notes)

> Recorded while `E1` walked through all 3 modes end-to-end to test the full flow (not a statistical study participant):

- **Condition A (Full Answer · `T1`, 78 s, 1 run):** `E1` noted it required almost no mental effort and contributed little to understanding/learning (*"beynimi çok kullanmadım, öğrenmeme çok etki etmedi"*).
- **Condition B (Hint Only · `T2`, 229 s, 24 runs):** Single L2 conceptual hint was insufficient to guide recovery; `E1` experienced high friction and repeated trial-and-error runs (24 runs, nearly unable to solve).
- **Condition C (Calibrated · `T3`, 547 s, 18 runs, L1→L2→L3→L4):** `E1` reported that stepwise calibrated hints felt genuinely helpful and developmental, aside from the `HE-4` transparency issue where `confidence = 4` silently paused offers.
- **Hardware Stability During 35-min Walkthrough:** 0 disconnects, 0 resets, all ESP32 commands acknowledged in **15.7–26.2 ms** (`E01.json`).

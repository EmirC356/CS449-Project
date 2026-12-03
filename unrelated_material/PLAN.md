# CS 449 Project Plan: Calibrated AI Feedback for Novice Programmers

> **Change one of the remaining "Person X" labels to your name, and tick or add anything you did.**

**Question:** For first-year students debugging short Python programs, does **calibrated** AI feedback (hint depth adapts to confidence + recent actions, with a physical Request / Defer / Silence control) improve debugging success and perceived autonomy vs. **full-answer** and **hint-only** feedback?

**Stack:** ESP32 (3 buttons, vibration motor, RGB LED) → WebSocket → browser IDE (Monaco + Pyodide) ↔ FastAPI backend (calibration policy, hint ladders, logging)

**Hint ladder:** L1 where to look → L2 which concept → L3 targeted hint → L4 full fix

**Remaining workload (hours per person, week by week):** [`docs/WORKLOAD_PLAN.md`](docs/WORKLOAD_PLAN.md) · **3D-printed enclosure:** [`hardware/enclosure/`](hardware/enclosure/README.md) · **PP2 guide:** [`docs/pp2_rehber.html`](docs/pp2_rehber.html)

**Evaluation protocol:** [`docs/EVALUATION_PROTOCOL.md`](docs/EVALUATION_PROTOCOL.md) (v2, 19 Nov, after the instructor's notes): claims → evidence, hypotheses with H0, validated scales, fixed statistical tests, hardware verification. Read it before preparing PP2.

**Hardware verification & design iteration log (27 Nov 2026):** [`docs/VERIFICATION_RESULTS.md`](docs/VERIFICATION_RESULTS.md) — **V1, V2, V4, V5 PASSED** on boxed ESP32 (`fw 2.0`), 7 hardware/UX issues documented and re-verified.

---

## Who owns what

| Person | Area |
|---|---|
| **Person 1** | Hardware: ESP32 firmware, buttons / LED / vibration, WebSocket + serial fallback |
| **Person 2** | Frontend: browser IDE (Monaco + Pyodide), hint panel, 3 condition modes, on-screen fallback buttons |
| **Person 3** | Backend: FastAPI, calibration policy, hint generation with the LLM, event logging, integration |
| **Person 4** | Research & evaluation: interviews, study protocol, questionnaires, recruiting, ethics/consent |
| **Person 5** | Study content + docs: buggy programs, hint ladder review, comparable systems, slides & report lead |

Everyone presents a section at every presentation (required).

---

## Phase 1: Define (Week 5–6, until Nov 8)

- [x] **Person 1:** Get the ESP32 kit (buy or borrow from CoSpace). One button press shows up in the browser console. *(Full boxed ESP32 running firmware v2.)*
- [x] **Person 2:** Figma wireframes / prototype UI of the 3 conditions (full answer / hint-only / calibrated).
- [x] **Person 3:** Write the calibration policy as rules (start level, when to escalate, when to drop). Repo skeleton.
- [ ] **Person 4:** 4–5 short interviews with IF100 / CS201 students on how they use AI when debugging → list of user needs. Email the TA + instructor about ethics (**blocker: written ethics confirmation still pending**).
- [x] **Person 5:** 2–3 comparable systems (ChatGPT/Copilot, CS50 Duck, CodeHelp). Draft 3 buggy programs + 1 practice task *(reference verification in Google Scholar still tracked under Phase 2)*.
- [x] **All, Nov 7–8:** Build PP1 slides, dry run (`docs/PP1_Calibrated_AI_Feedback_v2.pptx`).

## Progress Presentation I (Week 7, Nov 9–13), 7% — DONE
Problem & users · requirements from interviews · baseline · wireframes + hardware 5-point plan · evaluation plan

---

## Phase 2: Build & Verify (Week 7–9, until Nov 29 · Updated 27 Nov 2026)

Week 8 is the CS 449 midterm, so keep that week light.

- [x] **Person 1:** 3D-print and assemble the enclosure (`hardware/enclosure/stl/`), flash firmware v2 (`firmware/calibrated_device/`), and verify **V1, V2, V4, V5** (`docs/VERIFICATION_RESULTS.md`):
  - **V1 Latency (USB):** 100/100, median **14.91 ms**, p95 **16.10 ms**, max 25.58 ms (< 100 ms threshold).
  - **V2 Debounce:** 150/150 (50× Request / Defer / Silence), **0 double-presses, 0 loss** (after `serial_bridge.py` CP210x JSON recovery fix).
  - **V4 State & AI Filter:** **9/9 passed** (`offer_blocked` while silenced/deferred, autonomous 5 s defer expiry, live config, continuous `seq`).
  - **V5 Live Transport Failover:** USB → Wi-Fi **2.25 s**, Wi-Fi 50/50 (**median 14.98 ms, p95 30.06 ms, max 86.18 ms**), Wi-Fi → USB **0.09 s**, 0 resets (after Brownout & bridge echo-loop fixes).
  - **V3 Haptic / Tacton (Iteration #1):** Fixed `updateVibration()` bug and switched default to 4× 220 ms `burst` for through-case feel; perception check with TAs/pilot still to confirm below.
- [x] **Person 2:** IDE runs Python in the browser (Pyodide), shows test results, displays hints by level, switches between the 3 conditions, runs LCQ-6 / SUS / Raw TLX questionnaires, and resets/toggles device state cleanly (`demo/app.html`).
- [x] **Person 3:** Backend receives button + editor events, applies the policy, serves live Ollama hints, logs everything to `demo/events.jsonl`; `serial_bridge.py` handles CP210x recovery and Wi-Fi echo-loop lock; `analysis/analyze.py` & `analysis/verify_hardware.py` ready.
- [ ] **Person 1:** Record a **2-minute backup demo video** showing screen + boxed ESP32 side-by-side (safety net for PP2 and required for Final package).
- [ ] **Person 4 + Person 1:** **Expert evaluation with 3–5 external evaluators (IF100 TA + CS201/IF100 LAs/TAs)** using the boxed device + Calibrated task (`docs/expert_eval_sheet.html`), including **V3 under-case vibration perception check**.
- [ ] **Person 4:** Get **written ethics confirmation** (blocker for Week 11 user study) and cross-check statistical test rules against the instructor's flowchart PDF. *(LCQ-6 α from Williams & Deci 1996 / Black & Deci 2000 and NASA-TLX evidence filled into `docs/QUESTIONNAIRES.md` on 28 Nov.)*
- [x] **Person 5:** Verified key references and claims C1–C11 (`docs/EVALUATION_PROTOCOL.md`, fixed Prather 2023 title & Bastani 2025 authors, tightened C4, marked C8 verified). Wrote the 0–2 explain-the-bug rubric with 2 examples per score per task (`docs/RUBRIC.md`).
- [ ] **All:** Add top 1–2 fixes from the expert evaluation to our **7 already-documented hardware/UX design iterations** (`docs/VERIFICATION_RESULTS.md`: issue → evidence → change → verification).
- [ ] **Person 5 lead + All:** Finalize the **8-slide PP2 deck** (`docs/PP2_Calibrated_AI_Feedback.pptx` draft + `docs/PP2_SPEECH.md` built 28 Nov; plug in Monday E1–E3 findings + real box photo) and run **2 full rehearsals** with live hardware demo + 11 Q&A questions.

## Progress Presentation II (Week 10, Nov 30–Dec 4), 8%
Live end-to-end task with real boxed hardware (live config + Wi-Fi↔USB failover verified) · V1–V5 results · TA expert eval results · documented design iterations · plan to finish

---

## Phase 3: Evaluate (Week 10–12, until Dec 18)

- [ ] **Person 3 + Person 5 (before study starts):** Generate, manually review, and freeze **L1–L4 hint ladders** for T1–T3 as JSON + add **Frozen Ladder mode** to `demo/app.html` (keep live Ollama mode for demos). Add B1–B4 background items if moving from paper to app.
- [ ] **Person 4 (Week 10, only after written ethics approval):** Run a 2–3 person **pilot** to verify wording, full 50-min timing, and V3 tacton clarity.
- [ ] **Person 4 + Person 5:** Recruit and run **30** participants (minimum 24; multiple of 6 for counterbalancing). Power for a medium effect: .84 with 30, .74 with 24 (`python analysis/analyze.py --power`).
- [ ] **Person 3:** Export logs → `python analysis/analyze.py LOGS_FOLDER --rubric rubric.csv [--exclude ID,ID]` (check §0 and §0b first): α per scale (ours vs original), pre-registered tests, effect sizes, two-rater weighted κ. Non-significant = "no evidence of a difference".
- [ ] **Person 1 + Person 2:** Stability fixes during data collection and finalize backup demo video if updated.

## Phase 4: Ship (Week 13–14)

- [ ] **Week 13, Team leader:** Final prototype package: repo link, setup guide, hardware list, architecture figure, backup video.
- [ ] **Person 5:** Final report (all sections from the handbook). Each person writes their own part + "Individual Contributions".
- [ ] **All:** Final presentation + live demo. Demo Day: collect 5–10 visitor feedback responses, add a short reflection to the report.

---

## Weekly routine
- Short sync every week (same day/time).
- Each person updates their checkboxes here before the sync.
- Blocked for more than 2 days → say it in the group chat.

## Key rules (from the handbook)
- Hardware must actually change the interaction (not decorative). Real component must work live at least once.
- Instructor (Nov 2026): the hardware must respond **in real time** if the jury asks us to change the interaction or the signal behaviour / protocol during the demo (protocol §5.2 has the script).
- Instructor (Nov 2026): validated scales only, with the original α **and** α in our data; statistical tests chosen by the flowchart before data collection; every claim backed by a source or our own verification.
- At least 2 measures, at least 1 documented design iteration.
- No sensitive data. Anonymous participant IDs, consent first.

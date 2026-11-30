# PP2 Evaluation & Design Iteration Master Summary (Harmonized Data)

> **Updated:** 29 November 2026
> **Purpose:** Single source of truth combining all evidence ready for **Progress Presentation II** (`docs/PP2_Calibrated_AI_Feedback.pptx` & `docs/PP2_SPEECH.md`):
> 1. Hardware V&V (`V1, V2, V4, V5` from `docs/VERIFICATION_RESULTS.md`),
> 2. **Structured Expert Evaluation (3 External Evaluators — Handbook §3.4):**
>    - **E1 (UI/UX Expert — Completed 28 Nov, fixed 29 Nov):** [`docs/participant_feedbacks/expert_E01_uiux_feedback.md`](expert_E01_uiux_feedback.md) · logs [`docs/participant_results/experts/E01.json`](../participant_results/experts/E01.json)
>    - **E2 (4th-Year CS / Python Domain Evaluator — Completed & firmware-fixed 29 Nov):** [`docs/participant_feedbacks/expert_E02_feedback.md`](expert_E02_feedback.md) · logs [`docs/participant_results/experts/expter02.json`](../participant_results/experts/expter02.json)
>    - **E3 (Senior CS student, IF100 grade A — Completed 30 Nov, policy fixes HE-9/HE-10 same evening):** [`docs/participant_feedbacks/expert_E03_feedback.md`](expert_E03_feedback.md) · logs [`docs/participant_results/experts/E03.json`](../participant_results/experts/E03.json)

---

## 1. Hardware Verification Results (Slide 4 — COMPLETE)

Tested on the 3D-printed boxed ESP32 (`calibrated_device.ino` fw 2.0) via `analysis/verify_hardware.py` (27 Nov 2026):

| Test | Protocol Criterion | Measured Result | Status |
|---|---|---|---|
| **V1 · Latency (USB)** | p95 < 200 ms, all < 1000 ms (C8) | 100/100 pings, 0 loss · **median 14.91 ms**, p95 **16.10 ms**, max 25.58 ms *(all < 100 ms immediacy limit)* | **PASS** |
| **V1 · Latency (Wi-Fi)** | p95 < 200 ms, all < 1000 ms (C8) | 50/50 pings, 0 loss · **median 14.98 ms**, p95 **30.06 ms**, max 86.18 ms *(all < 100 ms)* | **PASS** |
| **V2 · Button Debounce** | 50/50 per button, 0 bounces, 0 loss | **150/150 PASS** (Request 50/50, Defer 50/50, Silence 50/50), 0 doubles, 0 `seq` loss | **PASS** |
| **V4 · State & AI Filter** | App & device agree at every step | **9/9 PASS** (`offer_blocked` when silenced/deferred, autonomous 4.79 s defer expiry, live config ack, 17/17 continuous `seq`) | **PASS** |
| **V5 · Live Failover** | Mid-task USB↔Wi-Fi, no resets/loss | **PASS**: USB→Wi-Fi **2.25 s**, Wi-Fi→USB **0.09 s**, 0 resets, continuous `seq 5 → 84` | **PASS** |
| **V3 · Haptic / Visual** | Eyes-free noticeability (experts) | **E1 (28 Nov):** LED clearly noticed, motor buzz heard, flagged hearing-accessibility risk (`Sev 2`). **E2 (29 Nov):** confirmed PLA-damped vibration is subtle for reduced hearing sensitivity, **but RGB LED clearly compensated (`Sev 2`)** → boosted burst `4×220→4×450 ms` & verified live. **E3 (30 Nov, first evaluator on the 4×450 ms burst):** felt the vibration clearly. | **PASS after fix (E3, n = 1; pilot re-test planned)** |

---

## 2. Structured Expert Evaluation (Slide 5 — 3 External Evaluators)

Combines **usability/UI expertise (`E1`)** and **Python/pedagogical domain expertise (`E2–E3`)** following Nielsen's heuristic evaluation methodology (all independent of Group 18):

| Evaluator | Role / Expertise | Scope & System Version | V3 Result (LED / Vibration) | Top Findings (Heuristic + Severity + Evidence) |
|---|---|---|---|---|
| **E1** | **UI/UX Evaluator** (interface, flow & accessibility focus) | Full walkthrough (`T0 + A/T1 + B/T2 + C/T3`), boxed ESP32 (`15.7–26.2 ms` RTT), pre-fix `app.html` (28 Nov) | LED clearly noticed; motor buzz clearly heard; flagged tactile accessibility note for hard-of-hearing users (`HE-5`, Sev **2**). | **6 confirmed findings (1×Sev 4, 1×Sev 3, 3×Sev 2, 1×Sev 1):** **HE-1 (H4, Sev 4 · Catastrophe):** button colors ≠ Green/Red/Black. **HE-2 (H1, Sev 3 · Major):** missed Practice *"Continue"* (**58 s**). **HE-3 (H10, Sev 2):** onboarding & 1–5 dial (**2m 17s**). **HE-4 (H1, Sev 2):** silent `offer_suppressed` at confidence 4. **HE-5 (V3, Sev 2):** tactile accessibility. **HE-6 (H8, Sev 1):** small text. |
| **E2** | **4th-Year CS Student** (Python/debugging domain evaluator) | Full walkthrough (`T0 + A/T1 + C/T2 + B/T3`), boxed ESP32 (`17.0–28.2 ms` RTT, med `19.2 ms`), **post-E1-fix `app.html`** (29 Nov) | Vibration subtle through PLA (especially w/ reduced hearing sensitivity), **RGB LED clearly visible & compensated** (`HE-8`, Sev **2**). | **0 Catastrophe, 0 Major** (re-verified `E1` fixes; onboarding dial time `2m17s→62s`). **2 Minor (Sev 2):** **HE-7 (H2, Sev 2):** confidence dial inverted (CCW increased) → **fixed & flashed live**. **HE-8 (V3, Sev 2):** subtle vibration → **boosted `4×450 ms` burst live** (2/2 convergence w/ `E1`). **Pedagogy:** praised **Calibrated** (`T2`, solved L1→L2, LCQ `5.50`, SUS `72.5`); **Hint-only** (`T3`) left user stuck/unsolved (LCQ `1.17`, TLX `74.2`); **Full Answer** (`T1`) yielded no learning (LCQ `2.50`, Effort `0`). |
| **E3** | **Senior CS Student, IF100 grade A** (Python domain) | Full walkthrough (`T0 + B/T1 + A/T2 + C/T3`), boxed ESP32 (`16.1–26.8 ms` RTT, med `18.3 ms`), **post-E2 firmware + post-E1 app** (30 Nov) | **Felt the 4×450 ms burst clearly** | **2 findings from the event log (severity by team):** **HE-9 (Sev 2):** 38/39 T3 runs repeated unchanged code yet counted toward offers → only edited runs count now. **HE-10 (Sev 2, converges with E1 HE-4):** 11 offers suppressed at confidence 4–5 during 36 failed runs → offer after 6 failed edits (Silence/Defer respected). **Conditions:** A *"I did not check the error. I just past the answer."* (LCQ `1.50`); B solved with L2 (LCQ `2.67`); C solved L1→L4 with correct explanation (LCQ `5.83`, SUS `87.5`). **Verbal:** calibrated mode *"guides IF100 students very well"*; T3 *"very hard, IF100 students probably could not solve it"* → **T3 kept on purpose** (forces help-seeking; 3/3 experts needed L4 or failed; Latin square + per-task reporting + pilot check). |

> **Why this iterative multi-stage expert design is strong for PP2:** `E1`'s UI/UX findings (`HE-1..HE-4`, `HE-6`) were fixed immediately in `demo/app.html` on 29 Nov; `E2` re-verified those fixes (**0 Major/Catastrophe UI issues**, onboarding dial time cut in half `2m17s → 62s`) while surfacing 2 physical-hardware issues (`HE-7` inverted dial, `HE-8` weak PLA-damped vibration converging `2/2` with `E1`'s `HE-5`) that were fixed and flashed onto the ESP32 live the same evening!

---

## 3. Complete Evidence-Backed Design Iterations (Slide 8 — 16 Iterations)

### Hardware, Firmware & Communication Iterations (7 — Verified 27 Nov)
1. **I-1 (UX · Defer Toggle):** Defer couldn't be cancelled once pressed (`seq 101–111`) → made Defer a clean toggle across ESP32 + UI → verified 50/50 in V2.
2. **I-2 (UX · State Carryover):** Green LED stayed on after task end (`task-21` log) → reset `silenced/deferUntil` + `syncDevice()` in `finishTask()` → verified clean LED clear.
3. **I-3 (Haptic · Cutoff Bug + PLA Dampening):** `updateVibration()` cut off final pulse after ~0.05 ms + weak single pulse under PLA → fixed firmware ordering + added full-power 4×220 ms `burst` default → confirmed noticeable in E1.
4. **E-1 (USB CP210x Byte Corruption):** 1-in-50 leading `{"` corruption dropped `seq=387` → added `extract_json_event()` recovery in `serial_bridge.py` → re-verified 50/50, 0 loss.
5. **E-2 (Wi-Fi Brownout Reset):** `WiFi.mode(WIFI_STA)` RF current spike triggered `BOD` reset → 11 dBm TX power + brief RF-init BOD guard + no redundant motor buzz → 0 resets in V5.
6. **E-3 (Dual-Transport `ack` Echo Storm):** `serial_bridge.py` echoed ESP32's own Wi-Fi `ack` back to USB (p95 131.9 ms, max 1274 ms) → added `source != "esp32"` filter + `device_on_ws` lock → Wi-Fi p95 dropped to **30.06 ms**.
7. **E-4 (Firewall & Secret Hygiene):** Windows Public network blocked TCP 8765 → Private profile + firewall rule + gitignored `wifi_config.h`.

### UI/UX Expert (`E1`) Iterations (5 — Implemented 29 Nov, Re-Verified Tonight with E2–E3)
8. **HE-1 (H4 Physical–Digital Color Alignment):** Tutorial showed teal/grey buttons vs. physical **Green (Request) / Red (Defer) / Black (Silence)** → aligned Welcome diagram, legend dots, Practice steps, offer banner, and `#deviceHint` to physical button colors.
9. **HE-2 (H1 Practice Completion CTA):** 58 s delay finding *"Continue to the real tasks"* after solving Practice (`E01.json`) → added prominent green completion CTA right inside `#results` + highlighted `#btnPracticeDone`.
10. **HE-3 (H10 Onboarding & Dial Clarity):** 2 min 17 s initial hesitation (`E01.json`) → added explicit 3-step onboarding and clear pre-task instructions for the 1–5 confidence dial.
11. **HE-4 (H1 Policy Transparency):** `offer_suppressed (high_confidence)` at confidence = 4 made vibration appear broken → added live `#confStatus` indicator in Condition C (*"Active 1–3"* vs. *"Paused at confidence 4–5 — lower dial or press Green Request"*).
12. **HE-6 (Typography & Readability):** `E1` noted small interface text → scaled up base text (`15px → 16.5px`), code editor (`14px → 16px`), hint cards, test output, and modal dialogs (`640px → 700px`).

### Domain Expert (`E2`) Firmware & Ergonomic Iterations (2 — Implemented & Flashed Live 29 Nov)
13. **HE-7 (H2 Natural Mapping — Inverted Confidence Dial):** `E2` caught that turning the physical potentiometer counter-clockwise increased confidence (`1→5`) and clockwise decreased it (`Sev 2`) → inverted ADC reading (`4095 - analogRead(POT)`) in `firmware/calibrated_device/calibrated_device.ino`, flashed to ESP32 via `arduino-cli`, and live-verified clockwise = `1→5`.
14. **HE-8 (V3 Haptic Spin-Up Strengthening & Multimodal Accessibility):** `E2` confirmed `E1`'s `HE-5` concern (`2/2` evaluators, Mean Sev `2.0`): vibration through the PLA case was subtle for reduced hearing sensitivity, while RGB LED visual cues clearly compensated → increased default `vibMs` (`440 → 600 ms`) and extended `PAT_BURST` from `4×220 ms` to **`4×450 ms on / 90 ms off`** for full ERM torque, flashed & verified live (hardware 5V `VIN` rail + rigid case coupling logged for next enclosure revision).

### Domain Expert (`E3`) Policy Iterations (2 — Implemented 30 Nov, verified by log replay)
15. **HE-9 (Policy robustness — unchanged-code runs):** 38 of 39 `T3` runs repeated identical code and still counted toward `same_result_3_runs` → `policyAfterRun()` now ignores unchanged-code runs (`policy: unchanged_code_run_ignored`) and asks the learner to change something first.
16. **HE-10 (Self-report vs behaviour — converges with `E1` HE-4):** 11 offers suppressed at confidence 4–5 during 36 failed runs → after `STUCK_ATTEMPTS = 6` failed edited attempts an offer is made even at confidence 4–5 (`stuck_despite_confidence`); Silence/Defer never overridden. Verified by replaying E3's log through old vs new policy code (old code reproduces the logged offers exactly) + 7 synthetic scenarios.

---

## 4. Formal User Study Plan (Slide 8 — Clean Ethics Boundary)

- **Main within-subjects study (`n = 24–30`, 6-order Latin square):** Starts in Weeks 11–12 **only after** written low-risk ethics confirmation + Frozen Hint Ladders (JSON) are locked.
- **No statistical claims at PP2:** All PP2 evidence comes cleanly from **V1–V5 hardware verification** + **3-evaluator structured expert evaluation (`E1` UI/UX + `E2–E3` Python domain)** + **16 logged design iterations**.

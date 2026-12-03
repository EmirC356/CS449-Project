# PP2 · Emir's part: slide 5 (study protocol & ethics) and slide 6 (scales & statistics)

**Split (Bekir, 1 Dec):** slide 5 and slide 6, about 40–45 s each. The deck is Bekir's (`unrelated_material/docs/pp2_deck/build_pp2.js`, rebuilt for **Study v3** on 1 Dec); this file has the speech, a few suggested text changes, and the questions to expect.
Both slides fall under section **2.3 "User Interaction Protocol and Evaluation Progress" (20 %)** of the instructor's PP2 brief.
**Updated 3 Dec for Study v3:** 9 tasks in 3 condition blocks (easy → medium → hard), questionnaires once per block, app metrics M1–M5, per-condition Shapiro-Wilk. Source of truth: `docs/EVALUATION_PROTOCOL.md` §2–§4.

---

## 1. What the instructor asks for (2.3), and where it is

| He asks for | Where | Status |
|---|---|---|
| Target participants and recruitment strategy | Slide 5, card 1 | ✓ 30 (min 24) IF100/CS201 first-years, via TAs, voluntary |
| Scenarios, tasks, step-by-step procedure | Slide 5, session flow | ✓ consent + background → practice → 3 blocks × (easy ≤ 5 → medium ≤ 7 → hard ≤ 10 min, explain each bug → LCQ-6 · SUS · TLX → break) → debrief, ≈ 55 min |
| Conditions and baseline comparison | Slide 5, card 2 (and slide 1) | ✓ A = full answer is the baseline (what students get from ChatGPT today), B = one fixed hint, C = calibrated L1–L4 |
| Metrics and data collection methods | Slide 5 footer + slide 6 | ✓ app log (success, time, hints, every press, M1–M5) + validated scales + rubric |
| **Consent, privacy, ethics** | Slide 5, card 3 | ✓ consent form draft `docs/CONSENT_FORM.md` (EN + TR, P4 to fill the brackets); privacy rules protocol §3.5; study data never in the public repo |
| Pilot / usability tests / expert evaluations so far | Slide 7 (Ongun) | ✓ 3 expert sessions; no student pilot yet (waits for written ethics confirmation) |
| Scales: why, what, scoring, source, original α **and our α** | Slide 6 + protocol §3.1 | ⚠ LCQ α .93–.96 is for the **15-item** LCQ; we use 6 items, so our own α decides |
| Test choice from the course flowchart, p < .05, "fail to reject ≠ H0 true" | Slide 6 | ✓ |

**Still open, outside this file:**
1. **Written ethics confirmation** (P4). Slide 5 says "ethics form submitted": make sure that is true before you say it.
2. The consent form's `[brackets]`: contact e-mail, storage place, deletion date, compensation (P4).
3. Hint ladders T1–T9 are **drafts** (`review.frozen: false`); P5 reviews them with `demo/hints/review_sheet.html` before the pilot.

---

## 2. Suggested slide text changes (ask Bekir; small)

| Slide | Now | Suggested | Why |
|---|---|---|---|
| 5, header tag | speaker "P4" | "Emir" | You present it |
| 5, card 3 | "Anonymous IDs; no recordings, no grades" | add: "Hints pre-written: no code leaves the laptop" | True and unexpected: study sessions make no model calls (frozen ladders) |
| 6, LCQ row | "α = .93–.96" | "α = .93–.96 (15-item LCQ)" | The published α is for the full form; for LCQ-6 we compute α in our own data |

---

## 3. Speech

### Slide 5 · Study protocol and ethics (≈ 45 s, ~115 words)
> Our study has 30 first-year IF100 and CS201 students, at least 24, recruited through their TAs. Taking part is voluntary and has no effect on grades. Everyone uses all three conditions. Following your advice, each condition is a block of three tasks, one easy, one medium and one hard, so difficulty can no longer favour one condition, and a Latin square balances the condition order. A session takes about 55 minutes: consent and background questions, a practice task on the device, then three blocks. Each task has a limit of 5, 7 or 10 minutes and ends with explaining the bug; the three questionnaires come once per block, then a short break. We record no audio or video, only codes like P07, and the hints are pre-written, so no code leaves the laptop. No students until the written ethics confirmation.

### Slide 6 · Scales and statistics (≈ 45 s, ~110 words)
> Every hypothesis has a null hypothesis and a test fixed before data collection. Each one now has two kinds of evidence: a validated questionnaire and a behaviour metric the app logs by itself. For autonomy, LCQ-6 plus how long students work before asking for help; for understanding, the rubric plus whether they keep editing after a hint or paste the help text. Repeated-measures correlation links the two. We compute Cronbach's alpha in our own data. As in the course, Shapiro-Wilk in each condition decides between repeated-measures ANOVA and Friedman, with Holm correction and effect sizes. A non-significant result means no evidence of a difference, never "as good as". Thirty participants give .84 power for a medium effect.

---

## 4. Questions to expect (answers ≤ 2 sentences)

| Question | Answer |
|---|---|
| 1. Why within-subjects? | Students differ a lot in skill; with every student in every condition each one is their own control, so 28–30 people reach .80 power, where three separate groups would need about 160. The cost is order effects, which the Latin square spreads evenly over the conditions. |
| 2. Why 3 tasks per condition, in blocks? | With one task per condition, whichever condition got the easy task would look better; now every condition gets the same easy/medium/hard mix. Blocks let each questionnaire refer to one condition and keep carry-over to two block borders. |
| 3. Isn't the task set confounded with block position? | Yes, by design set S1 is always block 1, but the 6 orders put every condition in every position, and with every set, exactly twice per 6 participants. We report a Friedman test on time by position as "practice/fatigue plus set difficulty". |
| 4. What exactly goes into the tests? | One value per participant and condition: success = share of the block's 3 tasks solved, time = sum of the 3 times (unsolved = that task's cap), rubric = mean, and the block's questionnaires. |
| 5. When do you use Friedman? | Shapiro-Wilk in each condition; if all pass → RM-ANOVA, paired t-tests, Holm, Cohen's d. Time measures that fail are log-transformed and tested again; anything still non-normal → Friedman, Wilcoxon, Holm. The rule is fixed before the data, so we cannot pick the test that happens to be significant. |
| 6. What are M1–M5? | Metrics the app logs per task: M1 time to first help, M2 edited runs after help, M3 pasted or copied help text, M4 pauses and deletions, M5 actions the interface refused. They form one Holm family, so they do not weaken the primary tests. |
| 7. What is rmcorr, and why not a normal correlation? | Each person gives 3 rows, which are not independent; rmcorr centres each person on their own mean and correlates within people (Bakdash & Marusich, 2017). |
| 8. Why these three scales? | Each matches a hypothesis: LCQ-6 → H3 autonomy support, SUS → usability of the help, Raw TLX → whether hint-only costs more effort. We replaced our own PP1 items because they were not validated. |
| 9. You changed the LCQ wording. Still valid? | Only the referent ("my instructor" → "the AI tutor"), which the official form allows; that is why our own α decides whether we interpret it, and anything below .70 is exploratory. |
| 10. What α do you have now? | None we can interpret: three experts are too few, and α from so few answers swings wildly. The script computes it per condition; first real values come from the pilot. |
| 11. What if p = .30 for H1? | Then we have no evidence of a difference; that does not show the conditions are equal, which would need an equivalence test with a margin set in advance. |
| 12. Why is 30 enough? | A-priori power for a one-way RM-ANOVA, 3 conditions, ρ = .5: 30 give .84 for a medium effect, 28 is the smallest n above .80, and 30 is a multiple of 6 for the Latin square. It is conservative now, since each score averages 3 tasks. |
| 13. How is "understanding" measured objectively? | Two raters blind to the condition score each explanation 0–2 with a written rubric (`docs/RUBRIC.md`); we report weighted κ (target ≥ .61) before using the scores. |
| 14. Why pre-written hints, not the live LLM? | A live model can answer differently, or above its level, for two students in the same condition; frozen ladders make "condition C, level 2" the same text for everyone. The app refuses to start a study session on live hints, and the analysis checks every hint's source. |
| 15. Where is the data, is it anonymous? | Under codes only; signed consent forms are kept on paper, apart from the data. The repository is public, so participant logs never go into it. |
| 16. What if the device or app fails mid-session? | Pre-registered: only technical failures or withdrawal exclude data, never the results; an incomplete block is left out of the task measures of that person. The analysis lists every restart and exclusion by ID. |

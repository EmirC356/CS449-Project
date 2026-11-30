# PP2 · Emir's part: slide 5 (study protocol & ethics) and slide 6 (scales & statistics)

**Split (Bekir, 1 Dec):** slide 5 and slide 6, about 40 s each. The deck itself is Bekir's (`docs/pp2_deck/build_pp2.js` on `main`); this file has the speech, a few suggested text changes, and the questions to expect.
Both slides fall under section **2.3 "User Interaction Protocol and Evaluation Progress" (20 %)** of the instructor's PP2 brief (`teacher_notes.txt`).

---

## 1. What the instructor asks for (2.3), and where it is

| He asks for | Where | Status |
|---|---|---|
| Target participants and recruitment strategy | Slide 5, card 1 | ✓ 30 (min 24) IF100/CS201 first-years, via TAs, voluntary |
| Scenarios, tasks, step-by-step procedure | Slide 5, session flow | ✓ consent → practice → 3 × (confidence → debug ≤ 10 min → explain → 3 scales) → debrief |
| Conditions and baseline comparison | Slide 5, card 2 (and slide 1) | ✓ A = full answer is the baseline (what students get from ChatGPT today), B = one fixed hint, C = calibrated |
| Metrics and data collection methods | Slide 5 footer + slide 6 table | ✓ log + validated scales + rubric |
| **Consent, privacy, ethics** | Slide 5, card 3 | ⚠ the slide says "written consent", but no consent form existed → **drafted now: `docs/CONSENT_FORM.md` (EN + TR), P4 to check**. Privacy and ethics rules were not written down anywhere → **added: protocol §3.5** |
| Pilot / usability tests / expert evaluations so far | Slide 7 (Ongun) | ✓ 3 expert sessions; no student pilot yet (waits for written ethics confirmation) |
| Preliminary results | Slide 7 (Ongun) | ✓ qualitative; too few people for statistics (see Q&A 9) |
| Scales: why, what, scoring, source, original α **and our α** | Slide 6 table + protocol §3.1 | ⚠ LCQ α on the slide is for the **15-item** LCQ, we use 6 items (see §2) |
| Test choice from the flowchart, p < .05, "fail to reject ≠ H0 true" | Slide 6, right box + blue box | ✓ |

**Still open, outside this file:**
1. **Written ethics confirmation** (checklist item 7, P4). Slide 5 says "ethics form submitted": make sure that is true before you say it.
2. The consent form's `[brackets]`: contact e-mail, storage place, deletion date, compensation (P4).
3. Check that the test choice matches the instructor's flowchart PDF (PLAN.md, P4). It is not in the repo; if you have it, look once: success → Cochran's Q/McNemar, scores → normality → RM-ANOVA or Friedman.

---

## 2. Suggested slide text changes (ask Bekir; small)

| Slide | Now | Suggested | Why |
|---|---|---|---|
| 5, card 2 | "Latin square balances the order" | "Latin square balances the **condition** order (tasks always T1 → T3)" | Only the condition order rotates (`planFor` in the app); the old protocol line said the task order was counterbalanced too, which was wrong (fixed in protocol §4) |
| 5, card 3 | "Anonymous IDs; no recordings, no grades" | add: "Hints pre-written: no code leaves the laptop" | A privacy point the jury will not expect, and it is true: study sessions make no model calls |
| 5, header tag | speaker "P4" | "Emir" | You present it |
| 6, LCQ row | "α = .93–.96" | "α = .93–.96 (15-item LCQ)" | .96 (Williams & Deci, 1996) and .93/.94 (Black & Deci, 2000) are for the full 15 items. For our 6-item adaptation the slide's own line, "in our data: α per condition", is what counts |
| 6, Secondary row | "SUS α = .91 (Bangor, 2008)" | "SUS α = .91 (Bangor et al., 2008) · TLX: α in our data" | TLX has no single published α; say so instead of leaving it blank |

---

## 3. Speech

### Slide 5 · Study protocol and ethics (≈ 40 s, 105 words)
> Our study has 30 first-year IF100 and CS201 students, at least 24, recruited through their TAs. Taking part is voluntary and has no effect on grades. Everyone uses all three conditions, on three buggy programs, and a Latin square balances which condition comes first. One session is about 50 minutes: consent, a practice task on the device, then for each task a confidence rating, up to ten minutes of debugging, explaining the bug, and three questionnaires. The app logs everything automatically. We record no audio or video, store only codes like P07, and the hints are pre-written, so no code leaves the laptop. Students come only after written ethics confirmation.

### Slide 6 · Scales and statistics (≈ 40 s, 100 words)
> Each hypothesis has a null hypothesis and a test chosen before data collection. We only use validated scales: LCQ for perceived autonomy support, SUS for usability, Raw NASA-TLX for workload. Because a scale validated elsewhere is not automatically reliable for us, we compute Cronbach's alpha in our own data and treat anything below .70 as exploratory. Task success goes to Cochran's Q and McNemar; scores go to repeated-measures ANOVA, or Friedman if not normal, with Holm correction and effect sizes. A non-significant result means no evidence of a difference, never "as good as". Thirty participants give .84 power for a medium effect.

---

## 4. Questions to expect (answers ≤ 2 sentences)

| Question | Answer |
|---|---|
| 1. Why within-subjects? | Students differ a lot in skill; with every student in every condition, each one is their own control, so 28–30 people reach .80 power, where three separate groups would need about 160 in total (one-way ANOVA, f = .25). The cost is order effects, which the Latin square spreads evenly over the conditions. |
| 2. Isn't task order a confound? | The tasks always run T1 → T3, but every condition appears equally often with every task and in every position, so task difficulty cannot favour one condition. We still test time by position and report it. |
| 3. Why these three scales? | Each one matches a hypothesis: LCQ → H3 autonomy support, SUS → usability of the help, TLX → whether hint-only costs more effort. We replaced our own PP1 autonomy items because they were not validated. |
| 4. You changed the LCQ wording. Is it still valid? | We changed only the referent ("my instructor" → "the AI tutor"), which the official form allows, and Black & Deci (2000) did the same with "my group leader". That is exactly why our own α decides whether we interpret it. |
| 5. What α do you have now? | None we can interpret yet: three expert sessions are nine answers, and α from that few swings wildly. The analysis script already computes it per condition; the first real values come from the pilot and the study. |
| 6. Why Holm and not Bonferroni? | Holm controls the same family-wise error rate but is less conservative, so it loses less power with three pairwise comparisons. |
| 7. When do you use Friedman? | When Shapiro-Wilk on the residuals rejects normality; the rule is fixed before the data, so we cannot pick the test after seeing which one is significant. |
| 8. What if p = .30 for H1? | Then we have no evidence of a difference; that does not show the conditions are equal, which would need an equivalence test with a margin set in advance. |
| 9. Why is 30 enough? | A-priori power for a one-way repeated-measures ANOVA, three conditions, ρ = .5: 30 participants give .84 for a medium effect (f = .25), the smallest n above .80 is 28, and 30 is a multiple of 6 for the Latin square. |
| 10. How is "understanding" measured objectively? | Two raters blind to the condition score each explanation 0–2 with a written rubric (`docs/RUBRIC.md`); we report weighted κ (target ≥ .61) before using the scores. |
| 11. Where is the data stored? Is it anonymous? | Under codes only; the signed consent forms are kept on paper, separate from the data. Our repository is public, so participant logs never go into it. |
| 12. What happens if the device or app fails mid-session? | Pre-registered rule: only technical failures or withdrawal exclude a participant, never the results. The analysis lists every restart, unfinished session and exclusion by ID. |
| 13. Ethics approved? | The form was submitted; we test no students until the written confirmation arrives, which is why only experts have tested so far. |
| 14. Why English questionnaires for Turkish students? | Sabancı is English-medium. SUS has a validated Turkish version (SUS-TR, α = .84) if someone asks; we never use our own translation of a measured scale. |

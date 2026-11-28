# PP2 · P3 section draft: hint design iteration + analysis readiness

**Status:** draft for the PP2 deck (P5 merges it). It covers only P3's part: two slides, about 2 minutes, plus Q&A. Everything in it comes from the repo as of 27 Nov. The `[ ]` placeholders are numbers that P1 (V1–V5) and P4 (expert evaluation) still have to deliver.

Sources: `docs/DESIGN_ITERATIONS.md`, `docs/EVALUATION_PROTOCOL.md` §4, `demo/hints/README.md`, `firmware/host_test/README.md`.

---

## Slide A · Design iteration 1: live hints → frozen, reviewed ladders

**Title:** Hints are study material, not live output

| Before | Problem we measured | After |
|---|---|---|
| Every hint generated live by a local LLM | One run over T1–T4: **6 of 16 levels wrong or too revealing** (e.g. a "full fix" that was the unchanged buggy code, a wrong concept at L2, the cause leaked at L1) | L1–L4 written per task (EN + TR), checked automatically, reviewed and frozen by the team |
| Two participants in one condition read different text | Condition differences could come from the text, not the policy | Everyone in a condition reads the same hint; only *when* and *how deep* help comes varies |

Small footer: *Checked automatically: L4 must pass the tests + hidden edge cases; L1–L3 may not contain code, the fix or line numbers. A study session will not start on live hints.*

Optional visual: the T4 L4 draft side by side with the buggy code (identical) and a red ✗ "fails 2 of 3 tests".

## Slide B · Ready to analyse

**Title:** Analysis fixed before data collection

- **Tests decided now:** success → Cochran's Q → McNemar; time, SUS, TLX, autonomy → Shapiro-Wilk → RM-ANOVA *or* Friedman; Holm for pairs; effect sizes always.
- **Sample:** 30 participants → power .84 for a medium effect (24 → .74).
- **Reliability in our data:** Cronbach's α per scale, next to the original α.
- **Data checks before any test:** same frozen hint version for everyone, no live or failed hints, one complete session per participant ID, condition orders balanced, exclusions listed by ID, κ for the two raters.
- **Tested end to end:** a full simulated session (practice, 3 tasks, questionnaires, no LLM) goes through the app, relay and analysis: 23/23 checks. Firmware v2 compiled on a PC against stubs and run through 25 protocol scenarios: 168/168 checks. *(Not a substitute for V1–V5 on the board: [V1 latency median … ms], [V2 …].)*

---

## Speech (≈ 2:00, about 260 words)

**[Slide A]**
In PP1 our hints were generated live by a language model. Preparing the study, we found two problems. First, two participants in the same condition would read different hints, so a difference between conditions could come from the wording and not from our feedback policy. Second, the model did not respect the levels. We ran our own prompts once over all four tasks: six of the sixteen levels were wrong or revealed too much. In one case the "full fix" was the original buggy code.

So we changed the design. Hints are now study material, like the buggy programs: every level is written per task, in English and Turkish, and reviewed by the team before the study. A checker runs on every edit: the full fix must pass the tests and extra edge cases, and the lower levels may not contain code or the fix. The app will not even start a study session on live hints. Live generation stays for the free demo.

**[Slide B]**
The analysis is fixed before we collect data. Task success uses Cochran's Q, the other measures use repeated-measures ANOVA or Friedman depending on normality, with Holm correction and effect sizes. With thirty participants we have .84 power for a medium effect. Before any test, the script checks that everyone saw the same hints and reports each scale's reliability in our own data. We have run a full simulated session through the app, the relay and the analysis, and the firmware's protocol on a PC. The real-board numbers are the V1 to V5 results [P1 shows them].

---

## Likely questions (answers ≤ 2 sentences)

| Question | Answer |
|---|---|
| Doesn't freezing hints make the system less "AI"? | The AI part we study is the *policy* (when and how deep help comes), and that stays adaptive. The text is fixed so the comparison is fair; live hints stay in the demo. |
| How do you know the frozen hints are good? | Automatic checks (tests, leakage, sentence limits) plus a review by a team member against each level rule; review status is versioned in the file. |
| Six of sixteen: isn't that one run of one model? | Yes, it illustrates the risk rather than measuring a rate; we say so. It was enough to show we could not control hint quality live. |
| Frozen hints can't see the student's current code. | True, and it is a limitation. We reduce it by referring to code structure, not line numbers, and every bug has one root cause. |
| Why Friedman sometimes and ANOVA other times? | The rule is fixed in advance: Shapiro-Wilk on the residuals decides; we don't pick the test after seeing which one is significant. |
| What if a hint fails during a session? | The app logs it, the analysis flags that participant, and our pre-registered rule treats it as a technical failure. |
| What does p > .05 mean for you? | Not enough evidence for a difference, not "the conditions are equal". |
| Did you test the analysis without real data? | On synthetic data and on a complete simulated session; synthetic numbers are stamped and never reported. |

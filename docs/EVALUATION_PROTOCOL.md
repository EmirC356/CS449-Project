# Evaluation Protocol v3: Calibrated AI Feedback

> **v3, 1 Dec 2026 (fixed before data collection):** (1) each condition is now a block of **3 tasks: one easy, one medium, one hard** (instructor's suggestion, removes the task-difficulty confound); (2) every hypothesis gets an **app-logged behavioural metric** next to its questionnaire (instructor: "the app must also collect metrics"; details in `docs/APP_METRICS_PLAN.md`); (3) procedure, logging and statistics aligned with the Week 7, Week 8 and "How to Evaluate Results" slides. Design note: `docs/superpowers/specs/2026-12-01-difficulty-blocks-app-metrics-design.md`.
> **Update, 16 Dec 2026 (after pilot P01, before the main study):** target group, inclusion criterion, sample and dates (§2, §4). H2 gets an **app-scored primary measure**, one code question after each task (§2, §3); the rater-scored explanation now supports it. H1, H3, H4 and their tests are unchanged.
> v2, 19 Nov 2026: updated after the instructor's announcements (`teacher_notes.txt`).
> Replaces section 6 of `PP1_SPRINT.md` and the measures line in `PLAN.md`.
> **Rule from now on:** every claim on a slide points to a row in §1, every measure to a row in §3, and every test to a rule in §4.

---

## 0. What the instructor asked, and what we changed

| Instructor's point | What it means for us | Change | Where |
|---|---|---|---|
| Use **validated scales** from published research, not questionnaires based on our own assumptions | Our 3 "autonomy" items are self-written, so they cannot support a claim | Autonomy items **replaced by LCQ-6** (§3.2, `docs/QUESTIONNAIRES.md`). **SUS added.** NASA-TLX documented with its source | `demo/app.html`, §3 |
| Read the **original validation paper**: α, factor structure, population, scoring | We must cite the reported reliability for each scale, not just the name | Instrument table with the source, population, scoring and α for each scale (§3) | §3 |
| **A scale validated elsewhere is not automatically reliable in our study**: compute α on our data | We need α per condition from our own data | `analysis/analyze.py` reports Cronbach's α per scale and per condition, and flags α < .70 | §3.4, `analysis/` |
| Use the **flowchart** to pick the statistical test; focus on **p < .05** | Choose the test for each measure before collecting data | Decision rules fixed in advance (§4), implemented in `analysis/analyze.py` | §4 |
| **Failing to reject H0 does not show H0 is true** | Our PP1 hypothesis "calibrated ≥ full answer on success" is a *no-difference* claim, and a non-significant test cannot support it | H1 reworded; non-significant results are written up as "no evidence of a difference" (§2) | §2 |
| Every observation and claim needs **sources, evidence or a V&V method** | Several PP1 statements had no source | Claim → evidence table; claims without evidence are dropped or become hypotheses (§1) | §1 |
| Be able to **defend everything** on the slides | Every member must be able to answer method questions | Q&A preparation list (§6) | §6 |
| *(Dec)* **The app itself must collect metrics** that support each hypothesis, not only questionnaires | H3 (LCQ-6), workload (TLX) and usability (SUS) were questionnaire-only; H2 was rater-scored only | M1–M5 logged per task (time to first help, edited runs after help, pasted / copied help text, pauses and deletions, refused actions); one supporting Holm family; rmcorr links them to the questionnaires | §2, §3.1, §4, `demo/app.html`, `analysis/` |
| *(Dec)* **One easy, one medium and one hard task per condition** reduces bias | With one task per condition, a hard task (T3) in one condition and an easy one in another adds noise to every comparison | 9 measured tasks in 3 condition blocks; each block = one set (easy → medium → hard); caps 5 / 7 / 10 min | §4 Design, `docs/RUBRIC.md` |
| *(Course slides)* Week 8: questionnaires once per condition, demographics, pilot participants excluded, numeric time stamps; Evaluate Results: Shapiro-Wilk **per condition**, log-transform for skew, Cohen's d and stars | Our procedure asked every questionnaire after every task; normality was checked on residuals | LCQ-6/SUS/TLX after each block; background items + age in the app; `t_ms` on every log record; per-condition Shapiro-Wilk, log time, d + d_z + stars in the report | §3, §4 |
| **Hardware must play an active, real-time role**; the jury may ask us to change the interaction or the signal behaviour / protocol live | In the old design the device was mostly a remote control | Firmware v2: the device owns the help state, refuses offers, encodes the level in vibration, can be reconfigured live (3 ways), can switch transport live, and acknowledges every command so we can measure latency (§5) | `firmware/calibrated_device/`, `demo/` |

---

## 1. Claims and their evidence

Status: **S** = supported by a source · **O** = needs our own data (interviews or verification test) · **H** = this is a hypothesis we test, not a claim · **✗** = drop it from the slides.

| # | Claim (as we would say it) | Evidence | Status |
|---|---|---|---|
| C1 | Novice programmers use AI code assistants while learning and debugging | Kazemitabaar et al. (2023); Prather et al. (2023); our interviews (pending) | S + O |
| C2 | Unrestricted, answer-giving AI help can improve practice performance but harm learning once the help is removed | Bastani et al. (2025): the unrestricted GPT-4 group did better during practice and worse on the later exam; the tutor-style version with guardrails mostly removed that harm. *This was in high-school maths:* for programming, it is our hypothesis H2, not a fact | S (other domain) → H |
| C3 | Learners often do not use help well (they avoid it or abuse it) | Aleven et al. (2003); Aleven et al. (2016) | S |
| C4 | Guardrailed programming assistants withhold direct solutions, but remain reactive chat tools without real-time learner-state calibration or eyes-free physical interruption control | Liffiton et al. (2023) CodeHelp; Kazemitabaar et al. (2024) CodeAid (700-student classroom deployment); Liu et al. (2024) CS50 Duck | S (verified 28 Nov) |
| C5 | How much help is right depends on the learner's current level | Scaffolding (Wood, Bruner & Ross, 1976); expertise reversal effect (Kalyuga et al., 2003) | S |
| C6 | Interruptions at bad moments hurt the task; letting the user negotiate *when* to be interrupted helps | Adamczyk & Bailey (2004); McFarlane (2002) | S → design rationale for offers + Defer/Silence |
| C7 | Vibration patterns can carry structured information without visual attention | Brewster & Brown (2004), tactons | S + **O: verification V3** (under-case check in expert eval) |
| C8 | The device responds "immediately" | Response-time limits: ~0.1 s feels instantaneous, ~1 s keeps flow of thought (Miller, 1968; Nielsen, 1993) | **O: VERIFIED (27 Nov)** — USB median 14.91 ms (p95 16.10 ms, max 25.58 ms); Wi-Fi median 14.98 ms (p95 30.06 ms, max 86.18 ms) |
| C9 | Calibrated help increases perceived autonomy | — | **H3** (tested, not claimed) |
| C10 | Students want a physical button to control AI help | No source yet | ✗ until interviews support it; then report it as "n of 5 interviewees said …" |
| C11 | "Students skip the reasoning when given the full answer" | Partly C2; direct evidence for novice programmers is weak | Soften to C2's wording, or ✗ |

> **Before any reference goes on a slide or into the report**, the owner checks it in Google Scholar (authors, year, venue) and reads at least the abstract and the relevant result. The reference list in §7 was assembled from memory and needs this check.

---

## 2. Research question and hypotheses (fixed before data collection)

**RQ.** For people who are not very confident in Python and who debug short Python programs, how does **calibrated** AI feedback (help depth adapts to stated confidence and recent actions, controlled through a physical Request / Defer / Silence device) compare with **full-answer** (A) and **hint-only** (B) feedback, in terms of debugging success, understanding of the bug, perceived autonomy, time, usability and workload?

**Participants (changed 16 Dec 2026).** The target group was first-year students. We could not expect to find 24 IF100 students in time, so we now recruit people who are not very confident in Python, whatever their age or courses. This fits the research question, because the calibrated condition adapts to stated confidence. *Inclusion:* a rating of **1–3** on "How confident are you in writing and debugging Python code on your own?" (1 = not at all, 5 = completely), asked before the session; at least 18 years old. The app asks the same question in the background form (`python_confidence`). Conclusions are limited to this group, not to first-year students.

| | Hypothesis (H₁) | H₀ | Measure (primary) | App metric (supporting, expected direction) | Test (§4) |
|---|---|---|---|---|---|
| **H1** | Success rates differ between conditions | No difference in success rate | Share of the block's 3 tasks solved within their caps (0, ⅓, ⅔, 1) | (the measure itself is app-logged) | course path: RM-ANOVA or Friedman; exploratory Cochran's Q per difficulty |
| **H2** | C yields better understanding of the bug than A | No difference between C and A | **Code question**, scored by the app: share of the block's 3 questions answered correctly (0, ⅓, ⅔, 1) | Explain-the-bug rubric 0–2, two raters (C > A); M2 edited runs after help (C > A); M3 pasted / copied help characters (A > C) | course path → C vs A |
| **H3** | C yields higher perceived autonomy (support) than A | No difference between C and A | LCQ-6 (§3.2), once per block | M1 time to first help (C > A); M2 edited runs after help (C > A) | course path → C vs A |
| **H4** | C is faster than B | No difference between C and B | Time to fix (s), sum of the block's 3 tasks, unsolved = that task's cap | (the measure itself is app-logged) | course path (log-transform allowed) → C vs B |
| Secondary | Usability and workload differ between conditions (two-sided, exploratory) | No difference | SUS; Raw TLX, once per block | M4 pause ratio and deletion ratio (B highest); M5 refused actions | same path |

**Why H2 changed (16 Dec 2026, after pilot P01, before the main study).** The only measure of understanding was rated by people, and the instructor asked for evidence collected by the app. M2 and M3 show behaviour, not understanding, and differ partly by design. The code question is scored by the app in the same way in every condition. Limits: it also depends on the ability to trace code (the same person does all conditions, so this does not favour one of them), and with 3 right/wrong answers per condition it only detects fairly large differences. Simulation for n = 24 with the planned path: about .85 power for 45% vs 75% correct, about .45 for 55% vs 75%.

**Primary vs supporting.** The questionnaire (for H2 the code question) is the primary measure of each hypothesis. The app metric is supporting evidence: it can strengthen a primary result ("participants reported more autonomy support in C, and behaved accordingly: …"), but a supporting result alone never confirms a hypothesis. M3 is partly high in A **by design** (A shows the full fix), so it is reported as evidence for the mechanism ("why understanding drops in A"), not as a separate finding.

**Why H1 changed.** In PP1 we wrote "calibrated ≥ full answer on success". That is a claim of *no worse*, and a non-significant test cannot support it: it only shows we lacked the evidence to find a difference. A real non-inferiority test (TOST, Lakens 2017) needs a margin chosen in advance and far more than 24 participants. So we test H1 two-sided, report the 95% CI of the C−A difference, and say "C was not shown to be worse/better", never "C is as good as A".

**Write-up rule.** Report every test in this table, significant or not. Discuss significant effects with effect sizes. For non-significant effects write "we found no evidence of a difference (p = …)".

---

## 3. Measurement instruments

### 3.1 Instrument table

| Construct | Instrument | Source | Items / scale | Scoring | Reliability in the source | Why this one | Status |
|---|---|---|---|---|---|---|---|
| Usability of the help (device + panel) | **System Usability Scale (SUS)** | Brooke (1996) | 10 items, 1–5 | Odd: x−1, even: 5−x, sum × 2.5 → 0–100 | α = .91 (Bangor, Kortum & Miller, 2008; large multi-study sample). Turkish SUS-TR: α = .84, n = 324 undergraduates, two factors (positive .769, negative .805) (Demirkol & Şeneler, 2018; checked in the full text) | Most-used standardized usability scale, short, sensitive in within-subjects comparisons | **In the app** (after each block of 3 tasks) |
| Workload | **Raw NASA-TLX** | Hart & Staveland (1988); raw (unweighted) version: Hart (2006) | 6 subscales, 0–100 | Mean of the six | Reduced between-rater variance & high task-demand sensitivity (Hart & Staveland, 1988); RTLX matches weighted sensitivity (Hart, 2006); test–retest ICC .71–.81 (Brain Sciences, 2020) | Standard workload measure; tells us whether hint-only costs more effort | **In the app** (after each block), wording from the NASA paper-and-pencil form |
| Perceived autonomy support from the tutor | **LCQ-6** (Learning Climate Questionnaire, short form), adapted "my instructor" → "the AI tutor" | Williams & Deci (1996); Black & Deci (2000, pp. 744–745); official CSDT form | 6 items (LCQ 1, 2, 4, 7, 10, 14), 1–7 (4 = neutral) | Mean of the 6 | Single factor; 15-item LCQ α = .93 (T1) & .94 (T2) in Black & Deci (2000, p. 745, verified in primary PDF); α = .96 in Williams & Deci (1996); 6-item short form α ≈ .75–.95 | Measures exactly what H3 is about; short; referent adaptation has direct precedent (*"My group leader..."*) | **In the app** (`LCQ-6-adapted`) |
| Understanding of the bug (**primary, H2**) | Code question, `code_check` per task | Predicting the result of short code is an established test of reading and tracing skill (Lister et al., 2004); the items are ours | After the explanation the app shows the original code and asks what it returns for a new call: 4 options + "I am not sure" (= wrong). The key is the buggy result; the intended result is one of the other options | Share correct of the block's 3 questions | — | Objective, no raters, same in every condition; keys checked by running the code (`tests/test_tasks.py`) | **In the app** (16 Dec 2026) |
| Understanding, in own words (supports H2) | Explain-the-bug answer, rubric 0 = wrong/none, 1 = partly right, 2 = right cause + why | Our rubric, so its reliability comes from **inter-rater agreement**, not from a paper | 1 open answer per task (9 per participant); block mean | Two raters blind to condition; quadratic-weighted Cohen's κ; disagreements resolved by discussion | Target κ ≥ .61 (substantial, Landis & Koch 1977) | A performance measure, not a self-report | **Rubric written (`docs/RUBRIC.md`)** |
| Behaviour | App log | — | Success, time, hint levels, requests, defers, silences, offers accepted / blocked | Automatic | — | Objective; no self-report bias | **In the app** |
| M1 Independent effort before help | `first_help_s`, `first_help_source` per task | Help-seeking research uses the time before asking for help as a sign of independent effort (Aleven et al., 2003, 2016) | Seconds from task start to the first help request; no help = the task's cap; C also records whether it came from an offer | Block value = mean of 3 tasks | — | Behavioural side of H3 | **In the app** |
| M2 Working with the help | `edited_runs_after_help` | "Gaming the system" (Baker et al., 2004); our HE-9 | Runs after the first shown hint whose code differs from the previous run | Sum over the block | — | Did the learner keep working with the hint, or take the answer and stop? (H2, H3) | **In the app** |
| M3 Taking over help text | `pasted_chars`, `copied_from_help_chars` | E3: *"I did not check the error. I just past the answer."* | Characters pasted (or dropped) into the editor; characters copied out of the help panel | Sum over the block | — | Mechanism for H2 (A > C by design) | **In the app** |
| M4 Indirect load | `pause_s`, `typed_chars`, `deleted_chars` | Swipe example: error rate as an objective DV (Week 7 p.17); Skulmowski & Rey (2020) on unreliable subjective load surveys | pause ratio = gaps ≥ 10 s / time on task; deletion ratio = deleted / (typed + pasted) | Ratios of block sums | — | Behavioural side of TLX | **In the app** |
| M5 Interaction friction | `invalid_actions` | — | Actions the interface refused during a task (help still being written, L4 locked, no more help, Defer/Silence not used) | Sum over the block | — | Exploratory, next to SUS | **In the app** |
| M6 Failed attempts *(added 16 Dec 2026, before data collection)* | `failed_runs`, `attempts_to_solve` per task | Error rate as an objective DV (Week 7 p.17) | Runs in which not all tests passed; `attempts_to_solve` = number of the run that passed (empty if unsolved, so it is descriptive only) | `failed_runs`: sum over the block | — | Behavioural side of H1 and H4 | **In the app** |

**Activity log (16 Dec 2026).** While a task is running the app also records every click (`click`: what, where, second of the task), every copy, cut and paste with its text (`clipboard`; a paste also has its source: help panel, editor, task text, or `outside` the app) and every time the window loses focus (`window_away`). Task totals are in `task_end` (`clicks`, `pasted_from_outside_chars`, `away_s`). These are descriptive and used to check sessions (for example code pasted from another AI tool); they are not hypothesis tests. No screen video or screenshots are taken.

Typing is logged as counts only (the code itself is already in the run records). Every log record also carries a numeric time stamp `t_ms` (Week 8: "a number, not a date").
| Confidence (policy input) | Single item, 1–5 | — | 1 item | — | Not a scale; **not an outcome**, never tested | Feeds the calibration policy | In the app |

### 3.2 Autonomy: why LCQ-6 (decided 19 Nov; full wording in `docs/QUESTIONNAIRES.md`)

Our three self-written items ("I decided when and how much help I received" …) have been **removed**. The LCQ-6 items were copied from the official form and only the referent was changed.

| Candidate | What it measures | Evidence found so far | Fit | Risk |
|---|---|---|---|---|
| **Learning Climate Questionnaire, short form (LCQ-6)**, Williams & Deci (1996); items 1, 2, 4, 7, 10, 14 of the 15-item LCQ | Perceived **autonomy support** from an instructor | Official SDT form describes the 6-item version; secondary sources report α ≈ .82–.92 for the LCQ; an IRT study (Motivation and Emotion, 2018) found item 4 weak | Good: "the help system" in place of "my instructor" asks whether the help respected the learner's autonomy | Changing the wording is an adaptation, so our own α matters; check item 4 |
| **TENS-Interface, autonomy subscale**, Peters, Calvo & Ryan (2018); validation in Burnell et al. (2023) | Autonomy experienced *while using a technology's interface* | Burnell et al. (2023): α > .75 for the subscales in Study 1 (exceptions: autonomy *frustration* in the behaviour and task spheres, .66 / .69) and > .75 in Study 2 (N = 1,221) | Very good: made for technology use | The full item list is only available through the METUX request form, and it measures autonomy *in using an interface*, not support from a tutor. **Second choice** if LCQ-6 fails the pilot |
| IMI **Perceived Choice** subscale, McAuley, Duncan & Tammen (1989) | Choice about *doing the activity* | Widely used SDT instrument | Weak: the task is assigned in our study, so choice about doing it does not vary by condition | Measures the wrong thing |

**Decision: LCQ-6**, because it measures the construct of H3 (did the help support the learner's autonomy?), the item list and scoring are public, and academic use is permitted. Remaining steps:
1. ~~Get the official form and paste the adapted items into the app~~ (done 19 Nov, items verified against the official PDF).
2. P4: read the α, population and response scale in Williams & Deci (1996) and Black & Deci (2000) through the SU library, and fill in `docs/QUESTIONNAIRES.md`.
3. Rename H3's construct to "perceived autonomy support" on the slides.
4. Pilot with 3–5 students (Week 9) and check that the wording is understood.
5. Item 4 was weak in an IRT study (Motivation and Emotion, 2018), so `analyze.py` also reports α without item 4. The hypothesis test uses all 6 official items.

### 3.3 Language

Sessions run in English (English-medium university). If a participant prefers Turkish, use **only** a published Turkish adaptation (search TOAD: <https://toad.halileksi.net/>, e.g. SUS-TR), never our own translation, and record the language in the log.

### 3.4 Reliability in our data

`analysis/analyze.py` prints α per scale and per condition. Report it in this form:

> The System Usability Scale had a Cronbach's α of .91 in its original evaluation (Bangor et al., 2008) and α = .xx / .xx / .xx in our study (conditions A / B / C), indicating … internal consistency.

If α < .70 in our data, say so and treat that scale's comparisons as exploratory.

---

## 4. Statistical analysis plan

**Design.** One within-subjects factor (condition: A, B, C), run in **blocks**: practice → block 1 → block 2 → block 3, one condition per block. Each block is one task set, always in the order easy (cap 5 min) → medium (7 min) → hard (10 min):

| Set | Easy | Medium | Hard |
|---|---|---|---|
| S1 (always block 1) | T5 passing grades | T1 longest rising run | T3 average of valid scores |
| S2 (always block 2) | T6 sum up to n | T2 most common word | T8 identity grid |
| S3 (always block 3) | T7 count the vowels | T4 second largest | T9 first pair with a given sum |

The condition order comes from the 6 orders in `ORDERS` (participant n uses order (n − 1) mod 6), so in every group of 6 participants each condition appears in each block position, and meets each task set, exactly twice. Difficulty is a **control factor**, not a hypothesis: every condition gets the same easy/medium/hard mix, so difficulty can no longer favour one condition. The easy → medium → hard order is the same in every block and every condition, so it cannot bias the condition comparison. Task set and block position coincide by design (as tasks and positions did in v2); counterbalancing spreads both evenly over the conditions. A short break is offered between blocks (Week 8: fatigue). α = .05, two-sided. Pairwise comparisons are Holm-corrected.

**Session length.** Measured tasks at most 3 × 22 = 66 min; typical session about 55 min including practice and questionnaires, at most about 90 min.

**Sample size.** A-priori power for a one-way repeated-measures ANOVA, 3 levels, ρ = .5 (`python analysis/analyze.py --power`, same model as G*Power 3):

| n | power, f = .25 (medium) | power, f = .40 (large) |
|---|---|---|
| 24 | .74 | .99 |
| 28 | .81 | 1.00 |
| 30 | .84 | 1.00 |

→ **Target 30 participants** (a multiple of 6, power ≥ .80 for a medium effect). 24 is the minimum. If we only reach 24, report that the study had .74 power for a medium effect. These numbers are conservative for v3: each condition score is now the mean or sum of 3 tasks, which makes it more reliable than a single task.

**Sample and dates (16 Dec 2026).** Pilots: P01 and P02. Main study: **P03–P26** (24 people = 4 full groups of the 6 condition orders). Data collection ends on **22 Dec 2026**; the analysis starts on 23 Dec 2026, which is also the withdrawal deadline in the consent form. The number of participants is not changed after looking at results.

**Pilot (2–3 people from the target group, Week 8 p.7).** Every participant signs the course consent form first. According to the team, the instructor accepts this without a separate ethics form (16 Dec 2026; written confirmation to be added). Run the full session. Check: (1) every v3 log field is filled and plausible (pauses not all zero, pastes visible in A, …); (2) the difficulty labels hold (solve rate easy > medium > hard; if a task clearly breaks the order, swap it **before** the main study and document the change); (3) the caps are long enough. Pilot participants do **not** take part in the main study, and pilot data are never used to estimate effect sizes.

*Pilot log.* **P01, 16 Dec 2026: pilot, excluded from the main analysis** (team decision, same day). Full session in 31 min, condition order A-B-C, 8 of 9 tasks solved, no time cap reached, export complete (`docs/participant_results/target_users/P01.json`). Found: the ends of the TLX Performance item were probably read the wrong way round (0 in the block with an unsolved task, 90 in an all-solved block; not confirmed with the participant); the B hint for T2 named the faulty line and the fix instead of only the concept. Changed afterwards: direction note under TLX Performance, Python confidence question (1–5) in the background form.

**P02, 17 Dec 2026: pilot, excluded from the main analysis.** Full session in 30 min, 7 of 9 tasks solved, no time cap reached, export complete (319 records, same as the server log). Found: (1) the session was recorded under the prefilled ID P01, so the condition order was A-B-C instead of A-C-B; the IDs in `P02.json` / `P02.csv` were corrected to P02 and the unchanged files are in `docs/participant_results/target_users/originals/`; (2) the participant read the TLX Performance ends the wrong way round despite the note (confirmed with the team; values unchanged); (3) the live B hint for T2 explained a different problem from the real bug. Changed afterwards: the ID field starts empty and a study session needs a valid ID; from P03 on the researcher explains the direction of TLX Performance to every participant, in the same words, before the questionnaire is submitted.

*Main-study session notes (written 17 Dec 2026, data collection still running).* These sessions stay in the main analysis with their raw values: none meets the exclusion rule in this section. Report them in the final report.

**P09, 17 Dec 2026 (order B-A-C): a second app tab disturbed Defer and Silence in condition C.** A second tab without a running task was open during the session. At every button press it reset the Defer/Silence state of the ESP32, so a second press did not switch Defer or Silence off; it was logged as a new `defer` or `silence_on`. In T9 (C) the log shows 11 Defer and 9 Silence presses within about 26 s, inside the task time of 112 s. Request and the hints worked, and Defer/Silence were not pressed in the other tasks. Consequence: T9 time and the Defer/Silence counts of P09 are partly a technical artefact, and the questionnaire answers for C may be affected. The logs of P03–P08 and P10–P12 show no second tab reacting to the device during the session. From P10 on: exactly one app tab per session.

**P10, 17 Dec 2026 (order B-C-A): the app window was often not in focus.** Time away inside the tasks: 363 s in B (T5 55 s, T1 200 s of the 420 s cap, T3 108 s of 138 s), 65 s in C (T8), 0 s in A; in practice another 145 s. The reason is not known; no text was pasted from outside the app. T1 ended by timeout and T3 was ended by the participant, so the absence may have lowered success and raised the time in B, which favours C in H1 and H4. The participant also rated TLX Performance 15 (towards good) in B with 1 of 3 tasks solved, so the ends of that item may have been read the wrong way round (not confirmed; value unchanged).

**P12, 17 Dec 2026 (order C-B-A): the live model gave a wrong full answer in condition A.** For T4 the level 4 answer returned 5 instead of 3 for `second_largest([5, 5, 3])` and passed 2 of 3 tests. The participant pasted it three times, ended the task after 99 s unsolved and wrote "ai misgave the answer". Among P03–P12 it is the only unsolved task in A and the only pasted level 4 answer that failed the tests. Consequence: it lowers success and raises the time in A for this participant and may have affected the questionnaires, which favours C. Limitation to report: the hints come live from the model and are not reviewed before they are shown.

**Interim look, 17 Dec 2026.** The analysis script, including the significance tests, was run once on P03–P09 (n = 7), and descriptive values without tests were compared for P03–P12 (n = 10). Nothing was changed because of it: sample size (24), end date, app, tasks, questions, hypotheses and tests stay as fixed above. The tests are run again only after data collection has ended. Report this interim look.

**Decision rules** (check them against the instructor's flowchart PDF before data collection; P4 signs off):

```
One value per participant and condition (block score)
  success (share solved), time (sum), code questions (share correct), rubric (mean), LCQ-6, SUS, TLX, M1–M5
      Shapiro-Wilk in EACH condition (course: "normality test for each condition")
      ├── all p ≥ .05 ──> one-way RM-ANOVA
      │                    Mauchly p < .05 → Greenhouse-Geisser correction
      │                    (p < .05) → paired t-tests, Holm, Cohen's d (course formula) and d_z; report partial η²
      ├── time measures (H4 time, M1) failing: log-transform, test again (course: skewed → log)
      │                    all p ≥ .05 on log values → RM-ANOVA on log values
      └── otherwise ─────> Friedman ──(p < .05)──> Wilcoxon signed-rank, Holm, rank-biserial r; report Kendall's W
Exploratory: success on the easy / medium / hard task alone (binary) → Cochran's Q → exact McNemar, Holm
```

**Families.** Primary measures (H1–H4, SUS, TLX) are tested one by one as in v2. The supporting measures (M1–M6 and the explanation rubric) form **one Holm family** over their omnibus p values, so adding them does not weaken the primary tests; pairwise tests for a metric only if its family-adjusted p < .05.

**Questionnaire ↔ behaviour.** Repeated-measures correlation (rmcorr; Bakdash & Marusich, 2017): each participant's values are centred on their own mean, r is computed on the centred values, df = N(k − 1) − 1. Pairs, fixed now: M1 ↔ LCQ-6; M2 ↔ LCQ-6 and rubric; M3 ↔ LCQ-6 and rubric; M4 (pause ratio, deletion ratio) ↔ TLX mental demand and effort. Holm over these 9 pairs.

**Reporting (course format).** For each test: M and SD per condition, the test statistic with df, p, the effect size, and stars (*** < .001, ** < .01, * < .05, ns), e.g. *"Time was lower in C (M = …, SD = …) than in B (M = …, SD = …), t(23) = …, p = …, d = …"*.

**Other fixed choices**
- *Unsolved tasks:* time = that task's cap (300 / 420 / 600 s, censored). M1 for a task without any help = that task's cap too. Say this in the report.
- *Thresholds fixed now:* pause = a gap of ≥ 10 s without any action. Not changed after seeing data.
- *Incomplete block:* a block with fewer than 3 finished tasks (technical failure) is left out of the task-based measures of that participant; questionnaire measures are kept.
- *Missing data:* a participant missing a condition is excluded from that measure (listwise); report how many.
- *Exclusions, decided now:* only technical failures (device or app down > 30 s, crash) or withdrawal. No outlier removal based on the results.
- *Order effect check:* Friedman on block time by block position (1st/2nd/3rd). Position and task set coincide, so report it as "practice/fatigue plus set difficulty".
- *Code questions:* "I am not sure" counts as wrong. A participant with a missing answer is left out of that block's score. No question is dropped after seeing the data.
- *Rubric:* weighted κ on all answers before the scores are analysed.

**Tooling.** `analysis/analyze.py LOG.json [--rubric rubric.csv]` produces the full report. It has been checked on synthetic data (`analysis/make_synthetic_log.py`, IDs `SYN..`, stamped "SYNTHETIC").

---

## 5. Hardware: active role, real-time response, verification

### 5.1 What the device now does (`firmware/calibrated_device`, protocol v2)

| Role | Behaviour | Why it is not "a passive input device" |
|---|---|---|
| **Owns the help state** | Silence on/off and the Defer timer live on the ESP32; the LED changes instantly, without the laptop. The app follows the device's reported state and adopts it after a reconnect | The learner's decision is stored and enforced in the hardware |
| **Filters the AI** | An offer that arrives while deferred or silenced is refused by the device (`offer_blocked`), and the app drops it | The hardware decides whether the AI may interrupt |
| **Encodes help depth in touch** | L1 = 1 pulse … L4 = 4 pulses; yellow "breathing" LED while an offer waits | Information goes out through the hardware, not only in |
| **Senses continuously** | Confidence dial (potentiometer), stable for 250 ms before it is sent | Analog input feeds the calibration policy |
| **Reconfigurable live** | From the app (Settings → Device), from the serial console (`set vib_ms 600`, `set defer_s 10`, `set pattern single`), or on the device itself (hold DEFER + SILENCE for 2 s → next haptic pattern); every change is confirmed back | The jury can change the signal behaviour during the demo |
| **Switchable transport** | Wi-Fi WebSocket ↔ USB serial (`transport serial`, needs `demo/serial_bridge.py`) | The protocol itself can be changed live |
| **Measurable** | Every command carries an id and is acknowledged; Settings → *Latency test* reports median / 95th percentile round trip | Evidence for C8 |

### 5.2 Live demo script: what we do if the jury says…

| Jury asks | We do | They see |
|---|---|---|
| "Make the vibration longer / stronger" | Settings → Device → pulse length 600 ms → *Send* (or `set vib_ms 600` in the serial console) | The device buzzes the new pattern once to confirm; the app shows "Device now runs …" |
| "Use light only" | Hold DEFER + SILENCE for 2 s on the device | Purple flash; app shows "Device changed its own signal behaviour" |
| "Change the protocol / unplug Wi-Fi" | `transport serial` (or select USB serial) + run `serial_bridge.py` | The same task continues over USB; events keep their sequence numbers |
| "Make Defer 10 seconds" | Set defer to 10 s, press DEFER | Dim green LED for 10 s, then the device reports the end and offers can return |
| "Silence it, then let the AI try to interrupt" | Press SILENCE, trigger three failed runs | The device refuses the offer: no vibration, nothing on screen, `offer_blocked` in the log |
| "Is it really real time?" | Settings → *Latency test (20 pings)* | Median / 95th percentile round trip in ms |

During **measured study sessions** the configuration stays at the defaults (pulses, 300 ms, defer 120 s) so conditions stay comparable; every change is logged as `device_config`.

### 5.3 Verification tests (run on the real board in Week 9; results go on the PP2 slides)

| ID | What | Procedure | Pass criterion |
|---|---|---|---|
| V1 | Latency | 100 pings over the study hotspot (Latency test ×5); plus 20 button presses filmed at 240 fps (press → screen change) | Round trip p95 < 200 ms; every press → screen < 1 s (C8) |
| V2 | Debounce | 50 presses per button, compare with the `seq` numbers in the log | Exactly 50 events per button, no doubles |
| V3 | Tacton recognition | 5 pilot users, eyes on the code, 20 random offers L1–L4; they say the level | ≥ 90% correct. If not: reduce to 2 patterns (that change is a documented **design iteration**) |
| V4 | State consistency | 30 scripted Silence / Defer / offer sequences with `fake_esp32.py`, 10 by hand on the board | App and device agree after every step (the automated browser test already passes 20/20 checks with the simulator) |
| V5 | Transport failover | Switch ws → serial → ws in the middle of a task | No lost events (continuous `seq`), task continues |

---

## 6. Defend what you present (every member)

Each member should be able to answer these without notes:

1. Why within-subjects, and what does the Latin square protect against?
2. What does p < .05 mean, and what does p = .30 **not** mean?
3. Why Holm, and why only after a significant omnibus test?
4. Why Friedman instead of RM-ANOVA for some measures? What is sphericity?
5. Why is α ≥ .70 the usual threshold, and why is a validated scale not automatically reliable in our data?
6. Why SUS and NASA-TLX, and what does each one **not** measure?
7. Why do we need two raters for the explanations? What is κ?
8. What does the device do that on-screen buttons cannot? Name the evidence (C6, C7, V3).
9. What happens if Wi-Fi drops mid-task? (Device keeps state → reconnect → app adopts it; serial fallback.)
10. Why 30 participants? What power do we have with 24?
11. Why was H1 rewritten?
12. Why three tasks (easy, medium, hard) per condition, and why in blocks? (Difficulty would otherwise favour whichever condition got the easy task; blocks let the questionnaires refer to one condition and keep carry-over to two block borders.)
13. What does each app metric add to its questionnaire, and why is it "supporting", not primary? Why is M3 high in A by design?
14. What is rmcorr, and why not an ordinary correlation over all 3N rows? (The rows of one person are not independent.)

---

## 7. References (check each one before use, see §1)

- Adamczyk, P. D., & Bailey, B. P. (2004). If not now, when? The effects of interruption at different moments within task execution. *CHI 2004*.
- Aleven, V., Stahl, E., Schworm, S., Fischer, F., & Wallace, R. (2003). Help seeking and help design in interactive learning environments. *Review of Educational Research, 73*(3).
- Aleven, V., Roll, I., McLaren, B. M., & Koedinger, K. R. (2016). Help helps, but only so much: Research on help seeking with intelligent tutoring systems. *IJAIED, 26*.
- Bakdash, J. Z., & Marusich, L. R. (2017). Repeated measures correlation. *Frontiers in Psychology, 8*, 456.
- Baker, R. S., Corbett, A. T., Koedinger, K. R., & Wagner, A. Z. (2004). Off-task behavior in the cognitive tutor classroom: When students "game the system". *CHI 2004*.
- Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the System Usability Scale. *IJHCI, 24*(6), 574–594. doi:10.1080/10447310802205776
- Black, A. E., & Deci, E. L. (2000). The effects of instructors' autonomy support and students' autonomous motivation on learning organic chemistry: A self-determination theory perspective. *Science Education, 84*, 740–756.
- Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., & Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *PNAS*.
- Brewster, S., & Brown, L. M. (2004). Tactons: Structured tactile messages for non-visual information display. *AUIC 2004*.
- Brooke, J. (1996). SUS: A "quick and dirty" usability scale. In *Usability Evaluation in Industry*.
- Burnell, R., Peters, D., Ryan, R. M., & Calvo, R. A. (2023). Technology evaluations are associated with psychological need satisfaction across different spheres of experience: an application of the METUX scales. *Frontiers in Psychology, 14*, 1092288. doi:10.3389/fpsyg.2023.1092288
- Cohen, J. (1968). Weighted kappa. *Psychological Bulletin, 70*(4).
- Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. *Psychometrika, 16*.
- Demirkol, D., & Şeneler, Ç. (2018). A Turkish translation of the System Usability Scale: The SUS-TR. *Uşak Üniversitesi Sosyal Bilimler Dergisi, 11*(3), 237–253. doi:10.29217/uujss.495
- Faul, F., Erdfelder, E., Lang, A.-G., & Buchner, A. (2007). G*Power 3. *Behavior Research Methods, 39*.
- Hart, S. G., & Staveland, L. E. (1988). Development of NASA-TLX. In *Human Mental Workload*.
- Hart, S. G. (1986). *NASA Task Load Index (TLX): Paper and pencil package, version 1.0*. NASA Ames Research Center. https://ntrs.nasa.gov/citations/20000021488
- Hart, S. G. (2006). NASA-Task Load Index (NASA-TLX); 20 years later. *HFES Annual Meeting*. doi:10.1177/154193120605000909
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*.
- Kalyuga, S., Ayres, P., Chandler, P., & Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist, 38*(1).
- Kazemitabaar, M., et al. (2023). Studying the effect of AI code generators on supporting novice learners in introductory programming. *CHI 2023*.
- Kazemitabaar, M., et al. (2024). CodeAid: Evaluating a classroom deployment of an LLM-based programming assistant. *CHI 2024*.
- Lakens, D. (2017). Equivalence tests. *Social Psychological and Personality Science, 8*(4).
- Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*.
- Liffiton, M., Sheese, B., Savelka, J., & Denny, P. (2023). CodeHelp: Using large language models with guardrails for scalable support in programming classes. *Koli Calling 2023*.
- Liu, R., et al. (2024). Teaching CS50 with AI. *SIGCSE 2024*.
- McAuley, E., Duncan, T., & Tammen, V. V. (1989). Psychometric properties of the Intrinsic Motivation Inventory. *Research Quarterly for Exercise and Sport, 60*.
- McFarlane, D. C. (2002). Comparison of four primary methods for coordinating the interruption of people in human-computer interaction. *Human-Computer Interaction, 17*(1).
- Miller, R. B. (1968). Response time in man-computer conversational transactions. *AFIPS Fall Joint Computer Conference*.
- Nielsen, J. (1993). *Usability Engineering*, ch. 5 (response times).
- Nunnally, J. C. (1978). *Psychometric Theory* (2nd ed.).
- Peters, D., Calvo, R. A., & Ryan, R. M. (2018). Designing for motivation, engagement and wellbeing in digital experience. *Frontiers in Psychology, 9*.
- Skulmowski, A., & Rey, G. D. (2020). Subjective cognitive load surveys lead to divergent results for interactive learning media. *Human Behavior and Emerging Technologies, 2*(2), 149–157. doi:10.1002/hbe2.184
- Lister, R., Adams, E. S., Fitzgerald, S., Fone, W., Hamer, J., Lindholm, M., McCartney, R., Moström, J. E., Sanders, K., Seppälä, O., Simon, B., & Thomas, L. (2004). A multi-national study of reading and tracing skills in novice programmers. *ACM SIGCSE Bulletin, 36*(4), 119–150. https://doi.org/10.1145/1041624.1041673
- Prather, J., Reeves, B. N., Denny, P., Becker, B. A., Leinonen, J., Luxton-Reilly, A., Powell, G., Finnie-Ansley, J., & Santos, E. A. (2023). "It's weird that it knows what I want": Usability and interactions with Copilot for novice programmers. *ACM Transactions on Computer-Human Interaction (TOCHI)*.
- Williams, G. C., & Deci, E. L. (1996). Internalization of biopsychosocial values by medical students. *Journal of Personality and Social Psychology, 70*, 767–779.
- Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. *Journal of Child Psychology and Psychiatry, 17*.

Web sources used for §3.2: [LCQ official form](https://selfdeterminationtheory.org/learning-climate-questionnaire/), [METUX / TENS scales](https://selfdeterminationtheory.org/metux-scales/), [Burnell et al. 2023](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1092288/pdf), [SUS-TR (DergiPark)](https://dergipark.org.tr/en/pub/usaksosbil/article/480920).

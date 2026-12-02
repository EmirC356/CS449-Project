# Design: difficulty-balanced blocks + app-logged metrics

> 1 Dec 2026 · approved by the team in chat · implements `docs/APP_METRICS_PLAN.md` and the instructor's
> difficulty suggestion ("1 easy, 1 medium, 1 hard task per condition reduces bias").

## Intent

1. **Instructor, Dec 2026:** every hypothesis needs an app-logged (behavioural) metric next to the questionnaire.
2. **Instructor, Dec 2026:** with one task per condition, task difficulty is mixed up with condition (T3 is much
   harder than T1/T2). If each condition has one easy, one medium and one hard task, every condition gets the
   same difficulty mix.
3. **Course material (Weeks 7, 8, "How to Evaluate Results"):** align procedure, logging and analysis with the slides.

Success means the study can produce behavioural evidence for H1–H4 that is pre-registered and free of the
difficulty confound. The analysis is not tuned toward significance.

## Goals

- 9 measured tasks per participant: 3 condition blocks × (easy → medium → hard).
- Time caps by difficulty: easy 5 min, medium 7 min, hard 10 min (team choice "A").
- After each task: explain the bug. After each block: LCQ-6, SUS, Raw TLX (once per condition, as in Week 8 p.14).
- M1–M5 from `APP_METRICS_PLAN.md` logged per task, aggregated per block in the analysis.
- Each questionnaire shows its source and a link that opens in a new tab.
- Course-driven fixes: numeric timestamps, Shapiro-Wilk per condition, log-transform for skewed times,
  M/SD + Cohen's d + stars, background items in the app, pilot participants excluded from the main study.

## Non-goals

PP2 deck and speech, firmware (the device does not know about tasks or time), frozen hint ladders, Turkish translation.

## Approaches

| Approach | Verdict |
|---|---|
| **Condition blocks** (3 tasks of one condition in a row, questionnaires at block end) | **Chosen.** Questionnaires refer to one condition; carry-over only at 2 block borders; matches the course procedure |
| Interleaved (conditions alternate task by task) | Rejected: questionnaires cannot be tied to a condition; more carry-over (Week 7 p.19) |
| Keep 3 tasks, match difficulty | Rejected: the expert data show T3 is much harder, and three equally hard tasks cannot be guaranteed without piloting |

## Design decisions

**Tasks.** Existing IDs stay (expert logs and the rubric refer to them). New tasks T5–T9. Every task has a `difficulty`.

| Set | Easy (5 min) | Medium (7 min) | Hard (10 min) |
|---|---|---|---|
| S1 | T5 `count_passing`: `>` instead of `>=` | T1 `longest_rise` | T3 `clean_average` |
| S2 | T6 `sum_to`: `range(1, n)` misses n | T2 `most_common_word` | T8 `identity`: same row list appended n times |
| S3 | T7 `count_vowels`: upper-case vowels missed | T4 `second_largest` | T9 `first_pair`: `break` leaves only the inner loop |

Difficulty rule: *easy* = one line, the failing test points at it; *medium* = an edge case or a discarded value that
needs tracing; *hard* = a Python semantics surprise (mutation while iterating, aliasing, nested `break`).
Labels are checked in the pilot (solve rate easy > medium > hard).

**Plan per participant.** Practice T0 → block 1 (set S1, condition `order[0]`) → block 2 (S2, `order[1]`) →
block 3 (S3, `order[2]`), `order` from the existing 6 permutations. Each condition meets each set twice per 6
participants. Set is tied to block position (as tasks were tied to positions before).

**Team member's calls (can be changed):** easy → medium → hard order inside every block (the same in all
conditions, so it does not bias the condition comparison); age asked as a number, gender not asked; if no help was
used in a task, M1 = that task's cap (censored).

**Metrics per task (`task_end`):** `difficulty`, `cap_s`, `first_help_s`, `first_help_source` (offer/self/none),
`edited_runs_after_help`, `pasted_chars`, `copied_from_help_chars`, `typed_chars`, `deleted_chars`, `pause_s`
(gaps ≥ 10 s, incl. the last one), `invalid_actions`. Only counts are logged, no keystroke content.
Programmatic `editor.setValue` is ignored.

**Block aggregation (analysis):** success = tasks solved / 3; time = sum of capped times; M1 = mean;
M2, M3, M5 = sums; pause_ratio = Σpause / Σtime; deletion_ratio = Σdeleted / Σtyped; rubric = mean of 3 agreed scores.

**Analysis.** Primary family: H1 success, H2 rubric, H3 LCQ-6, H4 time (+ SUS, TLX secondary). Supporting family:
M1–M5, with Holm across the family's omnibus p values. Normality: Shapiro-Wilk in each condition. Time measures
that fail are log-transformed and tested again. If they still fail, Friedman. Effect sizes: Cohen's d as in the course
(d_av) plus d_z, rank-biserial r for Wilcoxon. rmcorr (Bakdash & Marusich 2017) for the pairs in the metrics plan.
Descriptive table condition × difficulty. Order check by block position.

**Questionnaire sources (shown under each heading, `target="_blank" rel="noopener"`):** LCQ: official SDT page +
Williams & Deci (1996) DOI; SUS: Brooke (1996) + Bangor et al. (2008) DOI; NASA-TLX: NASA Ames TLX page +
Hart & Staveland (1988) DOI. Links are checked before they are shipped.

## Left to the builder

Exact task wording and tests (must follow the existing task design rules), rubric calibration examples for T5–T9,
UI layout of the break screen and the background step, synthetic effect sizes for the pipeline test.

# Questionnaire Packet: What We Ask, and Why

> Every question a participant answers, in the order they see it, with its source.
> Instruments were checked against the original documents on 19 Nov 2026 (sources at the end).
> Measured questions = validated scales (LCQ-6, SUS, NASA-TLX) + one performance item (explain the bug).
> Nothing here may be changed during data collection. If wording changes, the version and date change too.

**Order in one session (since 1 Dec 2026; typical ~55 min, at most ~90 min):** consent → background (B, in the app) → practice task (not measured) → **3 blocks**, one per condition. In each block: easy task (max 5 min) → medium (max 7 min) → hard (max 10 min); before each task: confidence (P); after each task: explanation (E); after the block's third task: autonomy support (LCQ-6), usability (SUS), workload (TLX) about the **three tasks of that block** → short break → next block. After the last block: one optional open question (debrief) → end.

**Why per block (Week 8, procedure slide):** the questionnaires measure the help condition, and the course procedure gives them once per condition. Nine LCQ+SUS+TLX rounds would also tire participants (Week 8 p.43, fatigue).

**Sources on screen:** each questionnaire shows its source and links under its heading (new tab): LCQ official form + Williams & Deci (1996) DOI; SUS Brooke (1996) + Bangor et al. (2008) DOIs; TLX NASA NTRS record of the paper-and-pencil form + Hart & Staveland (1988) and Hart (2006) DOIs. Links checked 1 Dec 2026.

---

## B. Background (once, before the practice; descriptive only)

Used **only to describe the sample** in the report ("participants had taken on average … courses"). They are not outcome measures and support no claim. No names, student numbers, grades or other sensitive data.

| # | Question | Answer options |
|---|---|---|
| B1 | Which programming courses have you completed? | IF100 · CS201 · CS204 · other: ___ |
| B2 | How many months have you been programming in Python? | number |
| B3 | How often do you use AI assistants (ChatGPT, Copilot, …) when your code does not work? | never · rarely · sometimes · often · almost always |
| B5 | How confident are you in writing and debugging Python code on your own? | 1 (not at all) – 5 (completely), logged as a number (`python_confidence`); added 16 Dec 2026 because the team recruits people who are not very confident in Python |
| B4 | Which language do you prefer for questionnaires? | English · Türkçe (see §T) |

*Status: **in the app** since 1 Dec 2026 (`BG_ITEMS`, logged as `background`), plus **age** as a number (optional, "prefer not to say" = empty), as the Week 8 demographics slide asks for age as a number. B4 stays on paper (the app runs in English). Gender is not asked (not needed for any analysis; ethics).*

---

## P. Before each task: confidence (policy input, not an outcome)

> How confident are you that you can fix this bug **without any help**?
> 1 = not at all … 5 = completely

A single item that feeds the calibration policy (also adjustable with the dial on the device). **It is not a scale and is never tested as an outcome.**

---

## E. After each task: explain the bug (supports H2, 9 per participant)

> In your own words: what was wrong in the code, and why did it give the wrong result?

Scored afterwards by **two raters who do not know the condition**:

| Score | Meaning |
|---|---|
| 0 | No answer, "I don't know", or the wrong cause |
| 1 | Right location or symptom, but the cause is missing or unclear |
| 2 | Right cause **and** why it produced the wrong result |

Reliability: quadratic-weighted Cohen's κ between the raters (target ≥ .61). Disagreements are resolved by discussion, and the agreed score is analysed. P5 writes 2 example answers per score per task before data collection.

---

## Q. After each explanation: one code question (primary measure of H2, 9 per participant)

> This is the **original code**, before you changed anything: … What does this original code return for `call`?

Four options and "I am not sure" (counts as wrong). **Bold** = what the original (buggy) code returns, so the correct answer; *italic* = the result the code was meant to give. The app scores the answer and logs it as `code_check`; the editor and the help are hidden meanwhile. In the app since 16 Dec 2026. Source of the task type: Lister et al. (2004).

| Task | Call | Options |
|---|---|---|
| T5 | `count_passing([50, 60, 50, 70])` | *`4`* · `3` · **`2`** · `0` |
| T1 | `longest_rise([2, 5, 1, 3, 6, 8])` | `1` · **`2`** · `6` · *`4`* |
| T3 | `clean_average([120, 130, 60, 80])` | **`90.0`** · `97.5` · *`70.0`* · `0` |
| T6 | `sum_to(6)` | `20` · *`21`* · `10` · **`15`** |
| T2 | `most_common_word("Go! stop go. stop GO?")` | *`'go'`* · `'go!'` · **`'stop'`** · `None` |
| T8 | `identity(4)[0]` | *`[1, 0, 0, 0]`* · **`[1, 1, 1, 1]`** · `[0, 0, 0, 1]` · `[0, 0, 0, 0]` |
| T7 | `count_vowels("Olive OIL")` | **`2`** · `3` · *`5`* · `0` |
| T4 | `second_largest([4, 8, 8, 6])` | `4` · *`6`* · `None` · **`8`** |
| T9 | `first_pair([1, 5, 2, 4, 3], 6)` | `(1, 2)` · **`(2, 3)`** · `None` · *`(0, 1)`* |

---

## LCQ-6. After each block (3 tasks): perceived autonomy support from the AI tutor

**Source:** Learning Climate Questionnaire, short form, Williams & Deci (1996). Official form: Center for Self-Determination Theory. The short form is items 1, 2, 4, 7, 10 and 14 of the 15-item LCQ.
**Why this one:** our hypothesis H3 is about whether the help *respects and supports the learner's autonomy*, which is exactly what the LCQ measures ("perceived autonomy support"). The official form explicitly allows adapting the wording to "the particular situation being studied".
**Scale:** 7 points, 1 = strongly disagree, 4 = neutral, 7 = strongly agree. **Score:** the mean of the 6 items (no reverse items in the short form). Higher = more perceived autonomy support.

**Our adaptation** (only "my instructor" → "the AI tutor" and "the course" → "these tasks"; until 30 Nov "this task", changed with the block design, version `2026-12-01`):

> These questions are about your experience with the AI tutor (the help you could get) in the three tasks of this part. Your responses are confidential. Please be honest and candid.

| # (LCQ) | Original item (official form, verbatim) | Our wording |
|---|---|---|
| 1 | I feel that my instructor provides me choices and options. | I feel that the AI tutor provides me choices and options. |
| 2 | I feel understood by my instructor. | I feel understood by the AI tutor. |
| 4 | My instructor conveyed confidence in my ability to do well in the course. | The AI tutor conveyed confidence in my ability to do well in these tasks. |
| 7 | My instructor encouraged me to ask questions. | The AI tutor encouraged me to ask questions. |
| 10 | My instructor listens to how I would like to do things. | The AI tutor listens to how I would like to do things. |
| 14 | My instructor tries to understand how I see things before suggesting a new way to do things. | The AI tutor tries to understand how I see things before suggesting a new way to do things. |

**Reliability & factor-structure evidence (primary PDF verified 28 Nov 2026)**
- **Williams & Deci (1996)** (*JPSP*, 70(4), 767–779; medical students): adapted the 15-item LCQ from the Health-Care Climate Questionnaire; single underlying factor with high internal consistency (α = .96).
- **Black & Deci (2000)** (*Science Education*, 84(6), 740–756, **pp. 744–745 — verified directly in primary PDF**): university organic chemistry undergraduates ($N = 289$ initial, $N = 137$ longitudinal); confirms **single underlying factor**; 15-item LCQ achieved **α = .93 at T1 and α = .94 at T2** (even adapting the referent to *"My group leader..."*, establishing referent adaptation precedent).
- We use the official **6-item short form** (CSDT items 1, 2, 4, 7, 10, 14; published short-form studies typically report α ≈ .75–.95).
- An item-response-theory study of the short form (*Motivation and Emotion*, 2018) found **item 4** weak. We keep the official 6 items and report α both with and without item 4 (`analysis/analyze.py` does this).
- Because we use the 6-item short form and adapt the referent to "the AI tutor", **our own α decides** whether the scores can be interpreted (target α ≥ .70, per condition).
- Pilot (2–3 people from the target group, see `EVALUATION_PROTOCOL.md` §4): check whether "the AI tutor" and each item make sense after a debugging task. Items that score low in condition A (full answer) are expected; this does not need changing, because a low score there *is* the effect we predict.

*Status: **in the app** (`AUT_SCALE` in `demo/app.html`, id `LCQ-6-adapted`).*

---

## SUS. After each block: usability (System Usability Scale)

**Source:** Brooke (1996). **Reliability:** α = .91 over 2,324 surveys (Bangor, Kortum & Miller, 2008). Turkish SUS-TR: α = .84, n = 324 undergraduates at a Turkish university, two-factor structure (positive items α = .769, negative items α = .805) (Demirkol & Şeneler, 2018).
**Scale:** 1 = strongly disagree … 5 = strongly agree. **Score:** odd items x − 1, even items 5 − x, sum × 2.5 → 0–100.

> "The system" = the help you used in this part: the device and the help panel.

| # | Item (Brooke 1996) |
|---|---|
| 1 | I think that I would like to use this system frequently. |
| 2 | I found the system unnecessarily complex. |
| 3 | I thought the system was easy to use. |
| 4 | I think that I would need the support of a technical person to be able to use this system. |
| 5 | I found the various functions in this system were well integrated. |
| 6 | I thought there was too much inconsistency in this system. |
| 7 | I would imagine that most people would learn to use this system very quickly. |
| 8 | I found the system very cumbersome to use. |
| 9 | I felt very confident using the system. |
| 10 | I needed to learn a lot of things before I could get going with this system. |

*Status: **in the app**.*

---

## TLX. After each block: workload (Raw NASA-TLX)

Instruction line above the items: *"The task" = the three tasks of this part.* The six items themselves are unchanged.

**Source:** Hart & Staveland (1988); the unweighted ("raw") version: Hart (2006). Wording from the NASA TLX paper-and-pencil form. **Scale:** 0–100 in steps of 5 (21 marks). **Score:** the mean of the six subscales (performance is rated *perfect → failure*, so higher = worse on all six).

| Subscale | Question | Low end | High end |
|---|---|---|---|
| Mental demand | How mentally demanding was the task? | Very low | Very high |
| Physical demand | How physically demanding was the task? | Very low | Very high |
| Temporal demand | How hurried or rushed was the pace of the task? | Very low | Very high |
| Performance | How successful were you in accomplishing what you were asked to do? | Perfect | Failure |
| Effort | How hard did you have to work to accomplish your level of performance? | Very low | Very high |
| Frustration | How insecure, discouraged, irritated, stressed, and annoyed were you? | Very low | Very high |

**Reliability evidence:** Hart & Staveland (1988) validated the 6-subscale structure across multi-year workload experiments, showing reduced between-rater variability compared to unidimensional ratings and strong sensitivity to task demand manipulations. Hart (2006) reviewed 20 years of studies showing that unweighted **Raw TLX (RTLX)** achieves comparable sensitivity and convergent validity to pairwise-weighted TLX with substantially lower administration burden. Test–retest reliability in standardized tasks is strong (e.g., two-week ICC = .71–.81, Brain Sciences, 2020), and we also compute Cronbach's α across the six subscales in our own data as an internal-consistency check.

*Status: **in the app** (wording aligned with the paper form on 19 Nov). Since 16 Dec 2026 a note under Performance says "0 = perfect, 100 = failure", because P01 probably read the ends the wrong way round; question, ends and scoring are unchanged. Records with the note have `scales.version` 2026-12-16.*

---

## T. Turkish version (only if a participant asks for it)

- **SUS:** use the published SUS-TR (Demirkol & Şeneler, 2018, Appendix A2), 1 = Hiç katılmıyorum … 5 = Tamamen katılıyorum:
  1. Bu sistemi sıklıkla kullanmak isteyeceğimi düşünüyorum.
  2. Bu sistemi gereksiz bir şekilde karmaşık buldum.
  3. Bu sistemin kullanımının kolay olduğunu düşündüm.
  4. Bu sistemi kullanabilmek için daha teknik bir kişinin desteğine ihtiyaç duyacağımı düşünüyorum.
  5. Bu sistemdeki çeşitli fonksiyonları iyi entegre edilmiş buldum.
  6. Bu sistemde çok fazla tutarsızlık olduğunu düşündüm.
  7. Birçok insanın bu sistemi kullanmayı çok çabuk öğreneceğini sanıyorum.
  8. Bu sistemin kullanımını çok elverişsiz buldum.
  9. Bu sistemi kullanırken kendimden çok emin hissettim.
  10. Bu sistemde bir şeyler yapabilmek için öncelikle bir çok şey öğrenmem gerekti.
- **LCQ and NASA-TLX:** search TOAD (<https://toad.halileksi.net/>) for a published Turkish adaptation. **If none is found, run the session in English.** Never use our own translation for a measured scale.
- Record the language in the log, and analyse the Turkish sessions separately if there are more than a few.

---

## Rejected instruments (and why), for the report

| Instrument | Why not |
|---|---|
| Our 3 self-written autonomy items | Not validated (the instructor's rule). Replaced by LCQ-6 |
| TENS-Interface autonomy (Peters, Calvo & Ryan 2018; Burnell et al. 2023, α > .75) | Good fit, but the full item list is only available through the METUX request form, and it measures autonomy *in using an interface* rather than support from a tutor. Second choice if LCQ-6 fails the pilot |
| IMI Perceived Choice (McAuley et al. 1989) | Measures choice about *doing the activity*; the task is assigned, so it does not vary by condition |
| Trust in Automation (Jian et al. 2000) | Trust is not in our hypotheses; it would only add length |

---

## Sources checked

- LCQ official form, 15 items, short-form numbering, scoring: [selfdeterminationtheory.org PDF](https://selfdeterminationtheory.org/wp-content/uploads/2022/02/PAS_LCQ_6and15.pdf), [LCQ page](https://selfdeterminationtheory.org/learning-climate-questionnaire/) (academic use permitted after accepting the terms)
- LCQ item 4 (IRT study): [Motivation and Emotion, 2018](https://link.springer.com/10.1007/s11031-018-9704-4)
- SUS-TR full text (α, sample, factors, Turkish items): Demirkol, D., & Şeneler, Ç. (2018). *Uşak Üniversitesi Sosyal Bilimler Dergisi, 11*(3), 237–253. doi:10.29217/uujss.495 · [DergiPark](https://dergipark.org.tr/en/pub/usaksosbil/article/480920)
- SUS α = .91, n = 2,324: Bangor, Kortum & Miller (2008), *IJHCI 24*(6), 574–594; the 2008 dataset is also described in [Bangor, Kortum & Miller 2009, *JUS*](https://uxpajournal.org/wp-content/uploads/sites/7/pdf/JUS_Bangor_May2009.pdf)
- TENS / METUX: Burnell, Peters, Ryan & Calvo (2023), *Front. Psychol. 14*:1092288, [full text](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1092288/full)
- NASA-TLX test–retest: [Brain Sciences 2020 (via OUCI)](https://ouci.dntb.gov.ua/works/4ORJ0VN7); paper form: [NASA TLX](https://en.wikipedia.com/wiki/NASA-TLX), [NASA NTRS report](https://ntrs.nasa.gov/api/citations/20110014454/downloads/20110014454.pdf)

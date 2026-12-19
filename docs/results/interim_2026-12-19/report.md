# Study analysis

Source: main participants P03–P26 (raw logs not in the repository) · participants with data: 24

## 1. Reliability in OUR sample

Report next to the value from the original validation paper (protocol §3). α ≥ .70 is the usual threshold (Nunnally, 1978); a low α means the scale score should not be interpreted.

| Scale | Condition | n | items | Cronbach's α |
|---|---|---|---|---|
| SUS (scored items) | A | 24 | 10 | 0.42 ⚠ below .70 |
| SUS (scored items) | B | 24 | 10 | 0.77 |
| SUS (scored items) | C | 24 | 10 | 0.68 ⚠ below .70 |
| SUS (scored items) | all | 72 | 10 | 0.89 |
| Raw NASA-TLX | A | 24 | 6 | 0.69 ⚠ below .70 |
| Raw NASA-TLX | B | 24 | 6 | 0.34 ⚠ below .70 |
| Raw NASA-TLX | C | 24 | 6 | 0.50 ⚠ below .70 |
| Raw NASA-TLX | all | 72 | 6 | 0.83 |
| LCQ-6 autonomy support | A | 24 | 6 | 0.47 ⚠ below .70 |
| LCQ-6 autonomy support | B | 24 | 6 | 0.30 ⚠ below .70 |
| LCQ-6 autonomy support | C | 24 | 6 | 0.47 ⚠ below .70 |
| LCQ-6 autonomy support | all | 72 | 6 | 0.96 |
| LCQ-6 without item 4 (weak in IRT study) | A | 24 | 5 | 0.38 ⚠ below .70 |
| LCQ-6 without item 4 (weak in IRT study) | B | 24 | 5 | 0.21 ⚠ below .70 |
| LCQ-6 without item 4 (weak in IRT study) | C | 24 | 5 | 0.56 ⚠ below .70 |
| LCQ-6 without item 4 (weak in IRT study) | all | 72 | 5 | 0.96 |

“all” pools the three conditions, so rows are not independent; report the per-condition values.

## 3. Condition comparisons (H1–H4, protocol §2)

### Task success, share of the block's 3 tasks solved (H1)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.97 | 0.09 | 1.00 | 1.00–1.00 |
| B · hint only | 24 | 0.49 | 0.17 | 0.33 | 0.33–0.67 |
| C · calibrated | 24 | 1.00 | 0.00 | 1.00 | 1.00–1.00 |

Shapiro-Wilk per condition: A W = 0.316, p < .001; B W = 0.637, p < .001; C constant → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 46.81, p < .001, Kendall's W = 0.975 → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |
| A vs C | Wilcoxon W = 0.0 | = .157 | ns | r_rb = -1.00 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |

### Success and time by condition × difficulty (descriptive; difficulty is a control factor, not a hypothesis)

| Condition | easy: solved · median s | medium: solved · median s | hard: solved · median s |
|---|---|---|---|
| A · full answer | 100% · 26 | 96% · 84 | 96% · 105 |
| B · hint only | 100% · 36 | 33% · 420 | 12% · 600 |
| C · calibrated | 100% · 40 | 100% · 126 | 100% · 168 |

### Exploratory: success on the easy task of each block (binary)

| Condition | n | Solved | Rate |
|---|---|---|---|
| A · full answer | 24 | 24 | 100% |
| B · hint only | 24 | 24 | 100% |
| C · calibrated | 24 | 24 | 100% |

Cochran's Q undefined (every participant has the same outcome in all conditions).

### Exploratory: success on the medium task of each block (binary)

| Condition | n | Solved | Rate |
|---|---|---|---|
| A · full answer | 24 | 23 | 96% |
| B · hint only | 24 | 8 | 33% |
| C · calibrated | 24 | 24 | 100% |

Cochran's Q(2) = 30.12, p < .001 → **significant**.

| Pair | discordant (only first / only second solved) | exact McNemar p (Holm) |
|---|---|---|
| A vs B | 15 / 0 | < .001 |
| A vs C | 0 / 1 | = 1.000 |
| B vs C | 0 / 16 | < .001 |

### Exploratory: success on the hard task of each block (binary)

| Condition | n | Solved | Rate |
|---|---|---|---|
| A · full answer | 24 | 23 | 96% |
| B · hint only | 24 | 3 | 12% |
| C · calibrated | 24 | 24 | 100% |

Cochran's Q(2) = 40.10, p < .001 → **significant**.

| Pair | discordant (only first / only second solved) | exact McNemar p (Holm) |
|---|---|---|
| A vs B | 20 / 0 | < .001 |
| A vs C | 0 / 1 | = 1.000 |
| B vs C | 0 / 21 | < .001 |

### Understanding, share of the block's 3 code questions answered correctly (H2)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.35 | 0.29 | 0.33 | 0.00–0.67 |
| B · hint only | 24 | 0.38 | 0.11 | 0.33 | 0.33–0.33 |
| C · calibrated | 24 | 0.61 | 0.27 | 0.67 | 0.33–0.75 |

Shapiro-Wilk per condition: A W = 0.860, p = .003; B W = 0.393, p < .001; C W = 0.789, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 11.51, p = .003, Kendall's W = 0.240 → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 52.5 | = .637 | ns | r_rb = -0.12 |
| A vs C | Wilcoxon W = 18.0 | = .008 | ** | r_rb = -0.76 |
| B vs C | Wilcoxon W = 11.0 | = .007 | ** | r_rb = -0.84 |

### Code questions by task: share correct (descriptive)

| Task | A · full answer | B · hint only | C · calibrated |
|---|---|---|---|
| T1 | 25% (n = 8) | 12% (n = 8) | 0% (n = 8) |
| T2 | 0% (n = 8) | 0% (n = 8) | 12% (n = 8) |
| T3 | 12% (n = 8) | 0% (n = 8) | 38% (n = 8) |
| T4 | 25% (n = 8) | 0% (n = 8) | 75% (n = 8) |
| T5 | 100% (n = 8) | 100% (n = 8) | 100% (n = 8) |
| T6 | 25% (n = 8) | 100% (n = 8) | 100% (n = 8) |
| T7 | 88% (n = 8) | 100% (n = 8) | 100% (n = 8) |
| T8 | 25% (n = 8) | 0% (n = 8) | 50% (n = 8) |
| T9 | 12% (n = 8) | 25% (n = 8) | 75% (n = 8) |

### Autonomy support, LCQ-6 mean (H3)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 2.34 | 0.45 | 2.42 | 2.00–2.67 |
| B · hint only | 24 | 1.72 | 0.33 | 1.67 | 1.50–1.88 |
| C · calibrated | 24 | 5.56 | 0.50 | 5.75 | 5.12–6.00 |

Shapiro-Wilk per condition: A W = 0.941, p = .168; B W = 0.961, p = .450; C W = 0.876, p = .007 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 41.83, p < .001, Kendall's W = 0.871 → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 8.0 | < .001 | *** | r_rb = 0.92 |
| A vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |

### Time to fix, s, sum of 3 tasks; unsolved = the task's cap (H4)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 253.75 | 133.12 | 253.00 | 157.75–277.50 |
| B · hint only | 24 | 928.50 | 163.05 | 1033.50 | 825.50–1056.75 |
| C · calibrated | 24 | 352.25 | 139.19 | 335.00 | 261.50–364.00 |

Shapiro-Wilk per condition: A W = 0.814, p < .001; B W = 0.863, p = .004; C W = 0.746, p < .001 → normality rejected in at least one condition.
Log-transformed data still fail → **non-parametric path**.

Friedman: χ²(2) = 39.00, p < .001, Kendall's W = 0.812 → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |
| A vs C | Wilcoxon W = 54.0 | = .005 | ** | r_rb = -0.64 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |

### SUS score (usability, secondary)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 67.40 | 7.01 | 67.50 | 64.38–70.62 |
| B · hint only | 24 | 33.96 | 12.53 | 30.00 | 26.88–35.62 |
| C · calibrated | 24 | 73.96 | 7.83 | 75.00 | 67.50–77.50 |

Shapiro-Wilk per condition: A W = 0.975, p = .783; B W = 0.881, p = .009; C W = 0.956, p = .359 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 41.83, p < .001, Kendall's W = 0.871 → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 1.0 | < .001 | *** | r_rb = 0.99 |
| A vs C | Wilcoxon W = 26.0 | < .001 | *** | r_rb = -0.81 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |

### Raw TLX mean (workload, secondary)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 19.97 | 7.33 | 20.83 | 16.46–22.71 |
| B · hint only | 24 | 59.44 | 6.99 | 60.83 | 57.08–62.71 |
| C · calibrated | 24 | 26.08 | 5.91 | 25.00 | 22.50–28.54 |

Shapiro-Wilk per condition: A W = 0.953, p = .320; B W = 0.846, p = .002; C W = 0.921, p = .062 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 43.98, p < .001, Kendall's W = 0.916 → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |
| A vs C | Wilcoxon W = 18.5 | < .001 | *** | r_rb = -0.87 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |

## 3b. Supporting metrics: app-logged behaviour (M1–M6, docs/APP_METRICS_PLAN.md) and the rubric

Supporting evidence for the hypotheses, never a replacement for the primary measure. One Holm family over the omnibus tests below; pairwise tests only where the family-adjusted p < .05.

### Explain-the-bug rubric, two raters, mean of 3 tasks, 0–2 [H2]

No complete data (logs from before 1 Dec 2026 have no app metrics; the rubric needs --rubric).

### M1 · time to first help, s (mean of 3 tasks; no help = cap) [H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 112.43 | 62.98 | 122.75 | 59.61–160.87 |
| B · hint only | 24 | 93.26 | 54.75 | 97.88 | 49.23–137.99 |
| C · calibrated | 24 | 77.81 | 47.51 | 54.72 | 39.49–130.28 |

Shapiro-Wilk per condition: A W = 0.952, p = .297; B W = 0.937, p = .140; C W = 0.873, p = .006 → normality rejected in at least one condition.
Log-transformed data still fail → **non-parametric path**.

Friedman: χ²(2) = 3.58, p = .167, Kendall's W = 0.075 (Holm over the supporting family: p = .167) → not significant: insufficient evidence for a difference (this does NOT show the conditions are equal).

### M2 · edited runs after help (sum) [H2, H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 2.50 | 0.66 | 2.00 | 2.00–3.00 |
| B · hint only | 24 | 3.33 | 2.43 | 3.00 | 1.00–5.00 |
| C · calibrated | 24 | 4.88 | 2.17 | 4.00 | 3.00–6.25 |

Shapiro-Wilk per condition: A W = 0.716, p < .001; B W = 0.901, p = .023; C W = 0.882, p = .009 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 15.52, p < .001, Kendall's W = 0.323 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 75.5 | = .160 | ns | r_rb = -0.35 |
| A vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |
| B vs C | Wilcoxon W = 51.0 | = .049 | * | r_rb = -0.56 |

### M3 · characters pasted into the editor (sum) [H2, H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 724.62 | 187.78 | 666.50 | 593.00–789.25 |
| B · hint only | 24 | 5.04 | 18.18 | 0.00 | 0.00–0.00 |
| C · calibrated | 24 | 145.75 | 115.48 | 216.00 | 0.00–224.00 |

Shapiro-Wilk per condition: A W = 0.836, p = .001; B W = 0.316, p < .001; C W = 0.793, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 45.09, p < .001, Kendall's W = 0.939 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |
| A vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |

### M3 · characters copied from the help panel (sum) [H2, H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 748.92 | 234.10 | 666.50 | 593.00–789.25 |
| B · hint only | 24 | 0.00 | 0.00 | 0.00 | 0.00–0.00 |
| C · calibrated | 24 | 138.67 | 121.69 | 216.00 | 0.00–224.00 |

Shapiro-Wilk per condition: A W = 0.782, p < .001; B constant; C W = 0.746, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 44.74, p < .001, Kendall's W = 0.932 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |
| A vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = 1.00 |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |

### M4 · pause ratio, gaps ≥ 10 s / time on task [workload]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.86 | 0.07 | 0.87 | 0.84–0.92 |
| B · hint only | 24 | 0.89 | 0.07 | 0.92 | 0.86–0.94 |
| C · calibrated | 24 | 0.76 | 0.09 | 0.77 | 0.67–0.84 |

Shapiro-Wilk per condition: A W = 0.918, p = .054; B W = 0.880, p = .009; C W = 0.920, p = .060 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 23.58, p < .001, Kendall's W = 0.491 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 116.0 | = .345 | ns | r_rb = -0.23 |
| A vs C | Wilcoxon W = 33.0 | < .001 | *** | r_rb = 0.78 |
| B vs C | Wilcoxon W = 5.0 | < .001 | *** | r_rb = 0.97 |

### M4 · deletion ratio, deleted / inserted characters [workload]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.77 | 0.06 | 0.78 | 0.76–0.80 |
| B · hint only | 24 | 0.32 | 0.29 | 0.25 | 0.06–0.57 |
| C · calibrated | 24 | 0.57 | 0.28 | 0.65 | 0.25–0.77 |

Shapiro-Wilk per condition: A W = 0.914, p = .043; B W = 0.895, p = .017; C W = 0.889, p = .012 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 18.75, p < .001, Kendall's W = 0.391 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 4.0 | < .001 | *** | r_rb = 0.97 |
| A vs C | Wilcoxon W = 60.0 | = .017 | * | r_rb = 0.60 |
| B vs C | Wilcoxon W = 61.0 | = .017 | * | r_rb = -0.59 |

### M5 · actions the interface refused (sum) [usability]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.04 | 0.20 | 0.00 | 0.00–0.00 |
| B · hint only | 24 | 2.33 | 1.66 | 2.00 | 1.00–3.00 |
| C · calibrated | 24 | 0.54 | 0.59 | 0.50 | 0.00–1.00 |

Shapiro-Wilk per condition: A W = 0.209, p < .001; B W = 0.905, p = .027; C W = 0.728, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 34.13, p < .001, Kendall's W = 0.711 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r_rb = -1.00 |
| A vs C | Wilcoxon W = 6.5 | = .003 | ** | r_rb = -0.86 |
| B vs C | Wilcoxon W = 4.5 | < .001 | *** | r_rb = 0.96 |

### M6 · failed runs, not all tests passed (sum) [H1, H4]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 2.71 | 1.49 | 3.00 | 2.00–3.00 |
| B · hint only | 24 | 5.71 | 2.35 | 5.00 | 4.00–7.00 |
| C · calibrated | 24 | 5.04 | 2.27 | 5.00 | 4.00–5.25 |

Shapiro-Wilk per condition: A W = 0.812, p < .001; B W = 0.902, p = .023; C W = 0.892, p = .014 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 22.60, p < .001, Kendall's W = 0.471 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect |
|---|---|---|---|---|
| A vs B | Wilcoxon W = 13.0 | = .002 | ** | r_rb = -0.88 |
| A vs C | Wilcoxon W = 16.5 | = .002 | ** | r_rb = -0.86 |
| B vs C | Wilcoxon W = 64.0 | = .209 | ns | r_rb = 0.33 |

## 4. Order / learning-effect check

Block time by block position (1st/2nd/3rd): medians [402.0, 346.0, 318.0] s; Friedman χ²(2) = 0.25, p = .882. Position and task set coincide by design (set k is always block k), so a difference here is practice/fatigue plus set difficulty. Counterbalancing spreads it evenly over conditions, but mention it in the report.

## 5. Questionnaire ↔ behaviour: repeated-measures correlation (rmcorr)

Bakdash & Marusich (2017): does a participant's behaviour change together with their own questionnaire score across the three conditions? Holm over the listed pairs.

| Pair | N | r_rm | df | p | p (Holm) | |
|---|---|---|---|---|---|---|
| M1 time to first help ↔ LCQ-6 | 24 | -0.27 | 47 | = .058 | = .231 | ns |
| M2 edited runs after help ↔ LCQ-6 | 24 | 0.56 | 47 | < .001 | < .001 | *** |
| M3 pasted characters ↔ LCQ-6 | 24 | -0.18 | 47 | = .216 | = .649 | ns |
| M4 pause ratio ↔ TLX mental demand | 24 | 0.15 | 47 | = .292 | = .649 | ns |
| M4 pause ratio ↔ TLX effort | 24 | 0.15 | 47 | = .308 | = .649 | ns |
| M4 deletion ratio ↔ TLX mental demand | 24 | -0.60 | 47 | < .001 | < .001 | *** |
| M4 deletion ratio ↔ TLX effort | 24 | -0.59 | 47 | < .001 | < .001 | *** |

---
Write-up rule: report every pre-registered test, significant or not; discuss significant effects with M, SD, the test statistic, p and the effect size; for non-significant ones say 'no evidence of a difference', not 'no difference'.
# Study analysis

Source: main participants P03–P26 (raw logs not in the repository) · participants with data: 24

## 1. Reliability in OUR sample

Report next to the value from the original validation paper (protocol §3). α ≥ .70 is the usual threshold (Nunnally, 1978); a low α means the scale score should not be interpreted.

| Scale | Condition | n | items | Cronbach's α |
|---|---|---|---|---|
| SUS (scored items) | A | 24 | 10 | 0.34 ⚠ below .70 |
| SUS (scored items) | B | 24 | 10 | 0.78 |
| SUS (scored items) | C | 24 | 10 | 0.83 |
| SUS (scored items) | all | 72 | 10 | 0.86 |
| Raw NASA-TLX | A | 24 | 6 | 0.65 ⚠ below .70 |
| Raw NASA-TLX | B | 24 | 6 | 0.73 |
| Raw NASA-TLX | C | 24 | 6 | 0.35 ⚠ below .70 |
| Raw NASA-TLX | all | 72 | 6 | 0.81 |
| LCQ-6 autonomy support | A | 24 | 6 | 0.82 |
| LCQ-6 autonomy support | B | 24 | 6 | 0.85 |
| LCQ-6 autonomy support | C | 24 | 6 | 0.72 |
| LCQ-6 autonomy support | all | 72 | 6 | 0.96 |
| LCQ-6 without item 4 (weak in IRT study) | A | 24 | 5 | 0.78 |
| LCQ-6 without item 4 (weak in IRT study) | B | 24 | 5 | 0.84 |
| LCQ-6 without item 4 (weak in IRT study) | C | 24 | 5 | 0.71 |
| LCQ-6 without item 4 (weak in IRT study) | all | 72 | 5 | 0.95 |

“all” pools the three conditions, so rows are not independent; report the per-condition values.

## 3. Condition comparisons (H1–H4, protocol §2)

### Task success, share of the block's 3 tasks solved (H1)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.97 | 0.09 | 1.00 | 1.00–1.00 |
| B · hint only | 24 | 0.53 | 0.22 | 0.50 | 0.33–0.67 |
| C · calibrated | 24 | 1.00 | 0.00 | 1.00 | 1.00–1.00 |

Shapiro-Wilk per condition: A W = 0.316, p < .001; B W = 0.752, p < .001; C constant → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 42.82, p < .001, Kendall's W = 0.892 → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r = 0.86 (n_nz = 22/24) | HL Δ = 0.50 [0.33, 0.50] |
| A vs C | Wilcoxon W = 0.0 | = .157 | ns | r = -0.29 (n_nz = 2/24) | HL Δ = 0.00 [0.00, 0.00] |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r = -0.86 (n_nz = 22/24) | HL Δ = -0.50 [-0.67, -0.33] |

### Success and time by condition × difficulty (descriptive; difficulty is a control factor, not a hypothesis)

| Condition | easy: solved · median s | medium: solved · median s | hard: solved · median s |
|---|---|---|---|
| A · full answer | 100% · 26 | 96% · 72 | 96% · 102 |
| B · hint only | 100% · 34 | 38% · 420 | 21% · 600 |
| C · calibrated | 100% · 42 | 100% · 126 | 100% · 174 |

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
| B · hint only | 24 | 9 | 38% |
| C · calibrated | 24 | 24 | 100% |

Cochran's Q(2) = 28.13, p < .001 → **significant**.

| Pair | discordant (only first / only second solved) | exact McNemar p (Holm) |
|---|---|---|
| A vs B | 14 / 0 | < .001 |
| A vs C | 0 / 1 | = 1.000 |
| B vs C | 0 / 15 | < .001 |

### Exploratory: success on the hard task of each block (binary)

| Condition | n | Solved | Rate |
|---|---|---|---|
| A · full answer | 24 | 23 | 96% |
| B · hint only | 24 | 5 | 21% |
| C · calibrated | 24 | 24 | 100% |

Cochran's Q(2) = 36.11, p < .001 → **significant**.

| Pair | discordant (only first / only second solved) | exact McNemar p (Holm) |
|---|---|---|
| A vs B | 18 / 0 | < .001 |
| A vs C | 0 / 1 | = 1.000 |
| B vs C | 0 / 19 | < .001 |

### Understanding, share of the block's 3 code questions answered correctly (H2)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.33 | 0.26 | 0.33 | 0.00–0.67 |
| B · hint only | 24 | 0.42 | 0.18 | 0.33 | 0.33–0.33 |
| C · calibrated | 24 | 0.58 | 0.26 | 0.67 | 0.33–0.67 |

Shapiro-Wilk per condition: A W = 0.812, p < .001; B W = 0.531, p < .001; C W = 0.778, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 8.82, p = .012, Kendall's W = 0.184 → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 30.0 | = .109 | ns | r = -0.33 (n_nz = 14/24) | HL Δ = -0.17 [-0.17, 0.00] |
| A vs C | Wilcoxon W = 28.0 | = .026 | * | r = -0.54 (n_nz = 18/24) | HL Δ = -0.17 [-0.33, 0.00] |
| B vs C | Wilcoxon W = 34.5 | = .075 | ns | r = -0.42 (n_nz = 17/24) | HL Δ = -0.17 [-0.33, 0.00] |

### Code questions by task: share correct (descriptive)

| Task | A · full answer | B · hint only | C · calibrated |
|---|---|---|---|
| T1 | 12% (n = 8) | 12% (n = 8) | 0% (n = 8) |
| T2 | 0% (n = 8) | 0% (n = 8) | 12% (n = 8) |
| T3 | 12% (n = 8) | 0% (n = 8) | 38% (n = 8) |
| T4 | 25% (n = 8) | 12% (n = 8) | 75% (n = 8) |
| T5 | 100% (n = 8) | 100% (n = 8) | 100% (n = 8) |
| T6 | 25% (n = 8) | 100% (n = 8) | 100% (n = 8) |
| T7 | 88% (n = 8) | 100% (n = 8) | 88% (n = 8) |
| T8 | 25% (n = 8) | 12% (n = 8) | 50% (n = 8) |
| T9 | 12% (n = 8) | 38% (n = 8) | 62% (n = 8) |

### Autonomy support, LCQ-6 mean (H3)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 2.49 | 0.80 | 2.42 | 2.00–2.71 |
| B · hint only | 24 | 1.93 | 0.79 | 1.67 | 1.62–2.00 |
| C · calibrated | 24 | 5.35 | 0.71 | 5.67 | 5.00–5.83 |

Shapiro-Wilk per condition: A W = 0.834, p = .001; B W = 0.713, p < .001; C W = 0.839, p = .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 35.83, p < .001, Kendall's W = 0.746 → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 11.0 | < .001 | *** | r = 0.72 (n_nz = 20/24) | HL Δ = 0.58 [0.33, 0.83] |
| A vs C | Wilcoxon W = 3.0 | < .001 | *** | r = -0.86 (n_nz = 24/24) | HL Δ = -3.08 [-3.33, -2.75] |
| B vs C | Wilcoxon W = 2.0 | < .001 | *** | r = -0.86 (n_nz = 24/24) | HL Δ = -3.67 [-4.08, -3.29] |

### Time to fix, s, sum of 3 tasks; unsolved = the task's cap (H4)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 247.46 | 136.85 | 253.00 | 143.50–277.50 |
| B · hint only | 24 | 864.04 | 264.30 | 974.50 | 766.25–1051.50 |
| C · calibrated | 24 | 362.21 | 136.78 | 340.50 | 277.75–377.25 |

Shapiro-Wilk per condition: A W = 0.809, p < .001; B W = 0.799, p < .001; C W = 0.757, p < .001 → normality rejected in at least one condition.
Log-transformed data still fail → **non-parametric path**.

Friedman: χ²(2) = 34.33, p < .001, Kendall's W = 0.715 → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r = -0.87 (n_nz = 24/24) | HL Δ = -644.75 [-726.25, -537.00] |
| A vs C | Wilcoxon W = 48.0 | = .003 | ** | r = -0.59 (n_nz = 24/24) | HL Δ = -108.75 [-181.00, -43.50] |
| B vs C | Wilcoxon W = 4.0 | < .001 | *** | r = 0.85 (n_nz = 24/24) | HL Δ = 551.00 [426.68, 639.50] |

### SUS score (usability, secondary)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 65.10 | 7.32 | 66.25 | 62.50–70.00 |
| B · hint only | 24 | 37.81 | 14.34 | 33.75 | 27.50–44.38 |
| C · calibrated | 24 | 70.00 | 12.25 | 75.00 | 67.50–77.50 |

Shapiro-Wilk per condition: A W = 0.943, p = .189; B W = 0.853, p = .003; C W = 0.816, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 30.72, p < .001, Kendall's W = 0.640 → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 11.0 | < .001 | *** | r = 0.81 (n_nz = 24/24) | HL Δ = 30.00 [20.00, 37.50] |
| A vs C | Wilcoxon W = 40.5 | = .005 | ** | r = -0.57 (n_nz = 22/24) | HL Δ = -6.25 [-8.75, -3.75] |
| B vs C | Wilcoxon W = 16.5 | < .001 | *** | r = -0.78 (n_nz = 24/24) | HL Δ = -35.00 [-43.75, -25.00] |

### Raw TLX mean (workload, secondary)

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 21.22 | 8.25 | 20.83 | 17.29–25.21 |
| B · hint only | 24 | 56.18 | 12.61 | 60.42 | 55.83–62.71 |
| C · calibrated | 24 | 26.77 | 6.24 | 25.83 | 22.50–29.38 |

Shapiro-Wilk per condition: A W = 0.957, p = .377; B W = 0.754, p < .001; C W = 0.944, p = .204 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 30.98, p < .001, Kendall's W = 0.645 → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 3.0 | < .001 | *** | r = -0.86 (n_nz = 24/24) | HL Δ = -38.75 [-42.50, -32.50] |
| A vs C | Wilcoxon W = 25.5 | = .001 | ** | r = -0.67 (n_nz = 22/24) | HL Δ = -4.79 [-8.75, -2.50] |
| B vs C | Wilcoxon W = 3.0 | < .001 | *** | r = 0.86 (n_nz = 24/24) | HL Δ = 32.08 [27.29, 35.83] |

## 3b. Supporting metrics: app-logged behaviour (M1–M6, docs/APP_METRICS_PLAN.md) and the rubric

Supporting evidence for the hypotheses, never a replacement for the primary measure. One Holm family over the omnibus tests below; pairwise tests only where the family-adjusted p < .05.

### Explain-the-bug rubric, two raters, mean of 3 tasks, 0–2 [H2]

No complete data (logs from before 1 Dec 2026 have no app metrics; the rubric needs --rubric).

### M1 · time to first help, s (mean of 3 tasks; no help = cap) [H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 105.92 | 65.71 | 117.88 | 43.15–160.87 |
| B · hint only | 24 | 86.53 | 54.36 | 81.00 | 43.73–132.68 |
| C · calibrated | 24 | 76.42 | 45.24 | 54.72 | 39.49–125.75 |

Shapiro-Wilk per condition: A W = 0.939, p = .154; B W = 0.920, p = .057; C W = 0.877, p = .007 → normality rejected in at least one condition.
Log-transformed data still fail → **non-parametric path**.

Friedman: χ²(2) = 1.75, p = .417, Kendall's W = 0.036 (Holm over the supporting family: p = .417) → not significant: insufficient evidence for a difference (this does NOT show the conditions are equal).

### M2 · edited runs after help (sum) [H2, H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 2.54 | 0.66 | 2.00 | 2.00–3.00 |
| B · hint only | 24 | 3.71 | 2.31 | 3.00 | 2.00–5.00 |
| C · calibrated | 24 | 4.88 | 2.17 | 4.00 | 3.00–6.25 |

Shapiro-Wilk per condition: A W = 0.737, p < .001; B W = 0.912, p = .039; C W = 0.882, p = .009 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 15.69, p < .001, Kendall's W = 0.327 (Holm over the supporting family: p = .001) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 54.5 | = .063 | ns | r = -0.44 (n_nz = 21/24) | HL Δ = -1.00 [-2.00, 0.00] |
| A vs C | Wilcoxon W = 0.0 | < .001 | *** | r = -0.78 (n_nz = 19/24) | HL Δ = -2.00 [-3.00, -1.50] |
| B vs C | Wilcoxon W = 56.0 | = .066 | ns | r = -0.38 (n_nz = 20/24) | HL Δ = -1.00 [-2.50, 0.00] |

### M3 · characters pasted into the editor (sum) [H2, H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 731.00 | 186.99 | 673.50 | 596.75–790.75 |
| B · hint only | 24 | 5.04 | 18.18 | 0.00 | 0.00–0.00 |
| C · calibrated | 24 | 190.12 | 178.82 | 220.00 | 0.00–261.25 |

Shapiro-Wilk per condition: A W = 0.855, p = .003; B W = 0.316, p < .001; C W = 0.826, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 42.94, p < .001, Kendall's W = 0.895 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r = 0.87 (n_nz = 24/24) | HL Δ = 691.75 [637.75, 786.00] |
| A vs C | Wilcoxon W = 1.0 | < .001 | *** | r = 0.87 (n_nz = 24/24) | HL Δ = 535.25 [468.50, 624.50] |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r = -0.74 (n_nz = 17/24) | HL Δ = -154.50 [-242.00, -111.50] |

### M3 · characters copied from the help panel (sum) [H2, H3]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 755.29 | 232.78 | 673.50 | 596.75–790.75 |
| B · hint only | 24 | 0.00 | 0.00 | 0.00 | 0.00–0.00 |
| C · calibrated | 24 | 192.04 | 207.72 | 220.00 | 0.00–261.25 |

Shapiro-Wilk per condition: A W = 0.800, p < .001; B constant; C W = 0.762, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 42.37, p < .001, Kendall's W = 0.883 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r = 0.87 (n_nz = 24/24) | HL Δ = 698.00 [639.50, 833.50] |
| A vs C | Wilcoxon W = 2.0 | < .001 | *** | r = 0.86 (n_nz = 24/24) | HL Δ = 565.00 [468.25, 669.56] |
| B vs C | Wilcoxon W = 0.0 | < .001 | *** | r = -0.70 (n_nz = 15/24) | HL Δ = -139.50 [-244.51, -111.25] |

### M4 · pause ratio, gaps ≥ 10 s / time on task [workload]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.86 | 0.08 | 0.87 | 0.82–0.92 |
| B · hint only | 24 | 0.86 | 0.10 | 0.90 | 0.80–0.93 |
| C · calibrated | 24 | 0.77 | 0.09 | 0.80 | 0.68–0.85 |

Shapiro-Wilk per condition: A W = 0.948, p = .243; B W = 0.857, p = .003; C W = 0.905, p = .027 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 16.08, p < .001, Kendall's W = 0.335 (Holm over the supporting family: p = .001) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 149.0 | = .989 | ns | r = -0.01 (n_nz = 24/24) | HL Δ = -0.00 [-0.04, 0.04] |
| A vs C | Wilcoxon W = 44.0 | = .003 | ** | r = 0.62 (n_nz = 24/24) | HL Δ = 0.09 [0.05, 0.15] |
| B vs C | Wilcoxon W = 41.0 | = .003 | ** | r = 0.64 (n_nz = 24/24) | HL Δ = 0.10 [0.05, 0.15] |

### M4 · deletion ratio, deleted / inserted characters [workload]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.77 | 0.06 | 0.77 | 0.76–0.80 |
| B · hint only | 24 | 0.39 | 0.32 | 0.33 | 0.15–0.61 |
| C · calibrated | 24 | 0.58 | 0.28 | 0.69 | 0.25–0.79 |

Shapiro-Wilk per condition: A W = 0.921, p = .061; B W = 0.936, p = .135; C W = 0.865, p = .004 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 14.08, p < .001, Kendall's W = 0.293 (Holm over the supporting family: p = .002) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 16.0 | < .001 | *** | r = 0.78 (n_nz = 24/24) | HL Δ = 0.40 [0.25, 0.54] |
| A vs C | Wilcoxon W = 73.0 | = .054 | ns | r = 0.45 (n_nz = 24/24) | HL Δ = 0.19 [0.02, 0.31] |
| B vs C | Wilcoxon W = 74.0 | = .054 | ns | r = -0.44 (n_nz = 24/24) | HL Δ = -0.20 [-0.42, -0.03] |

### M5 · actions the interface refused (sum) [usability]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 0.04 | 0.20 | 0.00 | 0.00–0.00 |
| B · hint only | 24 | 2.33 | 1.66 | 2.00 | 1.00–3.00 |
| C · calibrated | 24 | 0.71 | 0.75 | 1.00 | 0.00–1.00 |

Shapiro-Wilk per condition: A W = 0.209, p < .001; B W = 0.905, p = .027; C W = 0.753, p < .001 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 30.70, p < .001, Kendall's W = 0.640 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 0.0 | < .001 | *** | r = -0.83 (n_nz = 21/24) | HL Δ = -2.00 [-3.00, -1.50] |
| A vs C | Wilcoxon W = 7.0 | = .001 | ** | r = -0.67 (n_nz = 15/24) | HL Δ = -0.50 [-1.00, -0.50] |
| B vs C | Wilcoxon W = 16.5 | < .001 | *** | r = 0.71 (n_nz = 21/24) | HL Δ = 1.50 [1.00, 2.50] |

### M6 · failed runs, not all tests passed (sum) [H1, H4]

| Condition | n | Mean | SD | Median | IQR |
|---|---|---|---|---|---|
| A · full answer | 24 | 2.62 | 1.53 | 2.50 | 2.00–3.00 |
| B · hint only | 24 | 5.71 | 2.31 | 5.00 | 4.00–7.00 |
| C · calibrated | 24 | 5.17 | 2.35 | 5.00 | 4.00–6.25 |

Shapiro-Wilk per condition: A W = 0.826, p < .001; B W = 0.891, p = .014; C W = 0.914, p = .043 → normality rejected in at least one condition.
→ **non-parametric path**.

Friedman: χ²(2) = 23.74, p < .001, Kendall's W = 0.495 (Holm over the supporting family: p < .001) → **significant**.

| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |
|---|---|---|---|---|---|
| A vs B | Wilcoxon W = 14.0 | = .001 | ** | r = -0.72 (n_nz = 21/24) | HL Δ = -3.00 [-4.00, -2.00] |
| A vs C | Wilcoxon W = 15.0 | = .001 | ** | r = -0.72 (n_nz = 21/24) | HL Δ = -2.50 [-3.50, -1.50] |
| B vs C | Wilcoxon W = 63.0 | = .324 | ns | r = 0.20 (n_nz = 18/24) | HL Δ = 0.50 [-0.50, 2.00] |

## 4. Order / learning-effect check

Block time by block position (1st/2nd/3rd): medians [402.0, 338.0, 318.0] s; Friedman χ²(2) = 0.33, p = .846. Position and task set coincide by design (set k is always block k), so a difference here is practice/fatigue plus set difficulty. Counterbalancing spreads it evenly over conditions, but mention it in the report.

## 5. Questionnaire ↔ behaviour: repeated-measures correlation (rmcorr)

Bakdash & Marusich (2017): does a participant's behaviour change together with their own questionnaire score across the three conditions? Holm over the listed pairs.

| Pair | N | r_rm | df | p | p (Holm) | |
|---|---|---|---|---|---|---|
| M1 time to first help ↔ LCQ-6 | 24 | -0.26 | 47 | = .073 | = .293 | ns |
| M2 edited runs after help ↔ LCQ-6 | 24 | 0.50 | 47 | < .001 | = .001 | ** |
| M3 pasted characters ↔ LCQ-6 | 24 | -0.18 | 47 | = .209 | = .628 | ns |
| M4 pause ratio ↔ TLX mental demand | 24 | 0.14 | 47 | = .327 | = .628 | ns |
| M4 pause ratio ↔ TLX effort | 24 | 0.16 | 47 | = .258 | = .628 | ns |
| M4 deletion ratio ↔ TLX mental demand | 24 | -0.55 | 47 | < .001 | < .001 | *** |
| M4 deletion ratio ↔ TLX effort | 24 | -0.54 | 47 | < .001 | < .001 | *** |

## 6. Statistical interpretation & methodological notes

- **Effect sizes (`r` and Hodges–Lehmann shift):** Non-parametric pairwise tables report Rosenthal's tie-aware `r = Z / √N` over the full sample `N`, the count of non-zero paired differences (`n_nz / N`), and the Hodges–Lehmann paired shift (`HL Δ`, first minus second condition) with a 95% percentile bootstrap CI (2,000 resamples).
- **Ceiling effects on task success (H1):** Near-ceiling completion in A (97%, SD = 0.09), C (100%, SD = 0.00) compresses within-condition variance and produces many tied pairs between high-performing conditions; interpret differences alongside per-difficulty solve rates and `HL Δ [95% CI]`.
- **Right-censoring on time to fix (H4):** Unsolved tasks are recorded at their time cap (300 / 420 / 600 s). Share of capped tasks by condition — A: 2/72 (3%), B: 34/72 (47%), C: 0/72 (0%). Capping creates a floor/ceiling pile-up in time and contributes to consistent directional rankings against conditions with few timeouts.
- **Per-condition reliability & range restriction:** Internal consistency fell below .70 in SUS (A: α = 0.34), Raw NASA-TLX (A: α = 0.65), Raw NASA-TLX (C: α = 0.35). Narrow within-condition score spread (range restriction) mathematically lowers Cronbach's α even when pooled α across conditions is high; per protocol §3.4, report both values and treat comparisons involving low-α subscales as exploratory.

---
Write-up rule: report every pre-registered test, significant or not; discuss significant effects with M, SD, the test statistic, p and the effect size; for non-significant ones say 'no evidence of a difference', not 'no difference'.
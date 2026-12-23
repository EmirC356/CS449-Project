# Statistical Interpretation & Limitations Notes (Interim, n = 24, P03–P26)

Ready-to-adapt notes for the Results / Discussion / Limitations sections of the final CS449 report and presentation. All numbers come directly from the unmodified participant dataset (`P03–P26`, `n = 24`) via `analysis/analyze.py`.

---

## 1. Interpreting Non-Parametric Effect Sizes (`r = Z / √N` and `HL Δ`)

- **Tie-aware effect size (`r = Z / √N`) and shift (`HL Δ`):** All Wilcoxon signed-rank pairs are reported with Rosenthal's `r = Z / √N` over the full sample (`N = 24`), the number of non-zero paired differences (`n_nz / N`), and the Hodges–Lehmann paired shift (`HL Δ`) with a 95% percentile bootstrap CI (2,000 resamples).
  - On **H1 (Task success), A vs C**, 22 of 24 participants solved all 3 tasks in both conditions (`n_nz = 2/24`), so the Wilcoxon test is **not significant** (`p = .157, ns`), `r = -0.29`, and `HL Δ = 0.00 [0.00, 0.00]`.
- **Ceiling of `r = Z / √N`:** With `N = 24` and every participant moving in the same direction, `|Z / √N|` cannot exceed about **0.875** (up to ~0.90 with ties). So `|r| ≈ 0.85–0.87` in H3 A/B vs C (`n_nz = 24/24`), H4 A vs B and B vs C, and TLX A/B vs B/C means "(nearly) every participant in the same direction". This is the same information that a rank-biserial `r_rb = ±1` gives.
- **Protocol note:** `docs/EVALUATION_PROTOCOL.md` pre-registered the rank-biserial `r`. Switching to `Z / √N` is a reporting deviation; state it in the write-up (ideally report `r_rb` next to it).

---

## 2. Ceiling Effects & Right-Censoring

- **Task success ceiling (H1):** Completion rates reached 100% on easy tasks across all conditions, and near-ceiling overall in Condition A (97%, `SD = 0.09`) and Condition C (100%, `SD = 0.00`). H1 therefore separates A and C from B on medium and hard tasks (B: 38% medium, 21% hard; `HL Δ = ±0.50`), but has limited sensitivity to separate A from C.
- **Time-to-fix right-censoring (H4):** Per protocol, unsolved tasks are recorded at their time cap (300 / 420 / 600 s). In Condition B, 34 of 72 tasks (47%) reached the cap, compared to 2/72 (3%) in Condition A and 0/72 (0%) in Condition C. Condition B's reported median block time (`974.5 s`) is therefore a lower bound on true completion time, and capping makes the rankings between B and A/C more consistent than they would otherwise be.
- **H4 sensitivity analysis (actual seconds instead of caps):** most unsolved B tasks were given up early ("ended"), not timed out. With the actual seconds, the medians are A 229 s, B 428 s, C 340 s; Friedman `χ²(2) = 21.58, p < .001`; **C vs B `p = .025`, `r = 0.45`** (A vs B `p < .001, r = −0.78`; A vs C `p = .002, r = −0.64`). H4 holds under both rules, but the effect is clearly smaller with actual seconds.

---

## 3. Within-Condition Reliability (`Cronbach's α`) & Range Restriction

- Pooled across all 72 blocks, internal consistency is high (`SUS α = .86`, `Raw NASA-TLX α = .81`, `LCQ-6 α = .96`), but pooled rows are non-independent across conditions.
- Within conditions, `α` falls below `.70` in 3 of 12 cells: `SUS` in A (`.34`), and `Raw NASA-TLX` in A (`.65`) and C (`.35`). `LCQ-6` is now `.72–.85` in every condition (`.71–.84` without item 4).
- **Range restriction:** Narrow within-condition score spread mathematically lowers per-condition Cronbach's `α` even when pooled reliability across all 72 blocks is high (`0.81–0.96`). Low per-condition `α` in SUS-A and TLX-A/C therefore partly reflects tight within-condition agreement rather than an unreliable scale.
- **Reporting rule (protocol §3.4):** Report per-condition `α` alongside the published validation `α`, and treat subscales with per-condition `α < .70` as **exploratory**. Corroborate them with objective app-logged metrics: M2 edited runs after help ↔ LCQ-6 `r_rm = 0.50, p = .001` (Holm); M4 deletion ratio ↔ TLX mental demand `r_rm = −0.55, p < .001`.

---

## 4. H2 & Supporting Metrics Notes

- The H2 omnibus is significant (Friedman `χ²(2) = 8.82, p = .012, W = 0.184`), and the pre-registered directional comparison **C > A** holds: `p = .026` (Holm), `r = 0.54` (`n_nz = 18/24`), `HL Δ = +0.17 [0.00, 0.33]`.
- For **C vs B** (`p = .075`, `r = 0.42`, `HL Δ = +0.17 [0.00, 0.33]`) and A vs B (`p = .109`) there is no evidence of a difference. Neither is part of the pre-registered H2 directional hypothesis, but report them transparently.
- Borderline non-significant pairwise checks among supporting metrics: M2 B vs C (`p = .066`), M4 deletion ratio A vs C and B vs C (`p = .054`).

---

## 5. Sample & Design Caveats to Mention

- **Power:** With `n = 24` (4 balanced cycles of the 6 condition orders), a-priori power for a medium within-subjects effect (`f = .25`) is `.74` (`.99` for `f = .40`); the target was `n = 30` (power `.84` for `f = .25`).
- **Task set × block position:** Set `k` was always presented in block `k`. Counterbalancing distributes position evenly across conditions, and the order check showed no evidence of a block-position effect on time (`Friedman χ²(2) = 0.33, p = .846`).
- **Interim status:** Re-run `analysis/analyze.py` after the withdrawal deadline (23 Dec 2026), and once the blind two-rater rubric scores (`--rubric`) are final.

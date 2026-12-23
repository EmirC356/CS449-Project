"""Study analysis: reliability + pre-registered statistical tests (docs/EVALUATION_PROTOCOL.md §4-5).

    python analysis/analyze.py LOG.json [--rubric rubric.csv] [--out report.md]
    python analysis/analyze.py LOG.json --tasks tasks.csv   # also one row per participant and task
    python analysis/analyze.py --power            # a-priori power table

LOG.json   the app export (Settings -> Export JSON), or demo/events.jsonl.
rubric.csv optional "explain the bug" scores from two independent raters:
           pid,task,rater1,rater2[,agreed]   (0 = wrong/none, 1 = partly, 2 = correct cause + why)
           "agreed" = the score after the raters' discussion; without it the mean of the two raters is used.

Within-subjects design, 3 conditions (A full answer, B hint only, C calibrated). Since protocol v3 (1 Dec 2026)
each condition is a block of 3 tasks (easy, medium, hard), so every measure is one value per participant and
condition: success = share of the block's tasks solved, time = sum of the 3 capped times, rubric = mean, etc.

Decision rules (one per measure, fixed before data collection):
  continuous / scale scores / block success
        Shapiro-Wilk in EACH condition (course, "How to Evaluate Results" p.6)
        all normal -> one-way repeated-measures ANOVA (Mauchly; Greenhouse-Geisser if violated)
                      -> paired t-tests, Holm, Cohen's d (course formula, d_av) and d_z
        time measures that fail -> log-transform, test again (course p.4)
        still not normal -> Friedman -> Wilcoxon signed-rank, Holm, rank-biserial r; Kendall's W
  binary (success at one difficulty level, exploratory) ... Cochran's Q -> exact McNemar, Holm
H2 (since 16 Dec 2026, before the main study): primary = the app-scored code question after each task (what does
the original code return for a new call?); the rater-scored explanation rubric supports it.
Families: primary measures (H1-H4, SUS, TLX) are tested one by one as before; the supporting measures, the rubric and
the app metrics M1-M6 (docs/APP_METRICS_PLAN.md), form one Holm family over their omnibus p values. Questionnaire-behaviour
links use repeated-measures correlation (Bakdash & Marusich, 2017), Holm over the listed pairs.
Alpha = .05. A non-significant result means "not enough evidence for a difference",
never "the conditions are equal" (that needs an equivalence test, see the protocol).

Needs numpy + scipy only.
"""

import argparse
import csv
import json
import math
import sys
import warnings
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

CONDS = ["A", "B", "C"]
COND_NAMES = {"A": "full answer", "B": "hint only", "C": "calibrated"}
DIFFS = ["easy", "medium", "hard"]
TASKS_PER_BLOCK = 3
LEGACY_CAP_S = 600          # logs from before 1 Dec 2026 have no cap_s field: every task had 10 minutes
ALPHA = 0.05
METRIC_FIELDS = ["first_help_s", "edited_runs_after_help", "pasted_chars", "copied_from_help_chars",
                 "typed_chars", "deleted_chars", "pause_s", "invalid_actions"]


# ----------------------------------------------------------------------------- loading
def load_records(path: Path) -> list:
    text = path.read_text(encoding="utf-8").strip()
    if text.startswith("["):
        recs = json.loads(text)
    else:
        recs = [json.loads(line) for line in text.splitlines() if line.strip()]
    return [r for r in recs if r.get("type") == "log" and r.get("mode") == "study"]


def task_summary(t: dict) -> dict:
    cap = t.get("cap_s") or LEGACY_CAP_S
    solved = t.get("outcome") == "solved"
    on_task = min(t.get("seconds", cap), cap)
    return dict(task=t.get("task"), difficulty=t.get("difficulty"), solved=int(solved),
                time=on_task if solved else cap,       # unsolved = the task's cap (censored)
                seconds=on_task, hints=len(t.get("hint_levels") or []))


def block_measures(ts: list) -> dict:
    """Aggregate the task_end records of one participant x condition block."""
    per = [task_summary(t) for t in ts]
    out = dict(tasks=[p["task"] for p in per], n_tasks=len(per), per_task=per)
    if len(per) != TASKS_PER_BLOCK:
        keys = ["success", "time_s", "hints", "first_help_s", "edited_runs_after_help", "pasted_chars",
                "copied_from_help_chars", "invalid_actions", "pause_ratio", "deletion_ratio", "failed_runs"]
        out.update({k: None for k in keys})
        return out
    out.update(success=float(np.mean([p["solved"] for p in per])),
               time_s=float(sum(p["time"] for p in per)),
               hints=sum(p["hints"] for p in per),
               failed_runs=sum(t["failed_runs"] for t in ts) if all("failed_runs" in t for t in ts) else None)
    if all(all(k in t for k in METRIC_FIELDS) for t in ts):
        tot = lambda k: sum(t[k] for t in ts)   # noqa: E731
        inserted = tot("typed_chars") + tot("pasted_chars")
        on_task = sum(p["seconds"] for p in per)
        out.update(first_help_s=float(np.mean([t["first_help_s"] for t in ts])),
                   edited_runs_after_help=tot("edited_runs_after_help"), pasted_chars=tot("pasted_chars"),
                   copied_from_help_chars=tot("copied_from_help_chars"), invalid_actions=tot("invalid_actions"),
                   pause_ratio=tot("pause_s") / on_task if on_task > 0 else None,
                   deletion_ratio=tot("deleted_chars") / inserted if inserted > 0 else None)
    return out


def build_table(recs: list) -> dict:
    """(pid, cond) -> measures of that condition block. Practice (cond P) is excluded."""
    rows = defaultdict(dict)
    tasks = defaultdict(list)
    block_order = defaultdict(list)
    checks = {}
    for r in recs:
        pid, cond = r.get("pid"), r.get("cond")
        if cond not in CONDS:
            continue
        key = (pid, cond)
        if r["ev"] == "task_end":
            tasks[key].append(r)
            if cond not in block_order[pid]:
                block_order[pid].append(cond)
        elif r["ev"] == "code_check":
            checks[(pid, r["task"])] = r["correct"]
        elif r["ev"] == "questionnaire":
            aut = r.get("autonomy") or []
            sus = r.get("sus") or []
            tlx = r.get("tlx_raw") or {}
            rows[key].update(
                aut_items=aut, aut_mean=float(np.mean(aut)) if aut else None,
                sus_items=sus, sus_score=r.get("sus_score"),
                tlx_items=list(tlx.values()), tlx_mean=float(np.mean(list(tlx.values()))) if tlx else None,
                tlx_mental=tlx.get("Mental demand"), tlx_effort=tlx.get("Effort"),
                scales=r.get("scales"))
    for key, ts in tasks.items():
        rows[key].update(block_measures(ts), position=block_order[key[0]].index(key[1]) + 1)
        got = [checks.get((key[0], t["task"])) for t in ts]
        rows[key]["checks"] = {t["task"]: c for t, c in zip(ts, got) if c is not None}
        rows[key]["understanding"] = float(np.mean(got)) if len(ts) == TASKS_PER_BLOCK and None not in got else None
    return rows


TASK_COLUMNS = ["pid", "cond", "task", "difficulty", "outcome", "seconds", "cap_s", "runs", "failed_runs", "attempts_to_solve",
                "first_help_s", "first_help_source", "hint_levels", "edited_runs_after_help", "copied_from_help_chars",
                "pasted_chars", "pasted_from_outside_chars", "typed_chars", "deleted_chars", "pause_s", "away_s",
                "clicks", "invalid_actions", "code_check_answer", "code_check_correct"]


def write_task_table(recs: list, path):
    """One row per participant and measured task, in the order the tasks were done (practice left out)."""
    checks = {(r["pid"], r["task"]): r for r in recs if r["ev"] == "code_check"}
    with open(path, "w", newline="", encoding="utf-8-sig") as f:   # BOM: Excel then reads it as UTF-8
        w = csv.DictWriter(f, fieldnames=TASK_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in recs:
            if r["ev"] == "task_end" and r.get("cond") in CONDS:
                q = checks.get((r["pid"], r["task"]), {})
                w.writerow({**r, "hint_levels": " ".join(map(str, r.get("hint_levels") or [])),
                            "code_check_answer": q.get("answer"), "code_check_correct": q.get("correct")})


def load_rubric(path) -> dict:
    """(pid, task) -> score used in the analysis: 'agreed' if the column is filled, else the raters' mean."""
    scores = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            agreed = (r.get("agreed") or "").strip()
            scores[(r["pid"], r["task"])] = float(agreed) if agreed else (int(r["rater1"]) + int(r["rater2"])) / 2
    return scores


def add_rubric(rows: dict, scores: dict):
    """Rubric score per block (supports H2) = mean rubric score of the block's 3 tasks (None if any is missing)."""
    for (pid, _), row in rows.items():
        ts = row.get("tasks") or []
        vals = [scores.get((pid, t)) for t in ts]
        row["rubric"] = float(np.mean(vals)) if len(ts) == TASKS_PER_BLOCK and None not in vals else None


def complete_matrix(rows: dict, measure: str):
    """Participants x conditions matrix with listwise deletion."""
    pids = sorted({p for p, _ in rows})
    data, kept, dropped = [], [], []
    for p in pids:
        vals = [rows.get((p, c), {}).get(measure) for c in CONDS]
        if any(v is None for v in vals):
            dropped.append(p)
        else:
            data.append(vals)
            kept.append(p)
    return np.array(data, dtype=float), kept, dropped


# ----------------------------------------------------------------------------- statistics
def cronbach_alpha(items) -> float:
    x = np.asarray(items, dtype=float)
    if x.ndim != 2 or x.shape[0] < 3 or x.shape[1] < 2:
        return float("nan")
    k = x.shape[1]
    total_var = x.sum(axis=1).var(ddof=1)
    if total_var == 0:
        return float("nan")
    return k / (k - 1) * (1 - x.var(axis=0, ddof=1).sum() / total_var)


def sus_scored_items(raw):
    """SUS item contributions (0-4): odd items x-1, even items 5-x (Brooke 1996)."""
    return [x - 1 if i % 2 == 0 else 5 - x for i, x in enumerate(raw)]


def holm(ps):
    ps = np.asarray(ps, dtype=float)
    m = len(ps)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(np.argsort(ps)):
        running = max(running, min(1.0, (m - rank) * ps[i]))
        adj[i] = running
    return adj


def cochran_q(x):
    x = np.asarray(x, dtype=int)
    n, k = x.shape
    col, row, total = x.sum(0), x.sum(1), x.sum()
    denom = k * total - (row ** 2).sum()
    if denom == 0:
        return float("nan"), float("nan")
    q = (k - 1) * (k * (col ** 2).sum() - total ** 2) / denom
    return q, stats.chi2.sf(q, k - 1)


def mcnemar_exact(a, b):
    b01 = int(((a == 1) & (b == 0)).sum())
    b10 = int(((a == 0) & (b == 1)).sum())
    if b01 + b10 == 0:
        return 1.0, b01, b10
    return stats.binomtest(min(b01, b10), b01 + b10, 0.5).pvalue, b01, b10


def rm_anova(y):
    """One-way repeated-measures ANOVA with Mauchly's test and Greenhouse-Geisser epsilon."""
    n, k = y.shape
    grand = y.mean()
    ss_cond = n * ((y.mean(0) - grand) ** 2).sum()
    ss_subj = k * ((y.mean(1) - grand) ** 2).sum()
    ss_err = ((y - grand) ** 2).sum() - ss_cond - ss_subj
    df1, df2 = k - 1, (n - 1) * (k - 1)
    f = (ss_cond / df1) / (ss_err / df2) if ss_err > 0 else float("inf")
    p = stats.f.sf(f, df1, df2)
    # sphericity
    s = np.cov(y, rowvar=False)
    c = np.linalg.qr(np.vstack([np.ones(k), np.eye(k)[:-1]]).T)[0][:, 1:]  # orthonormal contrasts
    m = c.T @ s @ c
    tr = np.trace(m)
    eps = tr ** 2 / ((k - 1) * (m @ m).trace()) if tr > 0 else 1.0
    eps = max(1 / (k - 1), min(1.0, eps))
    w = np.linalg.det(m) / (tr / (k - 1)) ** (k - 1) if tr > 0 else 1.0
    d = 1 - (2 * (k - 1) ** 2 + (k - 1) + 2) / (6 * (k - 1) * (n - 1))
    chi = -(n - 1) * d * math.log(w) if w > 0 else float("inf")
    df_m = k * (k - 1) / 2 - 1
    p_mauchly = stats.chi2.sf(chi, df_m) if df_m > 0 else 1.0
    p_gg = stats.f.sf(f, df1 * eps, df2 * eps)
    return dict(F=f, df1=df1, df2=df2, p=p, eps=eps, mauchly_W=w, p_mauchly=p_mauchly, p_gg=p_gg,
                eta_p2=ss_cond / (ss_cond + ss_err) if ss_cond + ss_err > 0 else float("nan"))


def paired_diff(a, b):
    """a - b without floating-point noise. Shares such as 1/3 and 2/3 give 1 - 2/3 != 2/3 - 1/3 in the last
    bit, so equal differences would get different ranks in the signed-rank test instead of a shared one."""
    return np.round(np.asarray(a, dtype=float) - np.asarray(b, dtype=float), 9)


def rank_biserial(a, b):
    d = paired_diff(a, b)
    d = d[d != 0]
    if not len(d):
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()


def wilcoxon_r(a, b) -> float:
    """Signed Wilcoxon effect size r = Z / sqrt(N) over the full sample N (Rosenthal, 1991).
    Unlike rank_biserial (which drops zero-difference ties), r scales with the full N, so a small
    number of discordant pairs does not produce |r| = 1."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    d = paired_diff(a, b)
    n = len(d)
    nz = d[d != 0]
    if n == 0 or not len(nz):
        return 0.0
    ranks = stats.rankdata(np.abs(nz))
    r_pos, r_neg = ranks[nz > 0].sum(), ranks[nz < 0].sum()
    sign = 1.0 if r_pos > r_neg else (-1.0 if r_neg > r_pos else 0.0)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            res = stats.wilcoxon(d, method="approx")
        z = float(res.zstatistic)
    except ValueError:
        return 0.0
    if math.isnan(z):
        return 0.0
    return float(sign * abs(z) / math.sqrt(n))


def hodges_lehmann(d) -> float:
    """Hodges-Lehmann pseudomedian shift: median of pairwise Walsh averages (d_i + d_j) / 2 (i <= j)."""
    d = np.asarray(d, dtype=float)
    if not len(d):
        return float("nan")
    i, j = np.triu_indices(len(d))
    return float(np.median(0.5 * (d[i] + d[j])))


def bootstrap_ci(d, fn, n_boot=2000, alpha=ALPHA, seed=0):
    """Deterministic percentile bootstrap (1 - alpha) confidence interval for a 1-D difference array."""
    d = np.asarray(d, dtype=float)
    if not len(d):
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    vals = np.fromiter((fn(d[row]) for row in idx), dtype=float, count=n_boot)
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def cohen_d_av(a, b) -> float:
    """Cohen's d as taught in the course ("How to Evaluate Results" p.11): (M1 - M2) / sqrt((SD1² + SD2²) / 2)."""
    sd = math.sqrt((np.std(a, ddof=1) ** 2 + np.std(b, ddof=1) ** 2) / 2)
    return (np.mean(a) - np.mean(b)) / sd if sd > 0 else float("nan")


def stars(p) -> str:
    """Significance asterisks as in the course: *** p < .001, ** p < .01, * p < .05, ns."""
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < ALPHA else "ns"


def shapiro_each(y):
    """Shapiro-Wilk per condition column; a constant column counts as not normal."""
    res = []
    for j in range(y.shape[1]):
        col = y[:, j]
        res.append(tuple(stats.shapiro(col)) if len(col) >= 3 and np.ptp(col) > 0 else (float("nan"), 0.0))
    return res


def normal_all(y) -> bool:
    """Course rule: parametric only if the data of every condition pass Shapiro-Wilk (p ≥ .05)."""
    return all(p >= ALPHA for _, p in shapiro_each(np.asarray(y, dtype=float)))


def rmcorr(x, y):
    """Repeated-measures correlation (Bakdash & Marusich, 2017) for participants x conditions matrices.
    Each participant's values are centred on their own mean; r is the correlation of the centred values,
    df = N(k - 1) - 1. Returns (r, df, two-sided p)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    n, k = x.shape
    xc = (x - x.mean(1, keepdims=True)).ravel()
    yc = (y - y.mean(1, keepdims=True)).ravel()
    den = math.sqrt((xc ** 2).sum() * (yc ** 2).sum())
    r = float((xc * yc).sum() / den) if den > 0 else float("nan")
    df = n * (k - 1) - 1
    if math.isnan(r) or df < 1:
        return r, df, float("nan")
    t = r * math.sqrt(df / max(1e-12, 1 - r ** 2))
    return r, df, float(2 * stats.t.sf(abs(t), df))


def weighted_kappa(r1, r2, cats=(0, 1, 2)):
    k = len(cats)
    idx = {c: i for i, c in enumerate(cats)}
    o = np.zeros((k, k))
    for a, b in zip(r1, r2):
        o[idx[a], idx[b]] += 1
    o /= o.sum()
    e = np.outer(o.sum(1), o.sum(0))
    w = np.array([[(i - j) ** 2 / (k - 1) ** 2 for j in range(k)] for i in range(k)])
    return 1 - (w * o).sum() / (w * e).sum() if (w * e).sum() > 0 else float("nan")


def rm_power(n, f=0.25, m=3, rho=0.5, eps=1.0, alpha=ALPHA):
    """Power of a one-way RM-ANOVA (within factor), same model as G*Power 3 (Faul et al., 2007)."""
    lam = f ** 2 * n * m / (1 - rho) * eps
    df1, df2 = (m - 1) * eps, (n - 1) * (m - 1) * eps
    return stats.ncf.sf(stats.f.ppf(1 - alpha, df1, df2), df1, df2, lam)


# ----------------------------------------------------------------------------- reporting
def fmt_p(p):
    return "< .001" if p < 0.001 else f"= {p:.3f}".replace("0.", ".")


def verdict(p):
    if p < ALPHA:
        return "**significant**"
    return "not significant: insufficient evidence for a difference (this does NOT show the conditions are equal)"


def describe(y):
    lines = ["| Condition | n | Mean | SD | Median | IQR |", "|---|---|---|---|---|---|"]
    for j, c in enumerate(CONDS):
        col = y[:, j]
        q1, q3 = np.percentile(col, [25, 75])
        lines.append(f"| {c} · {COND_NAMES[c]} | {len(col)} | {col.mean():.2f} | {col.std(ddof=1):.2f} | {np.median(col):.2f} | {q1:.2f}–{q3:.2f} |")
    return lines


def omnibus(y, log_ok=False) -> dict:
    """Course decision path for one measure. Returns the text lines, the path, the omnibus p and the data tested."""
    if np.all(y == y[:, :1]):
        # every participant has the same value in all conditions (e.g. no refused actions at all): nothing to test
        return dict(lines=[], stat="No variation between conditions (every participant has the same value in all three); "
                    "no test possible, p = 1", p=1.0, parametric=False, y=y, transform=None)
    lines = []
    sw = shapiro_each(y)
    sw_txt = "; ".join(f"{c} W = {w:.3f}, p {fmt_p(p)}" if not math.isnan(w) else f"{c} constant" for c, (w, p) in zip(CONDS, sw))
    normal = all(p >= ALPHA for _, p in sw)
    lines.append(f"\nShapiro-Wilk per condition: {sw_txt} → "
                 + ("all conditions normal → **parametric path**." if normal else "normality rejected in at least one condition."))
    y_test, transform = y, None
    if not normal and log_ok and (y > 0).all():
        ly = np.log(y)
        if normal_all(ly):
            normal, y_test, transform = True, ly, "log"
            lines.append("Log-transformed data pass Shapiro-Wilk in every condition → **RM-ANOVA on log values** "
                         "(course: skewed data → consider a log-transform).")
        else:
            lines.append("Log-transformed data still fail → **non-parametric path**.")
    elif not normal:
        lines.append("→ **non-parametric path**.")
    n = y.shape[0]
    if normal:
        a = rm_anova(y_test)
        sph = a["p_mauchly"] >= ALPHA
        p_use = a["p"] if sph else a["p_gg"]
        df_txt = f"{a['df1']}, {a['df2']}" if sph else f"{a['df1'] * a['eps']:.2f}, {a['df2'] * a['eps']:.2f}"
        lines.append(f"\nMauchly W = {a['mauchly_W']:.3f}, p {fmt_p(a['p_mauchly'])} → "
                     + ("sphericity assumed." if sph else f"sphericity violated → Greenhouse-Geisser ε = {a['eps']:.3f}."))
        stat = f"RM-ANOVA{' (log)' if transform else ''}: F({df_txt}) = {a['F']:.2f}, p {fmt_p(p_use)}, partial η² = {a['eta_p2']:.3f}"
    else:
        chi, p_use = stats.friedmanchisquare(*[y[:, j] for j in range(3)])
        stat = f"Friedman: χ²(2) = {chi:.2f}, p {fmt_p(p_use)}, Kendall's W = {chi / (n * 2):.3f}"
    return dict(lines=lines, stat=stat, p=float(p_use), parametric=normal, y=y_test, transform=transform)


def pairwise_lines(res):
    y, n = res["y"], res["y"].shape[0]
    ps, rows = [], []
    for i, j in combinations(range(3), 2):
        a, b = y[:, i], y[:, j]
        d = paired_diff(a, b)
        if res["parametric"]:
            t, p = stats.ttest_rel(a, b)
            sd = d.std(ddof=1)
            dz = d.mean() / sd if sd > 0 else float("nan")
            se = sd / math.sqrt(n) if n > 1 else 0.0
            half = float(stats.t.ppf(1 - ALPHA / 2, n - 1) * se) if n > 1 else 0.0
            m = float(d.mean())
            rows.append((i, j, f"t({n - 1}) = {t:.2f}",
                         f"d = {cohen_d_av(a, b):.2f}, d_z = {dz:.2f}",
                         f"Δ_mean = {m:.2f} [{m - half:.2f}, {m + half:.2f}]"))
        else:
            nz = int(np.count_nonzero(d))
            hl = hodges_lehmann(d)
            lo, hi = bootstrap_ci(d, hodges_lehmann)
            shift = f"HL Δ = {hl:.2f} [{lo:.2f}, {hi:.2f}]"
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)   # all-zero differences
                    w = stats.wilcoxon(d)
                p = w.pvalue
                rows.append((i, j, f"Wilcoxon W = {w.statistic:.1f}",
                             f"r = {wilcoxon_r(a, b):.2f} (n_nz = {nz}/{n})",
                             shift))
            except ValueError:
                p = 1.0
                rows.append((i, j, "all differences zero", f"r = 0.00 (n_nz = 0/{n})", shift))
        ps.append(p)
    out = ["\n| Pair | Test | p (Holm) | | Effect | Shift (95% CI) |", "|---|---|---|---|---|---|"]
    for (i, j, tt, eff, shift), pa in zip(rows, holm(ps)):
        out.append(f"| {CONDS[i]} vs {CONDS[j]} | {tt} | {fmt_p(pa)} | {stars(pa)} | {eff} | {shift} |")
    return out


def analyze_continuous(name, y, out, log_ok=False, res=None, p_family=None):
    """One measure: descriptives, the course decision path, and pairwise tests if the omnibus is significant.
    p_family = Holm-adjusted omnibus p when the measure belongs to the supporting family."""
    out.append(f"\n### {name}\n")
    out += describe(y)
    if y.shape[0] < 3:
        out.append("\nToo few complete participants for a test.")
        return
    res = res or omnibus(y, log_ok)
    out += res["lines"]
    p_dec = res["p"] if p_family is None else p_family
    fam = "" if p_family is None else f" (Holm over the supporting family: p {fmt_p(p_family)})"
    out.append(f"\n{res['stat']}{fam} → {verdict(p_dec)}.")
    if p_dec < ALPHA:
        out += pairwise_lines(res)


def analyze_binary(name, y, out):
    out.append(f"\n### {name}\n")
    out.append("| Condition | n | Solved | Rate |\n|---|---|---|---|")
    for j, c in enumerate(CONDS):
        out.append(f"| {c} · {COND_NAMES[c]} | {len(y)} | {int(y[:, j].sum())} | {y[:, j].mean():.0%} |")
    q, p = cochran_q(y)
    if math.isnan(q):
        out.append("\nCochran's Q undefined (every participant has the same outcome in all conditions).")
        return
    out.append(f"\nCochran's Q(2) = {q:.2f}, p {fmt_p(p)} → {verdict(p)}.")
    if p < ALPHA:
        res = [mcnemar_exact(y[:, i], y[:, j]) for i, j in combinations(range(3), 2)]
        out.append("\n| Pair | discordant (only first / only second solved) | exact McNemar p (Holm) |\n|---|---|---|")
        for (i, j), (pv, b01, b10), pa in zip(combinations(range(3), 2), res, holm([r[0] for r in res])):
            out.append(f"| {CONDS[i]} vs {CONDS[j]} | {b01} / {b10} | {fmt_p(pa)} |")


def reliability_section(rows, out):
    out.append("\n## 1. Reliability in OUR sample\n")
    out.append("Report next to the value from the original validation paper (protocol §3). "
               "α ≥ .70 is the usual threshold (Nunnally, 1978); a low α means the scale score should not be interpreted.\n")
    out.append("| Scale | Condition | n | items | Cronbach's α |\n|---|---|---|---|---|")
    scales = [("SUS (scored items)", "sus_items", sus_scored_items), ("Raw NASA-TLX", "tlx_items", None),
              ("LCQ-6 autonomy support", "aut_items", None),
              ("LCQ-6 without item 4 (weak in IRT study)", "aut_items", lambda v: [x for i, x in enumerate(v) if i != 2] if len(v) == 6 else v)]
    for label, key, fn in scales:
        for c in CONDS + ["all"]:
            mats = [(fn(v[key]) if fn else v[key]) for (p, cc), v in rows.items()
                    if (c == "all" or cc == c) and v.get(key)]
            if not mats:
                continue
            a = cronbach_alpha(mats)
            note = " ⚠ below .70" if not math.isnan(a) and round(a, 2) < 0.70 else ""
            out.append(f"| {label} | {c} | {len(mats)} | {len(mats[0])} | {a:.2f}{note} |")
    out.append("\n“all” pools the three conditions, so rows are not independent; report the per-condition values.")


def rubric_section(path, out):
    out.append("\n## 2. Inter-rater agreement: explain-the-bug rubric\n")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    r1 = [int(r["rater1"]) for r in rows]
    r2 = [int(r["rater2"]) for r in rows]
    kw = weighted_kappa(r1, r2)
    out.append(f"Quadratic-weighted Cohen's κ = {kw:.2f} over {len(rows)} answers "
               "(Landis & Koch, 1977: .61–.80 substantial, > .80 almost perfect). "
               "Resolve disagreements by discussion, fill the `agreed` column, then analyse the agreed score.")


def difficulty_section(rows, out):
    """Descriptive condition x difficulty table + exploratory Cochran's Q per difficulty level."""
    out.append("\n### Success and time by condition × difficulty (descriptive; difficulty is a control factor, not a hypothesis)\n")
    out.append("| Condition | " + " | ".join(f"{d}: solved · median s" for d in DIFFS) + " |")
    out.append("|---|" + "---|" * len(DIFFS))
    cell = defaultdict(list)
    for (pid, c), v in rows.items():
        for t in v.get("per_task") or []:
            cell[(c, t["difficulty"])].append(t)
    for c in CONDS:
        parts = []
        for d in DIFFS:
            ts = cell[(c, d)]
            parts.append(f"{np.mean([t['solved'] for t in ts]):.0%} · {np.median([t['time'] for t in ts]):.0f}" if ts else "–")
        out.append(f"| {c} · {COND_NAMES[c]} | " + " | ".join(parts) + " |")
    for d in DIFFS:
        mat = []
        for pid in sorted({p for p, _ in rows}):
            vals = []
            for c in CONDS:
                hit = [t["solved"] for t in rows.get((pid, c), {}).get("per_task") or [] if t["difficulty"] == d]
                vals.append(hit[0] if len(hit) == 1 else None)
            if None not in vals:
                mat.append(vals)
        if len(mat) >= 3:
            analyze_binary(f"Exploratory: success on the {d} task of each block (binary)", np.array(mat), out)


def check_section(rows, out):
    """Share of correct code questions per task and condition: shows items that are too easy or too hard."""
    cell = defaultdict(list)
    for (_, c), v in rows.items():
        for task, correct in (v.get("checks") or {}).items():
            cell[(task, c)].append(correct)
    if not cell:
        return
    out.append("\n### Code questions by task: share correct (descriptive)\n")
    out.append("| Task | " + " | ".join(f"{c} · {COND_NAMES[c]}" for c in CONDS) + " |\n|---|" + "---|" * len(CONDS))
    for task in sorted({t for t, _ in cell}):
        out.append(f"| {task} | " + " | ".join(
            f"{np.mean(cell[(task, c)]):.0%} (n = {len(cell[(task, c)])})" if cell[(task, c)] else "–" for c in CONDS) + " |")


def rmcorr_section(rows, out):
    out.append("\n## 5. Questionnaire ↔ behaviour: repeated-measures correlation (rmcorr)\n")
    out.append("Bakdash & Marusich (2017): does a participant's behaviour change together with their own questionnaire "
               "score across the three conditions? Holm over the listed pairs.\n")
    pairs = [("first_help_s", "aut_mean", "M1 time to first help ↔ LCQ-6"),
             ("edited_runs_after_help", "aut_mean", "M2 edited runs after help ↔ LCQ-6"),
             ("edited_runs_after_help", "rubric", "M2 edited runs after help ↔ rubric"),
             ("pasted_chars", "aut_mean", "M3 pasted characters ↔ LCQ-6"),
             ("pasted_chars", "rubric", "M3 pasted characters ↔ rubric"),
             ("pause_ratio", "tlx_mental", "M4 pause ratio ↔ TLX mental demand"),
             ("pause_ratio", "tlx_effort", "M4 pause ratio ↔ TLX effort"),
             ("deletion_ratio", "tlx_mental", "M4 deletion ratio ↔ TLX mental demand"),
             ("deletion_ratio", "tlx_effort", "M4 deletion ratio ↔ TLX effort")]
    res = []
    for a, b, label in pairs:
        pids = sorted({p for p, _ in rows})
        xs, ys = [], []
        for p in pids:
            va = [rows.get((p, c), {}).get(a) for c in CONDS]
            vb = [rows.get((p, c), {}).get(b) for c in CONDS]
            if None not in va and None not in vb:
                xs.append(va)
                ys.append(vb)
        if len(xs) >= 3:
            res.append((label, len(xs), *rmcorr(np.array(xs), np.array(ys))))
    if not res:
        out.append("Not enough complete data.")
        return
    adj = holm([r[4] if not math.isnan(r[4]) else 1.0 for r in res])
    out.append("| Pair | N | r_rm | df | p | p (Holm) | |\n|---|---|---|---|---|---|---|")
    for (label, n, r, df, p), pa in zip(res, adj):
        out.append(f"| {label} | {n} | {r:.2f} | {df} | {fmt_p(p) if not math.isnan(p) else '–'} | {fmt_p(pa)} | {stars(pa)} |")


def order_section(rows, out):
    out.append("\n## 4. Order / learning-effect check\n")
    by_pos = defaultdict(dict)
    for (p, c), v in rows.items():
        if v.get("position") and v.get("time_s") is not None:
            by_pos[p][v["position"]] = v["time_s"]
    y = np.array([[d[i] for i in (1, 2, 3)] for d in by_pos.values() if all(i in d for i in (1, 2, 3))], dtype=float)
    if len(y) < 3:
        out.append("Not enough complete participants.")
        return
    chi, p = stats.friedmanchisquare(*[y[:, j] for j in range(3)])
    out.append(f"Block time by block position (1st/2nd/3rd): medians {np.median(y, 0).round(0).tolist()} s; "
               f"Friedman χ²(2) = {chi:.2f}, p {fmt_p(p)}. Position and task set coincide by design (set k is always "
               "block k), so a difference here is practice/fatigue plus set difficulty. Counterbalancing spreads it "
               "evenly over conditions, but mention it in the report.")


def power_table():
    lines = ["A-priori power, one-way RM-ANOVA, 3 conditions, α = .05, correlation between repeated measures ρ = .5, ε = 1",
             "(same model as G*Power 3: 'ANOVA: repeated measures, within factors')", "",
             "| n | f = .25 (medium) | f = .40 (large) |", "|---|---|---|"]
    for n in (18, 20, 24, 28, 30, 36):
        lines.append(f"| {n} | {rm_power(n, 0.25):.2f} | {rm_power(n, 0.40):.2f} |")
    need = next(n for n in range(6, 200) if rm_power(n, 0.25) >= 0.80)
    lines.append(f"\nSmallest n with power ≥ .80 for f = .25: **{need}**.")
    return "\n".join(lines)


PRIMARY = [("Task success, share of the block's 3 tasks solved (H1)", "success", False),
           ("Understanding, share of the block's 3 code questions answered correctly (H2)", "understanding", False),
           ("Autonomy support, LCQ-6 mean (H3)", "aut_mean", False),
           ("Time to fix, s, sum of 3 tasks; unsolved = the task's cap (H4)", "time_s", True),
           ("SUS score (usability, secondary)", "sus_score", False),
           ("Raw TLX mean (workload, secondary)", "tlx_mean", False)]
SUPPORTING = [("Explain-the-bug rubric, two raters, mean of 3 tasks, 0–2 [H2]", "rubric", False),
              ("M1 · time to first help, s (mean of 3 tasks; no help = cap) [H3]", "first_help_s", True),
              ("M2 · edited runs after help (sum) [H2, H3]", "edited_runs_after_help", False),
              ("M3 · characters pasted into the editor (sum) [H2, H3]", "pasted_chars", False),
              ("M3 · characters copied from the help panel (sum) [H2, H3]", "copied_from_help_chars", False),
              ("M4 · pause ratio, gaps ≥ 10 s / time on task [workload]", "pause_ratio", False),
              ("M4 · deletion ratio, deleted / inserted characters [workload]", "deletion_ratio", False),
              ("M5 · actions the interface refused (sum) [usability]", "invalid_actions", False),
              ("M6 · failed runs, not all tests passed (sum) [H1, H4]", "failed_runs", False)]


def comparisons(rows, out):
    out.append("\n## 3. Condition comparisons (H1–H4, protocol §2)")
    for name, key, log_ok in PRIMARY:
        y, kept, dropped = complete_matrix(rows, key)
        if not len(y):
            out.append(f"\n### {name}\n\nNo complete data.")
            continue
        if dropped:
            out.append(f"\n_{name}: {len(dropped)} participant(s) without all three conditions excluded: {', '.join(dropped)}_")
        analyze_continuous(name, y, out, log_ok)
        if key == "success":
            difficulty_section(rows, out)
        if key == "understanding":
            check_section(rows, out)
    out.append("\n## 3b. Supporting metrics: app-logged behaviour (M1–M6, docs/APP_METRICS_PLAN.md) and the rubric\n")
    out.append("Supporting evidence for the hypotheses, never a replacement for the primary measure. "
               "One Holm family over the omnibus tests below; pairwise tests only where the family-adjusted p < .05.")
    mats = []
    for name, key, log_ok in SUPPORTING:
        y, kept, dropped = complete_matrix(rows, key)
        mats.append((name, y, log_ok, dropped, omnibus(y, log_ok) if len(y) >= 3 else None))
    tested = [m for m in mats if m[4] is not None]
    adj = dict(zip([m[0] for m in tested], holm([m[4]["p"] for m in tested]))) if tested else {}
    for name, y, log_ok, dropped, res in mats:
        if not len(y):
            out.append(f"\n### {name}\n\nNo complete data (logs from before 1 Dec 2026 have no app metrics; the rubric needs --rubric).")
            continue
        if dropped:
            out.append(f"\n_{name}: {len(dropped)} participant(s) excluded (missing a block): {', '.join(dropped)}_")
        analyze_continuous(name, y, out, log_ok, res=res, p_family=adj.get(name))


def limitations_section(rows, out):
    """Data-grounded statistical notes on effect sizes, ceiling/floor effects, capping, and reliability."""
    out.append("\n## 6. Statistical interpretation & methodological notes\n")
    out.append("- **Effect sizes (`r` and Hodges–Lehmann shift):** Non-parametric pairwise tables report Rosenthal's "
               "tie-aware `r = Z / √N` over the full sample `N`, the count of non-zero paired differences (`n_nz / N`), "
               "and the Hodges–Lehmann paired shift (`HL Δ`, first minus second condition) with a 95% percentile "
               "bootstrap CI (2,000 resamples).")
    y_succ, _, _ = complete_matrix(rows, "success")
    if len(y_succ):
        ceil = [f"{c} ({y_succ[:, j].mean():.0%}, SD = {y_succ[:, j].std(ddof=1):.2f})"
                for j, c in enumerate(CONDS) if y_succ[:, j].mean() >= 0.95]
        if ceil:
            out.append("- **Ceiling effects on task success (H1):** Near-ceiling completion in "
                       + ", ".join(ceil)
                       + " compresses within-condition variance and produces many tied pairs between high-performing "
                         "conditions; interpret differences alongside per-difficulty solve rates and `HL Δ [95% CI]`.")
    capped = defaultdict(int)
    totals = defaultdict(int)
    for (_, c), v in rows.items():
        for t in v.get("per_task") or []:
            totals[c] += 1
            if not t["solved"]:
                capped[c] += 1
    if any(capped.values()):
        parts = [f"{c}: {capped[c]}/{totals[c]} ({capped[c] / totals[c]:.0%})" for c in CONDS if totals[c]]
        out.append("- **Right-censoring on time to fix (H4):** Unsolved tasks are recorded at their time cap "
                   "(300 / 420 / 600 s). Share of capped tasks by condition — " + ", ".join(parts)
                   + ". Capping creates a floor/ceiling pile-up in time and contributes to consistent directional "
                     "rankings against conditions with few timeouts.")
    low_alpha = []
    for label, key, fn in [("SUS", "sus_items", sus_scored_items),
                           ("Raw NASA-TLX", "tlx_items", None),
                           ("LCQ-6", "aut_items", None)]:
        for c in CONDS:
            mats = [(fn(v[key]) if fn else v[key]) for (_, cc), v in rows.items() if cc == c and v.get(key)]
            if mats:
                a = cronbach_alpha(mats)
                if not math.isnan(a) and round(a, 2) < 0.70:
                    low_alpha.append(f"{label} ({c}: α = {a:.2f})")
    if low_alpha:
        out.append("- **Per-condition reliability & range restriction:** Internal consistency fell below .70 in "
                   + ", ".join(low_alpha)
                   + ". Narrow within-condition score spread (range restriction) mathematically lowers Cronbach's α "
                     "even when pooled α across conditions is high; per protocol §3.4, report both values and treat "
                     "comparisons involving low-α subscales as exploratory.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log", nargs="?", type=Path)
    ap.add_argument("--rubric", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--tasks", type=Path, help="also write a CSV with one row per participant and task")
    ap.add_argument("--power", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")   # Windows consoles default to a legacy code page
    if args.power:
        print(power_table())
        return
    if not args.log:
        ap.error("give a log file, or --power")
    recs = load_records(args.log)
    if args.tasks:
        write_task_table(recs, args.tasks)
    rows = build_table(recs)
    if args.rubric:
        add_rubric(rows, load_rubric(args.rubric))
    pids = sorted({p for p, _ in rows})
    out = [f"# Study analysis\n\nSource: `{args.log.name}` · participants with data: {len(pids)}"]
    scale_ids = {json.dumps(v.get("scales"), sort_keys=True) for v in rows.values() if v.get("scales")}
    if len(scale_ids) > 1:
        out.append("\n> ⚠ The log mixes questionnaire versions: " + " | ".join(sorted(scale_ids)) + ". Analyse each version separately.")
    if any(str(p).startswith("SYN") for p in pids):
        out.append("\n> **SYNTHETIC DATA** — pipeline test only. Never report these numbers.")
    bad = [f"{p}/{c} ({v['n_tasks']} tasks)" for (p, c), v in sorted(rows.items()) if v.get("n_tasks", TASKS_PER_BLOCK) != TASKS_PER_BLOCK]
    if bad:
        out.append(f"\n> ⚠ Blocks without exactly {TASKS_PER_BLOCK} tasks are left out of the task measures: {', '.join(bad)}")
    reliability_section(rows, out)
    if args.rubric:
        rubric_section(args.rubric, out)
    comparisons(rows, out)
    order_section(rows, out)
    rmcorr_section(rows, out)
    limitations_section(rows, out)
    out.append("\n---\nWrite-up rule: report every pre-registered test, significant or not; discuss significant effects "
               "with M, SD, the test statistic, p and the effect size; for non-significant ones say "
               "'no evidence of a difference', not 'no difference'.")
    text = "\n".join(out)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"Report written to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()

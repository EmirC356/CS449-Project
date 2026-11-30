"""Study analysis: reliability + pre-registered statistical tests (docs/EVALUATION_PROTOCOL.md §4-5).

    python analysis/analyze.py LOG [LOG ...] [--exclude ID,ID] [--rubric rubric.csv] [--out report.md]
    python analysis/analyze.py --power            # a-priori power table

LOG        the app export (Settings -> Export JSON), demo/events.jsonl, or a folder of them.
           Several files are merged; a record that appears in more than one file (the browser
           export and the relay log hold the same events) is counted once.
--exclude  participant IDs to leave out (pilots, TA sessions, technical failures, withdrawals;
           protocol §4). Decide them from the session notes before looking at results; the
           report lists them.
rubric.csv optional "explain the bug" scores from two independent raters:
           pid,task,rater1,rater2   (0 = wrong/none, 1 = partly, 2 = correct cause + why)

Within-subjects design, 3 conditions (A full answer, B hint only, C calibrated).
Decision rules (one per measure, fixed before data collection):
  binary (task success) ............ Cochran's Q  -> pairwise exact McNemar, Holm
  continuous / scale scores ........ residual normality (Shapiro-Wilk)
        normal     -> one-way repeated-measures ANOVA (Mauchly; Greenhouse-Geisser if violated)
                      -> paired t-tests, Holm, Cohen's dz
        not normal -> Friedman -> Wilcoxon signed-rank, Holm, rank-biserial r; Kendall's W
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
TASK_LIMIT_S = 600
ALPHA = 0.05


# ----------------------------------------------------------------------------- loading
def log_files(paths: list) -> list:
    files = []
    for p in paths:
        files += sorted(q for q in p.iterdir() if q.suffix in (".json", ".jsonl")) if p.is_dir() else [p]
    return files


def load_records(paths: list) -> tuple:
    """Study-mode log records from one or more files, each event once, in time order.

    The relay copy of an event (demo/events.jsonl) only adds a receive time "t", and every browser
    export repeats all earlier records, so duplicates are matched on everything except "t".
    """
    files = log_files(paths)
    seen, recs, total = set(), [], 0
    for f in files:
        text = f.read_text(encoding="utf-8").strip()
        if not text:
            continue
        raw = json.loads(text) if text.startswith("[") else [json.loads(line) for line in text.splitlines() if line.strip()]
        for r in raw:
            if not isinstance(r, dict) or r.get("type") != "log" or r.get("mode") != "study":
                continue
            total += 1
            key = json.dumps({k: v for k, v in r.items() if k != "t"}, sort_keys=True, ensure_ascii=False)
            if key not in seen:
                seen.add(key)
                recs.append(r)
    if len(files) > 1 and all(r.get("ts") for r in recs):
        recs.sort(key=lambda r: r["ts"])   # ISO 8601 UTC strings sort in time order; the sort is stable
    return recs, {"files": [f.name for f in files], "records": total, "duplicates": total - len(recs)}


def build_table(recs: list) -> dict:
    """(pid, cond) -> measures. Practice (cond P) is excluded."""
    rows = defaultdict(dict)
    order = defaultdict(int)
    for r in recs:
        pid, cond = r.get("pid"), r.get("cond")
        if r.get("ev") == "session_start":
            order[pid] = 0   # a restarted session counts positions again (flagged in section 0b)
        if cond not in CONDS:
            continue
        key = (pid, cond)
        if r["ev"] == "task_end":
            order[pid] += 1
            solved = r.get("outcome") == "solved"
            levels = r.get("hint_levels") or []
            rows[key].update(task=r.get("task"), position=order[pid], success=int(solved),
                             time_s=min(r.get("seconds", TASK_LIMIT_S), TASK_LIMIT_S) if solved else TASK_LIMIT_S,
                             hints=len(levels), max_level=max(levels) if levels else 0)
        elif r["ev"] == "questionnaire":
            aut = r.get("autonomy") or []
            sus = r.get("sus") or []
            tlx = r.get("tlx_raw") or {}
            rows[key].update(
                aut_items=aut, aut_mean=float(np.mean(aut)) if aut else None,
                sus_items=sus, sus_score=r.get("sus_score"),
                tlx_items=list(tlx.values()), tlx_mean=float(np.mean(list(tlx.values()))) if tlx else None,
                scales=r.get("scales"), explanation=r.get("explanation"))
    return rows


def hint_source_section(recs: list, out: list) -> None:
    """Data check: every measured hint must come from the SAME reviewed frozen ladder version.

    Live LLM hints differ between participants (and can exceed their level), so a session that used
    them is not comparable with the others. Logs from before the frozen-ladder mode have no "source"
    field; their hints count as live unless the model is "canned".
    """
    out.append("\n## 0. Data check: hint source\n")
    shown = [r for r in recs if r.get("ev") == "hint_shown" and r.get("cond") in CONDS and not r.get("error")]
    if not shown:
        out.append("No measured hints in the log.")
        return
    by_label = defaultdict(set)
    for r in shown:
        src = r.get("source") or ("canned" if r.get("model") == "canned" else "live")
        by_label[f"{src} · {r.get('model') or '?'}"].add(r.get("pid"))
    out.append("| Hint source · version/model | Participants | IDs |\n|---|---|---|")
    for label, pids in sorted(by_label.items()):
        out.append(f"| {label} | {len(pids)} | {', '.join(sorted(map(str, pids)))} |")
    live = sorted({str(r.get("pid")) for r in shown if (r.get("source") or "live") == "live" and r.get("model") != "canned"})
    frozen_versions = {r.get("model") for r in shown if r.get("source") == "frozen"}
    unreviewed = sorted({str(r.get("pid")) for r in recs if r.get("ev") == "session_start" and r.get("ladders_unreviewed")})
    failed = sorted({str(r.get("pid")) for r in recs if r.get("ev") == "hint_unavailable" and r.get("cond") in CONDS})
    if live:
        out.append(f"\n> ⚠ Live LLM hints in measured tasks: {', '.join(live)}. These hints differ per participant; "
                   "analyse without these sessions (or report them separately).")
    if len(frozen_versions) > 1:
        out.append(f"\n> ⚠ More than one frozen ladder version: {', '.join(sorted(frozen_versions))}. "
                   "Participants did not all read the same hints; report which version each participant had.")
    if unreviewed:
        out.append(f"\n> ⚠ Sessions started while some study ladders were not reviewed yet: {', '.join(unreviewed)} "
                   "(fine for pilots, not for the real study).")
    if failed:
        out.append(f"\n> ⚠ Help was not available at least once (hint_unavailable) for: {', '.join(failed)}. "
                   "Check the session notes; a failed hint may affect success and autonomy ratings.")
    if not (live or len(frozen_versions) > 1 or unreviewed or failed):
        out.append("\nAll measured hints came from one frozen ladder version. ✓")


def session_section(recs: list, info: dict, excluded: list, out: list) -> None:
    """Data check: one complete, correctly ordered study session per participant ID.

    Nothing is dropped here: repeated sessions, shared IDs and incomplete sessions are listed so the
    researcher can apply the exclusion rule (protocol §4) with --exclude and re-run.
    """
    out.append("\n## 0b. Data check: sessions\n")
    out.append(f"Input: {len(info['files'])} file(s), {info['records']} study records, "
               f"{info['duplicates']} duplicate(s) counted once.")
    if excluded:
        out.append(f"\nExcluded with --exclude (decided before the analysis): **{', '.join(excluded)}**.")
    per = defaultdict(lambda: {"starts": 0, "quest": defaultdict(int), "done": defaultdict(int), "seq": [], "plan": None})
    for r in recs:
        d, ev, cond = per[r.get("pid")], r.get("ev"), r.get("cond")
        if ev == "session_start":
            d["starts"] += 1
            d["seq"] = []
            d["plan"] = [s.get("cond") for s in (r.get("plan") or []) if isinstance(s, dict) and s.get("cond") in CONDS] or None
        elif ev == "task_end" and cond in CONDS:
            d["done"][cond] += 1
            d["seq"].append(cond)
        elif ev == "questionnaire" and cond in CONDS:
            d["quest"][cond] += 1
    repeated, incomplete, off_plan, orders = [], [], [], defaultdict(list)
    # Before a session starts the app tags its records with the default ID and mode (P01, study):
    # an ID without a session start is not a participant.
    stray = {str(p): sum(1 for r in recs if r.get("pid") == p) for p, d in per.items() if not d["starts"]}
    for pid in sorted((p for p in per if per[p]["starts"]), key=str):
        d = per[pid]
        if d["starts"] > 1 or any(n > 1 for n in d["done"].values()) or any(n > 1 for n in d["quest"].values()):
            repeated.append(f"{pid} ({d['starts']} session starts, task ends per condition "
                            f"{', '.join(f'{c} {n}' for c, n in sorted(d['done'].items()))})")
        missing = [c for c in CONDS if not d["done"].get(c) or not d["quest"].get(c)]
        if missing:
            incomplete.append(f"{pid} (no task end or questionnaire for {', '.join(missing)})")
        if d["plan"] and d["seq"] and d["seq"] != d["plan"][:len(d["seq"])]:
            off_plan.append(f"{pid} (planned {''.join(d['plan'])}, ran {''.join(d['seq'])})")
        if len(d["seq"]) == 3:
            orders["".join(d["seq"])].append(str(pid))
    if repeated:
        out.append("\n> ⚠ More than one session (restart or shared ID) for: " + "; ".join(repeated) + ". "
                   "Until this is resolved the comparisons below use the last run of each condition, which can mix "
                   "two runs or two people. Decide from the session notes (technical failure rule, protocol §4): "
                   "--exclude drops the whole ID; to keep one run, delete the other run's records from the log file.")
    if incomplete:
        out.append("\n> ⚠ Incomplete sessions (left out of the measures they miss, listwise): " + "; ".join(incomplete) + ".")
    if off_plan:
        out.append("\n> ⚠ Condition order differs from the session plan: " + "; ".join(off_plan) + ".")
    if orders:
        counts = [len(v) for v in orders.values()]
        out.append("\n| Condition order (T1 T2 T3) | Participants | IDs |\n|---|---|---|")
        for o in sorted(orders):
            out.append(f"| {' '.join(o)} | {len(orders[o])} | {', '.join(orders[o])} |")
        if sum(counts) >= 6 and (len(orders) < 6 or max(counts) - min(counts) > 1):
            out.append(f"\n> ⚠ Orders are not balanced ({len(orders)} of 6 orders used, {min(counts)}–{max(counts)} "
                       "participants each). With 30 participants each order should appear 5 times.")
    if stray:
        out.append("\nRecords outside any study session (logged before a session started; not analysed): "
                   + ", ".join(f"{p} {n}" for p, n in sorted(stray.items())) + ".")
    if not (repeated or incomplete or off_plan):
        out.append("\nOne complete session per participant, in the planned order. ✓")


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


def rank_biserial(a, b):
    d = np.asarray(a) - np.asarray(b)
    d = d[d != 0]
    if not len(d):
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()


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


def analyze_continuous(name, y, out):
    out.append(f"\n### {name}\n")
    out += describe(y)
    n = y.shape[0]
    if n < 3:
        out.append("\nToo few complete participants for a test.")
        return
    resid = y - y.mean(1, keepdims=True) - y.mean(0, keepdims=True) + y.mean()
    w_sh, p_sh = stats.shapiro(resid.ravel()) if np.ptp(resid) > 0 else (1.0, 1.0)
    normal = p_sh >= ALPHA
    out.append(f"\nNormality of residuals (Shapiro-Wilk): W = {w_sh:.3f}, p {fmt_p(p_sh)} → "
               + ("no evidence against normality → **parametric path** (also inspect the Q-Q plot)." if normal
                  else "normality rejected → **non-parametric path**."))
    pairs = list(combinations(range(3), 2))
    if normal:
        a = rm_anova(y)
        sph = a["p_mauchly"] >= ALPHA
        p_use = a["p"] if sph else a["p_gg"]
        df_txt = f"{a['df1']}, {a['df2']}" if sph else f"{a['df1'] * a['eps']:.2f}, {a['df2'] * a['eps']:.2f}"
        out.append(f"\nMauchly W = {a['mauchly_W']:.3f}, p {fmt_p(a['p_mauchly'])} → "
                   + ("sphericity assumed." if sph else f"sphericity violated → Greenhouse-Geisser ε = {a['eps']:.3f}."))
        out.append(f"\nRM-ANOVA: F({df_txt}) = {a['F']:.2f}, p {fmt_p(p_use)}, partial η² = {a['eta_p2']:.3f} → {verdict(p_use)}.")
        if p_use < ALPHA:
            ps, rows = [], []
            for i, j in pairs:
                t, p = stats.ttest_rel(y[:, i], y[:, j])
                d = y[:, i] - y[:, j]
                dz = d.mean() / d.std(ddof=1) if d.std(ddof=1) > 0 else float("nan")
                ps.append(p)
                rows.append((i, j, f"t({n - 1}) = {t:.2f}", f"dz = {dz:.2f}"))
            out.append("\n| Pair | Test | p (Holm) | Effect |\n|---|---|---|---|")
            for (i, j, tt, eff), p in zip(rows, holm(ps)):
                out.append(f"| {CONDS[i]} vs {CONDS[j]} | {tt} | {fmt_p(p)} | {eff} |")
    else:
        chi, p = stats.friedmanchisquare(*[y[:, j] for j in range(3)])
        w = chi / (n * 2)
        out.append(f"\nFriedman: χ²(2) = {chi:.2f}, p {fmt_p(p)}, Kendall's W = {w:.3f} → {verdict(p)}.")
        if p < ALPHA:
            ps, rows = [], []
            for i, j in pairs:
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", RuntimeWarning)   # all-zero differences
                        res = stats.wilcoxon(y[:, i], y[:, j])
                    ps.append(res.pvalue)
                    rows.append((i, j, f"W = {res.statistic:.1f}", f"r_rb = {rank_biserial(y[:, i], y[:, j]):.2f}"))
                except ValueError:
                    ps.append(1.0)
                    rows.append((i, j, "all differences zero", "r_rb = 0"))
            out.append("\n| Pair | Test | p (Holm) | Effect |\n|---|---|---|---|")
            for (i, j, tt, eff), pp in zip(rows, holm(ps)):
                out.append(f"| {CONDS[i]} vs {CONDS[j]} | Wilcoxon {tt} | {fmt_p(pp)} | {eff} |")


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
            if len(mats) < 10:   # α from a handful of answers swings widely; do not read it either way
                note = " (n < 10: not interpretable)"
            else:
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
               "Resolve disagreements by discussion, then analyse the agreed score.")


def order_section(rows, out):
    out.append("\n## 4. Order / learning-effect check\n")
    by_pos = defaultdict(dict)
    for (p, c), v in rows.items():
        if "position" in v:
            by_pos[p][v["position"]] = v["time_s"]
    y = np.array([[d[i] for i in (1, 2, 3)] for d in by_pos.values() if all(i in d for i in (1, 2, 3))], dtype=float)
    if len(y) < 3:
        out.append("Not enough complete participants.")
        return
    chi, p = stats.friedmanchisquare(*[y[:, j] for j in range(3)])
    out.append(f"Time to fix by task position (1st/2nd/3rd): medians {np.median(y, 0).round(0).tolist()} s; "
               f"Friedman χ²(2) = {chi:.2f}, p {fmt_p(p)}. The tasks always run in the order T1, T2, T3, so position "
               "and task are the same here: a significant result can come from task difficulty or from practice/"
               "fatigue, and this check cannot tell them apart. Counterbalancing spreads both evenly over the "
               "conditions; mention the result in the report.")


def power_table():
    lines = ["A-priori power, one-way RM-ANOVA, 3 conditions, α = .05, correlation between repeated measures ρ = .5, ε = 1",
             "(same model as G*Power 3: 'ANOVA: repeated measures, within factors')", "",
             "| n | f = .25 (medium) | f = .40 (large) |", "|---|---|---|"]
    for n in (18, 20, 24, 28, 30, 36):
        lines.append(f"| {n} | {rm_power(n, 0.25):.2f} | {rm_power(n, 0.40):.2f} |")
    need = next(n for n in range(6, 200) if rm_power(n, 0.25) >= 0.80)
    lines.append(f"\nSmallest n with power ≥ .80 for f = .25: **{need}**.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log", nargs="*", type=Path)
    ap.add_argument("--exclude", default="", help="comma-separated participant IDs to leave out")
    ap.add_argument("--rubric", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--power", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")   # Windows consoles default to a legacy code page
    if args.power:
        print(power_table())
        return
    if not args.log:
        ap.error("give a log file, or --power")
    recs, info = load_records(args.log)
    excluded = sorted({x.strip() for x in args.exclude.split(",") if x.strip()})
    unknown = [x for x in excluded if x not in {str(r.get("pid")) for r in recs}]
    recs = [r for r in recs if str(r.get("pid")) not in excluded]
    rows = build_table(recs)
    pids = sorted({p for p, _ in rows})
    names = info["files"]
    src = ", ".join(f"`{n}`" for n in names[:5]) + (f" (+{len(names) - 5} more)" if len(names) > 5 else "")
    out = [f"# Study analysis\n\nSource: {src} · participants with data: {len(pids)}"]
    if unknown:
        out.append(f"\n> ⚠ --exclude names IDs that are not in the log: {', '.join(unknown)}. Check for typos.")
    scale_ids = {json.dumps(v.get("scales"), sort_keys=True) for v in rows.values() if v.get("scales")}
    if len(scale_ids) > 1:
        out.append("\n> ⚠ The log mixes questionnaire versions: " + " | ".join(sorted(scale_ids)) + ". Analyse each version separately.")
    if any(str(p).startswith("SYN") for p in pids):
        out.append("\n> **SYNTHETIC DATA** — pipeline test only. Never report these numbers.")
    hint_source_section(recs, out)
    session_section(recs, info, excluded, out)
    reliability_section(rows, out)
    if args.rubric:
        rubric_section(args.rubric, out)
    out.append("\n## 3. Condition comparisons (H1–H4, protocol §2)")
    for name, key, kind in [("Task success (H1)", "success", "bin"), ("Time to fix, s (H4; unsolved = 600 s)", "time_s", "cont"),
                            ("SUS score (usability)", "sus_score", "cont"), ("Raw TLX mean (workload)", "tlx_mean", "cont"),
                            ("Autonomy support, LCQ-6 mean (H3)", "aut_mean", "cont"),
                            ("Hint requests / views", "hints", "cont")]:
        y, kept, dropped = complete_matrix(rows, key)
        if not len(y):
            out.append(f"\n### {name}\n\nNo complete data.")
            continue
        if dropped:
            out.append(f"\n_{name}: {len(dropped)} participant(s) without all three conditions excluded: {', '.join(dropped)}_")
        (analyze_binary if kind == "bin" else analyze_continuous)(name, y, out)
    order_section(rows, out)
    out.append("\n---\nWrite-up rule: report every pre-registered test, significant or not; discuss significant effects; "
               "for non-significant ones say 'no evidence of a difference', not 'no difference'.")
    text = "\n".join(out)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"Report written to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()

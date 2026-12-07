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
Families: primary measures (H1-H4, SUS, TLX) are tested one by one as before; the supporting app metrics
M1-M5 (docs/APP_METRICS_PLAN.md) form one Holm family over their omnibus p values. Questionnaire-behaviour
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
# Turn the command-line paths into a list of log files: a folder stands for every .json / .jsonl
# file inside it (sorted by name), a file stands for itself.
def log_files(paths: list) -> list:
    files = []
    for p in paths:
        if p.is_dir():
            files += sorted(q for q in p.iterdir() if q.suffix in (".json", ".jsonl"))
        else:
            files.append(p)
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
        # The browser export is one JSON array; the relay log (.jsonl) is one JSON record per line.
        if text.startswith("["):
            raw = json.loads(text)
        else:
            raw = [json.loads(line) for line in text.splitlines() if line.strip()]
        for r in raw:
            # Keep only log records from study mode (records from the Free demo mode are not analysed).
            if not isinstance(r, dict) or r.get("type") != "log" or r.get("mode") != "study":
                continue
            total += 1
            # Fingerprint of the record without "t": the same event from the export and from the relay
            # log gives the same fingerprint, so it is kept only the first time it is seen.
            key = json.dumps({k: v for k, v in r.items() if k != "t"}, sort_keys=True, ensure_ascii=False)
            if key not in seen:
                seen.add(key)
                recs.append(r)
    # Files can be given in any order, so after merging several files put the records back in time
    # order (only if every record has an app time "ts" to sort on).
    if len(files) > 1 and all(r.get("ts") for r in recs):
        recs.sort(key=lambda r: r["ts"])   # ISO 8601 UTC strings sort in time order; the sort is stable
    return recs, {"files": [f.name for f in files], "records": total, "duplicates": total - len(recs)}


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
                "copied_from_help_chars", "invalid_actions", "pause_ratio", "deletion_ratio"]
        out.update({k: None for k in keys})
        return out
    out.update(success=float(np.mean([p["solved"] for p in per])),
               time_s=float(sum(p["time"] for p in per)),
               hints=sum(p["hints"] for p in per))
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
    for r in recs:
        pid, cond = r.get("pid"), r.get("cond")
        # A new session_start begins a new run for this ID, so its block positions (1st, 2nd, 3rd) restart.
        if r.get("ev") == "session_start":
            block_order[pid] = []   # a restarted session counts block positions again (flagged in section 0b)
        if cond not in CONDS:
            continue
        key = (pid, cond)
        if r["ev"] == "task_end":
            tasks[key].append(r)
            if cond not in block_order[pid]:
                block_order[pid].append(cond)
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
        # Block position = when this condition came in the session (1, 2 or 3), used for the order effect.
        order = block_order[key[0]]   # blocks of the last session of this ID; None if that session never ran this block
        rows[key].update(block_measures(ts), position=order.index(key[1]) + 1 if key[1] in order else None)
    return rows


def hint_source_section(recs: list, out: list) -> None:
    """Data check: every measured hint must come from the SAME reviewed frozen ladder version.

    Live LLM hints differ between participants (and can exceed their level), so a session that used
    them is not comparable with the others. Logs from before the frozen-ladder mode have no "source"
    field; their hints count as live unless the model is "canned".
    """
    out.append("\n## 0. Data check: hint source\n")
    # Hints shown in the measured conditions A/B/C (practice hints and hint records marked with an error do not count).
    shown = [r for r in recs if r.get("ev") == "hint_shown" and r.get("cond") in CONDS and not r.get("error")]
    if not shown:
        out.append("No measured hints in the log.")
        return

    def source(r):   # "frozen", "canned" or "live"; old logs have no "source" field
        return r.get("source") or ("canned" if r.get("model") == "canned" else "live")

    # Table: which participants saw hints from which source and ladder version / model.
    by_label = defaultdict(set)
    for r in shown:
        by_label[f"{source(r)} · {r.get('model') or '?'}"].add(r.get("pid"))
    out.append("| Hint source · version/model | Participants | IDs |\n|---|---|---|")
    for label, pids in sorted(by_label.items()):
        out.append(f"| {label} | {len(pids)} | {', '.join(sorted(map(str, pids)))} |")
    # The four problems that break "everyone read the same hints":
    #  live            = hints written by the LLM during the session (different text for every participant)
    #  frozen_versions = more than one frozen ladder version was used across participants
    #  unreviewed      = the session started while some ladders were not reviewed yet
    #  failed          = the app could not show a hint at least once (hint_unavailable)
    # (the model check also keeps a record tagged "live" whose model is "canned" out of the live list)
    live = sorted({str(r.get("pid")) for r in shown if source(r) == "live" and r.get("model") != "canned"})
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


def _runs(seq: list) -> str:
    """Condition order of a run: consecutive repeats collapsed (AAA BBB CCC -> ABC)."""
    return "".join(c for i, c in enumerate(seq) if i == 0 or seq[i - 1] != c)


def session_section(recs: list, info: dict, excluded: list, out: list) -> None:
    """Data check: one complete study session per participant ID, run in its planned order.

    Study v3: practice, then 3 blocks; a block is complete with TASKS_PER_BLOCK task_end records and one
    questionnaire (the app logs it at the block's last task). The expected number of task ends per condition
    comes from the plan in session_start (one entry per task, practice = cond "P"), so logs from before v3
    (one task per condition, plan without "block") are checked against their own plan.
    Nothing is dropped here: repeated sessions, shared IDs and incomplete sessions are listed so the
    researcher can apply the exclusion rule (protocol §4) with --exclude and re-run.
    """
    out.append("\n## 0b. Data check: sessions\n")
    out.append(f"Input: {len(info['files'])} file(s), {info['records']} study records, "
               f"{info['duplicates']} duplicate(s) counted once.")
    if excluded:
        out.append(f"\nExcluded with --exclude (decided before the analysis): **{', '.join(excluded)}**.")

    # Pass 1: walk the log once and collect, per participant ID, how many sessions were started, how many
    # task ends and questionnaires each condition got, the plan of the last session and what it actually ran.
    per = defaultdict(lambda: {"records": 0, "starts": 0, "quest": defaultdict(int), "done": defaultdict(int),
                               "run": [], "plan": None, "legacy": False})
    for r in recs:
        d, ev, cond = per[r.get("pid")], r.get("ev"), r.get("cond")
        d["records"] += 1
        if ev == "session_start":
            d["starts"] += 1
            d["run"] = []   # task ends of the latest session of this ID, in order
            steps = [s for s in (r.get("plan") or []) if isinstance(s, dict) and s.get("cond") in CONDS]
            d["plan"] = [(s.get("task"), s["cond"]) for s in steps] or None
            d["legacy"] = bool(steps) and not any("block" in s for s in steps)
        elif ev == "task_end" and cond in CONDS:
            d["done"][cond] += 1
            d["run"].append((r.get("task"), cond))
        elif ev == "questionnaire" and cond in CONDS:
            d["quest"][cond] += 1
    repeated, incomplete, off_plan, off_tasks, legacy, orders = [], [], [], [], [], defaultdict(list)
    # Before a session starts the app tags its records with the default ID and mode (P01, study):
    # an ID without a session start is not a participant.
    stray = {str(p): d["records"] for p, d in per.items() if not d["starts"]}

    # Pass 2: check each real participant (an ID with at least one session_start).
    for pid in sorted((p for p in per if per[p]["starts"]), key=str):
        d = per[pid]
        run, plan = d["run"], d["plan"]
        # How many task ends each condition should have: counted from the session's own plan
        # (3 per condition in Study v3, 1 in older logs); TASKS_PER_BLOCK if there is no plan.
        planned = [c for _, c in plan] if plan else None
        expect = {c: planned.count(c) if planned else TASKS_PER_BLOCK for c in CONDS}
        if d["legacy"]:
            legacy.append(str(pid))
        # Repeated: the ID started more than once, or has more task ends / questionnaires than one session gives
        # (a restart after a crash, or two people run under the same ID).
        if d["starts"] > 1 or any(d["done"][c] > expect[c] for c in CONDS) or any(d["quest"][c] > 1 for c in CONDS):
            done = ", ".join(f"{c} {d['done'][c]}" for c in CONDS)
            quest = ", ".join(f"{c} {d['quest'][c]}" for c in CONDS)
            repeated.append(f"{pid} ({d['starts']} session starts, task ends per condition {done}, questionnaires {quest})")
        # Incomplete: a block is complete with all its planned task ends and one questionnaire.
        miss = []
        for c in CONDS:
            parts = []
            if d["done"][c] < expect[c]:
                parts.append(f"{d['done'][c]} of {expect[c]} task ends")
            if not d["quest"][c]:
                parts.append("no questionnaire")
            if parts:
                miss.append(f"{c}: {', '.join(parts)}")
        if miss:
            incomplete.append(f"{pid} ({'; '.join(miss)})")
        # Off plan: compare what the last session ran with the start of its plan. If the condition order
        # differs it is an order problem; if only the task names differ, a block used the wrong task set.
        ran_conds = [c for _, c in run]
        if plan and run and run != plan[:len(run)]:
            ran_o, plan_o = _runs(ran_conds), _runs(planned)
            if ran_o != plan_o[:len(ran_o)]:
                off_plan.append(f"{pid} (planned {plan_o}, ran {ran_o})")
            else:
                off_tasks.append(f"{pid} (planned {' '.join(t for t, _ in plan[:len(run)])}, ran {' '.join(str(t) for t, _ in run)})")
        # Order table: only sessions that ran all three conditions with all their task ends are counted.
        order = _runs(ran_conds)
        if sorted(order) == CONDS and all(ran_conds.count(c) >= expect[c] for c in CONDS):
            orders[order].append(str(pid))

    # Write the findings. Nothing is dropped here; the researcher decides with --exclude and re-runs.
    if legacy:
        out.append(f"\nPlan without blocks (log from before Study v3, one task per condition): {', '.join(legacy)}. "
                   "Checked against its own plan; the block measures need 3 tasks per condition, so these "
                   "sessions drop out of the task measures.")
    if repeated:
        out.append("\n> ⚠ More than one session (restart or shared ID) for: " + "; ".join(repeated) + ". "
                   f"Until this is resolved, a condition with more than {TASKS_PER_BLOCK} task ends is left out of the "
                   "task measures, the questionnaire measures use the last questionnaire of each condition (which "
                   "can come from another run or another person), and block positions come from the last session. "
                   "Decide from the session notes (technical failure rule, protocol §4): --exclude drops the whole "
                   "ID; to keep one run, delete the other run's records from the log file.")
    if incomplete:
        out.append("\n> ⚠ Incomplete sessions (left out of the measures they miss, listwise): " + "; ".join(incomplete) + ".")
    if off_plan:
        out.append("\n> ⚠ Condition order differs from the session plan: " + "; ".join(off_plan) + ".")
    if off_tasks:
        out.append("\n> ⚠ Tasks differ from the session plan (block k must use task set k): " + "; ".join(off_tasks) + ".")
    if orders:
        counts = [len(v) for v in orders.values()]
        out.append("\n| Condition order (block 1 2 3) | Participants | IDs |\n|---|---|---|")
        for o in sorted(orders):
            out.append(f"| {' '.join(o)} | {len(orders[o])} | {', '.join(orders[o])} |")
        # Counterbalancing: with 6+ complete sessions every one of the 6 orders should be used and the
        # counts may differ by at most 1 (e.g. 26 participants -> 5 or 4 each). Fewer than 6: too early to judge.
        if sum(counts) >= 6 and (len(orders) < 6 or max(counts) - min(counts) > 1):
            out.append(f"\n> ⚠ Orders are not balanced ({len(orders)} of 6 orders used, {min(counts)}–{max(counts)} "
                       "participants each). With 30 participants each order should appear 5 times.")
    if stray:
        out.append("\nRecords outside any study session (logged before a session started; not analysed): "
                   + ", ".join(f"{p} {n}" for p, n in sorted(stray.items())) + ".")
    if not (repeated or incomplete or off_plan or off_tasks):
        out.append("\nOne complete session per participant, in the planned order. ✓")


def load_rubric(path) -> dict:
    """(pid, task) -> score used in the analysis: 'agreed' if the column is filled, else the raters' mean."""
    scores = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            agreed = (r.get("agreed") or "").strip()
            scores[(r["pid"], r["task"])] = float(agreed) if agreed else (int(r["rater1"]) + int(r["rater2"])) / 2
    return scores


def add_rubric(rows: dict, scores: dict):
    """H2 score per block = mean rubric score of the block's 3 tasks (None if any is missing)."""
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


def rank_biserial(a, b):
    d = np.asarray(a) - np.asarray(b)
    d = d[d != 0]
    if not len(d):
        return 0.0
    r = stats.rankdata(np.abs(d))
    return (r[d > 0].sum() - r[d < 0].sum()) / r.sum()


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
        if res["parametric"]:
            t, p = stats.ttest_rel(y[:, i], y[:, j])
            d = y[:, i] - y[:, j]
            dz = d.mean() / d.std(ddof=1) if d.std(ddof=1) > 0 else float("nan")
            rows.append((i, j, f"t({n - 1}) = {t:.2f}", f"d = {cohen_d_av(y[:, i], y[:, j]):.2f}, d_z = {dz:.2f}"))
        else:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)   # all-zero differences
                    w = stats.wilcoxon(y[:, i], y[:, j])
                p = w.pvalue
                rows.append((i, j, f"Wilcoxon W = {w.statistic:.1f}", f"r_rb = {rank_biserial(y[:, i], y[:, j]):.2f}"))
            except ValueError:
                p = 1.0
                rows.append((i, j, "all differences zero", "r_rb = 0"))
        ps.append(p)
    out = ["\n| Pair | Test | p (Holm) | | Effect |", "|---|---|---|---|---|"]
    for (i, j, tt, eff), pa in zip(rows, holm(ps)):
        out.append(f"| {CONDS[i]} vs {CONDS[j]} | {tt} | {fmt_p(pa)} | {stars(pa)} | {eff} |")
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
           ("Explain-the-bug rubric, mean of 3 tasks, 0–2 (H2)", "rubric", False),
           ("Autonomy support, LCQ-6 mean (H3)", "aut_mean", False),
           ("Time to fix, s, sum of 3 tasks; unsolved = the task's cap (H4)", "time_s", True),
           ("SUS score (usability, secondary)", "sus_score", False),
           ("Raw TLX mean (workload, secondary)", "tlx_mean", False)]
SUPPORTING = [("M1 · time to first help, s (mean of 3 tasks; no help = cap) [H3]", "first_help_s", True),
              ("M2 · edited runs after help (sum) [H2, H3]", "edited_runs_after_help", False),
              ("M3 · characters pasted into the editor (sum) [H2, H3]", "pasted_chars", False),
              ("M3 · characters copied from the help panel (sum) [H2, H3]", "copied_from_help_chars", False),
              ("M4 · pause ratio, gaps ≥ 10 s / time on task [workload]", "pause_ratio", False),
              ("M4 · deletion ratio, deleted / inserted characters [workload]", "deletion_ratio", False),
              ("M5 · actions the interface refused (sum) [usability]", "invalid_actions", False)]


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
    out.append("\n## 3b. Supporting metrics: app-logged behaviour (M1–M5, docs/APP_METRICS_PLAN.md)\n")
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
            out.append(f"\n### {name}\n\nNo complete data (logs from before 1 Dec 2026 have no app metrics).")
            continue
        if dropped:
            out.append(f"\n_{name}: {len(dropped)} participant(s) excluded (missing a block): {', '.join(dropped)}_")
        analyze_continuous(name, y, out, log_ok, res=res, p_family=adj.get(name))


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
    # Merge all given files / folders into one list of study records (duplicates counted once).
    recs, info = load_records(args.log)
    # --exclude: drop the listed IDs (pilots, failures; decided before the analysis) and remember any ID
    # that is not in the log at all, which is usually a typo.
    excluded = sorted({x.strip() for x in args.exclude.split(",") if x.strip()})
    ids_in_log = {str(r.get("pid")) for r in recs}
    unknown = [x for x in excluded if x not in ids_in_log]
    recs = [r for r in recs if str(r.get("pid")) not in excluded]
    rows = build_table(recs)
    if args.rubric:
        add_rubric(rows, load_rubric(args.rubric))
    pids = sorted({p for p, _ in rows})
    # Report header: name the input files (the first 5, then how many more).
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
    bad = [f"{p}/{c} ({v['n_tasks']} tasks)" for (p, c), v in sorted(rows.items()) if v.get("n_tasks", TASKS_PER_BLOCK) != TASKS_PER_BLOCK]
    if bad:
        out.append(f"\n> ⚠ Blocks without exactly {TASKS_PER_BLOCK} tasks are left out of the task measures: {', '.join(bad)}")
    # Data checks first (sections 0 and 0b): is the log fit to analyse at all?
    hint_source_section(recs, out)
    session_section(recs, info, excluded, out)
    reliability_section(rows, out)
    if args.rubric:
        rubric_section(args.rubric, out)
    comparisons(rows, out)
    order_section(rows, out)
    rmcorr_section(rows, out)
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

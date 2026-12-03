"""Generate a SYNTHETIC study log in the app's export format, to test analysis/analyze.py.

    python analysis/make_synthetic_log.py 24 --rubric analysis/synthetic_rubric.csv > analysis/synthetic_log.json
    python analysis/analyze.py analysis/synthetic_log.json --rubric analysis/synthetic_rubric.csv

Design as in the app (2026-12-01): practice, then 3 blocks; block b = task set SETS[b] (easy, medium, hard)
in condition ORDERS[(k - 1) % 6][b]. Each task_end carries the M1–M5 fields of docs/APP_METRICS_PLAN.md.
Like the app, every record has an ISO "ts", each session starts with a session_start holding the plan
(planFor in demo/app.html) and the frozen ladder version, and every hint level shown is a hint_shown
record from the frozen ladders.
Participant IDs start with "SYN" and the report is stamped as synthetic.
These numbers are invented: never put them in a slide or the report.
"""

import argparse
import csv
import json
import sys
from datetime import datetime, timedelta, timezone

import numpy as np

ORDERS = [["A", "B", "C"], ["A", "C", "B"], ["B", "A", "C"], ["B", "C", "A"], ["C", "A", "B"], ["C", "B", "A"]]
SETS = [["T5", "T1", "T3"], ["T6", "T2", "T8"], ["T7", "T4", "T9"]]
DIFFS = ["easy", "medium", "hard"]
CAP = {"easy": 300, "medium": 420, "hard": 600}
# difficulty: change in solve probability, factor on solve time
DIFF = {"easy": dict(dp=0.12, tf=0.45), "medium": dict(dp=0.0, tf=0.75), "hard": dict(dp=-0.25, tf=1.2)}
# condition effects (invented, in the directions of the hypotheses and the metrics plan)
EFFECT = {"A": dict(p=0.90, t=260, aut=4.0, sus=72, tlx=45, rubric=0.8, help_frac=0.25, edited=0.6, paste=0.75,
                    del_ratio=0.20, pause=0.15, invalid=0.4),
          "B": dict(p=0.55, t=470, aut=4.6, sus=60, tlx=62, rubric=1.1, help_frac=0.35, edited=2.0, paste=0.05,
                    del_ratio=0.45, pause=0.35, invalid=0.9),
          "C": dict(p=0.80, t=360, aut=5.2, sus=70, tlx=50, rubric=1.4, help_frac=0.50, edited=3.0, paste=0.20,
                    del_ratio=0.30, pause=0.25, invalid=0.5)}
LADDERS = "SYN-ladders"   # frozen ladder version written into session_start and the hint records
T0 = datetime(2026, 12, 7, 9, tzinfo=timezone.utc)   # time of the first record; then 10 s per record
TLX_NAMES = ["Mental demand", "Physical demand", "Temporal demand", "Performance", "Effort", "Frustration"]


def make_task(rng, base, cond, task, diff, skill, block):
    e, d, cap = EFFECT[cond], DIFF[diff], CAP[diff]
    solved = rng.random() < min(0.98, max(0.03, e["p"] + d["dp"] + 0.08 * skill))
    secs = int(np.clip(rng.normal(e["t"] * d["tf"] - 30 * skill - 10 * block, 45), 20, cap - 1)) if solved else cap
    if cond == "A":
        levels = [4] if rng.random() < 0.8 else []
    elif cond == "B":
        levels = [2] if rng.random() < 0.7 else []
    else:
        levels = list(range(1, int(rng.integers(0, 5)) + 1))
    helped = bool(levels)
    first_help = round(float(np.clip(rng.normal(e["help_frac"], 0.1), 0.02, 0.95) * secs), 1) if helped else cap
    source = ("offer" if rng.random() < 0.4 else "self") if (helped and cond == "C") else ("self" if helped else "none")
    typed = int(max(5, rng.normal(140, 40)))
    pasted = int(rng.normal(150, 30)) if helped and rng.random() < e["paste"] else 0
    copied = pasted + (int(rng.integers(0, 40)) if helped else 0)
    deleted = int(np.clip(rng.normal(e["del_ratio"], 0.08), 0.02, 0.95) * (typed + pasted))
    pause = round(float(np.clip(rng.normal(e["pause"], 0.08), 0, 0.9) * secs), 1)
    return {**base, "ev": "task_end", "task": task, "difficulty": diff, "cap_s": cap,
            "outcome": "solved" if solved else "timeout", "seconds": secs, "hint_levels": levels,
            "first_help_s": first_help, "first_help_source": source,
            "edited_runs_after_help": int(rng.poisson(e["edited"])) if helped else 0,
            "pasted_chars": pasted, "copied_from_help_chars": copied, "typed_chars": typed, "deleted_chars": deleted,
            "pause_s": pause, "invalid_actions": int(rng.poisson(e["invalid"]))}


def main(n=24, seed=7, rubric_path=None):
    rng = np.random.default_rng(seed)
    recs, rubric = [], []
    for k in range(1, n + 1):
        pid = f"SYN{k:02d}"
        skill = rng.normal(0, 1)
        # session_start as the app writes it: the plan (practice, then block b = task set b in condition order[b])
        # and the frozen ladder version every hint will come from.
        order = ORDERS[(k - 1) % 6]
        plan = [{"task": "T0", "cond": "P", "practice": True}] + \
               [{"task": t, "cond": order[b], "block": b + 1} for b, tasks in enumerate(SETS) for t in tasks]
        recs.append(dict(type="log", pid=pid, mode="study", task=None, cond="C", ev="session_start", plan=plan,
                         hint_source="frozen", ladders=LADDERS, ladders_unreviewed=[]))
        recs.append(dict(type="log", pid=pid, mode="study", task=None, cond="P", ev="background",
                         courses=["IF100"], python_months=int(rng.integers(3, 18)), ai_use="sometimes",
                         age=int(rng.integers(18, 24))))
        recs.append(dict(type="log", pid=pid, mode="study", task="T0", cond="P", ev="task_end", outcome="solved",
                         seconds=120, hint_levels=[]))   # practice: not analysed
        for block, (cond, tasks) in enumerate(zip(ORDERS[(k - 1) % 6], SETS)):
            base = dict(type="log", pid=pid, mode="study", cond=cond)
            for task, diff in zip(tasks, DIFFS):
                # one hint_shown record per hint level used, all from the frozen ladders, before the task_end
                t_end = make_task(rng, base, cond, task, diff, skill, block)
                recs += [{**base, "task": task, "ev": "hint_shown", "level": lv, "source": "frozen",
                          "model": "frozen:" + LADDERS} for lv in t_end["hint_levels"]]
                recs.append(t_end)
                recs.append({**base, "task": task, "ev": "explanation", "explanation": "synthetic"})
                true = int(np.clip(round(EFFECT[cond]["rubric"] + 0.3 * skill + rng.normal(0, 0.6)), 0, 2))
                other = true if rng.random() < 0.85 else int(np.clip(true + rng.choice([-1, 1]), 0, 2))
                rubric.append(dict(pid=pid, task=task, rater1=true, rater2=other))
            e = EFFECT[cond]
            trait = rng.normal(0, 0.6)
            aut = [int(np.clip(round(e["aut"] + trait + rng.normal(0, 0.7)), 1, 7)) for _ in range(6)]   # LCQ-6
            # SUS: positive items high when usable, negative items low (consistent responder + noise)
            u = (e["sus"] - 50) / 25 + rng.normal(0, 0.5)
            sus = [int(np.clip(round(3 + (u if i % 2 == 0 else -u) + rng.normal(0, 0.6)), 1, 5)) for i in range(10)]
            sus_score = sum(x - 1 if i % 2 == 0 else 5 - x for i, x in enumerate(sus)) * 2.5
            w = rng.normal(0, 10)
            tlx = {name: int(np.clip(round((e["tlx"] + w + rng.normal(0, 12)) / 5) * 5, 0, 100)) for name in TLX_NAMES}
            recs.append({**base, "task": tasks[-1], "ev": "questionnaire", "block": block + 1, "tasks": tasks,
                         "autonomy": aut, "sus": sus, "sus_score": sus_score, "tlx_raw": tlx,
                         "tlx_mean": round(sum(tlx.values()) / 6, 1),
                         "scales": {"autonomy": "LCQ-6-adapted", "version": "2026-12-01"}})
    # Time stamps last: record i gets T0 + 10 s * i, so the log is in time order like a real export.
    for i, r in enumerate(recs):   # the app writes an ISO time on every record (unique, in log order)
        r["ts"] = (T0 + timedelta(seconds=10 * i)).isoformat().replace("+00:00", "Z")
    json.dump(recs, sys.stdout, indent=1)
    if rubric_path:
        with open(rubric_path, "w", newline="", encoding="utf-8") as f:
            wr = csv.DictWriter(f, fieldnames=["pid", "task", "rater1", "rater2"])
            wr.writeheader()
            wr.writerows(rubric)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("n", nargs="?", type=int, default=24)
    ap.add_argument("--rubric", help="also write a synthetic two-rater rubric CSV here")
    a = ap.parse_args()
    main(a.n, rubric_path=a.rubric)

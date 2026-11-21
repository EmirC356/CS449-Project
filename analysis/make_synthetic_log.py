"""Generate a SYNTHETIC study log in the app's export format, to test analysis/analyze.py.

    python analysis/make_synthetic_log.py 24 > analysis/synthetic_log.json
    python analysis/analyze.py analysis/synthetic_log.json

Participant IDs start with "SYN" and the report is stamped as synthetic.
These numbers are invented: never put them in a slide or the report.
"""

import json
import sys

import numpy as np

ORDERS = [["A", "B", "C"], ["A", "C", "B"], ["B", "A", "C"], ["B", "C", "A"], ["C", "A", "B"], ["C", "B", "A"]]
TASKS = ["T1", "T2", "T3"]
LADDERS = "SYN-ladders"   # frozen ladder version written into the synthetic hint records
EFFECT = {"A": dict(p=0.90, t=260, aut=4.0, sus=72, tlx=45),
          "B": dict(p=0.55, t=470, aut=4.6, sus=60, tlx=62),
          "C": dict(p=0.80, t=360, aut=5.2, sus=70, tlx=50)}


def main(n=24, seed=7):
    rng = np.random.default_rng(seed)
    recs = []
    for k in range(1, n + 1):
        pid = f"SYN{k:02d}"
        skill = rng.normal(0, 1)
        for pos, (task, cond) in enumerate(zip(TASKS, ORDERS[(k - 1) % 6])):
            e = EFFECT[cond]
            solved = rng.random() < min(0.98, max(0.05, e["p"] + 0.08 * skill))
            secs = int(np.clip(rng.normal(e["t"] - 40 * skill - 20 * pos, 90), 60, 599)) if solved else 600
            base = dict(type="log", pid=pid, mode="study", task=task, cond=cond)
            if pos == 0:
                recs.append({**base, "ev": "session_start", "hint_source": "frozen", "ladders": LADDERS, "ladders_unreviewed": []})
            levels = list(range(1, int(rng.integers(0, 5)) + 1)) if cond == "C" else [4 if cond == "A" else 2]
            recs += [{**base, "ev": "hint_shown", "level": lv, "source": "frozen", "model": "frozen:" + LADDERS} for lv in levels]
            recs.append({**base, "ev": "task_end", "outcome": "solved" if solved else "timeout", "seconds": secs,
                         "hint_levels": levels})
            trait = rng.normal(0, 0.6)
            aut = [int(np.clip(round(e["aut"] + trait + rng.normal(0, 0.7)), 1, 7)) for _ in range(6)]   # LCQ-6
            # SUS: positive items high when usable, negative items low (consistent responder + noise)
            u = (e["sus"] - 50) / 25 + rng.normal(0, 0.5)
            sus = [int(np.clip(round(3 + (u if i % 2 == 0 else -u) + rng.normal(0, 0.6)), 1, 5)) for i in range(10)]
            sus_score = sum(x - 1 if i % 2 == 0 else 5 - x for i, x in enumerate(sus)) * 2.5
            w = rng.normal(0, 10)
            tlx = {name: int(np.clip(round((e["tlx"] + w + rng.normal(0, 12)) / 5) * 5, 0, 100))
                   for name in ["Mental demand", "Physical demand", "Temporal demand", "Performance", "Effort", "Frustration"]}
            recs.append({**base, "ev": "questionnaire", "explanation": "synthetic", "autonomy": aut, "sus": sus,
                         "sus_score": sus_score, "tlx_raw": tlx, "scales": {"autonomy": "LCQ-6-adapted", "version": "2026-11-19"}})
    json.dump(recs, sys.stdout, indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 24)

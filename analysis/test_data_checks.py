"""Check that analyze.py's data checks (sections 0 and 0b) catch broken study logs.

    python analysis/test_data_checks.py

Builds a clean synthetic log, then one broken copy per problem we expect in the real study
(browser export + relay log of the same events, a restarted session, two people on one ID,
a pilot to exclude, an unfinished session, a session that ran off its plan, unbalanced orders)
and checks that each one is reported. Synthetic data only; nothing is written to the repo.
"""

import json
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYZE = HERE / "analyze.py"
ORDERS = ["ABC", "ACB", "BAC", "BCA", "CAB", "CBA"]
fails = 0


def check(ok: bool, what: str) -> None:
    global fails
    fails += not ok
    print(("ok    " if ok else "FAIL  ") + what)


def synthetic(n: int) -> list:
    r = subprocess.run([sys.executable, str(HERE / "make_synthetic_log.py"), str(n)], capture_output=True, text=True, check=True)
    recs = json.loads(r.stdout)
    t0 = datetime(2026, 12, 7, 9, tzinfo=timezone.utc)
    for i, rec in enumerate(recs):   # the app writes an ISO time on every record
        rec["ts"] = (t0 + timedelta(seconds=10 * i)).isoformat().replace("+00:00", "Z")
        if rec["ev"] == "session_start":
            k = int(rec["pid"][3:])
            rec["plan"] = [{"task": "T0", "cond": "P", "practice": True}] + \
                          [{"task": t, "cond": c} for t, c in zip(["T1", "T2", "T3"], ORDERS[(k - 1) % 6])]
    return recs


def session_of(recs: list, pid: str) -> list:
    return [dict(r) for r in recs if r["pid"] == pid]


def run(tmp: Path, *files_and_args) -> str:
    args = [str(a) for a in files_and_args]
    r = subprocess.run([sys.executable, str(ANALYZE), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr)
    return r.stdout


def write(tmp: Path, name: str, recs: list, jsonl: bool = False) -> Path:
    p = tmp / name
    p.write_text("\n".join(json.dumps(r) for r in recs) if jsonl else json.dumps(recs), encoding="utf-8")
    return p


def body(report: str) -> str:
    """The report from section 1 on (the statistics), to compare runs."""
    return report[report.index("## 1."):]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    base = synthetic(30)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        clean = run(tmp, write(tmp, "clean.json", base))
        check("One complete session per participant, in the planned order. ✓" in clean, "clean log passes the session check")
        check("Orders are not balanced" not in clean and "| A B C | 5 |" in clean, "30 participants: each order 5 times")

        # 1. browser export + relay log (same events, relay adds "t"), and a second, cumulative export
        relay = [{**r, "t": 1765098000.0 + i} for i, r in enumerate(base)]
        rep = run(tmp, write(tmp, "export_1.json", base[:150]), write(tmp, "export_2.json", base),
                  write(tmp, "events.jsonl", relay, jsonl=True))
        check(f"{len(base) + 150} duplicate(s) counted once" in rep, "export + cumulative export + relay log: duplicates counted once")
        check(body(rep) == body(clean), "merged files give the same statistics as the clean log")
        folder = tmp / "logs"
        folder.mkdir()
        write(folder, "a.json", base[:200])
        write(folder, "b.jsonl", relay[150:], jsonl=True)
        check(body(run(tmp, folder)) == body(clean), "a folder of overlapping files gives the same statistics")

        # 2. restarted session: SYN05 crashed after its first task and started again
        first = session_of(base, "SYN05")
        cut = next(i for i, r in enumerate(first) if r["ev"] == "questionnaire") + 1
        rerun = [{**r, "ts": r["ts"].replace("2026-12-07", "2026-12-08")} for r in first]
        rep = run(tmp, write(tmp, "restart.json", [r for r in base if r["pid"] != "SYN05"] + first[:cut] + rerun))
        check("More than one session (restart or shared ID) for: SYN05 (2 session starts" in rep, "restarted session is flagged")
        check("| A B C | 5 |" in rep and "Orders are not balanced" not in rep, "restart: order check uses the last run")

        # 3. two people run as the same ID (the default P01)
        other = [{**r, "pid": "SYN01", "ts": r["ts"].replace("2026-12-07", "2026-12-09")} for r in session_of(base, "SYN02")]
        rep = run(tmp, write(tmp, "shared.json", base + other))
        check("More than one session (restart or shared ID) for: SYN01" in rep, "two people on one ID are flagged")
        check("Condition order differs from the session plan" not in rep, "shared ID: each run is checked against its own plan")

        # 4. exclusions: a pilot with a typo in a second ID
        rep = run(tmp, write(tmp, "clean.json", base), "--exclude", "SYN03,SYN3")
        check("Excluded with --exclude (decided before the analysis): **SYN03, SYN3**" in rep, "excluded IDs are listed")
        check("participants with data: 29" in rep, "excluded participant is left out of the analysis")
        check("not in the log: SYN3" in rep, "an --exclude ID that is not in the log is reported")
        check("SYN03" not in rep.split("## 1.")[1], "excluded participant appears nowhere in the results")

        # 5. unfinished session: SYN07 has no questionnaire for its last task
        last_q = max(i for i, r in enumerate(base) if r["pid"] == "SYN07" and r["ev"] == "questionnaire")
        rep = run(tmp, write(tmp, "unfinished.json", base[:last_q] + base[last_q + 1:]))
        check("Incomplete sessions (left out of the measures they miss, listwise): SYN07 (no task end or questionnaire for C)" in rep,
              "unfinished session is flagged")

        # 6. a session that ran a different condition order than its plan
        swapped = [dict(r) for r in base]
        for r in swapped:
            if r["pid"] == "SYN08" and r["cond"] in "BC":
                r["cond"] = "C" if r["cond"] == "B" else "B"
        rep = run(tmp, write(tmp, "offplan.json", swapped))
        check("Condition order differs from the session plan: SYN08 (planned ACB, ran ABC)" in rep, "off-plan order is flagged")

        # 7. unbalanced orders: only 26 of 30 participants
        rep = run(tmp, write(tmp, "n26.json", [r for r in base if int(r["pid"][3:]) <= 26]))
        check("Orders are not balanced" not in rep and "| C B A | 4 |" in rep, "26 participants: orders off by one are accepted")
        rep = run(tmp, write(tmp, "n24x.json", [r for r in base if int(r["pid"][3:]) % 6 != 0]))
        check("Orders are not balanced (5 of 6 orders used" in rep, "a missing order is flagged")

        # 8. records logged before any session started carry the app's default ID (P01) in study mode
        pre = [{"type": "log", "ev": ev, "ts": "2026-12-07T08:59:00Z", "pid": "P01", "mode": "study", "task": None, "cond": None}
               for ev in ("device_connected", "settings_changed")]
        rep = run(tmp, write(tmp, "pre.json", pre + base))
        check("Records outside any study session (logged before a session started; not analysed): P01 2." in rep
              and "One complete session per participant" in rep and "participants with data: 30" in rep,
              "pre-session records are reported, not counted as a participant")

    print(f"\n{'all checks passed' if not fails else f'{fails} check(s) FAILED'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

"""Check that analyze.py's data checks (sections 0 and 0b) catch broken study logs.

    python analysis/test_data_checks.py

Builds a clean synthetic log of the Study v3 design (practice, then 3 blocks of 3 tasks, one questionnaire
per block), then one broken copy per problem we expect in the real study (browser export + relay log of the
same events, a restarted session, two people on one ID, a pilot to exclude, an unfinished block, a session
that ran off its plan, unbalanced orders, records from before the session, live or mixed hints) and checks
that each one is reported. Synthetic data only; nothing is written to the repo.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYZE = HERE / "analyze.py"
fails = 0


# ----------------------------------------------------------------------------- helpers
# Print one result line ("ok" or "FAIL") and count the failures for the exit code.
def check(ok: bool, what: str) -> None:
    global fails
    fails += not ok
    print(("ok    " if ok else "FAIL  ") + what)


def synthetic(n: int) -> list:
    """make_synthetic_log.py output: session_start with the plan, frozen hints and an ISO ts on every record."""
    r = subprocess.run([sys.executable, str(HERE / "make_synthetic_log.py"), str(n)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


# Copies of one participant's records, so a test can change them without touching the clean log.
def session_of(recs: list, pid: str) -> list:
    return [dict(r) for r in recs if r["pid"] == pid]


# Run analyze.py on the given files / folders / flags, exactly as a user would, and return the report text.
def run(*files_and_args) -> str:
    args = [str(a) for a in files_and_args]
    r = subprocess.run([sys.executable, str(ANALYZE), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stderr)
    return r.stdout


# Save records into a temporary file: a JSON array like the browser export, or one record per line
# (jsonl=True) like the relay log demo/events.jsonl.
def write(folder: Path, name: str, recs: list, jsonl: bool = False) -> Path:
    p = folder / name
    p.write_text("\n".join(json.dumps(r) for r in recs) if jsonl else json.dumps(recs), encoding="utf-8")
    return p


def body(report: str) -> str:
    """The report from section 1 on (the statistics), to compare runs."""
    return report[report.index("## 1."):]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    # The reference: a clean 30-person log. Every broken log below is a changed copy of it.
    base = synthetic(30)
    with tempfile.TemporaryDirectory() as d:   # all test files go to a temp folder that is deleted at the end
        tmp = Path(d)
        # 0. the clean log must pass every data check (otherwise the warnings below would mean nothing)
        clean = run(write(tmp, "clean.json", base))
        check("One complete session per participant, in the planned order. ✓" in clean, "clean log passes the session check")
        check("Orders are not balanced" not in clean and "| A B C | 5 |" in clean and "| C B A | 5 |" in clean,
              "30 participants: each order 5 times")
        check("All measured hints came from one frozen ladder version. ✓" in clean and "frozen · frozen:SYN-ladders | 30 |" in clean,
              "clean log: all hints from one frozen ladder version")
        check("not interpretable" not in clean, "30 participants: α is read normally")

        # 1. browser export + relay log (same events, relay adds "t"), and a second, cumulative export
        #    Expected: each event counted once, and exactly the same statistics as the clean log.
        relay = [{**r, "t": 1765098000.0 + i} for i, r in enumerate(base)]
        rep = run(write(tmp, "export_1.json", base[:150]), write(tmp, "export_2.json", base),
                  write(tmp, "events.jsonl", relay, jsonl=True))
        check(f"{len(base) + 150} duplicate(s) counted once" in rep, "export + cumulative export + relay log: duplicates counted once")
        check(body(rep) == body(clean), "merged files give the same statistics as the clean log")
        # the same when a whole folder is given instead of single files
        folder = tmp / "logs"
        folder.mkdir()
        write(folder, "a.json", base[:400])
        write(folder, "b.jsonl", relay[300:], jsonl=True)
        rep = run(folder)
        check("2 file(s)" in rep and "100 duplicate(s) counted once" in rep and body(rep) == body(clean),
              "a folder of overlapping files gives the same statistics")
        later_first = tmp / "logs_later_first"   # the file with the later events sorts first by name
        later_first.mkdir()
        write(later_first, "a.jsonl", relay[300:], jsonl=True)
        write(later_first, "b.json", base[:400])
        rep = run(later_first)
        check(body(rep) == body(clean) and "One complete session per participant" in rep,
              "files given out of time order are merged in time order")

        # 2. restarted session: SYN05 crashed after its first block and started again the next day
        #    Expected: flagged as a repeated session; the block that now has 6 tasks is not measured.
        first = session_of(base, "SYN05")
        cut = next(i for i, r in enumerate(first) if r["ev"] == "questionnaire") + 1
        rerun = [{**r, "ts": r["ts"].replace("2026-12-07", "2026-12-08")} for r in first]
        rep = run(write(tmp, "restart.json", [r for r in base if r["pid"] != "SYN05"] + first[:cut] + rerun))
        check("More than one session (restart or shared ID) for: SYN05 (2 session starts, task ends per condition A 3, B 3, C 6"
              in rep, "restarted session is flagged")
        check("SYN05/C (6 tasks)" in rep, "restart: the doubled block is left out of the task measures")
        check("| C A B | 5 |" in rep and "Orders are not balanced" not in rep, "restart: order check uses the last run")
        # a second session_start with nothing after it (researcher restarted, then stopped) must not crash
        rep = run(write(tmp, "restart_empty.json", base + [{**first[0], "ts": "2026-12-08T09:00:00Z"}]))
        check("## 1." in rep and "for: SYN05 (2 session starts" in rep, "restart without any task afterwards: flagged, no crash")

        # 3. two people run as the same ID: SYN02's session (order ACB) logged again as SYN01 (order ABC)
        #    Expected: flagged, and each run is compared with its own plan (no false "off plan" warning).
        other = [{**r, "pid": "SYN01", "ts": r["ts"].replace("2026-12-07", "2026-12-09")} for r in session_of(base, "SYN02")]
        rep = run(write(tmp, "shared.json", base + other))
        check("More than one session (restart or shared ID) for: SYN01 (2 session starts, task ends per condition A 6, B 6, C 6, "
              "questionnaires A 2, B 2, C 2)" in rep, "two people on one ID are flagged")
        check("Condition order differs from the session plan" not in rep, "shared ID: each run is checked against its own plan")
        # block positions restart at session_start: the second run's order is used, not a mix of both
        sys.path.insert(0, str(HERE))   # import analyze.py directly to look at its table, not only the report
        import analyze
        rows = analyze.build_table(base + other)
        check([rows[("SYN01", c)].get("position") for c in "ABC"] == [1, 3, 2], "shared ID: block positions come from the last session")

        # 4. exclusions: a pilot with a typo in a second ID
        #    Expected: SYN03 disappears from the results; the typo "SYN3" is reported as not in the log.
        rep = run(write(tmp, "clean.json", base), "--exclude", "SYN03,SYN3")
        check("Excluded with --exclude (decided before the analysis): **SYN03, SYN3**" in rep, "excluded IDs are listed")
        check("participants with data: 29" in rep, "excluded participant is left out of the analysis")
        check("not in the log: SYN3" in rep, "an --exclude ID that is not in the log is reported")
        check("SYN03" not in rep.split("## 1.")[1], "excluded participant appears nowhere in the results")

        # 5. unfinished blocks: SYN07 stopped during the last task of its last block (C);
        #    SYN09 skipped the questionnaire of its middle block (A)
        last_task = max(i for i, r in enumerate(base) if r["pid"] == "SYN07" and r["ev"] == "task_end")
        last_q = max(i for i, r in enumerate(base) if r["pid"] == "SYN07" and r["ev"] == "questionnaire")
        q09 = [i for i, r in enumerate(base) if r["pid"] == "SYN09" and r["ev"] == "questionnaire"][1]
        rep = run(write(tmp, "unfinished.json", [r for i, r in enumerate(base) if i not in (last_task, last_q, q09)]))
        check("Incomplete sessions (left out of the measures they miss, listwise): SYN07 (C: 2 of 3 task ends, no questionnaire); "
              "SYN09 (A: no questionnaire)" in rep, "unfinished block and missing questionnaire are flagged")
        check("| A B C | 4 |" in rep, "an unfinished session is not counted in the order table")

        # 6. a session that ran a different condition order than its plan, and one that used the wrong task sets
        #    SYN08: B and C swapped. SYN10: task sets of blocks 1 and 2 swapped (same conditions, wrong tasks).
        swapped = [dict(r) for r in base]
        sets = {"T5": "T6", "T1": "T2", "T3": "T8", "T6": "T5", "T2": "T1", "T8": "T3"}
        for r in swapped:
            if r["pid"] == "SYN08" and r["cond"] in ("B", "C"):
                r["cond"] = "C" if r["cond"] == "B" else "B"
            if r["pid"] == "SYN10" and r["ev"] != "session_start" and r.get("task") in sets:
                r["task"] = sets[r["task"]]
        rep = run(write(tmp, "offplan.json", swapped))
        check("Condition order differs from the session plan: SYN08 (planned ACB, ran ABC)" in rep, "off-plan condition order is flagged")
        check("Tasks differ from the session plan (block k must use task set k): SYN10 (planned T5 T1 T3 T6 T2 T8 T7 T4 T9, "
              "ran T6 T2 T8 T5 T1 T3 T7 T4 T9)" in rep, "wrong task set in a block is flagged")
        check("planned order. ✓" not in rep, "off-plan sessions fail the session check")

        # 7. unbalanced orders (6 condition orders; with 30 people each should appear 5 times)
        rep = run(write(tmp, "n26.json", [r for r in base if int(r["pid"][3:]) <= 26]))
        check("Orders are not balanced" not in rep and "| C B A | 4 |" in rep, "26 participants: orders off by one are accepted")
        rep = run(write(tmp, "n25x.json", [r for r in base if int(r["pid"][3:]) % 6 != 0]))
        check("Orders are not balanced (5 of 6 orders used, 5–5 participants each)" in rep, "a missing order is flagged")
        rep = run(write(tmp, "n5.json", [r for r in base if int(r["pid"][3:]) <= 5]))
        check("Orders are not balanced" not in rep and "| C A B | 1 |" in rep, "fewer than 6 participants: no balance warning yet")
        check("(n < 10: not interpretable)" in rep, "5 participants: α marked as not interpretable")

        # 8. records logged before any session started carry the app's default ID (P01) in study mode
        #    Expected: listed as outside any session, not counted as a 31st participant.
        pre = [{"type": "log", "ev": ev, "ts": "2026-12-07T08:59:00Z", "pid": "P01", "mode": "study", "task": None, "cond": "C"}
               for ev in ("device_connected", "settings_changed")]
        rep = run(write(tmp, "pre.json", pre + base))
        check("Records outside any study session (logged before a session started; not analysed): P01 2." in rep
              and "One complete session per participant" in rep and "participants with data: 30" in rep,
              "pre-session records are reported, not counted as a participant")

        # 9. hint source: live hints, a second ladder version, unreviewed ladders, help not available
        #    A study must use frozen hints: everyone in a condition must read the same reviewed text.
        mixed = [dict(r) for r in base]
        for r in mixed:
            if r["ev"] == "hint_shown" and r["pid"] == "SYN04":
                r.pop("source")
                r["model"] = "gpt-oss:20b"
            if r["ev"] == "hint_shown" and r["pid"] == "SYN06":
                r["model"] = "frozen:SYN-ladders-v2"
            if r["ev"] == "session_start" and r["pid"] == "SYN11":
                r["ladders_unreviewed"] = ["T9"]
        mixed.append({"type": "log", "ev": "hint_unavailable", "ts": "2026-12-07T12:00:00Z", "pid": "SYN12", "mode": "study",
                      "task": "T2", "cond": "B", "level": 2, "source": "frozen", "reason": "missing"})
        rep = run(write(tmp, "hints.json", mixed))
        check("Live LLM hints in measured tasks: SYN04" in rep, "live hints are flagged")
        check("More than one frozen ladder version: frozen:SYN-ladders, frozen:SYN-ladders-v2" in rep, "a second ladder version is flagged")
        check("not reviewed yet: SYN11" in rep, "unreviewed ladders are flagged")
        check("(hint_unavailable) for: SYN12" in rep, "unavailable help is flagged")

        # 10. a log from before Study v3 (one task per condition, plan without blocks) is checked against its own plan
        #     Built by hand: session_start with an old plan, then one task_end + questionnaire per condition.
        old = [{"type": "log", "pid": "OLD01", "mode": "study", "task": None, "cond": "C", "ev": "session_start",
                "plan": [{"task": "T0", "cond": "P", "practice": True}, {"task": "T1", "cond": "A"},
                         {"task": "T2", "cond": "B"}, {"task": "T3", "cond": "C"}]}]
        for t, c in (("T1", "A"), ("T2", "B"), ("T3", "C")):
            old += [{"type": "log", "pid": "OLD01", "mode": "study", "task": t, "cond": c, "ev": "task_end", "outcome": "solved",
                     "seconds": 200, "hint_levels": []},
                    {"type": "log", "pid": "OLD01", "mode": "study", "task": t, "cond": c, "ev": "questionnaire",
                     "autonomy": [4] * 6, "sus": [3] * 10, "sus_score": 50,
                     "tlx_raw": {n: 50 for n in ("Mental demand", "Physical demand", "Temporal demand", "Performance", "Effort", "Frustration")}}]
        rep = run(write(tmp, "legacy.json", base + old))
        check("Plan without blocks (log from before Study v3, one task per condition): OLD01" in rep
              and "Incomplete sessions" not in rep and "| A B C | 6 |" in rep, "pre-v3 session is checked against its own plan")

    # Summary line and exit code: 0 if everything passed, 1 otherwise (so a script or CI can use it).
    print(f"\n{'all checks passed' if not fails else f'{fails} check(s) FAILED'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

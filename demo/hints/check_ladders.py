"""Check the frozen hint ladders (ladders.json) against the tasks in app.html.

    python demo/hints/check_ladders.py            # check, print a report
    python demo/hints/check_ladders.py --study    # also fail if a study task (T1-T3) is not frozen yet
    python demo/hints/check_ladders.py --file other.json

ERRORS (exit code 1) - the ladder must not be used like this:
  - a study task or a level 1-4 is missing
  - L4 has no ```python block, the block does not pass every test (task tests + the ladder's
    extra_tests, which cover edge cases the participants do not see), or it is the unchanged buggy code
  - L1-L3 contain a code block, or a line that L4 changes (the fix leaks to a lower level)
WARNINGS - a reviewer should look at it:
  - the original buggy code passes every extra_test (then they do not test the bug)
  - more sentences than the level rule allows (L1: 1, L2: 3, L3: 3, L4 explanation: 2)
  - L2 names something from the student's code (function name, `identifier`) or a number from the tests
  - L1 names the cause (words from the task's "cause" note)
  - L1-L3 refer to a line number (stale once the student edits the code)

Run it after every edit to ladders.json and before freezing (P5 review).
Needs Node.js (reads the tasks from app.html) and Python 3.9+.
"""

import argparse
import difflib
import json
import keyword
import re
import sys
from pathlib import Path

from common import LADDERS_PATH, code_blocks, load_content, run_tests

LIMITS = {"1": 1, "2": 3, "3": 3, "4": 2}
STOP = {"the", "and", "a", "an", "is", "of", "to", "in", "so", "it", "be", "on", "as", "that", "with", "its", "are", "by",
        "this", "then", "never", "only", "when", "which", "has", "have", "not", "from", "for", "or", "if", "at", "into",
        "through", "after", "every", "still", "there", "their", "while", "because", "inside"}


def strip_code(text: str) -> str:
    """Text without ```blocks```, `inline code` and "quoted strings" (they may contain . ! ?)."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "X", text)
    return re.sub(r"\"[^\"]*\"", "X", text)


def sentences(text: str) -> int:
    prose = strip_code(text).strip()
    if not prose:
        return 0
    # a new sentence starts with a capital or a digit; "4. satıra" (Turkish ordinal) does not end one
    return len([s for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9])", prose) if re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]", s)])


def identifiers(code: str) -> set:
    names = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", code))
    return {n for n in names if not keyword.iskeyword(n) and n not in dir(__builtins__)}


def changed_lines(before: str, after: str) -> list:
    """Lines that the fix adds or changes (stripped, non-trivial)."""
    out = []
    for line in difflib.ndiff(before.splitlines(), after.splitlines()):
        if line.startswith("+ ") and len(line[2:].strip()) > 3:
            out.append(line[2:].strip())
    return out


def check_level(tid, lang, lv, text, task, fixed_lines, cause, err, warn):
    where = f"{tid} {lang} L{lv}"
    if not text or not text.strip():
        err(f"{where}: empty")
        return
    n = sentences(text)
    if n > LIMITS[lv]:
        warn(f"{where}: {n} sentences (rule: at most {LIMITS[lv]})")
    if lv == "4":
        return
    if re.search(r"(?<![A-Za-z])lines? [0-9]|[0-9]+[.]? (?:satır|satir)|(?<![A-Za-z])line number", strip_code(text), re.I):
        warn(f"{where}: refers to a line number; it is wrong as soon as the student adds or removes a line")
    if "```" in text:
        err(f"{where}: contains a code block (only L4 may show code)")
    compact = re.sub(r"\s+", "", text)
    for line in fixed_lines:
        if re.sub(r"\s+", "", line) in compact:
            err(f"{where}: contains the fixed line `{line}` from L4 (the fix leaks)")
    if lv == "2":
        fn = re.match(r"\s*def\s+(\w+)", task["code"])
        if fn and fn.group(1) in text:
            warn(f"{where}: names the function {fn.group(1)}() (L2 must stay general)")
        ids = identifiers(task["code"])
        for m in re.findall(r"`([^`]+)`", text):
            if m in ids:
                warn(f"{where}: names `{m}` from the student's code (L2 must stay general)")
        nums = {x for t in task["tests"] for x in re.findall(r"\d+", t["call"] + t["expected"])}
        for x in re.findall(r"\b\d+\b", strip_code(text)):
            if x in nums and x not in {"0", "1"}:
                warn(f"{where}: mentions the number {x} from the tests")
    if lv == "1" and cause:
        words = {w for w in re.findall(r"[a-z_]{5,}", cause.lower()) if w not in STOP}
        named = {w for w in words if re.search(r"\b" + re.escape(w) + r"\b", text.lower())}
        loc = identifiers(task["code"]) | {"loop", "return", "line", "lines", "branch", "condition", "conditions", "function"}
        leaks = sorted(w for w in named if w not in loc)
        if leaks:
            warn(f"{where}: uses words from the cause note ({', '.join(leaks)}); L1 should only say where to look")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", type=Path, default=LADDERS_PATH)
    ap.add_argument("--study", action="store_true", help="fail if a study task is not frozen (use before the first session)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")   # Windows consoles default to a legacy code page

    content = load_content()
    tasks = {t["id"]: t for t in content["tasks"]}
    data = json.loads(args.file.read_text(encoding="utf-8"))
    if "model" in data:  # a raw draft from generate_drafts.py: check it the same way
        lang = data.get("lang", "English")
        data["tasks"] = {tid: {lang: {lv: x["text"] for lv, x in levels.items()}} for tid, levels in data["tasks"].items()}
    errors, warnings = [], []
    err, warn = errors.append, warnings.append

    for tid in content["study_tasks"]:
        if tid not in data.get("tasks", {}):
            err(f"{tid}: study task has no ladder")
    for tid, entry in data.get("tasks", {}).items():
        task = tasks.get(tid)
        if task is None:
            err(f"{tid}: not a task in app.html")
            continue
        if entry.get("extra_tests"):
            r = run_tests(task["code"], entry["extra_tests"])
            if not r["error"] and all(t["passed"] for t in r["tests"]):
                warn(f"{tid}: the buggy code passes every extra_test, so they do not test the bug")
        langs = [k for k, v in entry.items() if isinstance(v, dict) and set(v) & set(LIMITS)]
        if "English" not in langs:
            err(f"{tid}: no English ladder (English is the fallback for every language)")
        for lang in langs:
            levels = entry[lang]
            for lv in LIMITS:
                if lv not in levels:
                    err(f"{tid} {lang}: level {lv} missing")
            fixed_lines = []
            if "4" in levels:
                blocks = code_blocks(levels["4"])
                if len(blocks) != 1:
                    err(f"{tid} {lang} L4: needs exactly one ```python block, found {len(blocks)}")
                else:
                    fix = blocks[0]
                    if fix.strip() == task["code"].strip():
                        err(f"{tid} {lang} L4: the code block is the unchanged buggy code")
                    for label, tests in (("tests", task["tests"]), ("extra_tests", entry.get("extra_tests", []))):
                        r = run_tests(fix, tests)
                        bad = [t["call"] for t in r["tests"] if not t["passed"]]
                        if r["error"] or bad:
                            err(f"{tid} {lang} L4: fix does not pass the {label} ({r['error'] or ', '.join(bad)})")
                    fixed_lines = changed_lines(task["code"], fix)
            for lv in LIMITS:
                if lv in levels:
                    check_level(tid, lang, lv, levels[lv], task, fixed_lines, entry.get("cause", ""), err, warn)
        frozen = entry.get("review", {}).get("frozen")
        if args.study and tid in content["study_tasks"] and not frozen:
            err(f"{tid}: not frozen yet (review.frozen is false)")
        elif not frozen:
            warn(f"{tid}: not reviewed/frozen yet")

    print(f"{args.file.name} · version {data.get('version', '?')} · {len(data.get('tasks', {}))} tasks")
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("warning", w)
    print("OK, no errors." if not errors else f"{len(errors)} error(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

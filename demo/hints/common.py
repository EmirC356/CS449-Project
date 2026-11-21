"""Shared helpers for the hint-ladder tools (generate_drafts.py, check_ladders.py).

The study content (tasks, tests, prompts) is read from app.html through
extract_content.js, so these tools never use a stale copy.
"""

import json
import math
import subprocess
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).parent
LADDERS_PATH = HERE / "ladders.json"


def load_content() -> dict:
    """Tasks, prompts and level rules exactly as app.html defines them (needs Node.js)."""
    try:
        out = subprocess.run(["node", str(HERE / "extract_content.js")], capture_output=True, text=True,
                             encoding="utf-8", check=True)
    except FileNotFoundError:
        sys.exit("Node.js is needed to read the tasks from app.html (https://nodejs.org).")
    except subprocess.CalledProcessError as e:
        sys.exit("extract_content.js failed:\n" + e.stderr)
    return json.loads(out.stdout)


def _eq(a, b) -> bool:
    # same comparison as PY_RUNNER in app.html
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


def run_tests(code: str, tests: list) -> dict:
    """Run student code against the task tests, like the in-browser runner does."""
    res = {"error": None, "tests": []}
    ns = {"__name__": "__main__"}
    try:
        exec(compile(code, "main.py", "exec"), ns)
    except BaseException as e:  # noqa: BLE001 - report any failure like the app does
        res["error"] = "".join(traceback.format_exception_only(type(e), e)).strip()
        return res
    for t in tests:
        item = {"call": t["call"], "expected": t["expected"], "got": None, "passed": False}
        try:
            got = eval(t["call"], ns)
            item["got"] = repr(got)
            item["passed"] = bool(_eq(got, eval(t["expected"])))
        except BaseException as e:  # noqa: BLE001
            item["error"] = "".join(traceback.format_exception_only(type(e), e)).strip()
        res["tests"].append(item)
    return res


def describe_run(task: dict, r: dict) -> str:
    """Same text the app sends to the LLM as LATEST RUN (describeRun in app.html)."""
    if r["error"]:
        tests = "\n".join(f"  {t['call']} should return {t['expected']}" for t in task["tests"])
        return f"The code crashed: {r['error']}\nThe tests are:\n{tests}"
    return "\n".join(
        f"  PASS {t['call']} == {t['expected']}" if t["passed"]
        else f"  FAIL {t['call']} returned {t['got'] if t['got'] is not None else t.get('error', '?')}, expected {t['expected']}"
        for t in r["tests"])


def code_blocks(text: str) -> list:
    """Contents of ```python ... ``` blocks in a hint."""
    parts = text.split("```")
    out = []
    for i in range(1, len(parts), 2):
        block = parts[i]
        first, _, rest = block.partition("\n")
        out.append(rest if first.strip().isalpha() or not first.strip() else block)
    return out

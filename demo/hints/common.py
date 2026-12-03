"""Shared helpers for the hint-ladder tools (generate_drafts.py, check_ladders.py, make_review_sheet.py).

The study content (tasks, tests, prompts) is read from app.html through
extract_content.js, so these tools never use a stale copy.

Not run on its own: those three scripts import it.
"""

import json
import math
import subprocess
import sys
import traceback
from pathlib import Path

# This folder, and the file that holds the reviewed (frozen) hint ladders.
HERE = Path(__file__).parent
LADDERS_PATH = HERE / "ladders.json"


# Ask Node.js to read the tasks out of app.html and print them as JSON.
# We do not keep a Python copy of the tasks, because a copy could silently drift
# away from what participants actually see in the app.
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


# Compare a test result with the expected value the same way the app's in-browser
# runner (PY_RUNNER in app.html) does, so a fix passes here exactly when it passes there.
def _eq(a, b) -> bool:
    # Booleans first: in Python True == 1, but a function that should return True must not pass with 1.
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    # Floats: allow tiny rounding differences (0.1 + 0.2 vs 0.3).
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


# Short error text without the call stack, e.g. "ZeroDivisionError: division by zero".
def _error_text(e: BaseException) -> str:
    return "".join(traceback.format_exception_only(type(e), e)).strip()


def run_tests(code: str, tests: list) -> dict:
    """Run student code against the task tests, like the in-browser runner does."""
    res = {"error": None, "tests": []}
    ns = {"__name__": "__main__"}
    # Step 1: run the code once so its functions are defined in `ns`.
    # BaseException (not Exception) on purpose: student code may call exit() and we still want a report.
    try:
        exec(compile(code, "main.py", "exec"), ns)
    except BaseException as e:  # noqa: BLE001 - report any failure like the app does
        res["error"] = _error_text(e)
        return res
    # Step 2: evaluate every test call and compare it with the expected value.
    # The "error" key is only added when a test crashes (describe_run relies on that).
    for t in tests:
        item = {"call": t["call"], "expected": t["expected"], "got": None, "passed": False}
        try:
            got = eval(t["call"], ns)
            item["got"] = repr(got)
            item["passed"] = bool(_eq(got, eval(t["expected"])))
        except BaseException as e:  # noqa: BLE001
            item["error"] = _error_text(e)
        res["tests"].append(item)
    return res


# Turn a test run into the "LATEST RUN" text the app gives the LLM, so drafts are
# generated from the same information a real student's request would contain.
def describe_run(task: dict, r: dict) -> str:
    """Same text the app sends to the LLM as LATEST RUN (describeRun in app.html)."""
    if r["error"]:
        tests = "\n".join(f"  {t['call']} should return {t['expected']}" for t in task["tests"])
        return f"The code crashed: {r['error']}\nThe tests are:\n{tests}"
    return "\n".join(
        f"  PASS {t['call']} == {t['expected']}" if t["passed"]
        else f"  FAIL {t['call']} returned {t['got'] if t['got'] is not None else t.get('error', '?')}, expected {t['expected']}"
        for t in r["tests"])


# Splitting on ``` gives [text, code, text, code, ...], so every odd piece is a code block.
# The first line of a block is dropped when it is a language tag ("python") or empty.
def code_blocks(text: str) -> list:
    """Contents of ```python ... ``` blocks in a hint."""
    out = []
    for block in text.split("```")[1::2]:
        first, _, rest = block.partition("\n")
        tag = first.strip()
        out.append(rest if tag.isalpha() or not tag else block)
    return out

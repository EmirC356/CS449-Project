"""Task content checks: every measured task has one bug that fails some (not all) tests, a known fix passes all
tests, and the three sets each hold one easy, one medium and one hard task (design doc 2026-12-01).

The buggy code and the fixes run through the app's own PY_RUNNER, so pass/fail matches what participants see.
    pytest tests/test_tasks.py
"""

import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _dump():
    out = subprocess.run(["node", str(ROOT / "tests" / "dump_tasks.mjs")], capture_output=True, text=True,
                         encoding="utf-8", check=True)
    return json.loads(out.stdout)


DUMP = _dump()
TASKS = {t["id"]: t for t in DUMP["tasks"]}
STUDY = [t for t in DUMP["tasks"] if not t.get("practice") and not t.get("spare")]

FIXES = {
    "T1": "def longest_rise(nums):\n    if not nums:\n        return 0\n    best = 1\n    current = 1\n"
          "    for i in range(1, len(nums)):\n        if nums[i] > nums[i - 1]:\n            current += 1\n"
          "        else:\n            best = max(best, current)\n            current = 1\n    return max(best, current)\n",
    "T2": "def most_common_word(text):\n    counts = {}\n    for word in text.lower().split():\n"
          "        word = word.strip(\".,!?\")\n        counts[word] = counts.get(word, 0) + 1\n    best = None\n"
          "    for word in counts:\n        if best is None or counts[word] > counts[best]:\n            best = word\n    return best\n",
    "T3": "def clean_average(scores):\n    valid = [s for s in scores if 0 <= s <= 100]\n    if len(valid) == 0:\n"
          "        return 0\n    return sum(valid) / len(valid)\n",
    "T4": "def second_largest(nums):\n    first = None\n    second = None\n    for n in nums:\n"
          "        if first is None or n > first:\n            second = first\n            first = n\n"
          "        elif n != first and (second is None or n > second):\n            second = n\n    return second\n",
    "T5": "def count_passing(grades):\n    count = 0\n    for g in grades:\n        if g >= 50:\n            count += 1\n"
          "    return count\n",
    "T6": "def sum_to(n):\n    answer = 0\n    for i in range(1, n + 1):\n        answer += i\n    return answer\n",
    "T7": "def count_vowels(text):\n    count = 0\n    for ch in text:\n        if ch.lower() in \"aeiou\":\n"
          "            count += 1\n    return count\n",
    "T8": "def identity(n):\n    matrix = []\n    for i in range(n):\n        matrix.append([0] * n)\n"
          "    for i in range(n):\n        matrix[i][i] = 1\n    return matrix\n",
    "T9": "def first_pair(nums, target):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n"
          "            if nums[i] + nums[j] == target:\n                return (i, j)\n    return None\n",
}


def run_task(code, tests):
    ns = {}
    exec(DUMP["runner"], ns)
    return json.loads(ns["_run"](code, json.dumps(tests)))


def test_nine_measured_tasks_exist():
    assert sorted(t["id"] for t in STUDY) == [f"T{i}" for i in range(1, 10)]


@pytest.mark.parametrize("tid", [f"T{i}" for i in range(1, 10)])
def test_buggy_code_fails_some_but_not_all_tests(tid):
    t = TASKS[tid]
    res = run_task(t["code"], t["tests"])
    assert res["error"] is None, f"{tid} must load without an error (a crash would name the fix)"
    passed = [x["passed"] for x in res["tests"]]
    assert any(passed), f"{tid}: at least one test should pass, so the learner reasons about which case breaks"
    assert not all(passed), f"{tid}: the bug must make at least one test fail"


@pytest.mark.parametrize("tid", [f"T{i}" for i in range(1, 10)])
def test_reference_fix_passes_every_test(tid):
    t = TASKS[tid]
    res = run_task(FIXES[tid], t["tests"])
    assert res["error"] is None
    assert all(x["passed"] for x in res["tests"]), res["tests"]


def returned(code, call):
    """repr of what the call returns, through the app's own runner."""
    res = run_task(code, [{"call": call, "expected": "None"}])
    assert res["error"] is None
    return res["tests"][0]["got"]


@pytest.mark.parametrize("tid", [f"T{i}" for i in range(1, 10)])
def test_code_question_has_the_buggy_result_as_key_and_the_intended_result_as_lure(tid):
    t = TASKS[tid]
    q = t["check"]
    assert len(q["options"]) == 4 == len(set(q["options"]))
    assert q["call"] not in [x["call"] for x in t["tests"]], "the call must be new, not one whose result was on screen"
    key, lure = returned(t["code"], q["call"]), returned(FIXES[tid], q["call"])
    assert q["options"][q["answer"]] == key
    assert lure != key and lure in q["options"], "someone who missed the bug should find the intended result"


def test_code_question_keys_are_spread_over_the_positions():
    pos = [t["check"]["answer"] for t in STUDY]
    assert set(pos) == {0, 1, 2, 3}
    assert max(pos.count(i) for i in range(4)) <= 3
    assert "check" not in TASKS["T0"]


def test_t1_fallback_full_fix_passes_every_test():
    # Free-demo pre-written help (demo-portability design): the L4 code must really fix T1
    l4 = TASKS["T1"]["fallback"]["4"]
    code = l4.split("```python\n", 1)[1].split("```", 1)[0]
    res = run_task(code, TASKS["T1"]["tests"])
    assert res["error"] is None
    assert all(x["passed"] for x in res["tests"]), res["tests"]


def test_every_set_has_one_task_per_difficulty_in_order():
    assert DUMP["sets"] == [["T5", "T1", "T3"], ["T6", "T2", "T8"], ["T7", "T4", "T9"]]
    for s in DUMP["sets"]:
        assert [TASKS[i]["difficulty"] for i in s] == ["easy", "medium", "hard"]


def test_caps_follow_difficulty():
    assert DUMP["caps"] == {"easy": 300, "medium": 420, "hard": 600}
    for t in STUDY:
        assert DUMP["capFor"][t["id"]] == DUMP["caps"][t["difficulty"]]
    assert DUMP["capFor"]["T0"] == "inf"

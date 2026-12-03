"""analysis/analyze.py: block aggregation, rubric (H2), course-aligned statistics, supporting metrics, rmcorr.
    pytest tests/test_analyze.py
"""

import csv
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import analyze as an  # noqa: E402


def task_end(pid, cond, task, diff, outcome, seconds, cap, **m):
    base = dict(first_help_s=cap, first_help_source="none", edited_runs_after_help=0, pasted_chars=0,
                copied_from_help_chars=0, typed_chars=0, deleted_chars=0, pause_s=0, invalid_actions=0)
    base.update(m)
    return dict(type="log", ev="task_end", mode="study", pid=pid, cond=cond, task=task, difficulty=diff,
                outcome=outcome, seconds=seconds, cap_s=cap, hint_levels=[], **base)


def questionnaire(pid, cond, aut=4, tlx=50):
    return dict(type="log", ev="questionnaire", mode="study", pid=pid, cond=cond, autonomy=[aut] * 6,
                sus=[3] * 10, sus_score=50.0, tlx_raw={"Mental demand": tlx, "Effort": tlx, "Frustration": tlx},
                tlx_mean=tlx, scales={"version": "2026-12-01"})


BLOCK_A = [
    task_end("P01", "A", "T5", "easy", "solved", 100, 300, pause_s=10, typed_chars=100, deleted_chars=20, first_help_s=300),
    task_end("P01", "A", "T1", "medium", "timeout", 420, 420, typed_chars=50, deleted_chars=30, first_help_s=60,
             first_help_source="self", edited_runs_after_help=2),
    task_end("P01", "A", "T3", "hard", "solved", 200, 600, pause_s=50, typed_chars=50, pasted_chars=100, deleted_chars=50,
             first_help_s=30, first_help_source="self", edited_runs_after_help=1, invalid_actions=1, copied_from_help_chars=90),
]


def test_block_aggregates_three_tasks():
    rows = an.build_table(BLOCK_A + [questionnaire("P01", "A")])
    r = rows[("P01", "A")]
    assert r["success"] == pytest.approx(2 / 3)
    assert r["time_s"] == 720                       # 100 + 420 (cap) + 200
    assert r["first_help_s"] == pytest.approx(130)  # mean of 300, 60, 30
    assert r["edited_runs_after_help"] == 3
    assert r["pasted_chars"] == 100
    assert r["copied_from_help_chars"] == 90
    assert r["invalid_actions"] == 1
    assert r["pause_ratio"] == pytest.approx(60 / 720)
    assert r["deletion_ratio"] == pytest.approx(100 / 300)   # deleted / (typed + pasted)
    assert r["tasks"] == ["T5", "T1", "T3"]
    assert r["tlx_mental"] == 50 and r["tlx_effort"] == 50


def test_unsolved_time_is_the_task_cap_even_if_logged_longer():
    recs = [dict(t, seconds=t["cap_s"] + 3, outcome="timeout") for t in BLOCK_A]
    assert an.build_table(recs)[("P01", "A")]["time_s"] == 300 + 420 + 600


def test_incomplete_block_is_excluded_from_task_measures():
    rows = an.build_table(BLOCK_A[:2] + [questionnaire("P01", "A")])
    r = rows[("P01", "A")]
    assert r["success"] is None and r["time_s"] is None
    assert r["aut_mean"] == 4


def test_missing_questionnaire_drops_participant_only_from_that_measure():
    recs = []
    for pid in ("P01", "P02", "P03"):
        for c in "ABC":
            recs += [dict(t, pid=pid, cond=c) for t in BLOCK_A]
            if not (pid == "P02" and c == "B"):
                recs.append(questionnaire(pid, c))
    rows = an.build_table(recs)
    _, kept_aut, dropped_aut = an.complete_matrix(rows, "aut_mean")
    _, kept_succ, _ = an.complete_matrix(rows, "success")
    assert dropped_aut == ["P02"]
    assert kept_succ == ["P01", "P02", "P03"]


def test_rubric_uses_agreed_score_if_present_else_rater_mean(tmp_path):
    a = tmp_path / "a.csv"
    a.write_text("pid,task,rater1,rater2,agreed\nP01,T5,1,2,2\n", encoding="utf-8")
    b = tmp_path / "b.csv"
    b.write_text("pid,task,rater1,rater2\nP01,T5,1,2\n", encoding="utf-8")
    assert an.load_rubric(a)[("P01", "T5")] == 2
    assert an.load_rubric(b)[("P01", "T5")] == 1.5


def test_rubric_mean_per_condition_block():
    rows = an.build_table(BLOCK_A)
    an.add_rubric(rows, {("P01", "T5"): 2, ("P01", "T1"): 1, ("P01", "T3"): 0})
    assert rows[("P01", "A")]["rubric"] == pytest.approx(1.0)


def test_rmcorr_is_pearson_of_within_subject_centred_values():
    x = np.array([[1, 2, 3], [2, 4, 7], [0, 1, 1], [5, 5, 6]], dtype=float)
    y = np.array([[2, 3, 5], [1, 2, 2], [3, 3, 4], [0, 2, 3]], dtype=float)
    xc, yc = (x - x.mean(1, keepdims=True)).ravel(), (y - y.mean(1, keepdims=True)).ravel()
    expected = (xc * yc).sum() / np.sqrt((xc ** 2).sum() * (yc ** 2).sum())
    r, df, p = an.rmcorr(x, y)
    assert r == pytest.approx(expected)
    assert df == 4 * (3 - 1) - 1
    assert 0 < p < 1


def test_normality_is_checked_in_each_condition():
    from scipy import stats
    rng = np.random.default_rng(1)
    q = stats.norm.ppf(np.linspace(0.02, 0.98, 30))          # exactly normal-shaped, no sampling luck
    ok = np.column_stack([50 + 10 * q, 40 + 5 * q[::-1], 60 + 8 * q])
    skewed = ok.copy()
    skewed[:, 2] = rng.exponential(1, 30) ** 3
    assert an.normal_all(ok)
    assert not an.normal_all(skewed)


def test_cohen_d_matches_the_course_example():
    # "How to Evaluate Results", p. 6–12: swipe vs no swipe, d = -3.049
    swipe = [44.559, 42.951, 44.398, 25.026, 54.82, 44.034, 50.782, 55.549, 56.425, 43.983, 30.747, 46.634]
    no_swipe = [75.381, 76.255, 93.795, 82.015, 55.238, 70.151, 75.997, 88.35, 63.869, 68.029, 77.1, 87.327]
    assert round(an.cohen_d_av(np.array(swipe), np.array(no_swipe)), 3) == -3.049


def test_significance_stars_as_in_the_course():
    assert [an.stars(p) for p in (0.0004, 0.004, 0.04, 0.2)] == ["***", "**", "*", "ns"]


def test_end_to_end_report_on_synthetic_data(tmp_path):
    log, rub = tmp_path / "syn.json", tmp_path / "syn_rubric.csv"
    with open(log, "w", encoding="utf-8") as f:
        subprocess.run([sys.executable, str(ROOT / "analysis" / "make_synthetic_log.py"), "24", "--rubric", str(rub)],
                       stdout=f, check=True)
    with open(rub, newline="", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 24 * 9
    out = subprocess.run([sys.executable, str(ROOT / "analysis" / "analyze.py"), str(log), "--rubric", str(rub)],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    for heading in ("SYNTHETIC", "(H1)", "(H2)", "(H3)", "(H4)", "Supporting metrics", "rmcorr", "difficulty",
                    "Shapiro-Wilk", "M1", "M2", "M3", "M4", "M5"):
        assert heading in out, heading


def test_constant_metric_reports_no_variation_instead_of_nan():
    # e.g. nobody had a refused action in any condition: no test is possible, and the report must say so
    out = []
    an.analyze_continuous("M5", np.zeros((6, 3)), out)
    text = "\n".join(out)
    assert "nan" not in text
    assert "no variation" in text.lower()
    assert an.omnibus(np.zeros((6, 3)))["p"] == 1.0

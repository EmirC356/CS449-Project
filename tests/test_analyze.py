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


def code_check(pid, cond, task, correct):
    return dict(type="log", ev="code_check", mode="study", pid=pid, cond=cond, task=task, correct=correct)


def test_understanding_is_the_share_of_correct_code_questions_in_the_block():
    recs = BLOCK_A + [code_check("P01", "A", t, c) for t, c in (("T5", 1), ("T1", 0), ("T3", 1))]
    assert an.build_table(recs)[("P01", "A")]["understanding"] == pytest.approx(2 / 3)


def test_understanding_is_missing_when_a_code_question_is_missing():
    recs = BLOCK_A + [code_check("P01", "A", "T5", 1)]
    assert an.build_table(recs)[("P01", "A")]["understanding"] is None
    assert an.build_table(BLOCK_A)[("P01", "A")]["understanding"] is None


def test_code_questions_are_the_primary_h2_measure_and_the_rubric_supports_it():
    assert [k for n, k, _ in an.PRIMARY if "(H2)" in n] == ["understanding"]
    assert "rubric" in [k for _, k, _ in an.SUPPORTING]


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
                    "Shapiro-Wilk", "M1", "M2", "M3", "M4", "M5", "Code questions by task",
                    "Statistical interpretation & methodological notes", "HL Δ"):
        assert heading in out, heading


def test_constant_metric_reports_no_variation_instead_of_nan():
    # e.g. nobody had a refused action in any condition: no test is possible, and the report must say so
    out = []
    an.analyze_continuous("M5", np.zeros((6, 3)), out)
    text = "\n".join(out)
    assert "nan" not in text
    assert "no variation" in text.lower()
    assert an.omnibus(np.zeros((6, 3)))["p"] == 1.0


def test_failed_runs_are_summed_over_the_block():
    recs = [dict(t, failed_runs=n) for t, n in zip(BLOCK_A, (1, 4, 2))]
    assert an.build_table(recs)[("P01", "A")]["failed_runs"] == 7


def test_logs_without_failed_runs_keep_their_other_metrics():
    r = an.build_table(BLOCK_A)[("P01", "A")]
    assert r["failed_runs"] is None
    assert r["edited_runs_after_help"] == 3


def test_task_table_has_one_row_per_task_without_practice(tmp_path):
    practice = dict(BLOCK_A[0], cond="P", task="T0")
    recs = [practice] + [dict(t, runs=5, failed_runs=4, attempts_to_solve=5, clicks=9, away_s=1.5) for t in BLOCK_A]
    recs.append(code_check("P01", "A", "T5", 1))
    path = tmp_path / "tasks.csv"
    an.write_task_table(recs, path)
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert [r["task"] for r in rows] == ["T5", "T1", "T3"]
    assert (rows[0]["pid"], rows[0]["cond"], rows[0]["outcome"], rows[0]["seconds"]) == ("P01", "A", "solved", "100")
    assert [r["code_check_correct"] for r in rows] == ["1", "", ""]
    assert (rows[0]["runs"], rows[0]["failed_runs"], rows[0]["attempts_to_solve"]) == ("5", "4", "5")


def test_command_line_writes_the_task_table(tmp_path):
    log, table = tmp_path / "syn.json", tmp_path / "tasks.csv"
    with open(log, "w", encoding="utf-8") as f:
        subprocess.run([sys.executable, str(ROOT / "analysis" / "make_synthetic_log.py"), "6"], stdout=f, check=True)
    out = subprocess.run([sys.executable, str(ROOT / "analysis" / "analyze.py"), str(log), "--tasks", str(table)],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    with open(table, newline="", encoding="utf-8-sig") as f:
        assert len(list(csv.DictReader(f))) == 6 * 9
    assert "M6" in out


def test_wilcoxon_r_accounts_for_zero_difference_ties():
    # 22 tied pairs and 2 negative pairs: r_rb drops ties (-1.00), while wilcoxon_r scales by full N
    a = np.array([1.0] * 22 + [2 / 3, 2 / 3])
    b = np.ones(24)
    assert an.rank_biserial(a, b) == pytest.approx(-1.0)
    r = an.wilcoxon_r(a, b)
    assert -0.35 < r < -0.20
    assert an.wilcoxon_r(b, a) == pytest.approx(-r)
    assert an.wilcoxon_r(b, b) == 0.0


def test_hodges_lehmann_and_bootstrap_ci():
    d = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
    assert an.hodges_lehmann(d) == pytest.approx(0.0)
    shifted = d + 5.0
    hl = an.hodges_lehmann(shifted)
    lo, hi = an.bootstrap_ci(shifted, an.hodges_lehmann, n_boot=500, seed=42)
    assert hl == pytest.approx(5.0)
    assert lo <= hl <= hi


def test_synthetic_noise_scale_option_runs(tmp_path):
    log = tmp_path / "syn_noisy.json"
    with open(log, "w", encoding="utf-8") as f:
        subprocess.run([sys.executable, str(ROOT / "analysis" / "make_synthetic_log.py"),
                        "12", "--noise-scale", "1.8", "--seed", "11"], stdout=f, check=True)
    recs = an.load_records(log)
    rows = an.build_table(recs)
    assert len({p for p, _ in rows}) == 12
    assert all(p.startswith("SYN") for p, _ in rows)


def test_equal_differences_between_thirds_share_a_rank():
    # 1 - 2/3 and 2/3 - 1/3 differ in the last bit; the result must equal the one on whole counts (0-3)
    a = np.array([3, 2, 1, 3, 2, 0, 3, 1, 2, 3])
    b = np.array([2, 1, 2, 2, 0, 1, 0, 0, 3, 2])
    assert len(set(np.abs(an.paired_diff(a / 3, b / 3)))) == 3
    assert an.wilcoxon_r(a / 3, b / 3) == pytest.approx(an.wilcoxon_r(a, b))
    assert an.rank_biserial(a / 3, b / 3) == pytest.approx(an.rank_biserial(a, b))

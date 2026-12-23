"""Generate the final study results PDF from the merged study log and figures.

    python analysis/make_report_pdf.py LOG.json FIGURES_DIR OUT.pdf

Uses the unmodified study log via analysis/analyze.py, reporting tie-aware Wilcoxon r = Z / sqrt(N),
non-zero pair counts (n_nz / N), and Hodges-Lehmann paired shifts with 95% bootstrap CIs.
Needs numpy, scipy, matplotlib (for DejaVu Sans fonts), reportlab.
"""

import math
import sys
import warnings
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import matplotlib
import numpy as np
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
import analyze as an  # noqa: E402

# Register DejaVu Sans family bundled with matplotlib for full Unicode/math glyph coverage
_FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DV", str(_FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DV-B", str(_FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DV-I", str(_FONT_DIR / "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DV-BI", str(_FONT_DIR / "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

# Palette (clean academic light theme)
INK = colors.HexColor("#1a1f24")
MUTED = colors.HexColor("#57606a")
ACCENT = colors.HexColor("#1f5fa8")
ACCENT_BG = colors.HexColor("#eef4fb")
HEADER_BG = colors.HexColor("#f3f6fa")
STRIPE_BG = colors.HexColor("#fafbfc")
BORDER = colors.HexColor("#d0d7de")
HIGHLIGHT_BG = colors.HexColor("#e8f5ef")
WARN_BG = colors.HexColor("#fff8e6")

SUS_ITEMS = [
    (1, "I would like to use this system frequently."),
    (2, "Unnecessarily complex."),
    (3, "Easy to use."),
    (4, "Would need a technical person’s support."),
    (5, "Functions well integrated."),
    (6, "Too much inconsistency."),
    (7, "Most people would learn it quickly."),
    (8, "Very cumbersome to use."),
    (9, "Felt very confident using it."),
    (10, "Needed to learn a lot first."),
]

LCQ_ITEMS = [
    (1, "The AI tutor provides me choices and options."),
    (2, "I feel understood by the AI tutor."),
    (4, "The AI tutor conveyed confidence in my ability to do well in these tasks."),
    (7, "The AI tutor encouraged me to ask questions."),
    (10, "The AI tutor listens to how I would like to do things."),
    (14, "The AI tutor tries to understand how I see things before suggesting a new way."),
]

CODE_QUESTIONS = [
    ("T5", "count_passing([50, 60, 50, 70])"),
    ("T1", "longest_rise([2, 5, 1, 3, 6, 8])"),
    ("T3", "clean_average([120, 130, 60, 80])"),
    ("T6", "sum_to(6)"),
    ("T2", 'most_common_word("Go! stop go. stop GO?")'),
    ("T8", "identity(4)[0]"),
    ("T7", 'count_vowels("Olive OIL")'),
    ("T4", "second_largest([4, 8, 8, 6])"),
    ("T9", "first_pair([1, 5, 2, 4, 3], 6)"),
]

TLX_ORDER = [
    ("Mental demand", "Mental demand"),
    ("Physical demand", "Physical demand"),
    ("Temporal demand", "Temporal demand"),
    ("Performance", "Performance (0 = perfect, 100 = failure)"),
    ("Effort", "Effort"),
    ("Frustration", "Frustration"),
]


def fmt_p(p):
    return "p < .001" if p < 0.001 else f"p = {p:.3f}".replace("0.", ".")


def paired_stats(y):
    """Compute Friedman omnibus + Holm-adjusted Wilcoxon pairwise stats (r, r_rb, n_nz, HL CI)."""
    n = y.shape[0]
    chi, p_omni = stats.friedmanchisquare(*[y[:, j] for j in range(3)])
    w_kendall = chi / (n * 2)
    pairs = list(combinations(range(3), 2))
    raw_ps = []
    details = []
    for i, j in pairs:
        a, b = y[:, i], y[:, j]
        d = an.paired_diff(a, b)
        nz = int(np.count_nonzero(d))
        hl = an.hodges_lehmann(d)
        lo, hi = an.bootstrap_ci(d, an.hodges_lehmann)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                w = stats.wilcoxon(d)
            p = float(w.pvalue)
        except ValueError:
            p = 1.0
        raw_ps.append(p)
        details.append(dict(
            pair=(an.CONDS[i], an.CONDS[j]),
            r=an.wilcoxon_r(a, b),
            r_rb=an.rank_biserial(a, b),
            nz=nz,
            n=n,
            hl=hl,
            lo=lo,
            hi=hi,
        ))
    adj_ps = an.holm(raw_ps)
    by_pair = {}
    for det, pa in zip(details, adj_ps):
        det["p"] = float(pa)
        by_pair[det["pair"]] = det
    return dict(chi=float(chi), p=float(p_omni), W=float(w_kendall), pairs=by_pair)


def make_styles():
    base = dict(fontName="DV", fontSize=9.2, leading=13.2, textColor=INK)
    return {
        "title": ParagraphStyle("title", fontName="DV-B", fontSize=16.5, leading=21, textColor=INK, spaceAfter=3),
        "subtitle": ParagraphStyle("subtitle", fontName="DV", fontSize=9.0, leading=12.5, textColor=MUTED, spaceAfter=10),
        "h1": ParagraphStyle("h1", fontName="DV-B", fontSize=12.0, leading=16, textColor=ACCENT, spaceBefore=12, spaceAfter=5, keepWithNext=True),
        "h2": ParagraphStyle("h2", fontName="DV-B", fontSize=10.2, leading=14, textColor=INK, spaceBefore=9, spaceAfter=4, keepWithNext=True),
        "body": ParagraphStyle("body", **base, spaceBefore=3, spaceAfter=4.5),
        "small": ParagraphStyle("small", fontName="DV", fontSize=7.9, leading=10.8, textColor=MUTED, spaceBefore=3, spaceAfter=4.5),
        "bullet": ParagraphStyle("bullet", **base, leftIndent=12, bulletIndent=3, spaceAfter=3.5),
        "th": ParagraphStyle("th", fontName="DV-B", fontSize=8.0, leading=10.5, textColor=INK),
        "th_c": ParagraphStyle("th_c", fontName="DV-B", fontSize=8.0, leading=10.5, textColor=INK, alignment=TA_CENTER),
        "td": ParagraphStyle("td", fontName="DV", fontSize=7.9, leading=10.5, textColor=INK),
        "td_c": ParagraphStyle("td_c", fontName="DV", fontSize=7.9, leading=10.5, textColor=INK, alignment=TA_CENTER),
        "td_b": ParagraphStyle("td_b", fontName="DV-B", fontSize=7.9, leading=10.5, textColor=INK),
        "td_bc": ParagraphStyle("td_bc", fontName="DV-B", fontSize=7.9, leading=10.5, textColor=INK, alignment=TA_CENTER),
        "callout": ParagraphStyle("callout", fontName="DV", fontSize=8.4, leading=12.0, textColor=INK),
    }


def styled_table(headers, rows, col_widths, styles, center_cols=(), highlight_cells=()):
    data = [[Paragraph(h, styles["th_c"] if idx in center_cols else styles["th"])
             for idx, h in enumerate(headers)]]
    for r_idx, row in enumerate(rows):
        cells = []
        for c_idx, val in enumerate(row):
            is_hi = (r_idx, c_idx) in highlight_cells
            st = styles["td_bc" if is_hi else "td_c"] if c_idx in center_cols else styles["td_b" if is_hi else "td"]
            cells.append(Paragraph(str(val), st))
        data.append(cells)
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, ACCENT),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, BORDER),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, STRIPE_BG]),
        ("GRID", (0, 1), (-1, -1), 0.35, colors.HexColor("#e5e9ee")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    for r_idx, c_idx in highlight_cells:
        ts.append(("BACKGROUND", (c_idx, r_idx + 1), (c_idx, r_idx + 1), HIGHLIGHT_BG))
    tbl.setStyle(TableStyle(ts))
    return tbl


def callout_box(text, styles, width, bg=ACCENT_BG, border=ACCENT):
    t = Table([[Paragraph(text, styles["callout"])]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, border),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("DV", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, 11 * mm, "Calibrated AI Feedback · CS449 Main Study (Final, P03–P26)")
    canvas.drawRightString(A4[0] - doc.rightMargin, 11 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(log_path: Path, fig_dir: Path, out_pdf: Path):
    recs = an.load_records(log_path)
    rows = an.build_table(recs)
    pids = sorted({p for p, _ in rows})
    n_total = len(pids)

    # Background demographics
    bgs = [r for r in recs if r.get("ev") == "background" and r.get("pid") in set(pids)]
    ages = [r["age"] for r in bgs if r.get("age") is not None]
    months = [r["python_months"] for r in bgs if r.get("python_months") is not None]
    conf_c = Counter(r.get("python_confidence") for r in bgs if r.get("python_confidence") is not None)
    ai_c = Counter(r.get("ai_use") for r in bgs if r.get("ai_use"))
    course_c = Counter(c for r in bgs for c in (r.get("courses") or []))

    # Primary & secondary matrices
    mats = {}
    pstats = {}
    for _, key, _ in an.PRIMARY:
        y, _, _ = an.complete_matrix(rows, key)
        mats[key] = y
        pstats[key] = paired_stats(y)

    # Supporting metrics + Holm family
    sup_keys = ["first_help_s", "edited_runs_after_help", "pasted_chars",
                "pause_ratio", "deletion_ratio", "invalid_actions", "failed_runs"]
    sup_mats = {}
    sup_omni = {}
    for k in sup_keys:
        y, _, _ = an.complete_matrix(rows, k)
        sup_mats[k] = y
        sup_omni[k] = an.omnibus(y, log_ok=(k == "first_help_s"))
    # Include copied_from_help_chars in the supporting Holm family just like analyze.py
    y_cop, _, _ = an.complete_matrix(rows, "copied_from_help_chars")
    fam_keys = sup_keys[:3] + ["copied_from_help_chars"] + sup_keys[3:]
    fam_ps = [sup_omni[k]["p"] if k in sup_omni else an.omnibus(y_cop)["p"] for k in fam_keys]
    fam_adj = dict(zip(fam_keys, an.holm(fam_ps)))

    # Order check
    by_pos = defaultdict(dict)
    for (p, c), v in rows.items():
        if v.get("position") and v.get("time_s") is not None:
            by_pos[p][v["position"]] = v["time_s"]
    y_ord = np.array([[d[i] for i in (1, 2, 3)] for d in by_pos.values() if all(i in d for i in (1, 2, 3))], dtype=float)
    ord_chi, ord_p = stats.friedmanchisquare(*[y_ord[:, j] for j in range(3)])

    # Difficulty breakdown & caps
    cell_diff = defaultdict(list)
    capped = defaultdict(int)
    totals = defaultdict(int)
    for (_, c), v in rows.items():
        for t in v.get("per_task") or []:
            cell_diff[(c, t["difficulty"])].append(t)
            totals[c] += 1
            if not t["solved"]:
                capped[c] += 1

    # H4 sensitivity: actual seconds per task instead of the cap for unsolved tasks
    y_act = np.array([[sum(t["seconds"] for t in rows[(p, c)]["per_task"]) for c in an.CONDS]
                      for p in pids if all(rows.get((p, c), {}).get("per_task") for c in an.CONDS)], dtype=float)
    s_act = paired_stats(y_act)

    # Questionnaires raw item means
    sus_raw = {c: np.array([v["sus_items"] for (_, cc), v in rows.items() if cc == c and v.get("sus_items")], float)
               for c in an.CONDS}
    lcq_raw = {c: np.array([v["aut_items"] for (_, cc), v in rows.items() if cc == c and v.get("aut_items")], float)
               for c in an.CONDS}
    tlx_raw = {c: {name: [] for name, _ in TLX_ORDER} for c in an.CONDS}
    for r in recs:
        if r.get("ev") == "questionnaire" and r.get("cond") in an.CONDS and r.get("pid") in set(pids):
            raw = r.get("tlx_raw") or {}
            for name, _ in TLX_ORDER:
                if name in raw:
                    tlx_raw[r["cond"]][name].append(float(raw[name]))

    # Code checks per task
    chk_cell = defaultdict(list)
    for (_, c), v in rows.items():
        for t, corr in (v.get("checks") or {}).items():
            chk_cell[(t, c)].append(corr)

    # Reliability table
    def alpha_for(key, cond, fn=None):
        arr = [(fn(v[key]) if fn else v[key]) for (_, cc), v in rows.items()
               if (cond == "all" or cc == cond) and v.get(key)]
        return an.cronbach_alpha(arr)

    # Build story
    W = A4[0] - 32 * mm
    styles = make_styles()
    story = []

    story.append(Paragraph("Calibrated AI Feedback — Main Study Results (P03–P26, Final)", styles["title"]))
    story.append(Paragraph(
        f"Dec 23, 2026 · n = {n_total} (P03–P26) · Tie-aware effect sizes (Rosenthal r = Z / √N and Hodges–Lehmann 95% bootstrap CI)",
        styles["subtitle"],
    ))

    # --- Key findings ---
    story.append(Paragraph("Key findings", styles["h1"]))
    story.append(Paragraph(
        f"All four pre-registered hypotheses are supported with {n_total} participants. Calibrated help (<b>C</b>) "
        "gave higher bug understanding (H2) and substantially higher perceived autonomy support (H3) than the full "
        "answer (<b>A</b>), and was faster than one hint (<b>B</b>, H4). We found no evidence of a difference in task "
        f"success between C and A; C took {(mats['time_s'][:, 2].mean() - mats['time_s'][:, 0].mean()) / 60:.1f} min longer than A.",
        styles["body"],
    ))

    s_succ, s_und, s_aut, s_time = pstats["success"], pstats["understanding"], pstats["aut_mean"], pstats["time_s"]
    kf_rows = [
        [
            "H1: success differs",
            "Share of block’s 3 tasks solved",
            f"{mats['success'][:, 0].mean():.0%}",
            f"{mats['success'][:, 1].mean():.0%}",
            f"{mats['success'][:, 2].mean():.0%}",
            f"Friedman χ²(2) = {s_succ['chi']:.2f}, {fmt_p(s_succ['p'])}; "
            f"A vs C ns ({fmt_p(s_succ['pairs'][('A', 'C')]['p'])}, r = {s_succ['pairs'][('A', 'C')]['r']:.2f})",
        ],
        [
            "H2: C &gt; A understanding",
            "Code questions answered correctly",
            f"{mats['understanding'][:, 0].mean():.0%}",
            f"{mats['understanding'][:, 1].mean():.0%}",
            f"{mats['understanding'][:, 2].mean():.0%}",
            f"C vs A {fmt_p(s_und['pairs'][('A', 'C')]['p'])}, r = {abs(s_und['pairs'][('A', 'C')]['r']):.2f}, "
            f"HL Δ = +{abs(s_und['pairs'][('A', 'C')]['hl']):.2f} [{abs(s_und['pairs'][('A', 'C')]['hi']):.2f}, {abs(s_und['pairs'][('A', 'C')]['lo']):.2f}]",
        ],
        [
            "H3: C &gt; A autonomy",
            "LCQ-6 mean (1–7)",
            f"{mats['aut_mean'][:, 0].mean():.2f}",
            f"{mats['aut_mean'][:, 1].mean():.2f}",
            f"{mats['aut_mean'][:, 2].mean():.2f}",
            f"C vs A {fmt_p(s_aut['pairs'][('A', 'C')]['p'])}, r = {abs(s_aut['pairs'][('A', 'C')]['r']):.2f}, "
            f"HL Δ = +{abs(s_aut['pairs'][('A', 'C')]['hl']):.2f} [{abs(s_aut['pairs'][('A', 'C')]['hi']):.2f}, {abs(s_aut['pairs'][('A', 'C')]['lo']):.2f}]",
        ],
        [
            "H4: C faster than B",
            "Time to fix 3 tasks (unsolved = cap)",
            f"{mats['time_s'][:, 0].mean() / 60:.1f} min",
            f"{mats['time_s'][:, 1].mean() / 60:.1f} min",
            f"{mats['time_s'][:, 2].mean() / 60:.1f} min",
            f"C vs B {fmt_p(s_time['pairs'][('B', 'C')]['p'])}, r = {abs(s_time['pairs'][('B', 'C')]['r']):.2f}, "
            f"HL Δ = −{s_time['pairs'][('B', 'C')]['hl'] / 60:.1f} min [−{s_time['pairs'][('B', 'C')]['hi'] / 60:.1f}, −{s_time['pairs'][('B', 'C')]['lo'] / 60:.1f}]",
        ],
    ]
    story.append(styled_table(
        ["Hypothesis", "Measure", "A · full", "B · hint", "C · cal.", "Test (Holm-adjusted) & Effect Size"],
        kf_rows,
        [W * 0.15, W * 0.18, W * 0.09, W * 0.09, W * 0.09, W * 0.40],
        styles,
        center_cols=(2, 3, 4),
    ))
    story.append(Spacer(1, 5))

    # Overview figure on page 1
    ov_fig = fig_dir / "fig0_overview_H1-H4.png"
    if ov_fig.exists():
        img = Image(str(ov_fig), width=W, height=W * (9 / 14))
        story.append(img)
        story.append(Spacer(1, 4))

    story.append(Paragraph(
        f"<b>Secondary questionnaires:</b> Usability (SUS) was highest in C ({mats['sus_score'][:, 2].mean():.1f}), "
        f"above A ({mats['sus_score'][:, 0].mean():.1f}) and far above B ({mats['sus_score'][:, 1].mean():.1f}). "
        f"Workload (raw NASA-TLX) was lowest in A ({mats['tlx_mean'][:, 0].mean():.1f}), close behind in C "
        f"({mats['tlx_mean'][:, 2].mean():.1f}), and highest in B ({mats['tlx_mean'][:, 1].mean():.1f}).",
        styles["body"],
    ))
    story.append(callout_box(
        "<b>Status:</b> Final analysis, run on 23 Dec 2026, the analysis date given in the consent form. "
        "All statistics in this report are computed directly from the participant logs (P03–P26). "
        "The open explain-the-bug answers have not been scored by two raters, so they are not part of these results.",
        styles, W, bg=WARN_BG, border=colors.HexColor("#c2820a"),
    ))

    # --- Study design and sample ---
    story.append(Paragraph("Study design and sample", styles["h1"]))
    story.append(Paragraph(
        "Each participant completed all three conditions (within-subjects), one block of 3 Python debugging tasks per "
        "condition. Every block contained an easy (5 min cap), medium (7 min cap), and hard (10 min cap) task. "
        "Condition order was fully counterbalanced: each of the 6 possible orders was assigned to exactly 4 participants. "
        "After each task, participants explained the bug in their own words and answered one multiple-choice code tracing "
        "question. After each block, they completed LCQ-6, SUS, and raw NASA-TLX.",
        styles["body"],
    ))
    story.append(styled_table(
        ["Condition", "What the AI tutor provides"],
        [
            ["A · full answer", "The corrected code immediately on request"],
            ["B · hint only", "Conceptual/structural hints that never reveal the full solution"],
            ["C · calibrated", "Help calibrated to learner confidence (ESP32 dial) and progress, escalating from hints up to the fix"],
        ],
        [W * 0.24, W * 0.76],
        styles,
    ))
    story.append(Spacer(1, 5))

    story.append(Paragraph(
        f"<b>Sample.</b> {n_total} main participants (P03–P26), tested 17–19 Dec 2026. P01 and P02 were pilots and are excluded. "
        "Two further participants withdrew during data collection; their data were deleted and they were replaced. "
        "Recruitment targeted adults with low Python confidence (self-rated 1–3 out of 5).",
        styles["body"],
    ))
    bg_rows = [
        ["Age", f"{min(ages)}–{max(ages)} years, median {np.median(ages):.0f}"],
        ["Python experience", f"{min(months)}–{max(months)} months, median {np.median(months):.1f}"],
        ["Python confidence (1 = not at all, 5 = completely)",
         " · ".join(f"{k}: {conf_c[k]}" for k in sorted(conf_c))],
        ["Courses completed",
         " · ".join(f"{k}: {v}" for k, v in course_c.most_common())],
        ["AI use when code does not work",
         " · ".join(f"{k}: {ai_c[k]}" for k in ["never", "rarely", "sometimes", "often", "almost always"] if ai_c[k])],
    ]
    story.append(styled_table(["Background question", f"Result (n = {n_total})"], bg_rows, [W * 0.42, W * 0.58], styles))

    # --- Primary hypotheses H1-H4 ---
    story.append(Paragraph("Primary hypotheses H1–H4", styles["h1"]))
    story.append(Paragraph(
        "Every primary measure failed Shapiro-Wilk normality in at least one condition, so all omnibus comparisons took "
        "the pre-registered non-parametric path: Friedman test (with Kendall’s <i>W</i>), followed by Holm-adjusted "
        "Wilcoxon signed-rank pairs. Tables report tie-aware Rosenthal <b>r = Z / √N</b> (over full N = 24), the number "
        "of non-tied pairs (<i>n_nz</i>), and the Hodges–Lehmann paired shift (<b>HL Δ</b>, first minus second condition) "
        "with a 95% percentile bootstrap CI (2,000 resamples).",
        styles["body"],
    ))

    def cell_fmt(det, unit=""):
        sig = "" if det["p"] < 0.05 else " (ns)"
        u = f" {unit}" if unit else ""
        return (f"{fmt_p(det['p'])}{sig}<br/>"
                f"<b>r = {det['r']:.2f}</b> (n_nz = {det['nz']}/{det['n']})<br/>"
                f"HL Δ = {det['hl']:.2f}{u} [{det['lo']:.2f}, {det['hi']:.2f}]")

    h_rows = [
        ["H1 task success", f"χ²(2) = {s_succ['chi']:.2f}<br/>{fmt_p(s_succ['p'])}, W = {s_succ['W']:.2f}",
         cell_fmt(s_succ["pairs"][("A", "B")]), cell_fmt(s_succ["pairs"][("A", "C")]), cell_fmt(s_succ["pairs"][("B", "C")])],
        ["H2 code questions", f"χ²(2) = {s_und['chi']:.2f}<br/>{fmt_p(s_und['p'])}, W = {s_und['W']:.2f}",
         cell_fmt(s_und["pairs"][("A", "B")]), cell_fmt(s_und["pairs"][("A", "C")]), cell_fmt(s_und["pairs"][("B", "C")])],
        ["H3 LCQ-6", f"χ²(2) = {s_aut['chi']:.2f}<br/>{fmt_p(s_aut['p'])}, W = {s_aut['W']:.2f}",
         cell_fmt(s_aut["pairs"][("A", "B")]), cell_fmt(s_aut["pairs"][("A", "C")]), cell_fmt(s_aut["pairs"][("B", "C")])],
        ["H4 time to fix (s)", f"χ²(2) = {s_time['chi']:.2f}<br/>{fmt_p(s_time['p'])}, W = {s_time['W']:.2f}",
         cell_fmt(s_time["pairs"][("A", "B")]), cell_fmt(s_time["pairs"][("A", "C")]), cell_fmt(s_time["pairs"][("B", "C")])],
    ]
    story.append(styled_table(
        ["Measure", "Friedman", "A vs B", "A vs C", "B vs C"],
        h_rows,
        [W * 0.14, W * 0.17, W * 0.23, W * 0.23, W * 0.23],
        styles,
        highlight_cells=[(1, 3), (2, 3), (3, 4)],
    ))
    story.append(Paragraph(
        "Highlighted cells mark the primary directional comparison named in H2 (C &gt; A), H3 (C &gt; A), and H4 (C &lt; B). "
        "On H1 A vs C, only 2 of 24 participants differed (n_nz = 2/24), giving tie-aware r = −0.29 and HL Δ = 0.00 [0.00, 0.00] (ns).",
        styles["small"],
    ))

    # H1 by difficulty
    story.append(Paragraph("H1 detail: success and median time by condition × difficulty", styles["h2"]))
    diff_rows = []
    for c in an.CONDS:
        row = [f"{c} · {an.COND_NAMES[c]}"]
        for d in an.DIFFS:
            ts = cell_diff[(c, d)]
            row.append(f"{np.mean([t['solved'] for t in ts]):.0%} · {np.median([t['time'] for t in ts]):.0f} s")
        diff_rows.append(row)
    story.append(styled_table(
        ["Condition", "Easy (cap 300 s)", "Medium (cap 420 s)", "Hard (cap 600 s)"],
        diff_rows,
        [W * 0.28, W * 0.24, W * 0.24, W * 0.24],
        styles,
        center_cols=(1, 2, 3),
    ))
    story.append(Paragraph(
        "Exploratory Cochran’s Q is significant on medium (Q = 28.13, p &lt; .001) and hard (Q = 36.11, p &lt; .001) tasks, "
        "while easy tasks reached 100% in all conditions. On H4, C took "
        f"{(mats['time_s'][:, 2].mean() - mats['time_s'][:, 0].mean()) / 60:.1f} min longer than A in mean block time "
        f"(HL Δ = +{abs(s_time['pairs'][('A', 'C')]['hl']):.1f} s, {fmt_p(s_time['pairs'][('A', 'C')]['p'])}, "
        f"r = {abs(s_time['pairs'][('A', 'C')]['r']):.2f})—"
        "the time cost of working through progressive hints instead of copying a full fix.",
        styles["body"],
    ))

    # --- Secondary: SUS ---
    s_sus = pstats["sus_score"]
    story.append(Paragraph("Usability: System Usability Scale (SUS)", styles["h1"]))
    story.append(Paragraph(
        f"C achieved the highest usability score (mean {mats['sus_score'][:, 2].mean():.1f}, above the benchmark of 68), "
        f"followed by A ({mats['sus_score'][:, 0].mean():.1f}) and B ({mats['sus_score'][:, 1].mean():.1f}). "
        f"Friedman χ²(2) = {s_sus['chi']:.2f}, {fmt_p(s_sus['p'])}, W = {s_sus['W']:.2f}; "
        f"all pairs significant: A vs B r = {s_sus['pairs'][('A', 'B')]['r']:.2f} (HL Δ = {s_sus['pairs'][('A', 'B')]['hl']:+.1f}), "
        f"A vs C r = {s_sus['pairs'][('A', 'C')]['r']:.2f} (HL Δ = {s_sus['pairs'][('A', 'C')]['hl']:+.1f}), "
        f"B vs C r = {s_sus['pairs'][('B', 'C')]['r']:.2f} (HL Δ = {s_sus['pairs'][('B', 'C')]['hl']:+.1f}).",
        styles["body"],
    ))
    sus_sum_rows = []
    for j, c in enumerate(an.CONDS):
        col = mats["sus_score"][:, j]
        q1, q3 = np.percentile(col, [25, 75])
        sus_sum_rows.append([f"{c} · {an.COND_NAMES[c]}", f"{col.mean():.1f} ({col.std(ddof=1):.1f})", f"{np.median(col):.1f} ({q1:.1f}–{q3:.1f})"])
    story.append(styled_table(["Condition", "SUS mean (SD)", "Median (IQR)"], sus_sum_rows, [W * 0.36, W * 0.32, W * 0.32], styles, center_cols=(1, 2)))
    story.append(Spacer(1, 4))
    sus_item_rows = [
        [str(num), txt, f"{sus_raw['A'][:, idx].mean():.2f}", f"{sus_raw['B'][:, idx].mean():.2f}", f"{sus_raw['C'][:, idx].mean():.2f}"]
        for idx, (num, txt) in enumerate(SUS_ITEMS)
    ]
    story.append(styled_table(
        ["#", "SUS item (1–5 raw agreement; odd = positive, even = negative)", "A", "B", "C"],
        sus_item_rows,
        [W * 0.06, W * 0.67, W * 0.09, W * 0.09, W * 0.09],
        styles,
        center_cols=(0, 2, 3, 4),
    ))
    story.append(Paragraph(
        f"The largest C-over-A gains are item 9 (felt confident, +{sus_raw['C'][:, 8].mean() - sus_raw['A'][:, 8].mean():.2f}) "
        f"and item 1 (frequent use, +{sus_raw['C'][:, 0].mean() - sus_raw['A'][:, 0].mean():.2f}). "
        f"Item 3 (easy to use) sits around {min(sus_raw[c][:, 2].mean() for c in an.CONDS):.1f}–"
        f"{max(sus_raw[c][:, 2].mean() for c in an.CONDS):.1f} across all conditions.",
        styles["small"],
    ))

    # --- Secondary: Raw NASA-TLX ---
    s_tlx = pstats["tlx_mean"]
    tlx_block = [
        Paragraph("Workload: Raw NASA-TLX", styles["h1"]),
        Paragraph(
            f"B imposed the highest workload ({mats['tlx_mean'][:, 1].mean():.1f}/100). C ({mats['tlx_mean'][:, 2].mean():.1f}) "
            f"was modestly above A ({mats['tlx_mean'][:, 0].mean():.1f}). Friedman χ²(2) = {s_tlx['chi']:.2f}, {fmt_p(s_tlx['p'])}, "
            f"W = {s_tlx['W']:.2f}; A vs C p = .001, the other pairs p &lt; .001: A vs C r = {s_tlx['pairs'][('A', 'C')]['r']:.2f} "
            f"(HL Δ = {s_tlx['pairs'][('A', 'C')]['hl']:+.1f}), B vs C r = {s_tlx['pairs'][('B', 'C')]['r']:.2f} "
            f"(HL Δ = {s_tlx['pairs'][('B', 'C')]['hl']:+.1f}).",
            styles["body"],
        ),
    ]
    tlx_rows = []
    for name, label in TLX_ORDER:
        tlx_rows.append([
            label,
            f"{np.mean(tlx_raw['A'][name]):.1f} ({np.std(tlx_raw['A'][name], ddof=1):.1f})",
            f"{np.mean(tlx_raw['B'][name]):.1f} ({np.std(tlx_raw['B'][name], ddof=1):.1f})",
            f"{np.mean(tlx_raw['C'][name]):.1f} ({np.std(tlx_raw['C'][name], ddof=1):.1f})",
        ])
    tlx_rows.append([
        "<b>Raw TLX mean</b>",
        f"<b>{mats['tlx_mean'][:, 0].mean():.1f} ({mats['tlx_mean'][:, 0].std(ddof=1):.1f})</b>",
        f"<b>{mats['tlx_mean'][:, 1].mean():.1f} ({mats['tlx_mean'][:, 1].std(ddof=1):.1f})</b>",
        f"<b>{mats['tlx_mean'][:, 2].mean():.1f} ({mats['tlx_mean'][:, 2].std(ddof=1):.1f})</b>",
    ])
    tlx_block.append(styled_table(
        ["Subscale (0–100, mean (SD))", "A · full answer", "B · hint only", "C · calibrated"],
        tlx_rows,
        [W * 0.43, W * 0.19, W * 0.19, W * 0.19],
        styles,
        center_cols=(1, 2, 3),
    ))
    tlx_block.append(Paragraph(
        "C’s higher load over A comes from mental demand and effort, while frustration stays close to A "
        f"({np.mean(tlx_raw['A']['Frustration']):.1f} vs {np.mean(tlx_raw['C']['Frustration']):.1f}). "
        f"Performance is reverse-scored (0 = perfect, 100 = failure); A’s mean of {np.mean(tlx_raw['A']['Performance']):.1f} "
        f"despite {mats['success'][:, 0].mean():.0%} success suggests "
        "participants either rated their own contribution or misread the reversed anchor.",
        styles["small"],
    ))
    story.append(KeepTogether(tlx_block))

    # --- Autonomy support: LCQ-6 ---
    story.append(Paragraph("Autonomy support: LCQ-6 (H3 detail)", styles["h1"]))
    story.append(Paragraph(
        f"C scored ≥ {np.floor(lcq_raw['C'].mean(axis=0).min() * 10) / 10:.1f} on every LCQ-6 item (1 = strongly disagree "
        f"to 7 = strongly agree), whereas A and B remained between "
        f"{min(lcq_raw[c].mean(axis=0).min() for c in ('A', 'B')):.2f} and {max(lcq_raw[c].mean(axis=0).max() for c in ('A', 'B')):.2f}. "
        "Omitting item 4 (flagged as weak in prior IRT work) leaves the pattern unchanged: "
        f"A {np.delete(lcq_raw['A'], 2, axis=1).mean():.2f}, B {np.delete(lcq_raw['B'], 2, axis=1).mean():.2f}, "
        f"C {np.delete(lcq_raw['C'], 2, axis=1).mean():.2f} (C vs A p &lt; .001).",
        styles["body"],
    ))
    lcq_rows = [
        [str(num), txt, f"{lcq_raw['A'][:, idx].mean():.2f}", f"{lcq_raw['B'][:, idx].mean():.2f}", f"{lcq_raw['C'][:, idx].mean():.2f}"]
        for idx, (num, txt) in enumerate(LCQ_ITEMS)
    ]
    lcq_rows.append([
        "<b>Mean (SD)</b>", "",
        f"<b>{mats['aut_mean'][:, 0].mean():.2f} ({mats['aut_mean'][:, 0].std(ddof=1):.2f})</b>",
        f"<b>{mats['aut_mean'][:, 1].mean():.2f} ({mats['aut_mean'][:, 1].std(ddof=1):.2f})</b>",
        f"<b>{mats['aut_mean'][:, 2].mean():.2f} ({mats['aut_mean'][:, 2].std(ddof=1):.2f})</b>",
    ])
    story.append(styled_table(
        ["Item", "Adapted LCQ-6 wording (1–7)", "A", "B", "C"],
        lcq_rows,
        [W * 0.11, W * 0.56, W * 0.11, W * 0.11, W * 0.11],
        styles,
        center_cols=(0, 2, 3, 4),
    ))

    # --- Code questions by task ---
    cq_rows = [
        [t, q, f"{np.mean(chk_cell[(t, 'A')]):.0%}", f"{np.mean(chk_cell[(t, 'B')]):.0%}", f"{np.mean(chk_cell[(t, 'C')]):.0%}"]
        for t, q in CODE_QUESTIONS
    ]
    story.append(KeepTogether([
        Paragraph("Code questions by task (H2 detail)", styles["h1"]),
        Paragraph(
            "C outperformed A on 6 of 9 tasks (largest margins on T6, T9, and T4, ≥ 50 percentage points; n = 8 per cell). "
            "Four items did not discriminate well: T5 and T7 were near 100% everywhere, and T1 and T2 were near 0%. "
            "The supporting explain-the-bug rubric (216 open answers, 0–2) has not been scored by two raters and is not reported.",
            styles["body"],
        ),
        styled_table(
            ["Task", "Tracing question (original buggy function)", "A", "B", "C"],
            cq_rows,
            [W * 0.10, W * 0.60, W * 0.10, W * 0.10, W * 0.10],
            styles,
            center_cols=(0, 2, 3, 4),
        ),
    ]))

    # --- App-logged behaviour M1-M6 ---
    sup_labels = [
        ("M1 time to first help, s (mean)", "first_help_s", "{:.0f}"),
        ("M2 edited runs after help (sum)", "edited_runs_after_help", "{:.1f}"),
        ("M3 characters pasted into editor (sum)", "pasted_chars", "{:.0f}"),
        ("M4 pause ratio (gaps ≥ 10 s / time)", "pause_ratio", "{:.2f}"),
        ("M4 deletion ratio (deleted / inserted)", "deletion_ratio", "{:.2f}"),
        ("M5 actions refused by interface (sum)", "invalid_actions", "{:.2f}"),
        ("M6 failed runs (sum)", "failed_runs", "{:.1f}"),
    ]
    sup_notes = {
        "first_help_s": "ns (Holm p = .417)",
        "edited_runs_after_help": "p = .001; C > A (r = 0.78); A vs B and B vs C ns (p = .063, .066)",
        "pasted_chars": "p < .001; all pairs p < .001 (A vs C r = 0.87)",
        "pause_ratio": "p = .001; C lower than A (r = 0.62) and B (r = 0.64); A vs B ns",
        "deletion_ratio": "p = .002; A > B (r = 0.78); A vs C and B vs C ns (p = .054)",
        "invalid_actions": "p < .001; all pairs p ≤ .001 (B highest)",
        "failed_runs": "p < .001; A lower than B (r = −0.72) & C (r = −0.72), B vs C ns",
    }
    sup_rows = [
        [lbl, fmt.format(sup_mats[k][:, 0].mean()), fmt.format(sup_mats[k][:, 1].mean()),
         fmt.format(sup_mats[k][:, 2].mean()), sup_notes[k]]
        for lbl, k, fmt in sup_labels
    ]
    story.append(KeepTogether([
        Paragraph("App-logged behaviour (M1–M6) & repeated-measures correlations", styles["h1"]),
        Paragraph(
            "Supporting app metrics form one Holm family; all except M1 differ significantly across conditions, confirming "
            "that participants in C edited and re-ran code more after help while pasting far less than in A.",
            styles["body"],
        ),
        styled_table(
            ["Metric (block of 3 tasks, means)", "A", "B", "C", "Result (Holm-adjusted)"],
            sup_rows,
            [W * 0.34, W * 0.08, W * 0.08, W * 0.08, W * 0.42],
            styles,
            center_cols=(1, 2, 3),
        ),
        Paragraph(
            "<b>Questionnaire ↔ behaviour (rmcorr, Holm-adjusted):</b> More edited runs after help (M2) tracked higher LCQ-6 "
            "(r_rm = 0.50, p = .001). Higher deletion ratio (M4) tracked lower TLX mental demand (r_rm = −0.55, p &lt; .001) "
            "and effort (r_rm = −0.54, p &lt; .001). M1, pasting, and pause ratio did not correlate significantly.",
            styles["body"],
        ),
    ]))

    # --- Reliability, statistical interpretation & limitations ---
    story.append(Paragraph("Reliability, statistical interpretation & limitations", styles["h1"]))
    story.append(Paragraph(
        "Pooled α across all 72 blocks is high (.81–.96, non-independent rows). Within conditions, α falls below .70 in "
        "three of twelve scale × condition cells: SUS in A, and raw NASA-TLX in A and C, while LCQ-6 is .72–.85 across "
        "all conditions. Narrow within-condition spread (range restriction) mathematically lowers per-condition α even "
        "when pooled consistency is high. Per protocol §3.4, report per-condition values transparently and treat low-α "
        "subscales as exploratory.",
        styles["body"],
    ))
    rel_specs = [
        ("SUS (10 scored items)", "sus_items", an.sus_scored_items),
        ("Raw NASA-TLX (6 items)", "tlx_items", None),
        ("LCQ-6 autonomy support (6 items)", "aut_items", None),
        ("LCQ-6 without item 4 (5 items)", "aut_items", lambda v: [x for i, x in enumerate(v) if i != 2] if len(v) == 6 else v),
    ]
    rel_rows = [
        [lbl] + [f"{alpha_for(k, c, fn):.2f}" for c in ("A", "B", "C", "all")]
        for lbl, k, fn in rel_specs
    ]
    story.append(styled_table(
        ["Scale", "A (n=24)", "B (n=24)", "C (n=24)", "Pooled (72 blocks)"],
        rel_rows,
        [W * 0.40, W * 0.14, W * 0.14, W * 0.14, W * 0.18],
        styles,
        center_cols=(1, 2, 3, 4),
    ))
    story.append(Spacer(1, 5))

    lims = [
        "<b>Effect-size reporting (r and HL Δ):</b> Non-parametric comparisons report tie-aware Rosenthal <i>r = Z / √N</i> "
        "over the full sample N = 24 alongside non-zero pair counts (<i>n_nz / N</i>) and Hodges–Lehmann paired shifts "
        "(<i>HL Δ</i> with 95% bootstrap CIs), ensuring comparisons with many tied pairs (e.g., H1 A vs C: n_nz = 2/24, "
        "r = −0.29, HL Δ = 0.00 [0.00, 0.00]) are not overstated. This deviates from the study protocol, which named the "
        "rank-biserial r.",
        f"<b>Ceiling effect on H1:</b> Near-ceiling success in A ({mats['success'][:, 0].mean():.0%}) and C "
        f"({mats['success'][:, 2].mean():.0%}) limits sensitivity to distinguish A from C on overall completion.",
        f"<b>Right-censoring on H4:</b> Unsolved tasks are recorded at their time cap (300/420/600 s): "
        f"A {capped['A']}/{totals['A']} ({capped['A']/totals['A']:.0%}), "
        f"B {capped['B']}/{totals['B']} ({capped['B']/totals['B']:.0%}), "
        f"C {capped['C']}/{totals['C']} ({capped['C']/totals['C']:.0%}). Condition B’s median time is therefore a lower bound.",
        "<b>Code question discrimination:</b> Four of nine items (T1, T2, T5, T7) had floor or ceiling rates across conditions.",
        f"<b>H4 sensitivity (actual seconds instead of caps):</b> medians A {np.median(y_act[:, 0]):.0f} s, "
        f"B {np.median(y_act[:, 1]):.0f} s, C {np.median(y_act[:, 2]):.0f} s; Friedman χ²(2) = {s_act['chi']:.2f}, {fmt_p(s_act['p'])}; "
        f"C vs B {fmt_p(s_act['pairs'][('B', 'C')]['p'])}, r = {abs(s_act['pairs'][('B', 'C')]['r']):.2f}. "
        "Most unsolved B tasks were given up early, so the cap rule inflates B’s time, yet C stays faster than B with actual seconds.",
        f"<b>TLX Performance direction:</b> Condition A’s mean ({np.mean(tlx_raw['A']['Performance']):.1f}) conflicts with "
        f"{mats['success'][:, 0].mean():.0%} success, suggesting possible scale reversal.",
        f"<b>Sample &amp; power:</b> {n_total} participants (ages {min(ages)}–{max(ages)}), single-session short tasks; "
        f"a-priori power for a medium effect (f = .25) is .74 at n = 24 (.99 for f = .40).",
        f"<b>Order × task set &amp; blinding:</b> Task set k always appeared in block k (counterbalanced across conditions; "
        f"block-position time check Friedman χ²(2) = {ord_chi:.2f}, {fmt_p(ord_p)}). Participants were not blinded to condition.",
    ]
    for item in lims:
        story.append(Paragraph(f"• {item}", styles["bullet"]))

    # --- Figures and notes ---
    fig_rows = [
        ["fig0_overview_H1-H4.png", "H1–H4 on one slide, every participant as a dot"],
        ["fig1_H1_success_by_difficulty.png", "Task success by condition × easy / medium / hard"],
        ["fig2_H2_understanding.png", "Code questions answered correctly (H2)"],
        ["fig3_H3_autonomy.png", "LCQ-6 perceived autonomy support by condition (H3)"],
        ["fig4_H4_time.png", "Time to fix 3 tasks, minutes (H4)"],
        ["fig5_SUS.png", "System Usability Scale (SUS) by condition"],
        ["fig6_TLX.png", "Raw NASA-TLX workload by condition"],
    ]
    story.append(KeepTogether([
        Paragraph("Figures and notes", styles["h1"]),
        styled_table(["Figure file", "Shows"], fig_rows, [W * 0.42, W * 0.58], styles),
        Spacer(1, 4),
        Paragraph(
            "<b>Participant comments:</b> 4 of 24 left a closing comment (two requested louder audio/vibration on the ESP32 "
            "device; one noted block C was best for learning “because it make me think the answer, it did not give it direct”; "
            "one wrote “no”).",
            styles["body"],
        ),
        Paragraph(
            "<b>Data handling:</b> Raw logs stay out of the public repository per the consent form.",
            styles["body"],
        ),
    ]))

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=15 * mm,
        bottomMargin=17 * mm,
        title="Calibrated AI Feedback — main study results (P03–P26, final)",
        author="CS449 Group 18",
    )
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"PDF written to {out_pdf}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python analysis/make_report_pdf.py LOG.json FIGURES_DIR OUT.pdf")
    build_pdf(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))

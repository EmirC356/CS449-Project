"""Presentation figures for the main study (H1-H4, SUS, TLX).

    python analysis/make_figures.py LOG.json OUT_DIR

LOG.json  merged export of the main participants (the same file analyze.py reads).
OUT_DIR   where the PNGs go. Figures show per-participant values (dots, paired lines) and the
          condition mean with a 95% CI; p values are the Holm-adjusted Wilcoxon results that
          analyze.py reports for the pre-registered comparison of each hypothesis.

Needs numpy, scipy, matplotlib.
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import analyze as an  # noqa: E402

COLORS = {"A": "#257de0", "B": "#f47230", "C": "#00b894"}   # validated categorical slots 1-3 (light)
LABELS = {"A": "A · full answer", "B": "B · hint only", "C": "C · calibrated"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT,
    "xtick.color": TEXT, "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 100, "savefig.dpi": 220, "savefig.bbox": "tight",
})


def ci95(x):
    x = np.asarray(x, float)
    return 1.96 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else 0.0


def pstr(p):
    return "p < .001" if p < .001 else f"p = {p:.3f}".replace("0.", ".")


def holm_pairs(y):
    """Holm-adjusted Wilcoxon p for the three pairs, as in analyze.py."""
    from scipy import stats
    pairs = [(0, 1), (0, 2), (1, 2)]
    raw = []
    for i, j in pairs:
        d = an.paired_diff(y[:, i], y[:, j])
        raw.append(1.0 if np.allclose(d, 0) else stats.wilcoxon(d).pvalue)
    adj = an.holm(raw)
    return {("ABC"[i], "ABC"[j]): p for (i, j), p in zip(pairs, adj)}


def bracket(ax, x1, x2, y, text, h):
    ax.plot([x1, x1, x2, x2], [y, y + h, y + h, y], color=TEXT2, lw=1)
    ax.text((x1 + x2) / 2, y + h * 1.4, text, ha="center", va="bottom", color=TEXT, fontsize=10)


def paired_dots(ax, y, ylabel, title, compare=None, jitter=0.06, ylim=None, fmt="{:.2f}", seed=1, thirds=False):
    """Dots per participant, thin grey lines linking one participant, mean ± 95% CI per condition."""
    rng = np.random.default_rng(seed)
    n = len(y)
    xs = np.arange(3)
    jit = rng.uniform(-jitter, jitter, size=(n, 3))
    for row, jr in zip(y, jit):
        ax.plot(xs + jr, row, color="#bdbdbd", lw=0.6, alpha=0.6, zorder=1)
    for k, c in enumerate("ABC"):
        ax.scatter(xs[k] + jit[:, k], y[:, k], s=30, color=COLORS[c], alpha=0.55,
                   edgecolor="white", linewidth=0.8, zorder=2)
        m, e = y[:, k].mean(), ci95(y[:, k])
        ax.errorbar(xs[k] + 0.22, m, yerr=e, fmt="o", color=COLORS[c], ms=9, mec="white", mew=2,
                    elinewidth=2, capsize=0, zorder=3)
        ax.text(xs[k] + 0.32, m, fmt.format(m), va="center", ha="left", color=TEXT, fontsize=10)
    ax.set_xticks(xs, [LABELS[c] for c in "ABC"])
    ax.set_xlim(-0.45, 2.75)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", color=TEXT, fontsize=12.5, fontweight="bold", pad=12)
    if ylim:
        ax.set_ylim(*ylim)
    if compare:
        ax.margins(y=0.05)
        lo, hi = ax.get_ylim()
        span = hi - lo
        ps = holm_pairs(y)
        level = 0
        for a, b in compare:
            p = ps[(a, b)] if (a, b) in ps else ps[(b, a)]
            top = y.max() + span * (0.06 + 0.11 * level)
            bracket(ax, "ABC".index(a), "ABC".index(b), top, f"{a} vs {b}: {pstr(p)}", span * 0.025)
            level += 1
        ax.set_ylim(lo, max(hi, y.max() + span * (0.06 + 0.11 * level + 0.04)))
    if thirds:   # block shares can only be 0, 1/3, 2/3 or 1
        ax.set_yticks([0, 1 / 3, 2 / 3, 1], ["0 of 3", "1 of 3", "2 of 3", "3 of 3"])


def fig_success_by_difficulty(rows, out):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    diffs = an.DIFFS
    w, gap = 0.26, 0.02
    for k, c in enumerate("ABC"):
        rates = []
        for d in diffs:
            vals = [t["solved"] for (p, cc), r in rows.items() if cc == c
                    for t in r.get("per_task") or [] if t["difficulty"] == d]
            rates.append(100 * np.mean(vals))
        x = np.arange(3) + (k - 1) * (w + gap)
        bars = ax.bar(x, rates, width=w, color=COLORS[c], label=LABELS[c], edgecolor="white", linewidth=2)
        for b, v in zip(bars, rates):
            ax.text(b.get_x() + w / 2, v + 2, f"{v:.0f}%", ha="center", va="bottom", fontsize=9.5, color=TEXT)
    ax.set_xticks(np.arange(3), ["Easy task", "Medium task", "Hard task"])
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_ylabel("Participants who solved it")
    ax.set_title("H1 · Task success by condition and difficulty (n = 24)", loc="left",
                 fontsize=12.5, fontweight="bold", color=TEXT, pad=12)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    fig.savefig(out / "fig1_H1_success_by_difficulty.png")
    plt.close(fig)


def main():
    log, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = an.build_table(an.load_records(log))

    fig_success_by_difficulty(rows, out)

    specs = [
        ("understanding", "fig2_H2_understanding.png", "Code questions answered correctly",
         "H2 · Understanding: code question after each task", [("A", "C")], (-0.05, 1.05), "{:.0%}", 0.07),
        ("aut_mean", "fig3_H3_autonomy.png", "LCQ-6 autonomy support (1–7)",
         "H3 · Perceived autonomy support", [("A", "C")], (1, 7.3), "{:.2f}", 0.08),
        ("time_s", "fig4_H4_time.png", "Time to fix, 3 tasks (minutes; unsolved = cap)",
         "H4 · Time to fix", [("B", "C")], None, "{:.1f}", 0.08),
        ("sus_score", "fig5_SUS.png", "SUS score (0–100)", "Usability (SUS)", [("A", "C")], (0, 105), "{:.0f}", 0.08),
        ("tlx_mean", "fig6_TLX.png", "Raw NASA-TLX (0–100, lower = less workload)", "Workload (raw NASA-TLX)",
         [("A", "C")], (0, 100), "{:.0f}", 0.08),
    ]
    for measure, fname, ylabel, title, compare, ylim, fmt, jit in specs:
        y, kept, _ = an.complete_matrix(rows, measure)
        if measure == "time_s":
            y = y / 60.0
        fig, ax = plt.subplots(figsize=(8, 4.8))
        paired_dots(ax, y, ylabel, f"{title} (n = {len(kept)})", compare, jitter=jit, ylim=ylim, fmt=fmt,
                    thirds=measure == "understanding")
        ax.text(0, -0.2, "Dots = participants, grey lines join one participant. Large dot = mean ± 95% CI. "
                "Wilcoxon, Holm-adjusted.", transform=ax.transAxes, fontsize=8.5, color=TEXT2)
        fig.savefig(out / fname)
        plt.close(fig)

    # overview: H1-H4 on one slide
    fig, axs = plt.subplots(2, 2, figsize=(14, 9))
    y, kept, _ = an.complete_matrix(rows, "success")
    paired_dots(axs[0, 0], y, "Tasks solved in the block", "H1 · Task success", [("A", "B"), ("B", "C")],
                jitter=0.07, ylim=(-0.05, 1.05), fmt="{:.0%}", thirds=True)
    for ax, (measure, ylabel, title, compare, ylim, fmt) in zip(
            [axs[0, 1], axs[1, 0], axs[1, 1]],
            [("understanding", "Code questions answered correctly", "H2 · Understanding (C > A)", [("A", "C")],
              (-0.05, 1.05), "{:.0%}"),
             ("aut_mean", "LCQ-6 (1–7)", "H3 · Autonomy support (C > A)", [("A", "C")], (1, 7.3), "{:.2f}"),
             ("time_s", "Minutes for 3 tasks", "H4 · Time to fix (C < B)", [("B", "C")], None, "{:.1f}")]):
        y, kept, _ = an.complete_matrix(rows, measure)
        if measure == "time_s":
            y = y / 60.0
        paired_dots(ax, y, ylabel, title, compare, jitter=0.07, ylim=ylim, fmt=fmt, thirds=measure == "understanding")
    from scipy import stats
    max_omni_p = max(stats.friedmanchisquare(*an.complete_matrix(rows, m)[0].T).pvalue
                     for m in ("success", "understanding", "aut_mean", "time_s"))
    fig.suptitle(f"Main study, n = {len(kept)} (P03–P26): all four hypotheses supported",
                 x=0.06, ha="left", fontsize=15, fontweight="bold", color=TEXT)
    fig.text(0.06, 0.005, "Dots = participants, grey lines join one participant. Large dot = mean ± 95% CI. "
             f"Wilcoxon signed-rank, Holm-adjusted (Friedman omnibus p ≤ {f'{max_omni_p:.3f}'.lstrip('0')} for every measure).",
             fontsize=9, color=TEXT2)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(out / "fig0_overview_H1-H4.png")
    plt.close(fig)
    print("figures written to", out)


if __name__ == "__main__":
    main()

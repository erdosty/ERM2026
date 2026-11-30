"""
2 x 2 trend figure of preclinical retinal model literature in PubMed, 2000 to 2025.

    A  in vivo, in vitro, ex vivo and in silico studies (retina scope)
    B  in vitro 2D culture vs 3D models (sum of six 3D types)
    C  3D in vitro model types
    D  in vitro studies per retinal disease (AMD, DR, glaucoma, IRD)

Usage:
    python make_figure.py                                   # stored snapshot
    python make_figure.py --data data/pubmed_counts_refetched.csv
Outputs go to results/ (PNG 600 dpi, PDF, SVG, summary CSV).
"""

# =============================================================================
# 1. Imports and global style
# =============================================================================
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

from queries import Q_A, Q_D, THREE_D

YEARS = np.arange(2000, 2026)
INK, MUTED, GRID = "#222222", "#6b6b6b", "#e6e6e6"

# Okabe-Ito palette (colorblind-safe; checked: CVD dE >= 9.6, normal-vision dE >= 16.4).
# Low-contrast hues are always paired with distinct markers and direct labels.
OI = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#000000"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X"]

mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.labelsize": 8.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": MUTED, "axes.linewidth": 0.8,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK, "text.color": INK,
    "svg.fonttype": "none", "pdf.fonttype": 42,
})


# =============================================================================
# 2. Data loading
# =============================================================================
def load_counts(path="data/pubmed_counts_2000_2025.csv") -> pd.DataFrame:
    """Wide table: index = year, one column per series (names as in queries.py)."""
    return pd.read_csv(path, index_col="year").reindex(YEARS)


# =============================================================================
# 3. Trend and growth helpers
# =============================================================================
def trend(s, w=3):
    """Centered 3-year rolling mean used as the trendline."""
    return s.rolling(w, center=True, min_periods=1).mean()


def cagr(s, a=(2000, 2002), b=(2019, 2021)):
    """Compound annual growth between two 3-year means, ending before the 2022 indexing
    transition. Not computed (NaN) when the baseline mean is below 5 records per year."""
    m0, m1 = s.loc[a[0]:a[1]].mean(), s.loc[b[0]:b[1]].mean()
    n = (b[0] + b[1]) / 2 - (a[0] + a[1]) / 2
    return np.nan if m0 < 5 else (m1 / m0) ** (1 / n) - 1


# =============================================================================
# 4. Plotting helpers
# =============================================================================
def style(ax, ylabel, title, letter):
    ax.set_xlim(1999.5, 2025.5)
    ax.set_xticks(range(2000, 2026, 5))
    ax.set_xlabel("Publication year")
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, None)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_title(title)
    ax.text(-0.13, 1.04, letter, transform=ax.transAxes, fontsize=12, fontweight="bold", va="bottom")


def plot_series(ax, s, i, ms=3.5):
    """Yearly counts as markers, 3-year rolling mean as the trendline."""
    ax.plot(YEARS, s, ls="none", marker=MARKERS[i], ms=ms, color=OI[i], alpha=0.55, mec="white", mew=0.4)
    ax.plot(YEARS, trend(s), color=OI[i], lw=2)


def end_labels(ax, values, labels, colors, min_gap):
    """Direct labels at the right edge, spread apart to avoid collisions, with leader lines."""
    values = np.asarray(values, dtype=float)
    order = np.argsort(values)
    ys = values[order].copy()
    for _ in range(50):
        moved = False
        for j in range(1, len(ys)):
            gap = ys[j] - ys[j - 1]
            if gap < min_gap:
                shift = (min_gap - gap) / 2
                ys[j - 1] -= shift
                ys[j] += shift
                moved = True
        if not moved:
            break
    for y, k in zip(ys, order):
        ax.plot([2025.1, 2025.9], [values[k], y], color=colors[k], lw=0.8, clip_on=False)
        ax.plot([2026.15], [y], marker="s", ms=4.5, color=colors[k], clip_on=False)
        ax.annotate(labels[k], xy=(2026.5, y), fontsize=7.8, color=INK, va="center", ha="left",
                    annotation_clip=False)


# =============================================================================
# 5. The 2 x 2 figure
# =============================================================================
def make_figure(counts: pd.DataFrame, legend=True):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.4), gridspec_kw={"wspace": 0.42, "hspace": 0.38})
    (axA, axB), (axC, axD) = axes

    # A: in vivo, in vitro, ex vivo, in silico
    A = list(Q_A)
    for i, k in enumerate(A):
        plot_series(axA, counts[k], i)
    end_labels(axA, [trend(counts[k]).iloc[-1] for k in A], A, OI[:4], min_gap=80)
    style(axA, "Records per year (n)", "Preclinical model types", "A")

    # B: 2D culture vs 3D models
    sum3d = counts[THREE_D].sum(axis=1)
    plot_series(axB, counts["2D culture"], 6)
    plot_series(axB, sum3d, 0)
    end_labels(axB, [trend(counts["2D culture"]).iloc[-1], trend(sum3d).iloc[-1]],
               ["2D culture", "3D models"], [OI[6], OI[0]], min_gap=40)
    style(axB, "Records per year (n)", "In vitro: 2D culture vs 3D models", "B")

    # C: 3D in vitro model types
    for i, k in enumerate(THREE_D):
        plot_series(axC, counts[k], i, ms=3)
    end_labels(axC, [trend(counts[k]).iloc[-1] for k in THREE_D], THREE_D, OI[:6], min_gap=8)
    style(axC, "Records per year (n)", "3D in vitro model types", "C")

    # D: in vitro studies per retinal disease
    D = list(Q_D)
    for i, k in enumerate(D):
        plot_series(axD, counts[k], i)
    end_labels(axD, [trend(counts[k]).iloc[-1] for k in D], D, OI[:4], min_gap=10)
    style(axD, "In vitro records per year (n)", "In vitro studies per retinal disease", "D")

    if legend:
        fig.text(0.06, 0.035,
                 "(A) In vivo, in vitro, ex vivo and in silico studies. (B) 2D culture vs 3D in vitro models (sum of six "
                 "types). (C) 3D in vitro model types. (D) In vitro studies on AMD, diabetic retinopathy (DR), glaucoma and "
                 "inherited retinal diseases (IRD). Scope (A to C): retina and retinal disease literature. Markers: yearly "
                 "PubMed counts; lines: 3-year centered rolling mean. Sets overlap. Counts from 2022 onward are lowered by "
                 "automated MeSH indexing (notably 2D culture).",
                 ha="left", va="top", fontsize=7, color=MUTED, wrap=True)
    return fig


def save(fig, stem):
    for ext, kw in (("png", {"dpi": 600}), ("pdf", {}), ("svg", {})):
        fig.savefig(f"{stem}.{ext}", bbox_inches="tight", **kw)


# =============================================================================
# 6. Summary table (totals, growth, peak year)
# =============================================================================
def summarize(counts: pd.DataFrame) -> pd.DataFrame:
    series = [("A", k) for k in Q_A] + [("B", "2D culture"), ("B", "3D models (sum)")] \
           + [("C", k) for k in THREE_D] + [("D", k) for k in Q_D]
    data = counts.assign(**{"3D models (sum)": counts[THREE_D].sum(axis=1)})
    rows = []
    for panel, k in series:
        s = data[k]
        g = cagr(s)
        rows.append({"panel": panel, "series": k,
                     "total_2000_2025": int(s.sum()),
                     "mean_2000_02": round(s.loc[2000:2002].mean(), 1),
                     "mean_2019_21": round(s.loc[2019:2021].mean(), 1),
                     "mean_2023_25": round(s.loc[2023:2025].mean(), 1),
                     "CAGR_2001_to_2020_pct": None if np.isnan(g) else round(g * 100, 1),
                     "first_nonzero_year": int(s[s > 0].index.min()),
                     "peak_year": int(s.idxmax())})
    return pd.DataFrame(rows)


# =============================================================================
# 7. Command line entry point
# =============================================================================
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="data/pubmed_counts_2000_2025.csv")
    ap.add_argument("--outdir", default="results")
    args = ap.parse_args()

    Path(args.outdir).mkdir(exist_ok=True)
    counts = load_counts(args.data)
    fig = make_figure(counts)
    save(fig, f"{args.outdir}/Fig_PubMed_model_trends_2x2")
    plt.close(fig)
    summary = summarize(counts)
    summary.to_csv(f"{args.outdir}/pubmed_trend_summary.csv", index=False, na_rep="NA")  # NA: baseline < 5 records/year
    print(summary.to_string(index=False))

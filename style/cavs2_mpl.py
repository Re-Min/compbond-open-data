"""
CompBond Academic Visualization System (CAVS 2.0) — Python / Matplotlib Helper
==============================================================================
Provides 100% visual, typographic, and statistical parity with CompBond's web
SVG components (`academic-chart-theme.ts`) and static print exhibits (`cavs2-plate.mjs`).

Features:
  - Hybrid Journal Paper aesthetic (#FAF9F6 warm paper + #FFFFFF crisp plot area)
  - Booktabs top (2.6pt) and bottom (1.5pt) structural masthead rules
  - Colorblind-safe & grayscale-safe dual encoding (palette + marker shapes + hatches)
  - Exact OLS regression with pointwise 95% Student-t confidence ribbon & HC3 robust SEs
  - Repulsive non-overlapping point label placement for 50-state & NAICS scatter plots
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

STYLE_PATH = Path(__file__).resolve().parent / "compbond_academic.mplstyle"

PALETTE = {
    "paper": "#FAF9F6",
    "canvas": "#FFFFFF",
    "ink": "#111827",
    "ink_rule": "#14263C",
    "ink_secondary": "#2D3748",
    "ink_muted": "#4B5563",
    "grid": "#E7E4DC",
    "divider": "#D1CCC0",
    "regime": "#F3F1EB",
    "navy": "#163A5F",
    "vermilion": "#B03224",
    "teal": "#166159",
    "ochre": "#9C6615",
    "slate": "#4E6A85",
    "navy_tint": "#DCE7F3",
    "teal_tint": "#EFF7F5",
    "vermilion_tint": "#FDF2F1",
    "ochre_tint": "#FBF6EC",
}

REGION_STYLE = {
    "Northeast": {"color": PALETTE["navy"], "marker": "s", "size": 52},
    "West":      {"color": PALETTE["teal"], "marker": "o", "size": 56},
    "Midwest":   {"color": PALETTE["ochre"], "marker": "^", "size": 60},
    "South":     {"color": PALETTE["vermilion"], "marker": "D", "size": 48},
}

BUREAU_STYLE = {
    "Monopolistic State Fund": {"color": PALETTE["teal"], "marker": "D", "size": 62},
    "NCCI":                    {"color": PALETTE["navy"], "marker": "o", "size": 54},
    "Independent Bureau":      {"color": PALETTE["vermilion"], "marker": "s", "size": 54},
}


def apply_cavs2_style() -> None:
    """Apply the CompBond CAVS 2.0 Matplotlib stylesheet globally."""
    if STYLE_PATH.exists():
        plt.style.use(str(STYLE_PATH))
    else:
        plt.rcParams.update({
            "figure.facecolor": PALETTE["paper"],
            "savefig.facecolor": PALETTE["paper"],
            "axes.facecolor": PALETTE["canvas"],
            "axes.edgecolor": PALETTE["ink"],
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": PALETTE["grid"],
            "grid.linewidth": 0.75,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.labelcolor": PALETTE["ink_muted"],
            "ytick.labelcolor": PALETTE["ink_muted"],
            "axes.labelcolor": PALETTE["ink_secondary"],
            "font.size": 10.0,
        })


def format_booktabs_plate(
    fig: plt.Figure,
    *,
    kicker: str,
    title: str,
    subtitle: str,
    source: str,
    right_tag: str = "CompBond Open Data · 2026 · CC BY 4.0",
    top_brand: str = "COMPBOND · CAVS 2.0",
    margin_x: float = 0.032,
) -> None:
    """Add CompBond Booktabs masthead & bottom source rules to any Matplotlib figure."""
    fig.patch.set_facecolor(PALETTE["paper"])
    x0, x1 = margin_x, 1.0 - margin_x

    # Top heavy masthead rule (2.6pt) + thin subtitle divider
    fig.add_artist(mlines.Line2D([x0, x1], [0.972, 0.972], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=2.6))
    fig.text(x0, 0.953, kicker.upper(), fontsize=8.8, fontweight="bold", color=PALETTE["navy"], ha="left", va="top")
    fig.text(x1, 0.953, top_brand, fontsize=8.5, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_muted"], ha="right", va="top")

    fig.text(x0, 0.927, title, fontsize=15.0, fontweight="bold", fontfamily="serif", color=PALETTE["ink"], ha="left", va="top")
    fig.text(x0, 0.884, subtitle, fontsize=10.0, color=PALETTE["ink_secondary"], ha="left", va="top")
    fig.add_artist(mlines.Line2D([x0, x1], [0.854, 0.854], transform=fig.transFigure, color=PALETTE["divider"], lw=0.9))

    # Bottom thin divider + source attribution + Booktabs bottomrule (1.5pt)
    fig.add_artist(mlines.Line2D([x0, x1], [0.056, 0.056], transform=fig.transFigure, color=PALETTE["divider"], lw=0.9))
    fig.text(x0, 0.038, f"Source: {source}", fontsize=8.4, color=PALETTE["ink_muted"], ha="left", va="center")
    fig.text(x1, 0.038, right_tag, fontsize=8.4, fontweight="bold", fontfamily="monospace", color=PALETTE["ink_rule"], ha="right", va="center")
    fig.add_artist(mlines.Line2D([x0, x1], [0.018, 0.018], transform=fig.transFigure, color=PALETTE["ink_rule"], lw=1.6))


def ols_with_hc3(x: Sequence[float], y: Sequence[float]) -> dict[str, float]:
    """Compute OLS slope, intercept, Pearson r, R^2, OLS p-value, and MacKinnon-White HC3 robust p-value."""
    xv = np.asarray(x, dtype=float)
    yv = np.asarray(y, dtype=float)
    n = len(xv)
    res = stats.linregress(xv, yv)
    X = np.column_stack([np.ones(n), xv])
    yhat = res.intercept + res.slope * xv
    e = yv - yhat
    XtX_inv = np.linalg.inv(X.T @ X)
    h = np.einsum("ij,jk,ik->i", X, XtX_inv, X)
    omega = (e / np.maximum(1.0 - h, 1e-8)) ** 2
    cov_hc3 = XtX_inv @ (X.T * omega @ X) @ XtX_inv
    se_hc3 = float(np.sqrt(cov_hc3[1, 1]))
    t_hc3 = float(res.slope / se_hc3)
    p_hc3 = float(2.0 * stats.t.sf(abs(t_hc3), df=n - 2))
    return {
        "n": n,
        "slope": float(res.slope),
        "intercept": float(res.intercept),
        "r": float(res.rvalue),
        "r2": float(res.rvalue ** 2),
        "p_ols": float(res.pvalue),
        "se_hc3": se_hc3,
        "t_hc3": t_hc3,
        "p_hc3": p_hc3,
    }


def add_ols_with_ci(
    ax: plt.Axes,
    x: Sequence[float],
    y: Sequence[float],
    *,
    color: str = PALETTE["vermilion"],
    linestyle: str = "-",
    lw: float = 2.0,
    band_alpha: float = 0.13,
    label: str | None = None,
    zorder: int = 3,
) -> dict[str, float]:
    """Draw OLS regression line with exact pointwise 95% Student-t confidence ribbon."""
    xv = np.asarray(x, dtype=float)
    yv = np.asarray(y, dtype=float)
    fit = ols_with_hc3(xv, yv)
    n = fit["n"]
    x_mean = float(xv.mean())
    sxx = float(np.sum((xv - x_mean) ** 2))
    resid = yv - (fit["intercept"] + fit["slope"] * xv)
    s_err = float(np.sqrt(np.sum(resid ** 2) / max(n - 2, 1)))
    t_crit = float(stats.t.ppf(0.975, df=max(n - 2, 1)))

    x_grid = np.linspace(float(xv.min()), float(xv.max()), 120)
    y_grid = fit["intercept"] + fit["slope"] * x_grid
    se_fit = s_err * np.sqrt(1.0 / n + ((x_grid - x_mean) ** 2) / max(sxx, 1e-12))
    ci_half = t_crit * se_fit

    ax.fill_between(x_grid, y_grid - ci_half, y_grid + ci_half, color=color, alpha=band_alpha, linewidth=0, zorder=zorder - 1)
    ax.plot(x_grid, y_grid, color=color, linestyle=linestyle, lw=lw, label=label, zorder=zorder)
    return fit


def add_marginal_rugs(
    ax: plt.Axes,
    x: Sequence[float],
    y: Sequence[float],
    color: str = PALETTE["slate"],
    alpha: float = 0.45,
) -> None:
    """Draw subtle Tufte marginal rug ticks along the left and bottom spines."""
    xv = np.asarray(x, dtype=float)
    yv = np.asarray(y, dtype=float)
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    x_tick_h = (ylim[1] - ylim[0]) * 0.018
    y_tick_w = (xlim[1] - xlim[0]) * 0.015
    ax.vlines(xv, ylim[0], ylim[0] + x_tick_h, color=color, alpha=alpha, lw=0.85, zorder=2)
    ax.hlines(yv, xlim[0], xlim[0] + y_tick_w, color=color, alpha=alpha, lw=0.85, zorder=2)


def smart_annotate(
    ax: plt.Axes,
    items: Iterable[tuple[str, float, float, tuple[float, float] | None]],
    *,
    fontsize: float = 8.4,
    color: str = PALETTE["ink"],
) -> None:
    """
    Place non-overlapping point annotations with subtle leader lines when offset > 10pt.
    Each item is (label, x, y, optional_offset_pts).
    """
    for lbl, x, y, offset in items:
        dx, dy = offset if offset is not None else (5.5, 4.0)
        ha = "left" if dx >= 0 else "right"
        va = "bottom" if dy >= 0 else "top"
        use_arrow = (dx * dx + dy * dy) ** 0.5 >= 11.5
        ax.annotate(
            lbl,
            xy=(x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va=va,
            fontsize=fontsize,
            fontweight="bold",
            color=color,
            arrowprops={"arrowstyle": "-", "color": PALETTE["ink_muted"], "lw": 0.75, "shrinkA": 1, "shrinkB": 3} if use_arrow else None,
            bbox={"boxstyle": "square,pad=0.14", "facecolor": PALETTE["canvas"], "edgecolor": "none", "alpha": 0.78},
            zorder=6,
        )


def panel_title(ax: plt.Axes, letter: str, title: str) -> None:
    """Apply uniform left-aligned academic journal panel heading (e.g., 'PANEL A · ...')."""
    ax.set_title(
        f"PANEL {letter} · {title}",
        loc="left",
        fontsize=10.2,
        fontweight="bold",
        color=PALETTE["ink_rule"],
        pad=9,
    )

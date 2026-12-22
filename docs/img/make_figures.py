#!/usr/bin/env python3
"""Draw the README figures from figures.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))

# Palette shared by all repos. OURS = our result; STOCK = baseline.
OURS, OURS_LIGHT, OURS_PALE = "#f47230", "#f9a77e", "#fcd3be"
STOCK, STOCK_DARK = "#8c8c8c", "#555555"
BLUE, SKY, GREEN, PURPLE = "#0072b2", "#56b4e9", "#009e73", "#cc79a7"
INK, MUTED = "#222222", "#666666"

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11,
    "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTED, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": INK, "figure.dpi": 150, "savefig.dpi": 150,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "font.family": "DejaVu Sans",
})


def clean(ax, grid="x"):
    ax.grid(axis=grid, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def finish(fig, name, source, y=-0.06):
    fig.text(0.01, y, source, fontsize=8.5, color=MUTED, ha="left", va="top")
    fig.savefig(HERE / name, bbox_inches="tight", pad_inches=0.2, facecolor="white")
    plt.close(fig)

a = D["alpha"]
fig, ax = plt.subplots(figsize=(8, 2.3))
ax.plot([a["low"], a["high"]], [0, 0], color=OURS_LIGHT, lw=9, solid_capstyle="butt")
ax.plot(a["point"], 0, "o", color=OURS, ms=13)
ax.axvline(0, color=STOCK_DARK, lw=1.5, ls="--")
for x, t in ((a["low"], f'{a["low"]}%'), (a["point"], f'+{a["point"]}%'), (a["high"], f'+{a["high"]}%')):
    ax.text(x, 0.28, t, ha="center", fontsize=11)
ax.text(-0.5, -0.45, "zero", ha="right", fontsize=9.5, color=MUTED)
ax.set_ylim(-0.7, 0.7)
ax.set_xlim(-25, 33)
ax.set_yticks([])
ax.spines["bottom"].set_visible(True)
ax.set_xlabel("alpha against SPY, % per year, with 95 % confidence interval")
ax.set_title(f'The interval is far wider than the estimate: t = {a["t"]}', loc="left")
clean(ax)
finish(fig, "alpha-interval.png", "Daily returns regressed on SPY, n = 124, 2026-04-14 to 2026-10-09 (docs/results.md).", y=-0.14)

e = D["exits"]["usd"]
fig, ax = plt.subplots(figsize=(8, 3.3))
names = list(e)
for i, n in enumerate(names):
    v = e[n]
    ax.barh(i, v, color=OURS if v > 0 else STOCK, height=0.65)
    ax.text(v + (400 if v > 0 else -400), i, f'{"+" if v > 0 else "-"}${abs(v):,}', va="center",
            ha="left" if v > 0 else "right", fontsize=10)
ax.set_yticks(range(len(names)), names)
ax.tick_params(axis="y", pad=8)
ax.invert_yaxis()
ax.set_xlim(-18000, 21000)
ax.axvline(0, color="#cccccc", lw=1)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:+.0f}k" if v else "0"))
ax.set_title("Trailing stops made the money; hard stops gave most of it back", loc="left", x=-0.14)
clean(ax)
finish(fig, "pnl-by-exit.png", "Closed P&L in US dollars by the rule that sold, paper account, 2026-04-14 to 2026-10-09 (docs/results.md).")

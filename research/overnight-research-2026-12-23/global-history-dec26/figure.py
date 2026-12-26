"""Each dot pairs two national survey estimates for one education system."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
data = pd.read_csv(out / "wealth_pairs.csv").query("sample == 'all'")
fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.8), sharex=True, sharey=True)
lo = 5 * np.floor(data[["rich_gain", "poor_gain"]].min().min() / 5) - 2
hi = 5 * np.ceil(data[["rich_gain", "poor_gain"]].max().max() / 5) + 2
for ax, stage, title in zip(
    axes,
    ["primary", "lower_secondary", "upper_secondary"],
    ["Primary", "Lower secondary", "Upper secondary"],
):
    g = data[data.stage == stage]
    ax.set(xlim=(lo, hi), ylim=(lo, hi), aspect="equal")
    ax.fill_between([lo, 0], [0, 0], [hi, hi], color="#f6dfce", zorder=0)
    ax.plot([lo, hi], [lo, hi], ls="--", lw=1, color="#838b90", zorder=0)
    ax.axhline(0, lw=0.8, color="#6b7174")
    ax.axvline(0, lw=0.8, color="#6b7174")
    ax.scatter(
        g.poor_gain,
        g.rich_gain,
        s=20,
        color="#21596a",
        alpha=0.65,
        edgecolors="white",
        linewidths=0.25,
    )
    ax.set_title(title, loc="left", weight="bold", fontsize=13)
    ax.spines[["right", "top"]].set_visible(False)
axes[0].set_ylabel("Richest fifth: change in completion (points)")
fig.supxlabel(
    "Poorest fifth: change in completion (percentage points)", y=0.12, fontsize=11
)
fig.suptitle(
    "Who gained as schooling expanded?", x=0.07, ha="left", weight="bold", fontsize=18
)
fig.text(
    0.07,
    0.055,
    "One dot per system (79 per panel). Shading marks a gain for the richest fifth and a decline for the poorest. The diagonal marks equal gains.",
    fontsize=9,
)
fig.subplots_adjust(top=0.82, bottom=0.25, left=0.07, right=0.985, wspace=0.13)
fig.savefig(out / "wealth_changes.png", dpi=165, bbox_inches="tight")

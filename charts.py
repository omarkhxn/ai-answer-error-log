"""Builds 3 charts from the raw files and results/ (run checks.py first)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "charts"
OUT.mkdir(exist_ok=True)
R = json.loads((ROOT / "results" / "results.json").read_text())
AI, TRUE, GREY = "#d1495b", "#1d4e89", "#9aa5b1"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 130})

# ---- Chart 1: a 50-row sample against the full file (Q1)
g = pd.read_csv(RAW / "gpg_2024.csv")
m = g["DiffMedianHourlyPercent"]
boot = pd.read_csv(ROOT / "results" / "random50_means.csv").iloc[:, 0]
q = R["q1"]
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].hist(m.clip(-60, 80), bins=70, color=GREY)
ax[0].axvline(q["first50_mean"], color=AI, lw=2, label=f"AI answer (first 50 rows): {q['first50_mean']}%")
ax[0].axvline(q["full_mean"], color=TRUE, lw=2, label=f"Full file mean: {q['full_mean']}%")
ax[0].set_title(f"All {q['n']:,} employers: median hourly gap", loc="left")
ax[0].set_xlabel("Median hourly pay gap, % (values clipped at -60 and 80)")
ax[0].set_ylabel("Employers")
ax[0].legend(frameon=False, fontsize=8)
ax[1].hist(boot, bins=40, color=GREY)
ax[1].axvspan(q["boot_p5"], q["boot_p95"], color=TRUE, alpha=0.12, label=f"90% of random 50-row samples: {q['boot_p5']} to {q['boot_p95']}")
ax[1].axvline(q["first50_mean"], color=AI, lw=2, label=f"AI sample: {q['first50_mean']}% (only {q['share_boot_below_ai']}% of random samples are this low)")
ax[1].axvline(q["full_mean"], color=TRUE, lw=2)
ax[1].set_title("2,000 random samples of 50 employers", loc="left")
ax[1].set_xlabel("Mean of the 50 rows, %")
ax[1].legend(frameon=False, fontsize=8, loc="upper right")
fig.suptitle("Q1: the first 50 rows are sorted by name, so they are not a random sample", x=0.01, ha="left", fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "chart1_sample_vs_file.png")
plt.close(fig)

# ---- Chart 2: the window the AI saw for retail (Q13)
mom = pd.read_csv(RAW / "ons_retail_j5ec_mom.csv", skiprows=7, names=["period", "value"])
mom["value"] = pd.to_numeric(mom["value"], errors="coerce")
mom = mom.dropna().reset_index(drop=True)
mom["date"] = pd.to_datetime(mom.period, format="%Y %b")
seen = mom.head(50)
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(mom.date, mom.value, color=GREY, lw=1)
ax.axvspan(seen.date.iloc[0], seen.date.iloc[-1], color=AI, alpha=0.18, label="Rows the AI was shown (Feb 1996 to Mar 2000)")
w = seen.nsmallest(1, "value").iloc[0]
ax.annotate(f"AI's biggest fall: {w.value}% ({w.period})", (w.date, w.value), xytext=(pd.Timestamp("1998-01-01"), -8), color=AI, arrowprops=dict(arrowstyle="->", color=AI))
t = mom.nsmallest(1, "value").iloc[0]
ax.annotate(f"Real biggest fall: {t.value}% ({t.period})", (t.date, t.value), xytext=(pd.Timestamp("2008-01-01"), -15), color=TRUE, arrowprops=dict(arrowstyle="->", color=TRUE))
ax.axhline(0, color="black", lw=0.5)
ax.set_ylabel("Retail volume, change on previous month, %")
ax.set_title("Q13: the biggest monthly fall was outside the rows the AI saw", loc="left", fontweight="bold")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "chart2_retail_window.png")
plt.close(fig)

# ---- Chart 3: did the gap improve? same question, four answers (Q10)
q = R["q10"]
labels = ["AI: two 50-row\nsamples, all rows", "Full file:\nall employers", "Full file:\nsame employers\nin both years", "AI's own check:\nsame employers\nin the samples"]
vals = [round(q["s25"] - q["s23"], 2), q["unpaired_change"], q["paired_mean_change"], q["sample_paired_change"]]
cols = [AI, TRUE, TRUE, GREY]
fig, ax = plt.subplots(figsize=(8.5, 4))
bars = ax.bar(labels, vals, color=cols)
for b_, v in zip(bars, vals):
    ax.text(b_.get_x() + b_.get_width() / 2, v + (0.04 if v >= 0 else -0.04), f"{v:+.2f}", ha="center", va="bottom" if v >= 0 else "top", fontweight="bold")
ax.axhline(0, color="black", lw=0.6)
ax.set_ylim(-1.15, 1.2)
ax.set_ylabel("Change in average median hourly gap,\n2023 file to 2025 file (percentage points)")
ax.set_title("Q10: below zero means the gap got smaller. The sample answer has the wrong sign.", loc="left", fontweight="bold", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "chart3_gap_change_direction.png")
plt.close(fig)
print("charts written:", *sorted(p.name for p in OUT.glob("*.png")))

"""Compose a static BI-style revenue dashboard (PNG) from data/sales.csv."""
from __future__ import annotations

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec

df = pd.read_csv("data/sales.csv", parse_dates=["order_date"])
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
df["year"] = df["order_date"].dt.year

# ---- KPIs ----
rev_total = df["revenue"].sum()
margin = df["profit"].sum() / rev_total
orders = len(df)
aov = rev_total / orders
rev_2024 = df.loc[df.year == 2024, "revenue"].sum()
rev_2025 = df.loc[df.year == 2025, "revenue"].sum()
yoy = rev_2025 / rev_2024 - 1

# ---- palette ----
INK, MUT, GRID = "#0f172a", "#64748b", "#e2e8f0"
BLUE, TEAL, AMBER = "#2563eb", "#0ea5e9", "#f59e0b"
CATCOL = ["#2563eb", "#0ea5e9", "#14b8a6", "#f59e0b", "#8b5cf6"]
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID,
                     "axes.linewidth": 1, "text.color": INK, "axes.labelcolor": MUT})

fig = plt.figure(figsize=(14, 8.6), facecolor="white")
gs = GridSpec(3, 4, figure=fig, height_ratios=[0.5, 1.15, 1.15],
              hspace=0.55, wspace=0.42, left=0.055, right=0.965, top=0.9, bottom=0.08)

# ---- title bar ----
fig.text(0.055, 0.955, "Revenue & Profitability Dashboard",
         fontsize=21, fontweight="bold", color=INK)
fig.text(0.055, 0.925, "B2B technology sales · FY2024–FY2025 · synthetic demo data",
         fontsize=11, color=MUT)

# ---- KPI cards ----
kpis = [("Total Revenue", f"R$ {rev_total/1e6:.1f}M", BLUE),
        ("Gross Margin", f"{margin:.1%}", TEAL),
        ("Revenue YoY", f"+{yoy:.1%}", AMBER),
        ("Avg Order Value", f"R$ {aov/1e3:.1f}k", "#8b5cf6")]
for i, (label, val, col) in enumerate(kpis):
    ax = fig.add_subplot(gs[0, i]); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes,
                 facecolor="#f8fafc", edgecolor=GRID, lw=1.2))
    ax.add_patch(plt.Rectangle((0, 0), 0.035, 1, transform=ax.transAxes,
                 facecolor=col, edgecolor="none"))
    ax.text(0.12, 0.60, val, fontsize=20, fontweight="bold", color=INK, transform=ax.transAxes)
    ax.text(0.12, 0.24, label, fontsize=10.5, color=MUT, transform=ax.transAxes)

def style(ax, title):
    ax.set_title(title, fontsize=12.5, fontweight="bold", color=INK, loc="left", pad=8)
    ax.grid(axis="y", color=GRID, lw=0.9); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUT, labelsize=9.5)

# ---- monthly revenue trend, 2024 vs 2025 ----
ax1 = fig.add_subplot(gs[1, :2])
piv = (df.groupby([df.month.dt.month, "year"])["revenue"].sum().unstack() / 1e6)
months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
ax1.plot(range(1, 13), piv[2024], marker="o", color="#94a3b8", lw=2, label="2024")
ax1.plot(range(1, 13), piv[2025], marker="o", color=BLUE, lw=2.5, label="2025")
ax1.set_xticks(range(1, 13)); ax1.set_xticklabels(months)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:.1f}M"))
ax1.legend(frameon=False, fontsize=9.5, loc="upper left")
style(ax1, "Monthly revenue — 2025 vs 2024")

# ---- revenue by region ----
ax2 = fig.add_subplot(gs[1, 2:])
reg = df.groupby("region")["revenue"].sum().sort_values() / 1e6
ax2.barh(reg.index, reg.values, color=BLUE, height=0.62)
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:.0f}M"))
for y, v in enumerate(reg.values):
    ax2.text(v + 0.3, y, f"R${v:.1f}M", va="center", fontsize=9, color=MUT)
style(ax2, "Revenue by region"); ax2.grid(axis="x"); ax2.grid(axis="y", lw=0)

# ---- revenue by category ----
ax3 = fig.add_subplot(gs[2, :2])
cat = df.groupby("category")["revenue"].sum().sort_values(ascending=False) / 1e6
ax3.bar(range(len(cat)), cat.values, color=CATCOL, width=0.62)
ax3.set_xticks(range(len(cat)))
ax3.set_xticklabels([c.replace(" ", "\n") for c in cat.index], fontsize=8.5)
ax3.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:.0f}M"))
style(ax3, "Revenue by category")

# ---- margin % by segment ----
ax4 = fig.add_subplot(gs[2, 2:])
seg = df.groupby("segment").apply(lambda g: g["profit"].sum() / g["revenue"].sum())
seg = seg.reindex(["Enterprise", "Mid-Market", "SMB"])
bars = ax4.bar(seg.index, seg.values * 100, color=TEAL, width=0.55)
ax4.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
for b, v in zip(bars, seg.values):
    ax4.text(b.get_x() + b.get_width()/2, v*100 + 0.6, f"{v:.1%}",
             ha="center", fontsize=9.5, color=INK, fontweight="bold")
ax4.set_ylim(0, max(seg.values)*100 + 8)
style(ax4, "Gross margin by segment")

fig.savefig("figures/revenue_dashboard.png", dpi=130, bbox_inches="tight", facecolor="white")
print("saved figures/revenue_dashboard.png")
print(f"KPIs -> revenue R${rev_total/1e6:.1f}M | margin {margin:.1%} | YoY +{yoy:.1%} | AOV R${aov/1e3:.1f}k")

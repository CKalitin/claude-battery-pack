"""Harness route costs for PCB-30. Numbers: NextPCB quote 14 Dec (rev T), MB-33 DIY cart (4 Dec), 5 % NextPCB card fee and
~$38 DHL as on GE8287098. Output: fig/harness_route.png and printed table."""
import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "/home/claude/agents/rocket-trades/calc")
from style import check_print_text
FEE, SHIP = 1.05, 38.0
per_set, mains = 404.73, 196.47
diy_lo, diy_hi, tools = 195, 220, 82        # tools: CAD 114.95 ~ USD 82
lv_lo, lv_hi = 100, 130                     # DIY low-voltage parts only (estimate)
opts = [
 ("A  NextPCB 5 sets, rev T", 2023.65 * FEE + SHIP, 2023.65 * FEE + SHIP, "#9e9e9e"),
 ("B  Vendor 2 sets, new rev", 2 * per_set * FEE + SHIP, 2 * per_set * FEE + SHIP + 250, "#2e7d32"),
 ("D  Vendor mains, DIY rest", 2 * mains * FEE + SHIP + lv_lo + tools, 2 * mains * FEE + SHIP + 100 + lv_hi + tools, "#f9a825"),
 ("C  DIY 1 set", diy_lo + tools, diy_hi + tools, "#c62828"),
]
for n, lo, hi, _ in opts: print(f"{n:38s} {lo:8.0f} {hi:8.0f}")
fig, ax = plt.subplots(figsize=(5.2, 2.9), dpi=200)
for i, (n, lo, hi, c) in enumerate(opts):
    ax.barh(i, lo, color=c, height=0.55)
    if hi > lo: ax.barh(i, hi - lo, left=lo, color=c, alpha=0.35, height=0.55, hatch="//", edgecolor=c)
    ax.text(hi + 30, i, f"${lo:,.0f}" + (f"–{hi:,.0f}" if hi > lo else ""), va="center", fontsize=10)
ax.set_yticks(range(len(opts))); ax.set_yticklabels([o[0] for o in opts], fontsize=10)
ax.invert_yaxis(); ax.set_xlim(0, 3000); ax.set_xticks([0, 1000, 2000, 3000]); ax.set_xlabel("Landed cost, US $", fontsize=10)
ax.tick_params(axis="x", labelsize=10); ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Two vendor-built sets: about $890", fontsize=11, loc="left")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color="#777"), Patch(facecolor="#777", alpha=0.35, hatch="//")], labels=["known or floor", "estimated spread"],
          fontsize=10, loc="lower right", frameon=False)
fig.tight_layout(); check_print_text(fig)
fig.savefig("/home/claude/agents/pcb/lanes/pcb/reports/fig/harness_route.png")

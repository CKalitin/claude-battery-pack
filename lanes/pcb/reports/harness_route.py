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
 ("Vendor: 1 set", per_set * FEE + SHIP, per_set * FEE + SHIP + 140, "#66bb6a"),
 ("Vendor: 2 sets", 2 * per_set * FEE + SHIP, 2 * per_set * FEE + SHIP + 250, "#2e7d32"),
 ("NextPCB quote: 5 sets,\nold drawings", 2023.65 * FEE + SHIP, 2023.65 * FEE + SHIP, "#9e9e9e"),
 ("You build the\nlow-voltage cables", 2 * mains * FEE + SHIP + lv_lo + tools, 2 * mains * FEE + SHIP + 100 + lv_hi + tools, "#f9a825"),
 ("You build everything", diy_lo + tools, diy_hi + tools, "#c62828"),
]
for n, lo, hi, _ in opts: print(f"{n.replace(chr(10), ' '):38s} {lo:8.0f} {hi:8.0f}")
fig, ax = plt.subplots(figsize=(5.2, 3.3), dpi=200)
for i, (n, lo, hi, c) in enumerate(opts):
    ax.barh(i, lo, color=c, height=0.55)
    if hi > lo: ax.barh(i, hi - lo, left=lo, color=c, alpha=0.35, height=0.55, hatch="//", edgecolor=c)
    ax.text(hi + 30, i, (f"${round(lo, -1):,.0f}–{round(hi, -1):,.0f}" if hi > lo else f"${lo:,.0f}"), va="center", fontsize=10, bbox=dict(fc="white", ec="none", pad=0.5), zorder=5)
ax.set_yticks(range(len(opts))); ax.set_yticklabels([o[0] for o in opts], fontsize=10)
ax.invert_yaxis(); ax.set_xlim(0, 3000); ax.set_xticks([0, 1000, 2000, 3000]); ax.set_xlabel("Landed cost, US $", fontsize=10)
ax.tick_params(axis="x", labelsize=10); ax.spines[["top", "right"]].set_visible(False)
cap = ax.axvline(500, color="k", ls="--", lw=1); ax.set_axisbelow(True)
ax.set_title("One set may fit $500; two need a sponsor", fontsize=11, loc="right")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color="#777"), Patch(facecolor="#777", alpha=0.35, hatch="//"), cap], labels=["known or floor", "estimated spread", "your $500 cap"],
          fontsize=10, loc="lower right", bbox_to_anchor=(1.04, -0.02), frameon=False, handlelength=1.6)
fig.tight_layout(); check_print_text(fig)
fig.savefig("/home/claude/agents/pcb/lanes/pcb/reports/fig/harness_route.png")

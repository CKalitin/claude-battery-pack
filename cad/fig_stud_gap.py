"""Side view: cell terminal stud under deck 1 (MB-48). Numbers: tower17 (21.26 mm terminal face to deck-1 underside, deck 6.35 G10); stud ~20 mm measured by Chris 21 Dec."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=200)
CU, CELL, G10 = "#e8833a", "#9fd3f0", "#d9d27a"
ax.add_patch(Rectangle((-30, -8), 60, 8, fc=CELL, ec="k", lw=0.6)); ax.text(-28, -5, "cell top", fontsize=10, va="center")
ax.add_patch(Rectangle((-9, 0), 18, 2.5, fc=CU, ec="k", lw=0.6))
ax.text(10, 1.2, "busbar", fontsize=10, va="center")
ax.add_patch(Rectangle((-30, 21.26), 60, 6.35, fc=G10, ec="k", lw=0.6)); ax.text(-28, 24.4, "deck 1 (solid G10)", fontsize=10, va="center")
ax.add_patch(Rectangle((-3, 0), 6, 20, fc="#bbbbbb", ec="k", lw=0.8))
ax.annotate("", xy=(-20, 0), xytext=(-20, 21.26), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(-19, 10.6, "21.3 mm", fontsize=10, va="center")
ax.text(4, 12, "stud 20 mm\n(measured)", fontsize=10, ha="left", va="center")
ax.text(4, 20.6, "1.3 mm gap", fontsize=10, ha="left", va="center")
ax.set_xlim(-31, 31); ax.set_ylim(-9, 30); ax.set_aspect("equal"); ax.axis("off")
fig.savefig("docs/fig/stud_gap.png", dpi=200, bbox_inches="tight", facecolor="white")

"""Side view: cell terminal stud under deck 1 (MB-48). Numbers: tower17 (13.0 mm terminal face to deck-1 underside, deck 6.35 G10),
docs/cells.md (photo estimate 14 mm, 12-15; Docan 'Stud is 20mm', reference not stated)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=200)
CU, CELL, G10 = "#e8833a", "#9fd3f0", "#d9d27a"
ax.add_patch(Rectangle((-30, -8), 60, 8, fc=CELL, ec="k", lw=0.6)); ax.text(-28, -5, "cell top", fontsize=10, va="center")
ax.add_patch(Rectangle((-9, 0), 18, 2.5, fc=CU, ec="k", lw=0.6))
ax.text(10, 1.2, "busbar", fontsize=10, va="center")
ax.add_patch(Rectangle((-30, 13.0), 60, 6.35, fc=G10, ec="k", lw=0.6)); ax.text(-28, 16.2, "deck 1 (G10)", fontsize=10, va="center")
for h, ls, lab in ((14, "-", "photo estimate 14"), (20, "--", "Docan: \"20\" ?")):
    ax.add_patch(Rectangle((-3 if h == 14 else 4, 0), 3, h, fc="#bbbbbb" if h == 14 else "none", ec="k", lw=0.8, ls=ls))
ax.annotate("", xy=(-20, 0), xytext=(-20, 13.0), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(-19, 6.5, "13.0 mm", fontsize=10, va="center")
ax.text(-4.5, 21.5, "stud 14 mm\n(photo estimate)", fontsize=10, ha="right", va="bottom")
ax.text(8.5, 21.5, "20 mm?\n(Docan)", fontsize=10, ha="left", va="bottom")
ax.set_xlim(-31, 31); ax.set_ylim(-9, 28); ax.set_aspect("equal"); ax.axis("off")
fig.savefig("docs/fig/stud_gap.png", dpi=200, bbox_inches="tight", facecolor="white")

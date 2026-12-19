"""PE bond scheme diagram for Chris (MB-47). Data: docs/harnesses.md PE bond leads, docs/enclosure.md bonded design."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
W = 5.2; fig, ax = plt.subplots(figsize=(W, 5.2), dpi=200); ax.set_xlim(-6, 106); ax.set_ylim(-14, 90); ax.axis("off")
PANEL, MAINS, SPL, SENSE = "#C8102E", "#7a7a7a", "#2e8b57", "#1f5fbf"
def box(x, y, w, h, txt, fc, tc="white"):
    ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.6", fc=fc, ec="black", lw=0.6, zorder=3))
    ax.text(x, y, txt, ha="center", va="center", fontsize=10, color=tc, zorder=4, linespacing=1.1)
def lead(a, b, txt, side=(0, 2.2), col="#c9b400", style="-"):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=col, lw=3, ls=style, zorder=1, solid_capstyle="round")
    if txt: ax.text((a[0]+b[0])/2 + side[0], (a[1]+b[1])/2 + side[1], txt, ha="center", va="center", fontsize=10, zorder=5,
                    bbox=dict(fc="white", ec="none", pad=0.4))
# mains devices (left)
box(12, 80, 26, 9, "Inlet earth\n(wall plug)", MAINS)
box(12, 62, 26, 9, "Outlet\nearth pin", MAINS)
box(12, 44, 26, 9, "Charger\nearth", MAINS)
# splice
box(50, 62, 24, 11, "Earth point\n(4 wires\nin 1 ring)", SPL)
for y in (80, 62, 44): lead((25, y), (38, 62), "")
# panels (right)
box(86, 80, 22, 9, "Lid", PANEL)
box(86, 62, 22, 9, "Front plate", PANEL)
box(86, 40, 24, 9, "Body half B", PANEL)
box(50, 22, 22, 9, "Rear plate", PANEL)
box(12, 22, 24, 9, "Body half A", PANEL)
lead((61, 62), (75, 80), "lid lead", (-3, 3.5))
lead((61, 62), (75, 62), "stud", (0, 2.6), col="black")
lead((86, 57.5), (86, 44.5), "jumper 1", (-0.5, 0))
lead((80, 35.5), (56, 26.5), "jumper 2", (4, 2.5))
lead((39, 22), (24, 22), "jumper 3", (0, 3.6))
box(84, 6, 30, 9, "BMS insulation\nmonitor", SENSE)
lead((61, 20), (69, 9), "C03 sense", (8, 3), col=SENSE, style=":")
# key
ky = -8
ax.plot([-4, 2], [ky, ky], color="#c9b400", lw=3); ax.text(3, ky, "earth wire", fontsize=10, va="center")
ax.add_patch(FancyBboxPatch((27, ky-1.8), 4, 3.6, boxstyle="round,pad=0.3", fc=PANEL, ec="black", lw=0.6)); ax.text(33, ky, "coated part", fontsize=10, va="center")
ax.add_patch(FancyBboxPatch((62, ky-1.8), 4, 3.6, boxstyle="round,pad=0.3", fc=MAINS, ec="black", lw=0.6)); ax.text(68, ky, "mains device", fontsize=10, va="center")

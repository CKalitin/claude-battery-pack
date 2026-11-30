"""J2 shunt connector pinout diagrams (Chris's map, 2026-11-30, mating face confirmed). Writes docs/img/j2/j2_pinout.png."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
SIG = {1: "VDD\n+5 V", 2: "PIN8 (PC4)\nNC on BMS", 3: "MISO", 4: "SCK", 5: "VSS\nGND", 6: "NSS", 7: "MOSI", 8: "PIN7\n(OC)"}
COL = {1: "#e53935", 2: "#d0d0d0", 3: "#ffb74d", 4: "#fff176", 5: "#555555", 6: "#81c784", 7: "#64b5f6", 8: "#ba68c8"}
def cell(a, x, y, n, s=1.0, hole=False):
    a.add_patch(Rectangle((x - .45 * s, y - .45 * s), .9 * s, .9 * s, fc=COL[n], ec="k", lw=1.5))
    tc = "white" if n in (1, 5) else "black"
    a.text(x, y + .2, str(n), ha="center", va="center", fontsize=17, weight="bold", color=tc)
    a.text(x, y - .18, SIG[n], ha="center", va="center", fontsize=9.5, color=tc, weight="bold", linespacing=.95)
def face(a, top, bot, title, sub, latch, extra=None):
    a.add_patch(FancyBboxPatch((-.65, -.65), 4.3, 2.3, boxstyle="round,pad=0.05", fc="#f7f3e6", ec="k", lw=2))
    for i, n in enumerate(top): cell(a, i, 1, n)
    for i, n in enumerate(bot): cell(a, i, 0, n)
    a.add_patch(Rectangle((.95, 1.72), 1.1, .3, fc="#8d6e63", ec="k")); a.text(1.5, 1.87, latch, ha="center", va="center", fontsize=9, color="w", weight="bold")
    if extra == "pcb":
        a.add_patch(Rectangle((-1, -1.0), 5, .22, fc="#2e7d32", ec="k")); a.text(1.5, -.89, "BMS PCB", ha="center", va="center", fontsize=9, color="w", weight="bold")
    a.set_title(title, fontsize=13, weight="bold", loc="left"); a.text(1.5, -1.3, sub, ha="center", va="top", fontsize=10.5)
    a.set_xlim(-1.2, 4.2); a.set_ylim(-2.1, 2.3); a.set_aspect("equal"); a.axis("off")
fig, ax = plt.subplots(2, 2, figsize=(14, 11))
face(ax[0, 0], (5, 6, 7, 8), (1, 2, 3, 4), "1  HARNESS plug, mating face", "Looking into the end that plugs in. This is Chris's view.", "LATCH")
face(ax[0, 1], (8, 7, 6, 5), (4, 3, 2, 1), "2  HARNESS plug, wire side", "Looking at the end the wires go into (mirror of 1).\nUse this view when inserting crimps.", "LATCH")
face(ax[1, 0], (8, 7, 6, 5), (4, 3, 2, 1), "3  BMS header J2, mating face", "Looking into the header from off the −x edge of the board,\nboard below, parts side up (mirror of 1).", "LATCH RAMP", "pcb")
a = ax[1, 1]
a.add_patch(Rectangle((.0, -1.3), 4.3, 5.3, fc="#2e7d32", ec="k", alpha=.35)); a.plot([0, 0], [-1.3, 4.0], "k-", lw=3)
a.add_patch(Rectangle((-.05, -.65), 1.0, 4.3, fc="#f7f3e6", ec="k", lw=1.5)); a.text(.45, 1.5, "header body", rotation=90, ha="center", va="center", fontsize=10)
for i, n in enumerate((1, 2, 3, 4)): cell(a, 1.55, i, n)
for i, n in enumerate((5, 6, 7, 8)): cell(a, 2.95, i, n)
a.annotate("plug goes\nin here", (-.08, 1.5), (-1.25, 1.5), ha="center", va="center", fontsize=10, arrowprops=dict(arrowstyle="->", lw=2))
a.text(0.1, 3.78, "−x board edge", fontsize=9); a.text(3.85, 3.2, "+y ↑", fontsize=11, ha="center"); a.text(3.85, -1.0, "+x →", fontsize=11, ha="center")
a.set_title("4  BMS PCB, top view (parts side): solder pads", fontsize=13, weight="bold", loc="left")
a.text(1.5, -1.45, "Pads 1–4 are the row nearer the plug; 5–8 the row behind.", ha="center", va="top", fontsize=10.5)
a.set_xlim(-2, 4.6); a.set_ylim(-2.1, 4.3); a.set_aspect("equal"); a.axis("off")
fig.suptitle("J2 shunt connector, Mini-Fit Jr 2×4  (schematic B19; routed board not updated yet)", fontsize=15, weight="bold")
fig.text(.5, .012, "MISO: shunt → BMS.  MOSI, SCK, NSS: BMS → shunt.  Pin 2: wired in the harness, not connected on the BMS.\nColours are for the diagram only, not wire colours.", ha="center", fontsize=10)
plt.tight_layout(rect=(0, .05, 1, .97))
fig.savefig(os.path.join(os.path.dirname(__file__), "..", "..", "docs", "img", "j2", "j2_pinout.png"), dpi=130)

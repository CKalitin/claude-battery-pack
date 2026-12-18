"""Wiring map for the harness report: every cable assembly (C01-C17) as a line between the parts it joins.
Drawn at the 5.2 in viewing width (md2pdf), all text >= 10 pt. Colour = what the cable carries; dash = not in the rev W quote."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "fig", "map.png")
SIG, DC, AC, PE, FLEX = "#2A6FD0", "#E0701A", "#8E44AD", "#2E9E44", "#8A8D92"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

W, H = 52, 76
fig = plt.figure(figsize=(5.2, 7.6), dpi=200)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

def box(x0, y0, x1, y1, text, fc="#F2F2F0", ec="#333333", bold=False, fs=10):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.6", fc=fc, ec=ec, lw=1.0, zorder=3))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, zorder=4, weight="bold" if bold else "normal",
            linespacing=1.05)

def line(pts, col, cid, at=0.5, dashed=False, dx=0, dy=0.9, ha="center"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=col, lw=2.2, ls=(0, (4, 2.5)) if dashed else "-", zorder=2, solid_capstyle="butt")
    # label on the longest segment
    segs = list(zip(pts[:-1], pts[1:])); (a, b) = max(segs, key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
    mx, my = a[0] + at * (b[0] - a[0]), a[1] + at * (b[1] - a[1])
    ax.text(mx + dx, my + dy, cid, color=col, fontsize=10, weight="bold", ha=ha, va="center", zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.6))

# BMS board and its headers
box(18, 33, 34, 63, "", fc="#E3EEE5", ec="#2E6B3A")
ax.text(26, 61.2, "BMS board", ha="center", va="center", weight="bold", zorder=4)
hdr = {"J1": (18, 58), "J2": (18, 52), "J4": (18, 46), "J6": (18, 40), "H201": (34, 46),
       "J5": (34, 58), "J8": (34, 52), "J7": (34, 40), "J3": (30, 33)}
for k, (x, y) in hdr.items():
    if k == "J3":
        ax.text(x, y + 1.3, k, ha="center", va="bottom", zorder=4)
    else:
        ax.text(x + (1.0 if x == 18 else -1.0), y, k, ha="left" if x == 18 else "right", va="center", zorder=4)

# left column: parts on the board's left headers
box(0, 55.7, 12, 60.3, "Cell sense\nflex")
box(0, 49.7, 12, 54.3, "Tesla shunt")
box(0, 43.7, 12, 48.3, "GV14 contactor\ncoil")
box(0, 37.7, 12, 42.3, "Charger relay")
# right column
box(40, 55.7, 52, 60.3, "LED board")
box(40, 49.7, 52, 54.3, "Lid wake\nbutton")
box(40, 43.7, 52, 48.3, "Rear plate\n(chassis)")
box(40, 17, 52, 42.3, "Inverter\nNTS-400P")
box(44, 9.2, 52, 13.8, "Rear fan")
box(40, 2.7, 52, 7.3, "Lid outlet")
# bottom: power and mains
box(0, 21.7, 12, 26.3, "Charger\nNPB-360")
box(0, 2.7, 12, 7.3, "Lid inlet")
box(16, 13, 36, 25, "Pack copper\nB+ (5191 strap)\n2151 studs\nshunt nodes A, B")
box(16, 2.7, 36, 7.3, "PE splice: lid,\nshell walls")

# signal and control (board to parts)
line([(12, 58), (18, 58)], FLEX, "flex", dy=1.0)
line([(12, 52), (18, 52)], SIG, "C01", dashed=True)
line([(12, 46), (18, 46)], SIG, "C04")
line([(12, 40), (18, 40)], SIG, "C05", dashed=True)
line([(34, 46), (40, 46)], PE, "C03")
line([(34, 58), (40, 58)], SIG, "C08")
line([(34, 52), (40, 52)], SIG, "C07")
line([(34, 40), (40, 40)], SIG, "C06")
line([(30, 33), (30, 25)], DC, "C02", dx=0, dy=0, at=0.5)
# DC current (10 AWG)
line([(6, 26.3), (6, 37.7)], DC, "C10", dashed=True, dy=0)
line([(12, 38.5), (14, 38.5), (14, 24), (16, 24)], DC, "C11", dashed=True, dy=0)
line([(12, 22.5), (16, 22.5)], DC, "C12", dashed=True, dy=-0.9)
line([(36, 23), (40, 23)], DC, "C13", dashed=True)
line([(36, 18.5), (40, 18.5)], DC, "C14", dashed=True)
line([(48, 17), (48, 13.8)], SIG, "C09", dy=0, dx=2.2)
# mains and earth
line([(6, 7.3), (6, 21.7)], AC, "C15", dy=0)
line([(42, 17), (42, 7.3)], AC, "C16", dy=0, at=0.5)
line([(12, 5), (16, 5)], PE, "", dy=0)
line([(36, 5), (40, 5)], PE, "", dy=0)
line([(20, 7.3), (20, 10), (9, 10), (9, 21.7)], PE, "C17", dy=0.9, at=0.5)

# key
ky = 69.5
items = [(SIG, "-", "Signal and control"), (DC, "-", "Pack DC current"), (AC, "-", "120 V mains"),
         (PE, "-", "Protective earth"), (FLEX, "-", "Flex circuit (not a cable)"), ("#444444", "--", "Not in the harness quote")]
for i, (c, ls, t) in enumerate(items):
    x = 1 + (i % 2) * 26; y = ky + 4.6 - (i // 2) * 2.6
    ax.plot([x, x + 3.4], [y, y], color=c, lw=2.2, ls=(0, (4, 2.5)) if ls == "--" else "-")
    ax.text(x + 4.2, y, t, va="center", fontsize=10)
ax.text(1, 66.3, "C17 also joins the inlet, outlet and charger earths at the splice.", fontsize=10, va="center", color="#333333")
fig.savefig(OUT, dpi=200)
print("wrote", OUT)

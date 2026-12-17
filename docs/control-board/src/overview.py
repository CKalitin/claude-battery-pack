"""f00 overview: the control board as blocks, each naming the figure that draws it. 5.2 in wide, text 10.5 pt."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D
from cdraw import COL, FS

W, H = 5.2, 7.2
fig = plt.figure(figsize=(W, H), dpi=220)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
EDGE = "#2B2B2B"
FILL = {"in": "#F4F4F4", "chip": "#E8EEF7", "out": "#FDF1E4"}


def box(x, y, w, h, title, sub, kind="in"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=FILL[kind], ec=EDGE, lw=1.1, zorder=2))
    ax.text(x + w / 2, y + h - 0.07, title, ha="center", va="top", fontsize=FS, fontweight="bold", color="#111111", zorder=3)
    ax.text(x + w / 2, y + 0.07, sub, ha="center", va="bottom", fontsize=FS, color="#333333", zorder=3, linespacing=1.15)
    return (x, y, w, h)


def arrow(p, q, kind, both=False):
    ax.annotate("", xy=q, xytext=p, zorder=1,
                arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=COL[kind], lw=2.0, shrinkA=0, shrinkB=0, mutation_scale=11))


fig.text(0.12 / W, 1 - 0.1 / H, "The control board: a BQ76952 guards the cells,\nan ESP32-S3 runs the pack, and the contactor\nand charger relay need both to agree",
         ha="left", va="top", fontsize=FS + 2, fontweight="bold", color="#111111")

# power chain
y1, h1 = 5.25, 0.78
pw = box(0.1, y1, 1.55, h1, "Power in", "J203, fuses\nF201, F202 (fig 1)")
bk = box(1.85, y1, 1.5, h1, "5 V buck", "U301 (fig 2)", "chip")
ld = box(3.55, y1, 1.55, h1, "3.3 V regulator", "U303, USB OR (fig 3)", "chip")
arrow((1.65, y1 + h1 / 2), (1.85, y1 + h1 / 2), "pack")
arrow((3.35, y1 + h1 / 2), (3.55, y1 + h1 / 2), "rail")

# left inputs
LX, LW, LH = 0.1, 1.5, 0.66
cells = box(LX, 4.2, LW, 0.82, "Cell flex J201", "4 cells, 5 NTCs\n(fig 4, fig 6)")
wake = box(LX, 3.3, LW, LH, "Wake button", "J208 (fig 6)")
sh = box(LX, 2.45, LW, LH, "Tesla shunt", "J202 (fig 10)")
usb = box(LX, 1.6, LW, LH, "USB-C", "J601 (fig 9)")
ana = box(LX, 0.55, LW, 0.82, "Temperatures,\ninsulation", "(fig 15)")

# chips
bq = box(1.85, 4.2, 1.5, 0.82, "BQ76952", "U401 cell monitor\n(figs 4 to 6)", "chip")
esp = box(1.85, 0.55, 1.5, 3.25, "ESP32-S3", "U501 (fig 8)", "chip")

# right outputs
RX, RW, RH = 3.6, 1.5, 0.72
outs = [(4.2, "Contactor drive", "J204, needs BQ\nDDSG too (fig 7)"),
        (3.25, "Precharge", "Q901, Q902 (fig 11)"),
        (2.35, "Charger relay", "J206, needs BQ\nDCHG too (fig 12)"),
        (1.45, "Inverter remote", "J207 (fig 13)"),
        (0.55, "LED strip", "J205 (fig 14)")]
ob = []
for y, t, sub in outs:
    h = 0.82 if "\n" in sub else RH
    ob.append(box(RX, y, RW, h, t, sub, "out"))

# arrows: inputs
arrow((LX + LW, 4.61), (1.85, 4.61), "analog")                  # cells to BQ
arrow((LX + LW, 3.63), (1.85, 3.63), "logic")                   # wake to ESP32 (and BQ TS2)
ax.plot([1.72, 1.72], [3.63, 4.35], color=COL["logic"], lw=2.0, zorder=1)
arrow((1.72, 4.35), (1.85, 4.35), "logic")
arrow((LX + LW, 2.78), (1.85, 2.78), "logic", both=True)        # shunt SPI
arrow((LX + LW, 1.93), (1.85, 1.93), "logic", both=True)        # USB
arrow((LX + LW, 0.96), (1.85, 0.96), "analog")                  # analog
arrow((2.6, 4.2), (2.6, 3.8), "logic", both=True)               # BQ SPI
for (x, y, w, h) in ob:
    yy = y + h / 2
    if yy > 3.8:                                                # contactor: one line from the BQ (DDSG), one from the ESP32
        arrow((3.35, 4.8), (RX, 4.8), "logic")
        ax.plot([3.35, 3.47, 3.47], [3.7, 3.7, 4.38], color=COL["logic"], lw=2.0, zorder=1)
        arrow((3.47, 4.38), (RX, 4.38), "logic")
    else:
        arrow((3.35, yy), (RX, yy), "logic")

handles = [Line2D([0], [0], color=COL[k], lw=3) for k in ("pack", "rail", "logic", "analog")]
labels = ["pack power", "regulated supply", "logic and control", "measured signals"]
fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=2, fontsize=FS, frameon=False, handlelength=1.6,
           columnspacing=1.2, borderaxespad=0.3, handletextpad=0.5, labelspacing=0.25)
ax.set_ylim(-0.3, H - 0.25)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig", "f00_overview.png")
fig.savefig(out, dpi=220)
print(out)

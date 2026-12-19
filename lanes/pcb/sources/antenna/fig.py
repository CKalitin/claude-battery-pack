import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
fig, axs = plt.subplots(3, 2, figsize=(5.2, 6.4), dpi=200)
PL, BK, JK, YL, NY = "#404040", "#111111", "#b0b0b0", "#d4a017", "#f0f0f0"
Z = 20   # jack axis height
def base(ax, title, out, gap=False):
    if gap:
        ax.add_patch(Rectangle((-3.2, -8), 3.2, Z - 2.4 + 8, color=PL)); ax.add_patch(Rectangle((-3.2, Z + 2.4), 3.2, 76 - Z - 2.4, color=PL))
    else:
        ax.add_patch(Rectangle((-3.2, -8), 3.2, 84, color=PL))
    ax.set_xlim(-24, 62); ax.set_ylim(-8, 76); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=10, loc="left")
    ax.text(60, -6, out, ha="right", va="bottom", fontsize=10, weight="bold")
a = axs[0,0]; base(a, "Now: Linx whip, folded up", "34 mm out\n51 mm up")
a.add_patch(Rectangle((0, Z - 4.5), 12, 9, color=JK))
a.add_patch(Rectangle((12, Z - 4.2), 17, 8.4, color=BK))
a.add_patch(FancyBboxPatch((24.5, Z - 5.5), 9.4, 57, boxstyle="round,pad=0,rounding_size=4.5", color=BK))
a = axs[0,1]; base(a, "D: slot in the plate, antenna inside", "nothing out", gap=True)
a.add_patch(Rectangle((-21, Z - 10), 1.2, 20, color=YL)); a.add_patch(Rectangle((-19.8, Z - 6), 16.6, 12, color=NY, ec="#888888", lw=0.6))
a.text(4, Z + 8, "59 × 4.8 mm slot", fontsize=10)
a = axs[1,0]; base(a, "A: 28 mm stub, same socket", "32 mm out\n12 mm tall")
a.add_patch(Rectangle((0, Z - 4.5), 4, 9, color=JK))
a.add_patch(FancyBboxPatch((4, Z - 6), 28, 12, boxstyle="round,pad=0,rounding_size=5", color=BK))
a = axs[1,1]; base(a, "B: antenna inside, behind the grill", "nothing out")
a.add_patch(Rectangle((-21, Z - 10), 1.2, 20, color=YL)); a.add_patch(Rectangle((-19.8, Z - 6), 16.6, 12, color=NY, ec="#888888", lw=0.6))
a = axs[2,0]; base(a, "C: wire through one grill hole", "≈ 31 mm out\n1.5 mm thick")
a.add_patch(Rectangle((0, Z - 0.75), 31, 1.5, color=BK))
k = axs[2,1]; k.axis("off")
k.text(0, 0.95, "Side view, all to the same scale.\nOutside is to the right.", fontsize=10, va="top", transform=k.transAxes)
for i, (c, t) in enumerate([(PL, "rear plate, 3.2 mm"), (JK, "socket (today's, kept in A)"), (BK, "antenna outside"), (YL, "flat antenna inside"), (NY, "plastic spacer")]):
    y = 0.62 - i * 0.13
    k.add_patch(Rectangle((0, y - 0.04), 0.08, 0.08, color=c, ec="#888888", lw=0.6, transform=k.transAxes))
    k.text(0.12, y, t, fontsize=10, va="center", transform=k.transAxes)
fig.tight_layout(); fig.savefig("antenna_sizes.png")

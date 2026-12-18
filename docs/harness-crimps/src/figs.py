"""Figures for the crimp rundown: one strip per cable (end A terminals | wire | end B terminals, with maker photos),
and the summary chart of crimps per tool. Drawn at 5.2 in, text >= 10 pt. Photos: PHOTOS dir (from the helper's tools.json)."""
import os, json, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "..", "fig")
PHOTOS = os.environ.get("CRIMP_PHOTOS", os.path.join(HERE, "..", "photos"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
# what each end needs, by colour (same in every figure; key on each figure)
KIND = {"crimp": ("#E0701A", "Crimp"), "solder": ("#2A6FD0", "Solder or heat"), "none": ("#8A8D92", "No tool: screw, lever or press")}

def photo(key):
    for ext in (".jpg", ".png", ".jpeg", ".webp"):
        f = os.path.join(PHOTOS, key + ext)
        if os.path.exists(f):
            return Image.open(f).convert("RGB")
    return None

def strip(fname, left, right, wire, w_in=5.2):
    """left/right: [(photo key or None, caption, kind)], wire: text over the wire. Writes fig/<fname>."""
    def nlines(items):
        cw = 2.05 / len(items); chars = max(8, int((cw - 0.05) / 0.085))
        return max(len(textwrap.wrap(it[1], chars)) for it in items)
    ph = 0.95
    h = 0.08 + ph + 0.1 + 0.175 * max(nlines(left), nlines(right)) + 0.06
    fig = plt.figure(figsize=(w_in, h), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w_in); ax.set_ylim(0, h); ax.axis("off")
    def side(items, x0, x1):
        cw = (x1 - x0) / len(items)
        for i, it in enumerate(items):
            key, cap, kind = it[:3]; word = it[3] if len(it) > 3 else "solder" if kind == "solder" else "no tool"
            cx = x0 + (i + 0.5) * cw; col = KIND[kind][0]
            im = photo(key) if key else None
            y0 = h - 0.08 - ph
            ax.add_patch(plt.Rectangle((cx - cw / 2 + 0.04, y0), cw - 0.08, ph, fc="white", ec=col, lw=2.0))
            if im is not None:
                r = im.size[0] / im.size[1]; bw, bh = cw - 0.16, ph - 0.08
                if bw / bh > r:
                    bw = bh * r
                else:
                    bh = bw / r
                ax.imshow(im, extent=(cx - bw / 2, cx + bw / 2, y0 + (ph - bh) / 2, y0 + (ph + bh) / 2), zorder=3)
            else:
                ax.text(cx, y0 + ph / 2, textwrap.fill(word, 7), ha="center", va="center", color=col, fontsize=10, weight="bold")
            chars = max(8, int((cw - 0.05) / 0.085))
            ax.text(cx, y0 - 0.06, textwrap.fill(cap, chars), ha="center", va="top", fontsize=10, linespacing=1.1)
    side(left, 0.0, 2.05); side(right, w_in - 2.05, w_in)
    yw = h - 0.08 - ph / 2
    ax.plot([2.08, w_in - 2.08], [yw, yw], color="#333333", lw=3, solid_capstyle="round")
    ax.text(w_in / 2, yw + 0.1, textwrap.fill(wire, 14), ha="center", va="bottom", fontsize=10, linespacing=1.1)
    ax.set_xlim(0, w_in)
    fig.savefig(os.path.join(FIG, fname), dpi=200)
    plt.close(fig)

def key_fig(fname="kinds.png"):
    fig = plt.figure(figsize=(5.2, 0.42), dpi=200); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 5.2); ax.set_ylim(0, 0.42); ax.axis("off")
    x = 0.05
    for k in ("crimp", "solder", "none"):
        col, t = KIND[k]
        ax.add_patch(plt.Rectangle((x, 0.1), 0.3, 0.22, fc="white", ec=col, lw=2.0)); ax.text(x + 0.38, 0.21, t, va="center", fontsize=10)
        x += 0.42 + 0.075 * len(t) + 0.15
    fig.savefig(os.path.join(FIG, fname), dpi=200); plt.close(fig)

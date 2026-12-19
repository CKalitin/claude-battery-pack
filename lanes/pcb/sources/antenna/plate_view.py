import sys, math
sys.path.insert(0, "/home/claude/agents/pcb/cad")
import tower17 as t17
from build123d import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle

SLOT_C, SLOT_L, SLOT_W = (-7.5, 322.5), 7 * t17.PITCH + t17.HOLE_D, t17.HOLE_D   # 8 holes joined ~ 59 mm tip to tip
print("slot length", SLOT_L)
def build(d):
    if d:
        t17.ANT_YZ = (9999.0, 9999.0)
    p = t17.plate(False)
    if d:
        y, z = SLOT_C
        cut = Pos(t17.XR - 1.6, y, z) * Rot(0, 90, 0) * extrude(SlotOverall(SLOT_L, SLOT_W, rotation=90), 10, both=True)
        p = p - cut
    return p
def outer_face(p):
    xs = min(f.center().X for f in p.faces())
    fs = [f for f in p.faces() if abs(f.center().X - xs) < 0.05 and abs(f.normal_at().X) > 0.99]
    return max(fs, key=lambda f: f.area)
def wire_pts(w):
    pts = []
    for e in w.edges():
        n = max(2, int(e.length / 0.5))
        pts += [(e.position_at(i / n).Y, e.position_at(i / n).Z) for i in range(n + 1)]
    return pts
def path_of(face):
    verts, codes = [], []
    for w in [face.outer_wire()] + list(face.inner_wires()):
        pts = [(v.Y, v.Z) for v in w.order_edges().vertices()] if False else None
        # ordered sampling
        ow = Wire(w.order_edges()) if hasattr(w, "order_edges") else w
        P = []
        for e in ow.edges():
            n = max(2, int(e.length / 0.4))
            P += [(e.position_at(i / n).Y, e.position_at(i / n).Z) for i in range(n + 1)]
        verts += P + [P[0]]; codes += [Path.MOVETO] + [Path.LINETO] * (len(P) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes)
paths = {}
for d in (False, True):
    p = build(d); paths[d] = path_of(outer_face(p))
fig, axs = plt.subplots(1, 2, figsize=(5.2, 5.6), dpi=250)
for ax, d, title in ((axs[0], False, "Now: socket and folded\nwhip (black)"), (axs[1], True, "D: slot below the handle,\nnothing outside")):
    ax.add_patch(PathPatch(paths[d], fc="#2b2b2b", ec="none"))
    ax.set_xlim(95, -95); ax.set_ylim(-35, 395); ax.set_aspect("equal"); ax.axis("off")   # seen from behind: +y on the left
    ax.set_title(title, fontsize=10)
    if not d:
        y, z = 4.47 * 0 + (-54.47), 273.44
        ax.add_patch(plt.Circle((y, z), 5.0, color="#c9c9c9", zorder=3))            # knurled coupling seen end-on
        ax.add_patch(Rectangle((y - 4.7, z), 9.4, 51.5, color="#111111", zorder=4))   # folded whip seen from behind
    else:
        pass
fig.text(0.5, 0.02, "Rear plate seen from behind, to scale (190 mm wide). Matte black as cut.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig("/home/claude/issues-drafts/ant/rear_D_compare.png", facecolor="white")
# close-up
fig, axs = plt.subplots(1, 2, figsize=(5.2, 2.4), dpi=250)
for ax, d, title in ((axs[0], False, "Now (close-up)"), (axs[1], True, "D (close-up): 59 × 4.8 mm slot")):
    ax.add_patch(PathPatch(paths[d], fc="#2b2b2b", ec="none"))
    ax.set_xlim(30, -90); ax.set_ylim(255, 345); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10)
    if not d:
        ax.add_patch(plt.Circle((-54.47, 273.44), 5.0, color="#c9c9c9", zorder=3))
        ax.add_patch(Rectangle((-54.47 - 4.7, 273.44), 9.4, 51.5, color="#111111", zorder=4))
fig.tight_layout(); fig.savefig("/home/claude/issues-drafts/ant/rear_D_close.png", facecolor="white")

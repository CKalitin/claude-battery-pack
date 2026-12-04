#!/usr/bin/env python3
"""Plot a window of the board: plot.py y0 y1 z0 z1 out.png [board]"""
import sys, pcbnew, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
y0, y1, z0, z1 = map(float, sys.argv[1:5]); out = sys.argv[5]; b = pcbnew.LoadBoard(sys.argv[6] if len(sys.argv) > 6 else "led.kicad_pcb")
XY = lambda v: (v.x / 1e6 - 130, 350.9 - v.y / 1e6); fig, ax = plt.subplots(figsize=(14, 14 * (z1 - z0) / (y1 - y0)))
col = {"+5V": "red", "GND": "blue", "GND_IN": "purple"}
for f in b.GetFootprints():
    for p in f.Pads():
        for l, a in ((pcbnew.F_Cu, .8), (pcbnew.B_Cu, .3)):
            if not p.IsOnLayer(l): continue
            ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, l, 0, 5000, pcbnew.ERROR_INSIDE)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i); ax.add_patch(MP([XY(o.CPoint(k)) for k in range(o.PointCount())], color=col.get(p.GetNetname(), "green" if p.GetNetname() else "gray"), alpha=a, lw=0))
    r = f.GetReference()
    if not r.startswith("H") and not r.startswith("FID"):
        q = XY(f.GetPosition())
        if y0 < q[0] < y1 and z0 < q[1] < z1: ax.text(q[0], q[1], r, fontsize=5, ha="center", va="center")
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": ax.add_patch(Circle(XY(t.GetPosition()), .3, color=col.get(t.GetNetname(), "green"), alpha=.9, lw=0)); ax.add_patch(Circle(XY(t.GetPosition()), .15, color="white"))
    else:
        a, c = XY(t.GetStart()), XY(t.GetEnd()); ax.plot([a[0], c[0]], [a[1], c[1]], color=col.get(t.GetNetname(), "orange" if t.GetLayer() == pcbnew.F_Cu else "cyan"), lw=t.GetWidth() / 1e6 * 72 * 14 / (y1 - y0), solid_capstyle="round", alpha=.8 if t.GetLayer() == pcbnew.F_Cu else .5)
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts: a, c = XY(d.GetStart()), XY(d.GetEnd()); ax.plot([a[0], c[0]], [a[1], c[1]], "k", lw=1)
for x in sys.argv[7:]:
    y, z = map(float, x.split(",")); ax.add_patch(Circle((y, z), .5, fill=False, color="magenta", lw=2))
ax.set_xlim(y0, y1); ax.set_ylim(z0, z1); ax.set_aspect("equal"); ax.grid(alpha=.2); plt.tight_layout(); plt.savefig(out, dpi=110)

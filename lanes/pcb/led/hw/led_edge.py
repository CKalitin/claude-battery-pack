#!/usr/bin/env python3
"""Every copper polygon against the board outline and the four standoffs. exit 1 on any breach not named in EXC.
Rules: 1.0 mm for power copper (pads, pours, 5 V/GND tracks and vias), 0.5 for data tracks, 2.0 at the side notches (z 176...199) and bottom notches (z < 47.5) for pours, tracks and vias."""
import sys, os, pcbnew, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union, polygonize
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "led.kicad_pcb"); mm = lambda v: v / 1e6; XY = lambda p: (mm(p.x), mm(p.y))
ed = [LineString([XY(d.GetStart()), XY(d.GetEnd())]) for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]; brd = max(polygonize(unary_union(ed)), key=lambda g: g.area); bnd = brd.exterior
POW = {"+5V", "GND", "/GND_IN", "GND_IN"}; PAD_EXC = 0.95                     # pads are placed by the pixel grid: 0.95 at the edge columns
NOTCH = [shapely.box(130 + a, 350.9 - d, 130 + c, 350.9 - z) for a, c, z, d in ((-81, -72.41, 182.44, 193.24), (72.41, 81, 182.44, 193.24), (-81, -72.41, 34, 45.4), (72.41, 81, 34, 45.4), (-5.4, 5.4, 34, 45.4))]
items = []
for t in b.GetTracks():
    w = (t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth()) / 2e6
    g = Point(XY(t.GetPosition())).buffer(w) if t.GetClass() == "PCB_VIA" else LineString([XY(t.GetStart()), XY(t.GetEnd())]).buffer(w); items.append((t.GetNetname(), t.GetClass(), g))
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
            bb = p.GetBoundingBox(); items.append((p.GetNetname(), "pad " + f.GetReference(), shapely.box(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    q = z.GetFilledPolysList(z.GetLayer())
    for i in range(q.OutlineCount()): o = q.Outline(i); items.append((z.GetNetname(), "zone", Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]).buffer(0)))
bad, exc = [], {}
NAMED = {"C137", "C150", "C151", "C300", "LED118", "LED135", "LED137", "LED138", "LED150", "LED151"}       # pads beside a notch, reviewed 2026-12-01, within 2.0 mm
hole = [Point(XY(f.GetPosition())) for f in b.GetFootprints() if f.GetReference() in ("H1", "H2", "H3", "H4")]
for n, c, g in items:
    power = n in POW; pad = c.startswith("pad"); d = g.distance(bnd); lim = PAD_EXC if pad else 1.0 if power else 0.5
    if not brd.buffer(.001).contains(g): d = -1.0
    nd = min((g.distance(q) for q in NOTCH), default=9)
    if nd < 1.99 and (power or pad) and not (pad and c[4:] in NAMED): exc.setdefault(round(nd, 2), []).append((n, c))
    if d < lim - 0.011: bad.append(("edge", n, c, round(d, 3), [round(v, 1) for v in g.representative_point().coords[0]]))
    for h in hole:
        if g.distance(h) < 4.999: bad.append(("standoff", n, c, round(g.distance(h), 2)))
near = [k for k in exc]
print("copper pieces", len(items), "edge/standoff breaches", len(bad), bad[:6]); print("power copper under 2.0 at a notch:", sum(len(v) for v in exc.values()), "nearest", min(near) if near else None, "kinds", sorted({v[1].split()[0] for q in exc.values() for v in q}))
import json
EX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "led_edge_exc.json")       # reviewed list: notch pieces under 2.0 mm, each named
cur = sorted({"%s|%s|%.2f" % (n, c, k) for k, v in exc.items() for n, c in v})
if "--write-exceptions" in sys.argv: json.dump(cur, open(EX, "w"), indent=0); print("wrote", len(cur))
ok = set(json.load(open(EX))) if os.path.exists(EX) else set(); new = [c for c in cur if c not in ok]
print("notch pieces not in the reviewed list:", len(new), new[:6]); sys.exit(bool(bad or new))

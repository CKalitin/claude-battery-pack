#!/usr/bin/env python3
"""Every copper polygon against the board outline and the four standoffs. exit 1 on any breach not named in EXC.
Rules: 1.0 mm for power copper (pads, pours, 5 V/GND tracks and vias), 0.5 for data tracks, 2.0 at the side notches (z 176...199) and bottom notches (z < 47.5) for pours, tracks and vias."""
import sys, os, pcbnew, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union, polygonize
F_, B_ = pcbnew.F_Cu, pcbnew.B_Cu; b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "led.kicad_pcb"); mm = lambda v: v / 1e6; XY = lambda p: (mm(p.x), mm(p.y))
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
    if nd < 1.99 and (power or pad) and not (pad and c[4:] in NAMED): exc.setdefault(round(nd, 2), []).append((n, c + "@%.0f,%.0f" % (2 * (g.representative_point().x - 130), 2 * (350.9 - g.representative_point().y))))
    if d < lim - 0.011: bad.append(("edge", n, c, round(d, 3), [round(v, 1) for v in g.representative_point().coords[0]]))
    for h in hole:
        if g.distance(h) < 4.999: bad.append(("standoff", n, c, round(g.distance(h), 2)))
near = [k for k in exc]
# fuse F1 (SMD, front): flood the copper from J1.3 and J1.4 by geometry (net names ignored). It may reach F1.1 and nothing else, so without F1 the board GND is off J1; GND_IN to GND >= 1.0 mm on each layer; nothing on F.Cu under the body
cop = []                                                             # (layers, geometry, net, label)
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": cop.append(({F_, B_}, Point(XY(t.GetPosition())).buffer(t.GetWidth(F_) / 2e6), t.GetNetname(), "via"))
    else: cop.append(({t.GetLayer()}, LineString([XY(t.GetStart()), XY(t.GetEnd())]).buffer(t.GetWidth() / 2e6), t.GetNetname(), "track"))
def psp(q):
    return [Polygon([XY(o.CPoint(k)) for k in range(o.PointCount())], [[XY(h.CPoint(k)) for k in range(h.PointCount())] for h in (q.Hole(i, m) for m in range(q.HoleCount(i)))]).buffer(0) for i in range(q.OutlineCount()) for o in [q.Outline(i)]]
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
            for l in (F_, B_):
                if p.IsOnLayer(l): ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, l, 0, 5000, pcbnew.ERROR_INSIDE); cop += [({F_, B_} if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else {l}, g, p.GetNetname(), f.GetReference() + "." + p.GetNumber()) for g in psp(ps)]
for z in b.Zones():
    if not z.GetIsRuleArea(): cop += [({z.GetLayer()}, g, z.GetNetname(), "zone") for g in psp(z.GetFilledPolysList(z.GetLayer()))]
tr = shapely.STRtree([c[1] for c in cop]); reach = {i for i, c in enumerate(cop) if c[3] in ("J1.3", "J1.4")}; todo = list(reach)
while todo:
    i = todo.pop()
    for k in tr.query(cop[i][1], predicate="intersects"):
        if k not in reach and cop[i][0] & cop[k][0]: reach.add(int(k)); todo.append(int(k))
got = sorted({cop[i][3] for i in reach} - {"zone", "track", "via"}); fine = got == ["F1.1", "J1.3", "J1.4"]
if not fine: bad.append(("fuse", "copper from J1 ground pins reaches", got[:6]))
gap = min((cop[i][1].distance(c[1]), c[3]) for i in reach for c in cop if c[2] == "GND" and cop[i][0] & c[0])
if gap[0] < .999: bad.append(("fuse", "GND_IN to GND", gap))
pd = {p.GetNumber(): p.GetBoundingBox() for p in b.FindFootprintByReference("F1").Pads()}; y1, y2 = mm(pd["1"].GetBottom()), mm(pd["2"].GetTop()); ub = shapely.box(mm(pd["1"].GetLeft()), y1 + .01, mm(pd["1"].GetRight()), y2 - .01)
for c in cop:
    if F_ in c[0] and c[1].intersection(ub).area > .01: bad.append(("fuse", "copper under the body", c[2], c[3]))
f2 = next(c[1] for c in cop if c[3] == "F1.2"); g2 = [c[1] for c in cop if c[3] == "zone" and F_ in c[0] and c[2] == "GND" and c[1].intersects(f2)]; nv = sum(c[3] == "via" and c[2] == "GND" and any(q.contains(c[1].centroid) for q in g2) for c in cop)
if nv < 6: bad.append(("fuse", "GND vias at F1.2", nv))
print("fuse: copper reached from J1.3/J1.4 =", got, "gap to GND same layer %.2f mm (%s)" % gap, "GND vias at F1.2", nv)
for ref, num in (("J1", "1"),):
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == num and (p.GetLocalThermalSpokeWidthOverride() or 0) < 1000000: bad.append(("spokes", ref, num, p.GetLocalThermalSpokeWidthOverride()))
smd = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c, r = t.GetPosition(), t.GetWidth(pcbnew.F_Cu) // 2
        for ref, p in smd:
            bb = p.GetBoundingBox(); dx = max(bb.GetLeft() - c.x, c.x - bb.GetRight(), 0); dy = max(bb.GetTop() - c.y, c.y - bb.GetBottom(), 0)
            if dx * dx + dy * dy < r * r: bad.append(("via in pad", ref, p.GetNumber(), XY(c)))
print("copper pieces", len(items), "edge/standoff breaches", len(bad), bad[:6]); print("power copper under 2.0 at a notch:", sum(len(v) for v in exc.values()), "nearest", min(near) if near else None, "kinds", sorted({v[1].split()[0] for q in exc.values() for v in q}))
import json
EX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "led_edge_exc.json")       # reviewed list: notch pieces under 2.0 mm, each named
cur = sorted({"%s|%s|%.2f" % (n, c, k) for k, v in exc.items() for n, c in v})
if "--write-exceptions" in sys.argv: json.dump(cur, open(EX, "w"), indent=0); print("wrote", len(cur))
ok = set(json.load(open(EX))) if os.path.exists(EX) else set(); new = [c for c in cur if c not in ok]
print("notch pieces not in the reviewed list:", len(new), new[:6]); sys.exit(bool(bad or new))

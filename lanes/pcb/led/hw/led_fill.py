#!/usr/bin/env python3
"""Fill in a fresh process, then join the 5 V strips on F.Cu with B.Cu bridges placed from the real filled copper. Last step: refill and count."""
import math, os, pcbnew, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb"); b = pcbnew.LoadBoard(f); F, B = pcbnew.F_Cu, pcbnew.B_Cu; mm = lambda v: v / 1e6
for t in list(b.GetTracks()):                                        # idempotent: drop bridges from an earlier run (only bridges use 5 V vias or B.Cu)
    if t.GetNetname() == "+5V" and (t.GetClass() == "PCB_VIA" or t.GetLayer() == B): b.Delete(t)
import shapely.ops
edge = [LineString([(mm(d.GetStart().x), mm(d.GetStart().y)), (mm(d.GetEnd().x), mm(d.GetEnd().y))]) for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
brd = max(shapely.ops.polygonize(shapely.ops.unary_union(edge)), key=lambda q: q.area).buffer(-1.05)
def fill():
    b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
def polys(z):
    p = z.GetFilledPolysList(z.GetLayer()); out = []
    for i in range(p.OutlineCount()):
        o = p.Outline(i); q = Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())], [[(mm(p.Hole(i, h).CPoint(k).x), mm(p.Hole(i, h).CPoint(k).y)) for k in range(p.Hole(i, h).PointCount())] for h in range(p.HoleCount(i))]); out.append(q.buffer(0))
    return out
zz0 = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "+5V"][0]   # keep the strips that hold no 5 V pad, then join them too (short bridges, no long slots in the ground plane)
zz0.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_AREA); zz0.SetMinIslandArea(int(20e12)); fill(); zv = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "+5V"][0]; V5 = zv.GetNet()
W, VD = 1.2, .7
obs = []                                                            # things a B.Cu 5 V bridge must clear: (geometry, clearance)
for fp in b.GetFootprints():
    for p in fp.Pads():
        c = p.GetPosition(); r = max(mm(p.GetSize().x), mm(p.GetSize().y)) / 2
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: obs.append(Point(mm(c.x), mm(c.y)).buffer(r + .35))
        elif p.IsOnLayer(B) and p.GetNetname() != "+5V": obs.append(Point(mm(c.x), mm(c.y)).buffer(r + .3))
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd()
    if t.GetClass() == "PCB_VIA": obs.append(Point(mm(s.x), mm(s.y)).buffer(.3 + .3))
    elif t.GetLayer() == B: obs.append(LineString([(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y))]).buffer(mm(t.GetWidth()) / 2 + .3))
obs.append(shapely.box(130 - 79.0, 350.9 - 278.2, 130 - 75.3, 350.9 - 274.9))   # GND landing at F1 pin 2: keep the plane whole there
for _ry in (-72.0, 72.0):
    for _rz in (51.3, 142.3): obs.append(Point(130 + _ry, 350.9 - _rz).buffer(7.0 + .3 + .3))   # rod ends (main-battery): no +5 V bridge or via near
tree = shapely.STRtree(obs)
isl = [p for p in polys(zv) if p.area > .5]; par = list(range(len(isl))); good = [p.buffer(-(VD / 2 + .02)) if p.area > 5 else p.buffer(-.32) for p in isl]
def root(i):
    while par[i] != i: i = par[i]
    return i
via_pts, cnt, cand = [], {}, []
x0, y0, x1, y1 = shapely.union_all(isl).bounds
def scan(horizontal):
    lo, hi = (y0, y1) if horizontal else (x0, x1); n = int((hi - lo) / .2)
    for k in range(n):
        c = lo + k * .2; ln = LineString([(x0, c), (x1, c)]) if horizontal else LineString([(c, y0), (c, y1)]); iv = []
        for i, g in enumerate(good):
            gb = g.bounds
            if not gb or not ((gb[1] <= c <= gb[3]) if horizontal else (gb[0] <= c <= gb[2])): continue
            h = g.intersection(ln)
            for s in getattr(h, "geoms", [h]):
                if s.geom_type == "LineString" and s.length > .05:
                    q = sorted(p[0 if horizontal else 1] for p in s.coords); iv.append((q[0], q[-1], i))
        iv.sort()
        for a, d in zip(iv, iv[1:]):
            if a[2] != d[2] and 0 < d[0] - a[1] < 30:
                p, q = ((a[1], c), (d[0], c)) if horizontal else ((c, a[1]), (c, d[0])); cand.append((d[0] - a[1], p, q, a[2], d[2]))
brd2 = brd
scan(False); scan(True); cand.sort(key=lambda t: t[0]); added = 0; dbl = 0
for want, big, W in ((1, False, 1.2), (1, False, .6), (4, True, 1.2)):                           # first join every island, then up to 4 bridges between big neighbours
    for L, p, q, i, j in cand:
        key = (min(i, j), max(i, j))
        if not big and root(i) == root(j): continue
        if big and (cnt.get(key, 0) >= want or min(isl[i].area, isl[j].area) < 60): continue
        if any(math.dist(v, w) < 9 for v in (p, q) for w in via_pts) and big: continue
        small = min(isl[i].area, isl[j].area) < 5; W_ = min(W, .5) if small else W; VD_ = .6 if small else VD; geo = LineString([p, q]).buffer(W_ / 2)
        if not (brd2 if small else brd).contains(geo) or len(tree.query(geo, predicate="intersects")) or any(math.dist(v, w) < 1.0 for v in (p, q) for w in via_pts): continue
        for v in (p, q):
            o = q if v is p else p; n = math.dist(v, o) or 1; ux, uy = (v[0] - o[0]) / n, (v[1] - o[1]) / n; isl_i = i if v is p else j
            w2 = next((w for w in ((v[0] + ux * d + sx * uy * 0, v[1] + uy * d) if sx == 0 else (v[0] - uy * sx * d, v[1] + ux * sx * d) for d in (.95,) for sx in (0, 1, -1)) if good[isl_i].contains(Point(w)) and not len(tree.query(Point(w).buffer(VD / 2), predicate="intersects")) and brd.contains(Point(w).buffer(VD / 2)) and all(math.dist(w, z0) > .95 for z0 in via_pts)), None)
            if w2:
                x = pcbnew.PCB_VIA(b); x.SetPosition(pcbnew.VECTOR2I(int(w2[0] * 1e6), int(w2[1] * 1e6))); x.SetWidth(int(VD * 1e6)); x.SetDrill(300000); x.SetNet(V5); b.Add(x); via_pts.append(w2); k2 = pcbnew.PCB_TRACK(b); k2.SetStart(pcbnew.VECTOR2I(int(v[0] * 1e6), int(v[1] * 1e6))); k2.SetEnd(pcbnew.VECTOR2I(int(w2[0] * 1e6), int(w2[1] * 1e6))); k2.SetWidth(700000); k2.SetLayer(B); k2.SetNet(V5); b.Add(k2); dbl += 1
            x = pcbnew.PCB_VIA(b); x.SetPosition(pcbnew.VECTOR2I(int(v[0] * 1e6), int(v[1] * 1e6))); x.SetWidth(int(VD_ * 1e6)); x.SetDrill(300000); x.SetNet(V5); b.Add(x)
        t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(int(p[0] * 1e6), int(p[1] * 1e6))); t.SetEnd(pcbnew.VECTOR2I(int(q[0] * 1e6), int(q[1] * 1e6))); t.SetWidth(int(W_ * 1e6)); t.SetLayer(B); t.SetNet(V5); b.Add(t)
        par[root(i)] = root(j); via_pts += [p, q]; cnt[key] = cnt.get(key, 0) + 1; added += 1
far = [i for i in range(len(isl)) if root(i) != root(max(range(len(isl)), key=lambda k: isl[k].area))]
print("left at", [(round(isl[i].centroid.x - 130, 1), round(350.9 - isl[i].centroid.y, 1), round(isl[i].area, 1)) for i in far])
print("islands", len(isl), "bridges", added, "doubled via ends", dbl, "separate groups left", len({root(i) for i in range(len(isl))}), "areas of the unjoined", sorted(round(isl[i].area, 1) for i in range(len(isl)) if root(i) != root(max(range(len(isl)), key=lambda k: isl[k].area)))[:8])
zz0.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); fill()
for z in [z for z in b.Zones() if not z.GetIsRuleArea()]: print(z.GetNetname(), z.GetLayerName(), "islands", z.GetFilledPolysList(z.GetLayer()).OutlineCount(), "area mm2", round(z.GetFilledArea() / 1e12))
pcbnew.SaveBoard(f, b)

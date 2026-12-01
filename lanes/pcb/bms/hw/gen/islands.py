#!/usr/bin/env python3
"""BMS: fill empty pockets and double-tie small GND islands with GND vias only, no re-route (Chris, 2026-12-01). islands.py <in> <out>"""
import sys, collections, pcbnew, shapely
from shapely.geometry import Polygon, Point, LineString
MM = pcbnew.FromMM; mm = lambda v: v / 1e6; b = pcbnew.LoadBoard(sys.argv[1]); G = b.FindNet("GND"); bx = b.GetBoardEdgesBoundingBox(); ox, oy = mm(bx.GetLeft()), mm(bx.GetTop())
sizes = collections.Counter((mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue())) for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"); (VD, VH) = sizes.most_common(1)[0][0]; print("GND via", VD, VH)
def polys(z, l):
    p = z.GetFilledPolysList(l); o = []
    for i in range(p.OutlineCount()):
        q = p.Outline(i); o.append(Polygon([(mm(q.CPoint(k).x), mm(q.CPoint(k).y)) for k in range(q.PointCount())], [[(mm(p.Hole(i, h).CPoint(k).x), mm(p.Hole(i, h).CPoint(k).y)) for k in range(p.Hole(i, h).PointCount())] for h in range(p.HoleCount(i))]).buffer(0))
    return o
Z = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND" and (z.IsOnLayer(pcbnew.F_Cu) or z.IsOnLayer(pcbnew.B_Cu))]; mode = [z.GetIslandRemovalMode() for z in Z]
for z in Z: z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
box = lambda q: shapely.box(mm(q.GetLeft()), mm(q.GetTop()), mm(q.GetRight()), mm(q.GetBottom()))
obs = []                                                            # a GND via passes all four layers: other-net tracks, every via, pad and rule area
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd()
    if t.GetClass() == "PCB_VIA": obs.append(Point(mm(s.x), mm(s.y)).buffer(mm(t.GetWidth(pcbnew.F_Cu)) / 2))
    elif t.GetNetname() != "GND": obs.append(LineString([(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y))]).buffer(mm(t.GetWidth()) / 2))
obs += [box(p.GetBoundingBox()) for f in b.GetFootprints() for p in f.Pads()] + [box(z.GetBoundingBox()) for z in b.Zones() if z.GetIsRuleArea()]
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname() not in ("GND", "+BATT"):
        for l in z.GetLayerSet().Seq(): obs += polys(z, l)
gv = [Point(mm(t.GetPosition().x), mm(t.GetPosition().y)) for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
gp = [Point(mm(q.GetPosition().x), mm(q.GetPosition().y)) for f in b.GetFootprints() for q in f.Pads() if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and q.GetNetname() == "GND"]
CL, added, stats = .25, 0, []
for z in Z:
    for l in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(l): continue
        for p in polys(z, l):
            if p.area < 1.2 or p.area > 400: continue
            have = [q for q in gv if p.buffer(.1).contains(q)] + [q for q in gp if p.buffer(.6).contains(q)]; h0 = len(have); need = (2 if p.area >= 4 else 1) - h0
            for _ in range(max(need, 0)):
                i = p.buffer(-(VD / 2 + .05)); best = None
                for g in getattr(i, "geoms", [i]):
                    if g.is_empty: continue
                    x0, y0, x1, y1 = g.bounds
                    for a in range(int((x1 - x0) / .2) + 1):
                        for c in range(int((y1 - y0) / .2) + 1):
                            q = Point(x0 + a * .2, y0 + c * .2)
                            if not g.contains(q) or (have and min(h.distance(q) for h in have) < 1.2): continue
                            d = min(o.distance(q) for o in obs) - VD / 2
                            if d >= CL and (best is None or d > best[0]): best = (d, q)
                if best is None: break
                q = best[1]; v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(int(q.x * 1e6), int(q.y * 1e6))); v.SetWidth(MM(VD)); v.SetDrill(MM(VH)); v.SetNet(G); b.Add(v); have.append(q); gv.append(q); obs.append(q.buffer(VD / 2)); added += 1
            if need > 0: stats.append((b.GetLayerName(l), round(p.area, 1), round(p.centroid.x - ox, 1), round(p.centroid.y - oy, 1), "ties", h0, "->", len(have)))
for z, m in zip(Z, mode): z.SetIslandRemovalMode(m)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
for s in stats: print(s)
print("vias added", added)

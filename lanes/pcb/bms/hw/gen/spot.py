#!/usr/bin/env python3
"""spot.py REF PAD K: move that pad's in-pad via to the K-th best spot, ripping only what is in the way.
Spots: rings round the pad, straight stub on the pad layer, straight jumper on the other layer(s) where tracks
ended on the old via. Hard obstacles: pads, locked copper, non-Default nets, holes, keepouts, edge. Soft:
unlocked Default signal tracks/vias, which are deleted (finish.py re-routes them). Rank: ripped nets, then
ripped items, then distance. Exit 4: no K-th spot."""
import math, sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, viapad, route as R, fanout as F
MM = pcbnew.FromMM
ref, num, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
b = pcbnew.LoadBoard(R.PCB)
hit = [(v, p) for v, p in (x[:2] for x in viapad.in_pad_vias(b))
       if p.GetParentFootprint().GetReference() == ref and p.GetNumber() == num]
if not hit or hit[0][0].IsLocked():
    sys.exit(5)
v, pad = hit[0]
net, vp, pp = v.GetNet(), v.GetPosition(), pad.GetPosition()
obs = F.Obstacles(b)
obs.items = [i for i in obs.items if i.m_Uuid.AsString() != v.m_Uuid.AsString()]
layer = pad.GetLayer()
other = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetCode() == v.GetNetCode()
         and t.GetLayer() != layer and (t.GetStart() == vp or t.GetEnd() == vp)]
jump = {t.GetLayer(): t.GetWidth() for t in other}
w, cc, vd0, vh0 = F.cls(pad.GetNetClassName())
ES = 0.03

def soft(it):
    return it.GetClass() != "PAD" and not it.IsLocked() and it.GetNetClassName() == "Default" and it.GetNetname() != "GND" and not re.search(r"USB|CELL\d|VC\d|SRP|SRN|/SW|BOOT|\bFB\b", it.GetNetname())

def hits(pt, vd, vh):
    out = {}
    x0, y0, x1, y1 = obs.edge
    if not (x0 + MM(vd / 2) <= pt.x <= x1 - MM(vd / 2) and y0 + MM(vd / 2) <= pt.y <= y1 - MM(vd / 2)):
        return None
    if any(z.Outline().Contains(pt) for z in obs.keepouts):
        return None
    for it in obs.near(pt, MM(3)):
        isp = it.GetClass() == "PAD"
        hole = (isp and it.HasHole()) or it.GetClass() == "PCB_VIA"
        bad = False
        if hole:
            hr = (it.GetDrillSize().x if isp else it.GetDrillValue()) / 2
            bad = math.hypot(it.GetPosition().x - pt.x, it.GetPosition().y - pt.y) < hr + MM(0.5 + vh / 2)
        same = it.GetNetCode() == net.GetNetCode()
        if same and isp and not it.HasHole():
            if obs.poly(it, it.GetLayer(), MM(vd / 2 + 0.15)).Contains(pt):
                return None
            continue
        if isp and not it.HasHole() and obs.poly(it, it.GetLayer(), MM(vh / 2 + 0.2)).Contains(pt):
            return None
        if not same and not bad:
            c = max(cc, F.cls(it.GetNetClassName())[1]) + ES
            for lay in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu):
                if it.IsOnLayer(lay) and (hole or lay in (pcbnew.F_Cu, pcbnew.B_Cu)) and obs.poly(it, lay, MM(c + vd / 2)).Contains(pt):
                    bad = True
        if bad:
            if not soft(it) or (same and hole):
                return None
            out[it.m_Uuid.AsString()] = it
    return out

def line(a, c_, wd, lay):
    out = {}
    L = math.hypot(c_.x - a.x, c_.y - a.y)
    n = max(2, int(L / MM(0.05)))
    cands = [it for it in obs.near(pcbnew.VECTOR2I((a.x + c_.x) // 2, (a.y + c_.y) // 2), int(L / 2) + MM(2))
             if it.GetNetCode() != net.GetNetCode() and it.IsOnLayer(lay)]
    for i in range(n + 1):
        p = pcbnew.VECTOR2I(int(a.x + (c_.x - a.x) * i / n), int(a.y + (c_.y - a.y) * i / n))
        own = lay == layer and pad.HitTest(p, 0)
        for it in cands:
            if own and it.GetClass() == "PAD":
                continue
            c = max(cc, F.cls(it.GetNetClassName())[1]) + (0 if it.GetClass() == "PAD" else ES)
            if obs.poly(it, lay, MM(c) + wd // 2).Contains(p):
                if not soft(it):
                    return None
                out[it.m_Uuid.AsString()] = it
    return out

bb = pad.GetBoundingBox()
pmin = pcbnew.ToMM(min(pad.GetSize().x, pad.GetSize().y))
sw = MM(0.2 if pmin <= 0.35 or net.GetNetname() not in ("GND", "+BATT") else min(0.4, pmin))
cand = []
for vd, vh in ((vd0, vh0), F.SMALL):
    for ai in range(24):
        a = ai * math.pi / 12
        ex = bb.GetWidth() / 2 / abs(math.cos(a)) if abs(math.cos(a)) > 1e-6 else 1e18
        ey = bb.GetHeight() / 2 / abs(math.sin(a)) if abs(math.sin(a)) > 1e-6 else 1e18
        for s in (0, .15, .3, .5, .75, 1, 1.3, 1.6, 2, 2.4):
            r = min(ex, ey) + MM(vd / 2 + 0.15 + s)
            pt = pcbnew.VECTOR2I(int(pp.x + r * math.cos(a)), int(pp.y + r * math.sin(a)))
            h = hits(pt, vd, vh)
            if h is None:
                continue
            st = line(pp, pt, sw, layer)
            if st is None:
                continue
            h.update(st)
            ok = True
            for lay, wd in jump.items():
                j = line(vp, pt, wd, lay)
                if j is None:
                    ok = False
                    break
                h.update(j)
            if ok:
                cand.append((len({i.GetNetname() for i in h.values()}), len(h), vd < vd0, r, pt, vd, vh, h))
cand.sort(key=lambda c: c[:4])
pick = []
for c in cand:                              # distinct: different rip sets or > 0.6 mm apart
    if all(set(c[7]) != set(q[7]) or math.hypot(c[4].x - q[4].x, c[4].y - q[4].y) > MM(0.6) for q in pick):
        pick.append(c)
if k >= len(pick):
    print(f"   {len(pick)} spots"); sys.exit(4)
nn, ni, _, r, pt, vd, vh, h = pick[k]
print(f"   spot {k}: ({pcbnew.ToMM(pt.x):.2f},{pcbnew.ToMM(pt.y):.2f}) via {vd}/{vh}, rips {ni} items of {sorted({i.GetNetname() for i in h.values()})}")
for it in h.values():
    b.Delete(it)
def track(a, c_, wd, lay):
    t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c_); t.SetWidth(wd); t.SetLayer(lay); t.SetNet(net); b.Add(t)
for lay, wd in jump.items():
    track(vp, pt, wd, lay)
track(pp, pt, sw, layer)
v.SetPosition(pt); v.SetWidth(MM(vd)); v.SetDrill(MM(vh))
R.fill(b)
pcbnew.SaveBoard(R.PCB, b)

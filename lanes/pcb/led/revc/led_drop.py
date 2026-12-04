#!/usr/bin/env python3
"""REV C (4 layers): voltage drop, J1 -> every pixel on +5V and pixel -> F1 on GND, over F.Cu, In1, In2, B.Cu copper and vias.
Resistor grid G mm; outer 35 um, inner 17.5 um (0.5 oz, conservative until the fab stack-up is confirmed). Usage: led_drop.py <total amps>"""
import os, sys, numpy as np, pcbnew, shapely
from shapely.geometry import Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
I = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0; G = .4; RSL = {pcbnew.F_Cu: 1.72e-5 / .035, pcbnew.In1_Cu: 1.72e-5 / .0175, pcbnew.In2_Cu: 1.72e-5 / .0175, pcbnew.B_Cu: 1.72e-5 / .035}                                  # ohm per square, mm units
b = pcbnew.LoadBoard(os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb")); mm = lambda v: v / 1e6
def polys(z):
    p = z.GetFilledPolysList(z.GetFirstLayer()); out = []
    for i in range(p.OutlineCount()):
        o = p.Outline(i); out.append(Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())], [[(mm(p.Hole(i, h).CPoint(k).x), mm(p.Hole(i, h).CPoint(k).y)) for k in range(p.Hole(i, h).PointCount())] for h in range(p.HoleCount(i))]).buffer(0))
    return out
def solve(net):
    L = {}; lay = {l: [] for l in RSL}; [lay[z.GetFirstLayer()].extend(polys(z)) for z in b.Zones() if z.GetNetname() == net]
    vias, src, snk = [], [], []
    for t in b.GetTracks():
        if t.GetNetname() != net: continue
        s, e = t.GetStart(), t.GetEnd()
        if t.GetClass() == "PCB_VIA": vias.append((mm(s.x), mm(s.y))); [lay[l].append(shapely.Point(mm(s.x), mm(s.y)).buffer(.45)) for l in (pcbnew.F_Cu, pcbnew.B_Cu)]   # via land on the outer layers (the grid must see it)
        else: lay[t.GetLayer()].append(shapely.LineString([(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y))]).buffer(max(mm(t.GetWidth()) / 2, G * .75)))   # at least 1.5 grid cells wide, so a 0.3 mm track stays connected (optimistic for those short tracks)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() != net: continue
            c = (mm(p.GetPosition().x), mm(p.GetPosition().y)); bb = p.GetBoundingBox(); sh = shapely.box(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
            for l in lay:
                if p.IsOnLayer(l) and l in (pcbnew.F_Cu, pcbnew.B_Cu): lay[l].append(sh)
            if f.GetReference() == ("J1" if net == "+5V" else "F1"): src.append(c); vias += [c] if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else []
            elif f.GetReference().startswith("LED"): snk.append(c)
    x = np.arange(49, 211.5, G); y = np.arange(49, 316.5, G); X, Y = np.meshgrid(x, y, indexing="ij"); idx = {}; n = 0
    for l in lay:
        u = shapely.union_all(lay[l]).buffer(.05) if lay[l] else None
        m = shapely.contains_xy(u, X, Y) if u is not None else np.zeros(X.shape, bool); a = -np.ones(X.shape, int); a[m] = np.arange(n, n + m.sum()); n += m.sum(); idx[l] = a
    r, c, v = [], [], []
    def add(p, q, g): r.extend((p, q, p, q)); c.extend((q, p, p, q)); v.extend((-g, -g, g, g))
    for l_, a in idx.items():
        for p, q in ((a[:-1], a[1:]), (a[:, :-1], a[:, 1:])):
            k = (p >= 0) & (q >= 0); P, Q = p[k], q[k]; g = 1 / RSL[l_]; r.append(P); 
            r[-1] = None; r.pop()
            r.extend(np.concatenate([P, Q, P, Q]).tolist()); c.extend(np.concatenate([Q, P, P, Q]).tolist()); v.extend(np.concatenate([-g * np.ones(2 * len(P)), g * np.ones(2 * len(P))]).tolist())
    def near(l, pt, R=3):
        a = idx[l]; i, k = int(round((pt[0] - 49) / G)), int(round((pt[1] - 49) / G)); best = None
        for di in range(-R, R + 1):
            for dk in range(-R, R + 1):
                if 0 <= i + di < a.shape[0] and 0 <= k + dk < a.shape[1] and a[i + di, k + dk] >= 0 and (best is None or di * di + dk * dk < best[0]): best = (di * di + dk * dk, a[i + di, k + dk])
        return None if best is None else best[1]
    for p in vias:
        ks = [k for k in (near(l, p, 5) for l in RSL) if k is not None]   # 2 mm: J1's PTH reaches In2 through thermal spokes past its 1.55 mm antipad
        for a_, b_ in zip(ks, ks[1:]): add(a_, b_, 1 / .0005)                 # 0.3 mm drill, 25 um plating: ~1.5 mohm through 1.6 mm, a third per layer step
    rhs = np.zeros(n); snk_n = [near(pcbnew.F_Cu, p) for p in snk]; miss = sum(s is None for s in snk_n)
    for s in snk_n:
        if s is not None: rhs[s] -= I / len(snk)
    sn = [k for p in src for l in lay for k in [near(l, p)] if k is not None]
    A = coo_matrix((v, (r, c)), shape=(n, n)).tolil(); A = A.tocsr()
    from scipy.sparse import diags
    d = np.zeros(n); d[sn] = 1e6; d += 1e-9; V = spsolve((A + diags(d)).tocsc(), rhs); w = [-V[s] for s in snk_n if s is not None]
    bad = [(round(snk[i][0] - 130, 1), round(350.9 - snk[i][1], 1)) for i, s_ in enumerate(snk_n) if s_ is not None and -V[s_] > 1]; print(net, "floating sinks", len(bad), bad[:8])
    print(net, "nodes", n, "pads without copper", miss, "max drop mV %.0f mean %.0f" % (1000 * max(w), 1000 * sum(w) / len(w)))
for net in ("+5V", "GND"): solve(net)

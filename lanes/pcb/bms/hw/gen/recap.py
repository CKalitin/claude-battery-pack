#!/usr/bin/env python3
"""recap.py CAP REF PIN K: move one decoupling cap to the K-th best spot beside its IC pin (layout review 3, M1).
Its rail pad gets a straight track to the pin, its GND pad its own via + stub; only unlocked Default signal copper
in the way is ripped (nego.py re-routes it). The cap's old GND via/stub is removed when nothing else uses it."""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, route as R, fanout as F
MM, mm = pcbnew.FromMM, pcbnew.ToMM
cap, ref, num, k = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
b = pcbnew.LoadBoard(R.PCB)
f, u = b.FindFootprintByReference(cap), b.FindFootprintByReference(ref)
num, _, ix_ = num.partition('#')                        # '2#1' = second pad numbered 2 (SOT-223 tab)
q = [p for p in u.Pads() if p.GetNumber() == num][int(ix_ or 0)]
rn = [p for p in f.Pads() if p.GetNetCode() == q.GetNetCode()][0].GetNumber()
gn = [p for p in f.Pads() if p.GetNetname() == "GND"][0].GetNumber()
pads = lambda: ([p for p in f.Pads() if p.GetNumber() == rn][0], [p for p in f.Pads() if p.GetNumber() == gn][0])
KEEP = re.compile(r"USB|CELL\d|VC\d|SRP|SRN|/SW|BOOT|\bFB\b")
soft = lambda t: t.GetClass() != "PAD" and not t.IsLocked() and t.GetNetClassName() == "Default" and t.GetNetname() != "GND" and not KEEP.search(t.GetNetname())
old_g = pads()[1].GetPosition()
dead = {}                                            # old GND stub + via of this cap
for t in b.GetTracks():
    if t.GetNetname() == "GND" and t.GetClass() != "PCB_VIA" and (t.GetStart() == old_g or t.GetEnd() == old_g):
        o = t.GetEnd() if t.GetStart() == old_g else t.GetStart()
        dead[t.m_Uuid.AsString()] = t
        for v in b.GetTracks():
            if v.GetClass() == "PCB_VIA" and v.GetPosition() == o and v.GetNetname() == "GND": dead[v.m_Uuid.AsString()] = v
for t in dead.values(): b.Delete(t)
obs = F.Obstacles(b)
mine = {p.m_Uuid.AsString() for p in f.Pads()}
obs.items = [i for i in obs.items if i.m_Uuid.AsString() not in mine]
rest = [(g, (g.BuildCourtyardCaches(), g.GetCourtyard(pcbnew.F_CrtYd))[1]) for g in b.GetFootprints() if g.GetReference() != cap]
def line(a, c, wd, net, own):
    out, L = {}, (c - a).EuclideanNorm(); n = max(2, int(L / MM(.05)))
    cands = [it for it in obs.near(pcbnew.VECTOR2I((a.x + c.x) // 2, (a.y + c.y) // 2), int(L / 2) + MM(2)) if it.GetNetCode() != net.GetNetCode() and it.IsOnLayer(pcbnew.F_Cu)]
    for i in range(n + 1):
        p = pcbnew.VECTOR2I(int(a.x + (c.x - a.x) * i / n), int(a.y + (c.y - a.y) * i / n))
        if any(o.HitTest(p, 0) for o in own): continue
        for it in cands:
            if obs.poly(it, pcbnew.F_Cu, MM(max(.2, F.cls(it.GetNetClassName())[1])) + wd // 2).Contains(p):
                if not soft(it): return None
                out[it.m_Uuid.AsString()] = it
    return out
def padhits(p):
    out = {}
    s = pcbnew.SHAPE_POLY_SET()
    for it in obs.near(p.GetPosition(), MM(3)):
        if it.GetNetCode() == p.GetNetCode() and not it.GetClass() == "PCB_VIA": continue
        if not it.IsOnLayer(pcbnew.F_Cu): continue
        same = it.GetNetCode() == p.GetNetCode()
        c = .2 if same else max(.2, F.cls(it.GetNetClassName())[1])
        s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, pcbnew.F_Cu, MM(c + .02), MM(.005), pcbnew.ERROR_OUTSIDE)
        o = pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(o, pcbnew.F_Cu, 0, MM(.005), pcbnew.ERROR_OUTSIDE)
        s.BooleanIntersection(o)
        if s.Area() > 0:
            if same or not soft(it): return None
            out[it.m_Uuid.AsString()] = it
    return out
e = b.GetBoardEdgesBoundingBox(); cand = []
span = 28 if "1206" not in f.GetFPID().GetLibItemName().wx_str() else 32
for rot in (0, 90, 180, 270):
    f.SetOrientationDegrees(rot)
    for ix in range(-span, span + 1):
        for iy in range(-span, span + 1):
            f.SetPosition(pcbnew.VECTOR2I(q.GetPosition().x + MM(ix * .2), q.GetPosition().y + MM(iy * .2)))
            r, g = pads(); d = mm((r.GetPosition() - q.GetPosition()).EuclideanNorm())
            if d > 5.5: continue
            f.BuildCourtyardCaches(); c1 = f.GetCourtyard(pcbnew.F_CrtYd); bb = c1.BBox()
            if bb.GetLeft() < e.GetLeft() + MM(.5) or bb.GetRight() > e.GetRight() - MM(.5) or bb.GetTop() < e.GetTop() + MM(.5) or bb.GetBottom() > e.GetBottom() - MM(.5): continue
            bad = False
            for _, o in rest:
                if o.BBox().Intersects(bb):
                    i = pcbnew.SHAPE_POLY_SET(c1); i.BooleanIntersection(o)
                    if i.Area() > 0: bad = True; break
            if bad: continue
            cand.append((d, rot, f.GetPosition().x, f.GetPosition().y))
cand.sort(); good = []
for d, rot, x, y in cand:
    if len(good) > 60: break
    if any(math.hypot(x - h[3], y - h[4]) < MM(.35) for h in good): continue
    f.SetOrientationDegrees(rot); f.SetPosition(pcbnew.VECTOR2I(x, y)); r, g = pads()
    hits = {}
    ok = True
    for p in (r, g):
        h = padhits(p)
        if h is None: ok = False; break
        hits.update(h)
    if not ok: continue
    w = MM(min(.4, mm(min(q.GetSize().x, q.GetSize().y)), mm(min(r.GetSize().x, r.GetSize().y))))
    h = line(r.GetPosition(), q.GetPosition(), w, q.GetNet(), (r, q))
    if h is None: continue
    hits.update(h)
    saved = obs.items; obs.items = saved + [r]           # the cap's own rail pad blocks its GND via
    vp = None
    for s in (0, .2, .4, .7, 1.0):
        for ai in range(16):
            a = ai * math.pi / 8; bbp = g.GetBoundingBox()
            ex = bbp.GetWidth() / 2 / abs(math.cos(a)) if abs(math.cos(a)) > 1e-6 else 1e18
            ey = bbp.GetHeight() / 2 / abs(math.sin(a)) if abs(math.sin(a)) > 1e-6 else 1e18
            rr = min(ex, ey) + MM(.3 + .16 + s)
            pt = pcbnew.VECTOR2I(int(g.GetPosition().x + rr * math.cos(a)), int(g.GetPosition().y + rr * math.sin(a)))
            it0 = obs.items; obs.items = [i for i in it0 if not soft(i)]
            good_v = obs.via_ok(pt, g.GetNet(), .6, .3, .2); obs.items = it0
            if not good_v or r.HitTest(pt, MM(.3 + .22)): continue
            h2 = line(g.GetPosition(), pt, MM(.4), g.GetNet(), (g,))
            if h2 is None: continue
            vh = {t.m_Uuid.AsString(): t for t in obs.near(pt, MM(2)) if soft(t) and any(t.IsOnLayer(l) and obs.poly(t, l, MM(.2 + .03 + .3)).Contains(pt) for l in (pcbnew.F_Cu, pcbnew.B_Cu))}
            vp = (pt, {**h2, **vh}); break
        if vp: break
    obs.items = saved
    if not vp: continue
    hits.update(vp[1])
    good.append((d + .7 * len({t.GetNetname() for t in hits.values()}), d, rot, x, y, vp[0], w, hits))
good.sort(key=lambda g: g[0])
if k >= len(good): print(f"   {len(good)} spots"); sys.exit(4)
_, d, rot, x, y, vp, w, hits = good[k]
f.SetOrientationDegrees(rot); f.SetPosition(pcbnew.VECTOR2I(x, y)); r, g = pads()
print(f"   spot {k}: {cap} ({mm(x):.2f},{mm(y):.2f}) rot {rot}, rail pad {d:.2f} mm from {ref}.{num}, rips {sorted({t.GetNetname() for t in hits.values()})}")
for t in hits.values(): b.Delete(t)
def trk(a, c, wd, net):
    t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(wd); t.SetLayer(pcbnew.F_Cu); t.SetNet(net); b.Add(t)
trk(r.GetPosition(), q.GetPosition(), w, q.GetNet()); trk(g.GetPosition(), vp, MM(.4), g.GetNet())
v = pcbnew.PCB_VIA(b); v.SetPosition(vp); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(g.GetNet()); b.Add(v)
R.fill(b); pcbnew.SaveBoard(R.PCB, b)

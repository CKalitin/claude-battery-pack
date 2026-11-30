#!/usr/bin/env python3
"""Negotiated rip-up and re-route of Default-class signal nets: python3 nego.py [NET ...]  (BMS_PCB / BMS_WORK)

Closes the open connections of the named nets (default: every open soft net). Pads, locked copper, GND and every
non-Default class are hard; other unlocked Default signal copper is soft: a route may cross it at a cost, the
pieces it crosses are ripped and those nets are queued. Cells fought over get dearer (history), so it converges or
gives up after MAXRIP. Never uses a via in an SMD pad. Clearances as finish.py; DRC is the judge afterwards.
Exit 0 = all closed."""
import ctypes, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbnew
import finish as F
import placement as P
import route as R
MM, TO = pcbnew.FromMM, pcbnew.ToMM
RES, LAY = 0.05, (pcbnew.F_Cu, pcbnew.B_Cu)
W, CC = 0.2, 0.2
VIAC, TURN = float(os.environ.get("NEGO_VIAC", "30")), float(os.environ.get("NEGO_TURN", "0.6"))     # cost of a via and of a bend, in 0.05 mm cells
VD, VH = (0.5, 0.2) if os.environ.get("NEGO_SMALL", "1") == "1" else (0.6, 0.3)
KEEP = re.compile(os.environ.get("NEGO_HOLD", r"USB|CELL\d|VC\d|SRP|SRN|/SW|BOOT|\bFB\b"))      # never ripped for someone else
MAXRIP = int(os.environ.get("NEGO_MAXRIP", "60"))
SOFTC = float(os.environ.get("NEGO_SOFTC", "40"))                                             # extra cost per cell per crossed net


def is_soft(t):
    return (t.GetClass() != "PAD" and not t.IsLocked() and t.GetNetClassName() == "Default"
            and t.GetNetname() != "GND" and not KEEP.search(t.GetNetname()))


def core():
    so = os.path.join(R.WORK, "nego_core.so")
    src = os.path.join(HERE, "nego_core.cpp")
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.run(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-o", so, src], check=True)
    return ctypes.CDLL(so)


class Router:
    def __init__(self, path):
        self.path, self.b, self.lib = path, pcbnew.LoadBoard(path), core()
        e, ce = self.b.GetBoardEdgesBoundingBox(), TO(self.b.GetDesignSettings().m_CopperEdgeClearance)
        self.x0, self.y0 = TO(e.GetLeft()) + ce + W / 2, TO(e.GetTop()) + ce + W / 2
        self.nx = int((TO(e.GetRight()) - ce - W / 2 - self.x0) / RES) + 1
        self.ny = int((TO(e.GetBottom()) - ce - W / 2 - self.y0) / RES) + 1
        self.hist = np.zeros((2, self.ny, self.nx), np.float32)
        self.vhist = np.zeros((self.ny, self.nx), np.float32)
        self.pc = {}
        self.pads = [p for fp in self.b.GetFootprints() for p in fp.Pads()]
        self.rips = 0
        base = self.blank(); bt = self.blank()
        for z in self.b.Zones():
            if z.GetIsRuleArea():
                ps = pcbnew.SHAPE_POLY_SET(z.Outline())
                if z.GetDoNotAllowVias(): self.draw(base, ps)
                if z.GetDoNotAllowTracks(): self.draw(bt, ps)
        self.kv, self.kt = np.array(base, bool), np.array(bt, bool)

    def blank(self):
        return Image.new("1", (self.nx, self.ny), 0)

    def draw(self, img, ps):
        d = ImageDraw.Draw(img)
        for k in range(ps.OutlineCount()):
            o = ps.Outline(k)
            pts = [((TO(o.CPoint(n).x) - self.x0) / RES, (TO(o.CPoint(n).y) - self.y0) / RES) for n in range(o.PointCount())]
            if len(pts) >= 3: d.polygon(pts, fill=1)

    def poly(self, it, l, c):
        k = (it.m_Uuid.AsString(), l, round(c, 4))
        if k not in self.pc: self.pc[k] = F.inflated(it, l, c)
        return self.pc[k]

    def clr(self, it, netname):
        c = F.PAIR.get(frozenset({netname, it.GetNetname()}), max(CC, F.item_clearance(it)))
        if it.GetClass() != "PAD" or min(it.GetSize().x, it.GetSize().y) > MM(0.4): c += 0.03
        return c

    def has_hole(self, it):
        return it.GetClass() == "PCB_VIA" or (it.GetClass() == "PAD" and it.HasHole())

    def holer(self, it):
        return TO(it.GetDrillSize().x if it.GetClass() == "PAD" else it.GetDrillValue()) / 2

    def draw_item(self, it, net, trk, via):
        if self.has_hole(it): self.draw(via, F.hole_poly(it.GetPosition(), self.holer(it) + 0.5 + VH / 2))
        if it.GetNetCode() == net.GetNetCode() and it.GetNetCode() > 0:
            if it.GetClass() == "PAD" and not it.HasHole(): self.draw(via, self.poly(it, it.GetLayer(), VD / 2 + 0.05))
            return
        c = self.clr(it, net.GetNetname())
        for k, l in enumerate(LAY):
            if it.IsOnLayer(l):
                self.draw(trk[k], self.poly(it, l, c + W / 2))
                self.draw(via, self.poly(it, l, c + F.EPS + VD / 2))

    def maps(self, net):
        trk, via = [self.blank(), self.blank()], self.blank()
        soft = {}
        for it in self.pads: self.draw_item(it, net, trk, via)
        for t in self.b.GetTracks():
            if t.GetNetCode() != net.GetNetCode() and is_soft(t): soft.setdefault(t.GetNetname(), []).append(t)
            else: self.draw_item(t, net, trk, via)
        hard = np.stack([np.array(trk[0], bool) | self.kt, np.array(trk[1], bool) | self.kt])
        vh = np.array(via, bool) | self.kv
        cost, vs = self.hist.copy(), self.vhist.copy()
        for n, its in soft.items():
            st, sv = [self.blank(), self.blank()], self.blank()
            for t in its: self.draw_item(t, net, st, sv)
            for k in (0, 1): cost[k] += SOFTC * np.array(st[k], bool)
            vs += 10 * SOFTC * np.array(sv, bool)
        return hard, vh, cost, vs, soft

    # ---- connectivity of one net by geometry
    def items(self, net):
        return [p for p in self.pads if p.GetNetCode() == net.GetNetCode()] + \
               [t for t in self.b.GetTracks() if t.GetNetCode() == net.GetNetCode()]

    def touch(self, a, c):
        if not any(a.IsOnLayer(l) and c.IsOnLayer(l) for l in LAY): return False
        ends = lambda t: [t.GetPosition()] if t.GetClass() in ("PAD", "PCB_VIA") else [t.GetStart(), t.GetEnd()]
        return any(c.HitTest(p) for p in ends(a)) or any(a.HitTest(p) for p in ends(c))

    def comps(self, net):
        its = self.items(net); par = list(range(len(its)))
        def f(i):
            while par[i] != i: i = par[i]
            return i
        for i in range(len(its)):
            for j in range(i):
                if f(i) != f(j) and its[i].GetBoundingBox().Intersects(its[j].GetBoundingBox()) and self.touch(its[i], its[j]): par[f(i)] = f(j)
        g = {}
        for i, it in enumerate(its): g.setdefault(f(i), []).append(it)
        return list(g.values())

    def prune(self, net):
        """drop dangling track ends and islands without pads"""
        while True:
            its = self.items(net); dead = []
            for c in self.comps(net):
                if not any(i.GetClass() == "PAD" for i in c): dead += c
            for t in its:
                if t.GetClass() == "PAD" or t.IsLocked(): continue
                others = [o for o in its if o.m_Uuid.AsString() != t.m_Uuid.AsString() and o.GetBoundingBox().Intersects(t.GetBoundingBox())]
                if t.GetClass() == "PCB_VIA":
                    if len({l for o in others if o.GetClass() != "PCB_VIA" for l in LAY if o.IsOnLayer(l) and self.touch(t, o)}) < 2: dead.append(t)
                elif any(not any(o.IsOnLayer(t.GetLayer()) and (o.HitTest(p) ) for o in others) for p in (t.GetStart(), t.GetEnd())): dead.append(t)
            dead = {t.m_Uuid.AsString(): t for t in dead if not t.IsLocked()}
            if not dead: return
            for t in dead.values(): self.b.Delete(t)

    def cells(self, comp, hard):
        m = np.zeros((2, self.ny, self.nx), bool)
        for it in comp:
            for k, l in enumerate(LAY):
                if not it.IsOnLayer(l): continue
                if it.GetClass() == "PAD":
                    im = self.blank(); shape = F.inflated(it, l, 0)
                    self.draw(im, shape); a = np.array(im, bool)
                    e = a.copy(); r = int(W / 2 / RES)
                    for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)): e &= np.roll(np.roll(a, dx, 1), dy, 0)
                    e &= ~hard[k]
                    if not e.any(): 
                        p = it.GetPosition(); e[self.ij(p)[1], self.ij(p)[0]] = True
                    m[k] |= e
                elif it.GetClass() == "PCB_VIA":
                    i, j = self.ij(it.GetPosition()); m[k][j, i] = True
                else:
                    a, c = it.GetStart(), it.GetEnd(); n = max(1, int((c - a).EuclideanNorm() / MM(RES)))
                    for q in range(n + 1):
                        i, j = self.ij(pcbnew.VECTOR2I(int(a.x + (c.x - a.x) * q / n), int(a.y + (c.y - a.y) * q / n)))
                        m[k][j, i] = True
        return m

    def ij(self, p):
        return (min(self.nx - 1, max(0, round((TO(p.x) - self.x0) / RES))), min(self.ny - 1, max(0, round((TO(p.y) - self.y0) / RES))))

    def pt(self, i, j):
        return pcbnew.VECTOR2I(MM(round(self.x0 + i * RES, 5)), MM(round(self.y0 + j * RES, 5)))

    def route(self, net):
        """join all components of net; returns the soft nets it ripped, or None if no path"""
        ripped = set()
        for _ in range(12):
            cs = [c for c in self.comps(net) if any(i.GetClass() == "PAD" for i in c)]
            if len(cs) < 2: return ripped
            cs.sort(key=len)
            hard, vh, cost, vs, soft = self.maps(net)
            s = self.cells(cs[0], hard); g = np.zeros_like(s)
            for c in cs[1:]: g |= self.cells(c, hard)
            out = np.zeros(200000, np.int32)
            ptr = lambda a, t: np.ascontiguousarray(a).ctypes.data_as(ctypes.POINTER(t))
            H, V, C, VS, S, G = (np.ascontiguousarray(x) for x in (hard.astype(np.uint8), vh.astype(np.uint8), cost, vs, s.astype(np.uint8), g.astype(np.uint8)))
            n = self.lib.nego_route(self.nx, self.ny, ptr(H, ctypes.c_uint8), ptr(V, ctypes.c_uint8), ptr(C, ctypes.c_float), ptr(VS, ctypes.c_float),
                                    ptr(S, ctypes.c_uint8), ptr(G, ctypes.c_uint8), ctypes.c_float(VIAC), ctypes.c_float(TURN), ptr(out, ctypes.c_int32), 200000)
            if not n: return None
            A = self.nx * self.ny
            path = [(int(o) // A, (int(o) % A) % self.nx, (int(o) % A) // self.nx) for o in out[:n]]
            # rip what it crosses
            for nm, its in soft.items():
                for t in its:
                    c = self.clr(t, net.GetNetname()); hit = False
                    bb = t.GetBoundingBox(); bb.Inflate(MM(1.0))
                    for a, (l, i, j) in enumerate(path):
                        p = self.pt(i, j)
                        if not bb.Contains(p): continue
                        via = (a and path[a - 1][0] != l) or (a + 1 < n and path[a + 1][0] != l)
                        if t.IsOnLayer(LAY[l]) and self.poly(t, LAY[l], c + W / 2).Contains(p): hit = True
                        if via and any(t.IsOnLayer(L) and self.poly(t, L, c + F.EPS + VD / 2).Contains(p) for L in LAY): hit = True
                        if via and self.has_hole(t) and (t.GetPosition() - p).EuclideanNorm() < MM(self.holer(t) + 0.5 + VH / 2): hit = True
                        if hit:
                            self.hist[l, max(0, j - 4):j + 5, max(0, i - 4):i + 5] += 1.5
                            self.vhist[max(0, j - 4):j + 5, max(0, i - 4):i + 5] += 8
                            break
                    if hit:
                        self.b.Delete(t); ripped.add(nm); self.rips += 1
            # emit
            run = [path[0]]
            def flush(run):
                pts = [run[0]]
                for q in range(1, len(run) - 1):
                    a, m, c = run[q - 1], run[q], run[q + 1]
                    if (m[1] - a[1], m[2] - a[2]) != (c[1] - m[1], c[2] - m[2]): pts.append(m)
                if len(run) > 1: pts.append(run[-1])
                for a, c in zip(pts, pts[1:]):
                    t = pcbnew.PCB_TRACK(self.b); t.SetStart(self.pt(a[1], a[2])); t.SetEnd(self.pt(c[1], c[2]))
                    t.SetWidth(MM(W)); t.SetLayer(LAY[a[0]]); t.SetNet(net); self.b.Add(t)
            for q in path[1:]:
                if q[0] != run[-1][0]:
                    flush(run); v = pcbnew.PCB_VIA(self.b); v.SetPosition(self.pt(q[1], q[2])); v.SetWidth(MM(VD)); v.SetDrill(MM(VH)); v.SetNet(net); self.b.Add(v); run = [q]
                else: run.append(q)
            flush(run)
        return None

    def run(self, names):
        queue, fails = list(names), 0
        while queue:
            n = queue.pop(0); net = self.b.FindNet(n)
            self.prune(net)
            r = self.route(net)
            if r is None:
                print(f"   nego: no path for {n}", flush=True); fails += 1; continue
            for m in sorted(r):
                self.prune(self.b.FindNet(m))
                if m not in queue: queue.append(m)
            if r: print(f"   nego: {n} ripped {sorted(r)} (total {self.rips})", flush=True)
            if self.rips > MAXRIP:
                print("   nego: gave up", queue); return False
        return not fails


def main():
    r = Router(R.PCB)
    names = sys.argv[1:]
    if not names:
        names = [x for x in {p.GetNetname() for p in r.pads if p.GetNetClassName() == "Default" and p.GetNetname() not in ("GND", "")}
                 if len([c for c in r.comps(r.b.FindNet(x)) if any(i.GetClass() == "PAD" for i in c)]) > 1]
    ok = r.run(names)
    if ok or os.environ.get("NEGO_KEEP"):           # NEGO_KEEP: save a partial result
        R.fill(r.b); pcbnew.SaveBoard(R.PCB, r.b)
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()

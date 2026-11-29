#!/usr/bin/env python3
"""Plane fan-out, called from route.preroute() (and runnable alone: python3 fanout.py [board]).

Every SMD pad on a plane net (GND -> In1, +BATT -> In2) gets its own via just beyond the pad end,
joined by a short locked stub, before Freerouting runs. Freerouting then has no plane connections
left to make; left to itself it dropped ~110 plane vias straight into SMD pads (layout re-review
B1, skill pcb-design layout.md 4a).

Via spot: along the line from the footprint centre through the pad (outward), then +-45 and +-90 deg,
at pad extent + via radius + 0.15 mm (mask web) and a little further. Clear of other-net copper by
the class clearance, of every SMD pad (own net too) by the via radius + 0.1 mm, of other holes by
0.5 mm, of keepouts and the board edge. A pad that already has a same-net via within 1.5 mm
(route.PREVIAS, footprint thermal vias) is skipped. Class via first, then 0.5/0.2 mm.
"""
from __future__ import annotations

import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as P  # noqa: E402

MM = pcbnew.FromMM
PLANE_NETS = ("GND", "+BATT")
SMALL = (0.5, 0.2)
MASK_WEB = 0.15        # mm from pad edge to via copper
STEPS = (0.0, 0.25, 0.5, 0.8, 1.2, 1.6, 2.0, 2.5)
ANGLES = (0, 45, -45, 90, -90, 135, -135, 180)


def cls(name):
    return P.NETCLASSES.get(name, (0.2, 0.2, 0.6, 0.3))


class Obstacles:
    def __init__(self, board):
        self.b = board
        self.items = [p for fp in board.GetFootprints() for p in fp.Pads()]
        self.items += [t for t in board.GetTracks()]
        self.cache = {}
        e = board.GetBoardEdgesBoundingBox()
        m = MM(0.5)
        self.edge = (e.GetLeft() + m, e.GetTop() + m, e.GetRight() - m, e.GetBottom() - m)
        self.keepouts = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]

    def add(self, item):
        self.items.append(item)

    def poly(self, it, layer, c_nm):
        k = (it.m_Uuid.AsString(), layer, c_nm)
        if k not in self.cache:
            ps = pcbnew.SHAPE_POLY_SET()
            it.TransformShapeToPolygon(ps, layer, int(c_nm), MM(0.005), pcbnew.ERROR_OUTSIDE)
            self.cache[k] = ps
        return self.cache[k]

    def near(self, pt, r_nm):
        box = pcbnew.BOX2I(pcbnew.VECTOR2I(pt.x - r_nm, pt.y - r_nm), pcbnew.VECTOR2I(2 * r_nm, 2 * r_nm))
        return [it for it in self.items if it.GetBoundingBox().Intersects(box)]

    def via_ok(self, pt, net, vd, vh, cc):
        x0, y0, x1, y1 = self.edge
        if not (x0 + MM(vd / 2) <= pt.x <= x1 - MM(vd / 2) and y0 + MM(vd / 2) <= pt.y <= y1 - MM(vd / 2)):
            return False
        if any(z.Outline().Contains(pt) for z in self.keepouts):
            return False
        for it in self.near(pt, MM(3)):
            is_pad = it.GetClass() == "PAD"
            hole = (is_pad and it.HasHole()) or it.GetClass() == "PCB_VIA"
            if hole:
                hr = (it.GetDrillSize().x if is_pad else it.GetDrillValue()) / 2
                if math.hypot(it.GetPosition().x - pt.x, it.GetPosition().y - pt.y) < hr + MM(0.5 + vh / 2):
                    return False
            same = it.GetNetCode() == net.GetNetCode() and net.GetNetCode() > 0
            if same and is_pad and not it.HasHole():
                lay = it.GetLayer()
                if self.poly(it, lay, MM(vd / 2 + MASK_WEB)).Contains(pt):
                    return False
                continue
            if same:
                continue
            c = max(cc, cls(it.GetNetClassName())[1])
            for lay in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu):
                if lay in (pcbnew.In1_Cu, pcbnew.In2_Cu) and not hole:
                    continue
                if it.IsOnLayer(lay) and self.poly(it, lay, MM(c + vd / 2)).Contains(pt):
                    return False
        return True

    def stub_ok(self, a, b, net, w, cc, layer, own_pad):
        n = max(2, int(math.hypot(b.x - a.x, b.y - a.y) / MM(0.05)))
        cands = [it for it in self.near(pcbnew.VECTOR2I((a.x + b.x) // 2, (a.y + b.y) // 2),
                                         int(math.hypot(b.x - a.x, b.y - a.y) / 2) + MM(2))
                 if it.GetNetCode() != net.GetNetCode() and it.IsOnLayer(layer)]
        for k in range(n + 1):
            p = pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * k / n), int(a.y + (b.y - a.y) * k / n))
            if own_pad.HitTest(p, 0):                   # inside its own pad: the land pattern's gap
                continue
            for it in cands:
                c = max(cc, cls(it.GetNetClassName())[1])
                if self.poly(it, layer, MM(c + w / 2)).Contains(p):
                    return False
        return True


def fanout(board, verbose=True):
    obs = Obstacles(board)
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    pre = list(vias)                                    # scripted vias (route.PREVIAS) placed for these pads
    done = skipped = 0
    failed = []
    for fp in board.GetFootprints():
        fc = fp.GetPosition()
        for pad in fp.Pads():
            net = pad.GetNet()
            if pad.GetNetname() not in PLANE_NETS or pad.HasHole():
                continue
            pp = pad.GetPosition()
            have = [v for v in pre if v.GetNetCode() == net.GetNetCode()
                    and math.hypot(v.GetPosition().x - pp.x, v.GetPosition().y - pp.y) < MM(1.5)]
            thermal = [q for q in fp.Pads() if q.HasHole() and q.GetNetCode() == net.GetNetCode()
                       and math.hypot(q.GetPosition().x - pp.x, q.GetPosition().y - pp.y) < MM(1.5)]
            w, cc, vd0, vh0 = cls(pad.GetNetClassName())
            pmin = pcbnew.ToMM(min(pad.GetSize().x, pad.GetSize().y))
            sw = MM(0.2 if pmin <= 0.35 else min(0.4, pmin))     # fine pitch: a 0.2 mm stub between pins
            if thermal:
                skipped += 1
                continue
            if have:                                    # a scripted via beside this pad: join them in copper
                v0 = min(have, key=lambda v: math.hypot(v.GetPosition().x - pp.x, v.GetPosition().y - pp.y))
                if not pad.HitTest(v0.GetPosition(), v0.GetWidth(pcbnew.F_Cu) // 2) and \
                        obs.stub_ok(pp, v0.GetPosition(), net, pcbnew.ToMM(sw), cc, pad.GetLayer(), pad):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pp)
                    t.SetEnd(v0.GetPosition())
                    t.SetWidth(sw)
                    t.SetLayer(pad.GetLayer())
                    t.SetNet(net)
                    t.SetLocked(True)
                    board.Add(t)
                    obs.add(t)
                skipped += 1
                continue
            dx, dy = pp.x - fc.x, pp.y - fc.y
            L = math.hypot(dx, dy)
            base = math.atan2(dy, dx) if L > MM(0.05) else 0.0
            bb = pad.GetBoundingBox()
            half = max(bb.GetWidth(), bb.GetHeight()) / 2
            # the pad's own long axis, outward then inward (pins of QFP/SOT rows), then around `base`
            if bb.GetHeight() > bb.GetWidth():
                axis = math.pi / 2 if dy > 0 else -math.pi / 2
            elif bb.GetWidth() > bb.GetHeight():
                axis = 0.0 if dx > 0 else math.pi
            else:
                axis = base
            dirs = [axis, axis + math.pi] + [base + math.radians(g) for g in ANGLES]
            placed = None
            for vd, vh in ((vd0, vh0), SMALL):
                for a in dirs:
                    # distance from pad centre to its edge along this direction (box approximation)
                    ex = abs(bb.GetWidth() / 2 / math.cos(a)) if abs(math.cos(a)) > 1e-6 else 1e18
                    ey = abs(bb.GetHeight() / 2 / math.sin(a)) if abs(math.sin(a)) > 1e-6 else 1e18
                    edge = min(ex, ey, half)
                    for s in STEPS:
                        r = edge + MM(vd / 2 + MASK_WEB + s)
                        pt = pcbnew.VECTOR2I(int(pp.x + r * math.cos(a)), int(pp.y + r * math.sin(a)))
                        if obs.via_ok(pt, net, vd, vh, cc) and obs.stub_ok(pp, pt, net, pcbnew.ToMM(sw), cc,
                                                                           pad.GetLayer(), pad):
                            placed = (pt, vd, vh)
                            break
                    if placed:
                        break
                if placed:
                    break
            if not placed:
                failed.append(f"{fp.GetReference()}.{pad.GetNumber()}")
                continue
            pt, vd, vh = placed
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pt)
            v.SetWidth(MM(vd))
            v.SetDrill(MM(vh))
            v.SetNet(net)
            v.SetLocked(True)
            board.Add(v)
            obs.add(v)
            vias.append(v)
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pp)
            t.SetEnd(pt)
            t.SetWidth(sw)
            t.SetLayer(pad.GetLayer())
            t.SetNet(net)
            t.SetLocked(True)
            board.Add(t)
            obs.add(t)
            done += 1
    if verbose:
        print(f"  plane fan-out: {done} pads given a via, {skipped} already had one, {len(failed)} no room: "
              + ", ".join(failed))
    return failed


if __name__ == "__main__":
    import route as R
    path = sys.argv[1] if len(sys.argv) > 1 else R.PCB
    b = pcbnew.LoadBoard(path)
    fanout(b)
    pcbnew.SaveBoard(path, b)

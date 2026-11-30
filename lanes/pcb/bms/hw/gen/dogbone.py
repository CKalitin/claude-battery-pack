#!/usr/bin/env python3
"""Dog-bone vias out of SMD pads: python3 dogbone.py   (after route/finish, before widen)

Freerouting 2.6 drops vias into SMD pads (~200 per run, fanout on or off, despite `(attach off)`);
an open via in a pad wicks the joint's solder (layout re-review B1). For every via that viapad.py
flags, this moves the via to the nearest free spot just outside the pad's mask opening and joins it
back: a short track from the pad on the pad's layer, and on the other outer layer a track from the
old via position to the new one if tracks ended there. Inner-plane connections follow the via
(zone refill). Clearances as finish.py (class / pair / hole-to-hole / keepouts + 0.03 mm).
"""
from __future__ import annotations

import heapq
import math
import os
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finish as F  # noqa: E402
import route as R  # noqa: E402
import viapad  # noqa: E402

MM = pcbnew.FromMM
RES = F.RES
REACH = 2.5          # mm searched around the old via
MARGIN = 0.03        # mm on every clearance (grid rounding)
OUTER = (pcbnew.F_Cu, pcbnew.B_Cu)


def ends_at(t, p):
    return t.GetClass() != "PCB_VIA" and (t.GetStart() == p or t.GetEnd() == p)


SMALL = (0.5, 0.2)    # mm via (diameter, drill) when the class via finds no spot: PCBWay min drill 0.2, ring 0.15


def bone(board, v, pad, keepouts, small=False, reach=REACH):
    net = v.GetNet()
    netname = net.GetNetname()
    p = v.GetPosition()
    px, py = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
    cw, cc, vd, vh = F.cls(v.GetNetClassName())
    vd, vh = SMALL if small else (pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)), pcbnew.ToMM(v.GetDrillValue()))
    play = pad.GetLayer() if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
    other = pcbnew.B_Cu if play == pcbnew.F_Cu else pcbnew.F_Cu
    psz = min(pcbnew.ToMM(pad.GetSize().x), pcbnew.ToMM(pad.GetSize().y))
    w_pad = max(0.2, min(cw, psz, 0.8))
    others = [t for t in board.GetTracks() if t.GetNetCode() == net.GetNetCode() and t is not v
              and ends_at(t, p) and t.GetLayer() == other]
    w_oth = max([pcbnew.ToMM(t.GetWidth()) for t in others] + [0.2]) if others else None
    g = F.Grid(px - reach - 1, py - reach - 1, px + reach + 1, py + reach + 1)
    win = pcbnew.BOX2I(pcbnew.VECTOR2I(MM(g.x0), MM(g.y0)), pcbnew.VECTOR2I(MM(g.nx * RES), MM(g.ny * RES)))
    vblk = g.blank()
    tblk = {l: g.blank() for l in OUTER}
    obstacles = [q for fp in board.GetFootprints() if fp.GetBoundingBox().Intersects(win) for q in fp.Pads()]
    obstacles += [t for t in board.GetTracks() if t.GetBoundingBox().Intersects(win) and t is not v]
    wmax = max(w_pad, w_oth or 0)
    for it in obstacles:
        is_pad = it.GetClass() == "PAD"
        if (is_pad and it.HasHole()) or it.GetClass() == "PCB_VIA":
            hr = pcbnew.ToMM(it.GetDrillSize().x if is_pad else it.GetDrillValue()) / 2
            g.draw_poly(vblk, F.hole_poly(it.GetPosition(), hr + 0.5 + vh / 2 + MARGIN))
        if it.GetNetCode() == net.GetNetCode() and it.GetNetCode() > 0:
            if is_pad and not it.HasHole():                  # own-net SMD pads: hole clear of the mask opening
                g.draw_poly(vblk, F.inflated(it, it.GetLayer(), vd / 2 + viapad.MASK + MARGIN))
            continue
        c = F.PAIR.get(frozenset({netname, it.GetNetname()}), max(cc, F.item_clearance(it))) + MARGIN
        for l in OUTER:
            if it.IsOnLayer(l):
                g.draw_poly(vblk, F.inflated(it, l, c + vd / 2))
                g.draw_poly(tblk[l], F.inflated(it, l, c + wmax / 2))
    for z in keepouts:
        o = z.Outline()
        if z.GetDoNotAllowVias():
            g.draw_poly(vblk, o)
        for l in OUTER:
            if z.GetDoNotAllowTracks() and z.IsOnLayer(l):
                g.draw_poly(tblk[l], o)
    vb = np.array(vblk, dtype=bool).T
    tb = {l: np.array(tblk[l], dtype=bool).T for l in OUTER}
    e = board.GetBoardEdgesBoundingBox()
    edge = pcbnew.ToMM(board.GetDesignSettings().m_CopperEdgeClearance) + vd / 2
    ex0, ey0 = pcbnew.ToMM(e.GetLeft()) + edge, pcbnew.ToMM(e.GetTop()) + edge
    ex1, ey1 = pcbnew.ToMM(e.GetRight()) - edge, pcbnew.ToMM(e.GetBottom()) - edge

    steps = [(1, 0, 1.0), (1, 1, 1.414), (0, 1, 1.0), (-1, 1, 1.414), (-1, 0, 1.0), (-1, -1, 1.414),
             (0, -1, 1.0), (1, -1, 1.414)]

    def search(blk, starts, limit):
        """Dijkstra over free cells (8-way, small turn cost): dist and prev from any start cell."""
        dist, prev, pq = {}, {}, []
        for s in starts:
            dist[s] = 0.0
            heapq.heappush(pq, (0.0, s))
        while pq:
            d, (i, j) = heapq.heappop(pq)
            if d > dist[(i, j)] or d > limit:
                continue
            for di, dj, c in steps:
                n = (i + di, j + dj)
                if 0 <= n[0] < g.nx and 0 <= n[1] < g.ny and not blk[n] and d + c < dist.get(n, 1e18):
                    dist[n] = d + c
                    prev[n] = (i, j)
                    heapq.heappush(pq, (d + c, n))
        return dist, prev

    def path(prev, n):
        out = [n]
        while out[-1] in prev:
            out.append(prev[out[-1]])
        return out[::-1]

    def emit(cells, lay, w, start_pt):
        pts = [cells[0]]
        for k in range(1, len(cells) - 1):
            a, b_, c = pts[-1], cells[k], cells[k + 1]
            if (b_[0] - a[0]) * (c[1] - b_[1]) != (b_[1] - a[1]) * (c[0] - b_[0]):
                pts.append(b_)
        if len(cells) > 1:
            pts.append(cells[-1])
        xy = [start_pt] + [pcbnew.VECTOR2I(*[MM(u) for u in g.xy(*c)]) for c in pts[1:]]
        for s_, e_ in zip(xy, xy[1:]):
            if s_ == e_:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(s_)
            t.SetEnd(e_)
            t.SetWidth(MM(w))
            t.SetLayer(lay)
            t.SetNet(net)
            board.Add(t)

    lim = reach / RES * 1.6
    ci, cj = g.ij(px, py)
    # pad layer: start anywhere on the pad (a track end on the pad), through cells free for w_pad
    pstarts = []
    bb = pad.GetBoundingBox()
    i0, j0 = g.ij(pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()))
    i1, j1 = g.ij(pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
    for i in range(max(0, i0), min(g.nx, i1 + 1)):
        for j in range(max(0, j0), min(g.ny, j1 + 1)):
            if pad.HitTest(pcbnew.VECTOR2I(*[MM(u) for u in g.xy(i, j)]), 0):
                pstarts.append((i, j))
                tb[play][i, j] = False
    if (ci, cj) not in pstarts:
        pstarts.append((ci, cj))
        tb[play][ci, cj] = False
    dpad, ppad = search(tb[play], pstarts, lim)
    if others:
        tb[other][ci, cj] = False
        doth, poth = search(tb[other], [(ci, cj)], lim)
    goals = []
    for (i, j), d in dpad.items():
        if vb[i, j] or (i, j) in pstarts:
            continue
        qx, qy = g.xy(i, j)
        if not (ex0 <= qx <= ex1 and ey0 <= qy <= ey1):
            continue
        if others and (i, j) not in doth:
            continue
        goals.append((d + (doth[(i, j)] if others else 0), i, j))
    if not goals:
        return None
    d, i, j = min(goals)
    q = pcbnew.VECTOR2I(*[MM(u) for u in g.xy(i, j)])
    cells = path(ppad, (i, j))
    s0 = cells[0]
    emit(cells, play, w_pad, pcbnew.VECTOR2I(*[MM(u) for u in g.xy(*s0)]) if s0 != (ci, cj) else p)
    if others:
        emit(path(poth, (i, j)), other, w_oth, p)
    v.SetPosition(q)
    if small:
        v.SetWidth(MM(vd))
        v.SetDrill(MM(vh))
    return d * RES


def rip():
    """python3 dogbone.py --rip: delete the in-pad vias still left (crowded spots), then finish.py
    reconnects their pads without vias in pads (GND pads usually need nothing: the F/B pour)."""
    b = pcbnew.LoadBoard(R.PCB)
    only = set(sys.argv[sys.argv.index("--rip") + 1:])
    bad = [(v, p) for v, p in viapad.in_pad_vias(b) if not v.IsLocked() and (not only or v.GetNetname() in only)]
    for v, p in bad:
        print(f"  rip in-pad via {v.GetNetname()} {p.GetParentFootprint().GetReference()}.{p.GetNumber()}")
        b.Remove(v)
    pcbnew.SaveBoard(R.PCB, b)
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, os.path.join(HERE, "finish.py")])


def clear(box=1.5):
    """python3 dogbone.py --clear: for every in-pad via the dog-bone could not move, remove the unlocked
    Default-class signal tracks/vias within `box` mm of its pad (its own net included), then the dog-bone
    runs again with that room and finish.py re-routes what was cleared (no vias in pads)."""
    b = pcbnew.LoadBoard(R.PCB)
    stuck = [(v, p) for v, p in viapad.in_pad_vias(b) if not v.IsLocked()]
    boxes = []
    for v, p in stuck:
        bb = p.GetBoundingBox()
        bb.Inflate(MM(box))
        boxes.append(bb)
    gone = []
    for t in b.GetTracks():
        if t.IsLocked() or t.GetNetClassName() != "Default" or t.GetNetname() in ("GND",):
            continue
        if any(t.GetBoundingBox().Intersects(bb) for bb in boxes):
            gone.append(t)
    nets = {t.GetNetname() for t in gone}
    for t in gone:
        b.Remove(t)
    print(f"  clear: {len(gone)} tracks/vias of {len(nets)} signal nets around {len(stuck)} stuck vias")
    pcbnew.SaveBoard(R.PCB, b)
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, __file__])


def main():
    if "--rip" in sys.argv:
        rip()
    if "--clear" in sys.argv:
        clear()
    b = pcbnew.LoadBoard(R.PCB)
    keepouts = [z for z in b.Zones() if z.GetIsRuleArea()]
    bad = viapad.in_pad_vias(b)
    moved, failed = [], []
    for v, pad in bad:
        if v.IsLocked():                                 # pre-placed (route.py PREVIAS): fix the table instead
            failed.append((v, pad, "locked"))
            continue
        d = bone(b, v, pad, keepouts)
        if d is None:                                   # crowded: a 0.45/0.2 mm via, searched further out
            d = bone(b, v, pad, keepouts, small=True, reach=3.5)
        (moved if d is not None else failed).append((v, pad, d))
    for z in b.Zones():                                 # keep the outer pours' solid pad connection
        if not z.GetIsRuleArea() and z.GetLayer() in OUTER:
            pass  # keeps the zone setting (it used to force FULL and undid the thermal spokes, review 6 F2)
    R.fill(b)
    pcbnew.SaveBoard(R.PCB, b)
    print(f"  dogbone: {len(moved)} vias moved out of pads (mean {np.mean([d for *_, d in moved]) if moved else 0:.2f} mm), "
          f"{len(failed)} not moved")
    for v, pad, why in failed:
        x, y = pcbnew.ToMM(v.GetPosition())
        print(f"    not moved: {v.GetNetname()} {pad.GetParentFootprint().GetReference()}.{pad.GetNumber()} "
              f"({x:.2f}, {y:.2f}) {why or 'no free spot within ' + str(REACH) + ' mm'}")
    R.drc()


if __name__ == "__main__":
    main()

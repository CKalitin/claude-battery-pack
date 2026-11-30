#!/usr/bin/env python3
"""Finish routing: python3 finish.py   (after route.py)

Routes every connection kicad-cli DRC still reports as unconnected, with a grid A* on F.Cu /
B.Cu (0.05 mm grid, vias allowed), honouring each obstacle's net-class clearance (the larger of
the two classes, so 0.5 mm to COIL / RLY_HV copper), the board-edge clearance and hole-to-hole.
Freerouting cannot finish these because a land pattern itself breaks the class clearance
(e.g. Q801's gate pad 0.21 mm from its source pad); inside such a part's courtyard the
clearance to its own pads is the DRU value (ESCAPE below, mirrored in bms.kicad_dru).
Then the outer GND pours are rebuilt, zones refilled, and DRC re-run.
"""
from __future__ import annotations

import heapq
import json
import math
import os
import re
import sys

import numpy as np
import pcbnew
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as P  # noqa: E402
import route as R  # noqa: E402

MM = pcbnew.FromMM
RES = 0.05                     # mm per cell
MARGIN = 6.0                   # mm around the two endpoints
ESCAPE = {"U301": 0.12}        # footprints whose own pads may sit at this clearance inside their courtyard (DRU)
# Net pairs whose voltage difference is bounded by the circuit, so the HV class clearance does
# not apply between them (DRU rule of the same name): D801 clamps Q801's gate to GV14_MID - 0.7 V
# and the 5 V buffer limits it to GV14_MID + 5 V.
PAIR = {frozenset({"/8. CONTACTOR/GV14_MID", "Net-(D801-K)"}): 0.2,
        # Q1001 clamps CHG_RLY_X - CHG_MID to its own avalanche (<= ~75 V): IPC-2221B B2 0.6 mm
        frozenset({"/CHG_RLY_X", "/10. CHARGER RELAY/CHG_MID"}): 0.6,
        # DRU "CHASSIS to pack copper": chassis >= 1 mm from B+ / LOAD+ (ad-dividers.md 2)
        frozenset({"/CHASSIS", "+BATT"}): 1.0, frozenset({"/CHASSIS", "/LOAD_P"}): 1.0}
EPS = 0.03                     # mm added to via clearances (a via centre snaps to the 0.05 mm grid); tracks keep
                               # the exact value so a 0.2 mm track still fits between 0.5 mm-pitch pins
VIA_COST = 30                  # cells
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)


def cls(name):
    return P.NETCLASSES.get(name, (0.2, 0.2, 0.6, 0.3))


def item_clearance(item):
    return cls(item.GetNetClassName())[1]


class Grid:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0 = x0, y0
        self.nx = int(math.ceil((x1 - x0) / RES)) + 1
        self.ny = int(math.ceil((y1 - y0) / RES)) + 1

    def ij(self, x_mm, y_mm):
        return int(round((x_mm - self.x0) / RES)), int(round((y_mm - self.y0) / RES))

    def xy(self, i, j):
        return self.x0 + i * RES, self.y0 + j * RES

    def blank(self):
        return Image.new("1", (self.nx, self.ny), 0)

    def draw_poly(self, img, ps):
        d = ImageDraw.Draw(img)
        for k in range(ps.OutlineCount()):
            o = ps.Outline(k)
            pts = []
            for n in range(o.PointCount()):
                p = o.CPoint(n)
                pts.append(((pcbnew.ToMM(p.x) - self.x0) / RES, (pcbnew.ToMM(p.y) - self.y0) / RES))
            if len(pts) >= 3:
                d.polygon(pts, fill=1)


def inflated(item, layer, c_mm):
    ps = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(ps, layer, MM(c_mm), MM(0.005), pcbnew.ERROR_OUTSIDE)
    return ps


def hole_poly(pos, r_mm):
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for k in range(24):
        a = 2 * math.pi * k / 24
        ps.Append(int(pos.x + MM(r_mm) * math.cos(a)), int(pos.y + MM(r_mm) * math.sin(a)))
    return ps


def endpoint(board, it, pos):
    """(x_mm, y_mm, [layers], pad-or-None) for one DRC unconnected item."""
    if it.GetClass() == "PAD":
        lays = [l for l in LAYERS if it.IsOnLayer(l)]
        c = it.GetPosition()
        return pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), lays, it
    if it.GetClass() == "PCB_VIA":
        c = it.GetPosition()
        return pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), list(LAYERS), None
    # track: the end nearer the DRC position
    x, y = pos["x"], pos["y"]
    s, e = it.GetStart(), it.GetEnd()
    ds_ = math.hypot(pcbnew.ToMM(s.x) - x, pcbnew.ToMM(s.y) - y)
    de_ = math.hypot(pcbnew.ToMM(e.x) - x, pcbnew.ToMM(e.y) - y)
    c = s if ds_ <= de_ else e
    return pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), [it.GetLayer()], None


def route_one(board, a_it, a_pos, b_it, b_pos, width=None, via_cost=None, margin=None):
    net = a_it.GetNet()
    netname = net.GetNetname()
    ax, ay, alay, apad = endpoint(board, a_it, a_pos)
    bx, by, blay, bpad = endpoint(board, b_it, b_pos)
    cw, cc, vd, vh = cls(a_it.GetNetClassName())
    pads_min = [min(pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)) for p in (apad, bpad) if p]
    w = width or max(0.2, min([cw] + pads_min))         # neck to the smaller end pad
    mg = margin if margin is not None else MARGIN
    vcost = via_cost if via_cost is not None else VIA_COST
    e = board.GetBoardEdgesBoundingBox()
    edge = board.GetDesignSettings().m_CopperEdgeClearance
    bx0, by0 = pcbnew.ToMM(e.GetLeft() + edge), pcbnew.ToMM(e.GetTop() + edge)
    bx1, by1 = pcbnew.ToMM(e.GetRight() - edge), pcbnew.ToMM(e.GetBottom() - edge)
    g = Grid(max(bx0 + w / 2, min(ax, bx) - mg), max(by0 + w / 2, min(ay, by) - mg),
             min(bx1 - w / 2, max(ax, bx) + mg), min(by1 - w / 2, max(ay, by) + mg))
    win = pcbnew.BOX2I(pcbnew.VECTOR2I(MM(g.x0 - 2), MM(g.y0 - 2)),
                       pcbnew.VECTOR2I(MM(g.nx * RES + 4), MM(g.ny * RES + 4)))
    trk = {l: g.blank() for l in LAYERS}               # blocked for a track centre
    via = g.blank()                                     # blocked for a via centre
    relaxed = {l: g.blank() for l in LAYERS}
    court = g.blank()
    esc_fps = [p.GetParentFootprint() for p in (apad, bpad) if p and p.GetParentFootprint().GetReference() in ESCAPE]
    for fp in esc_fps:
        fp.BuildCourtyardCaches()
        g.draw_poly(court, fp.GetCourtyard(pcbnew.F_CrtYd))
    obstacles = []
    for fp in board.GetFootprints():
        if not fp.GetBoundingBox().Intersects(win):
            continue
        for p in fp.Pads():
            obstacles.append(p)
    for t in board.GetTracks():
        if t.GetBoundingBox().Intersects(win):
            obstacles.append(t)
    for it in obstacles:
        is_pad = it.GetClass() == "PAD"
        if is_pad and it.HasHole() or it.GetClass() == "PCB_VIA":
            hr = pcbnew.ToMM(it.GetDrillSize().x if is_pad else it.GetDrillValue()) / 2
            g.draw_poly(via, hole_poly(it.GetPosition(), hr + 0.5 + vh / 2))      # hole to hole
        if it.GetNetCode() == net.GetNetCode() and it.GetNetCode() > 0:
            if is_pad and not it.HasHole():             # no via in an SMD pad of our own net
                g.draw_poly(via, inflated(it, it.GetLayer(), vd / 2 + 0.05))
            continue
        c = PAIR.get(frozenset({netname, it.GetNetname()}), max(cc, item_clearance(it)))
        if not is_pad or min(it.GetSize().x, it.GetSize().y) > MM(0.4):
            c += 0.03                                   # diagonal grid steps clip corners and arcs (not at
                                                        # 0.5 mm-pitch pins, where it closes the channel)
        esc = is_pad and it.GetParentFootprint() in esc_fps
        for l in LAYERS:
            if not it.IsOnLayer(l):
                continue
            g.draw_poly(trk[l], inflated(it, l, c + w / 2))
            g.draw_poly(via, inflated(it, l, c + EPS + vd / 2))
            if esc:
                g.draw_poly(relaxed[l], inflated(it, l, ESCAPE[it.GetParentFootprint().GetReference()] + w / 2))
            else:
                g.draw_poly(relaxed[l], inflated(it, l, c + w / 2))
    cm = np.array(court, dtype=bool).T
    blocked = {}
    for l in LAYERS:
        full, rel = np.array(trk[l], dtype=bool).T, np.array(relaxed[l], dtype=bool).T
        blocked[l] = np.where(cm, rel, full)
    vblock = np.array(via, dtype=bool).T
    # A*
    L = {l: k for k, l in enumerate(LAYERS)}
    def inside(pad, lays):
        """Free cells where a track end (radius w/2) sits wholly on the pad: a route may start anywhere
        on its own pad, so it can leave from the side away from a close neighbour pad."""
        if pad is None:
            return []
        bb = pad.GetBoundingBox()
        i0, j0 = g.ij(pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()))
        i1, j1 = g.ij(pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
        r = w / 2
        out = []
        for i in range(max(0, i0), min(g.nx, i1 + 1)):
            for j in range(max(0, j0), min(g.ny, j1 + 1)):
                x, y = g.xy(i, j)
                if all(pad.HitTest(pcbnew.VECTOR2I(MM(x + dx), MM(y + dy)))
                       for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))):
                    out += [((i, j), L[l]) for l in lays if not blocked[l][i, j]]
        return out

    starts = inside(apad, alay) or [(g.ij(ax, ay), L[l]) for l in alay]
    goals = set(inside(bpad, blay)) or {(g.ij(bx, by), L[l]) for l in blay}
    gi, gj = g.ij(bx, by)
    for (i, j), k in list(starts) + list(goals):
        blocked[LAYERS[k]][i, j] = False
    TURN = 8.0                                          # cells: keeps runs straight, 45/90 deg bends
    dist = {}
    prev = {}
    pq = []
    for (i, j), k in starts:
        dist[(i, j, k, -1)] = 0
        heapq.heappush(pq, (math.hypot(i - gi, j - gj), 0, (i, j, k, -1)))
    steps = [(1, 0, 1), (1, 1, 1.414), (0, 1, 1), (-1, 1, 1.414), (-1, 0, 1), (-1, -1, 1.414), (0, -1, 1), (1, -1, 1.414)]
    found = None
    while pq:
        f, d, s = heapq.heappop(pq)
        if d > dist.get(s, 1e18):
            continue
        i, j, k, dr = s
        if ((i, j), k) in goals:
            found = s
            break
        nb = []
        for n, (di, dj, c) in enumerate(steps):
            if dr >= 0:
                turn = min((n - dr) % 8, (dr - n) % 8)
                if turn > 2:                            # no acute or reversing bends
                    continue
                c += TURN * (turn > 0)
            ni, nj = i + di, j + dj
            if 0 <= ni < g.nx and 0 <= nj < g.ny and not blocked[LAYERS[k]][ni, nj]:
                nb.append(((ni, nj, k, n), c + (0.2 if k == 1 else 0)))
        if not vblock[i, j]:
            if not blocked[LAYERS[1 - k]][i, j]:
                nb.append(((i, j, 1 - k, -1), vcost))
        for t, c in nb:
            nd = d + c
            if nd < dist.get(t, 1e18):
                dist[t] = nd
                prev[t] = s
                heapq.heappush(pq, (nd + math.hypot(t[0] - gi, t[1] - gj), nd, t))
    if not found:
        if os.environ.get("FINISH_DEBUG"):
            for k, l in enumerate(LAYERS):
                im = np.zeros((g.ny, g.nx, 3), np.uint8)
                im[blocked[l].T] = (200, 60, 60)
                im[vblock.T & ~blocked[l].T] = (230, 200, 120)
                for (sk, kk) in [(st[0], st[1]) for st in starts] + list(goals):
                    im[max(0, sk[1] - 3):sk[1] + 4, max(0, sk[0] - 3):sk[0] + 4] = (40, 40, 220)
                seen = {(s_[0], s_[1]) for s_ in dist if s_[2] == k}
                for (i, j) in seen:
                    if not blocked[l][i, j]:
                        im[j, i] = (120, 220, 120)
                Image.fromarray(im).resize((g.nx * 4, g.ny * 4), Image.NEAREST).save(
                    os.path.join(R.WORK, f"finish-{netname.replace('/', '_')}-{k}.png"))
        return False, f"{netname}: no path"
    path = [found]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    path.reverse()
    # emit: compress straight runs, vias at layer changes
    added = 0
    run = [path[0]]

    def flush(run):
        nonlocal added
        pts = [run[0]]
        for k in range(1, len(run) - 1):
            a, b, c = pts[-1], run[k], run[k + 1]
            if (b[0] - a[0]) * (c[1] - b[1]) != (b[1] - a[1]) * (c[0] - b[0]):
                pts.append(b)
        if len(run) > 1:
            pts.append(run[-1])
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(*[MM(v) for v in g.xy(a[0], a[1])]))
            t.SetEnd(pcbnew.VECTOR2I(*[MM(v) for v in g.xy(b[0], b[1])]))
            t.SetWidth(MM(w))
            t.SetLayer(LAYERS[a[2]])
            t.SetNet(net)
            board.Add(t)
            added += 1

    for s in path[1:]:
        if s[2] != run[-1][2]:
            flush(run)
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(*[MM(c) for c in g.xy(s[0], s[1])]))
            v.SetWidth(MM(vd))
            v.SetDrill(MM(vh))
            v.SetNet(net)
            board.Add(v)
            run = [s]
        else:
            run.append(s)
    flush(run)
    # first / last segment: from the exact endpoint, not the grid cell
    return True, f"{netname}: {added} segments, w {w} mm, {sum(1 for a, b in zip(path, path[1:]) if a[2] != b[2])} vias"


def main():
    pcb = R.PCB
    R.drc()
    d = json.load(open(os.path.join(R.WORK, "drc.json")))
    board = pcbnew.LoadBoard(pcb)
    byid = {t.m_Uuid.AsString(): t for t in board.GetTracks()}
    # route.py PREROUTE stubs Freerouting did not use: remove, then re-run DRC for fresh items
    dangl = [it["uuid"] for v in d.get("violations", []) if v["type"] == "track_dangling" for it in v["items"]]
    rnd = int(os.environ.get("FINISH_ROUND", "0"))
    if dangl:
        if rnd >= 12:
            print("  dangling tracks remain after stripping:", dangl)
        else:
            for u in dangl:
                if u in byid:
                    board.Remove(byid[u])
                    print("  removed dangling stub", u)
            pcbnew.SaveBoard(pcb, board)
            # pcbnew's SWIG objects do not survive a Remove + second LoadBoard in one process
            os.environ["FINISH_ROUND"] = str(rnd + 1)       # a cut chain dangles one segment at a time
            os.execv(sys.executable, [sys.executable, __file__, "--stage2"])
    byid = {t.m_Uuid.AsString(): t for t in board.GetTracks()}
    byid.update({p.m_Uuid.AsString(): p for fp in board.GetFootprints() for p in fp.Pads()})
    jobs = []
    for u in d.get("unconnected_items", []):
        a, b = u["items"][0], u["items"][1]
        ia, ib = byid.get(a["uuid"]), byid.get(b["uuid"])
        if ia is None or ib is None:
            print("  cannot resolve", a["description"], b["description"])
            continue
        jobs.append((ia, a["pos"], ib, b["pos"]))
    if os.environ.get('FINISH_POWER'):                 # only what nego.py can't route: every class but Default, and USB
        jobs = [j for j in jobs if j[0].GetNetClassName() != 'Default' or 'USB' in j[0].GetNetname()]
    # high-voltage classes first, then wider classes: they need the most room
    jobs.sort(key=lambda j: (j[0].GetNetClassName() not in P.HV_CLASSES, -cls(j[0].GetNetClassName())[0]))
    ok_all = len(jobs) == len(d.get("unconnected_items", []))
    for ia, pa, ib, pb in jobs:
        ok, msg = route_one(board, ia, pa, ib, pb)
        if not ok:                                      # long nets: a wider search window
            ok, msg = route_one(board, ia, pa, ib, pb, margin=15.0)
        print("  ", "routed" if ok else "FAILED", msg)
        ok_all &= ok
    for z in board.Zones():                             # outer GND pours: solid pad connection
        if not z.GetIsRuleArea() and z.GetLayer() in LAYERS:    # (thermal spokes starved on small islands)
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    R.fill(board)
    pcbnew.SaveBoard(pcb, board)
    R.drc()
    return ok_all


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

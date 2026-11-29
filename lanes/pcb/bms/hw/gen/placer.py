"""Placement engine: hand anchors from placement.py, then a greedy cluster placer.

Every non-anchor part goes as close as possible to the pads it shares nets with (rails count
only toward parts on the same schematic sheet, GND not at all), in order of how strongly it is
tied to what is already placed. Legal = courtyard inside the board (0.3 mm in from the edge)
and not overlapping any other courtyard (0.2 mm gap). Rotations tried: 0, 90, 180, 270.
"""
from __future__ import annotations

import math
import re

import pcbnew

MM = pcbnew.FromMM
GAP = 0.6          # courtyard-to-courtyard: leaves a routing channel between parts
EDGE = 0.3         # courtyard to board edge (non-connectors)
RAILS = {"+BATT", "+5V", "+3V3", "VBUS"}
STEP = 0.25


def sheet_of(ref):
    m = re.search(r"(\d+)$", ref)
    return int(m.group(1)) // 100 if m else 0


def crtyd(fp):
    """Courtyard bbox (x0, y0, x1, y1) in mm, KiCad coordinates."""
    fp.BuildCourtyardCaches()
    poly = fp.GetCourtyard(pcbnew.F_CrtYd)
    if poly.OutlineCount():
        bb = poly.BBox()
    else:
        bb = fp.GetBoundingBox(False)
    return (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()),
            pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))


def set_pose(fp, x, y, rot):
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))


def place_center(fp, cx, cy, rot):
    """Put the courtyard centre at (cx, cy) KiCad mm."""
    set_pose(fp, 0, 0, rot)
    x0, y0, x1, y1 = crtyd(fp)
    set_pose(fp, cx - (x0 + x1) / 2, cy - (y0 + y1) / 2, rot)


class Occ:
    def __init__(self):
        self.rects = []

    def free(self, r, gap=GAP):
        x0, y0, x1, y1 = r
        for a0, b0, a1, b1 in self.rects:
            if x0 < a1 + gap and a0 < x1 + gap and y0 < b1 + gap and b0 < y1 + gap:
                return False
        return True

    def add(self, r):
        self.rects.append(r)


def place_all(board, fps, P, pinnet):
    X0, Y0 = P.ORIGIN
    W, H = P.BOARD["w"], P.BOARD["h"]
    bx0, by0, bx1, by1 = X0, Y0, X0 + W, Y0 + H

    def kic(x, y):
        return X0 + x, Y0 + H - y

    occ = Occ()
    placed = set()

    # mounting holes
    for ref, (x, y) in P.HOLES.items():
        if ref in fps:
            kx, ky = kic(x, y)
            set_pose(fps[ref], kx, ky, 0)
            occ.add(crtyd(fps[ref]))
            placed.add(ref)

    # anchors
    for ref, a in P.ANCHORS.items():
        if ref not in fps:
            print(f"  anchor {ref} not in the netlist")
            continue
        fp = fps[ref]
        if a[0] == "edge":
            _, side, along, rot = a
            set_pose(fp, 0, 0, rot)
            x0, y0, x1, y1 = crtyd(fp)
            w, h = x1 - x0, y1 - y0
            if side == "left":
                cx, cy = bx0 + w / 2, kic(0, along)[1]
            elif side == "right":
                cx, cy = bx1 - w / 2, kic(0, along)[1]
            elif side == "top":
                cx, cy = kic(along, 0)[0], by0 + h / 2
            else:
                cx, cy = kic(along, 0)[0], by1 - h / 2
            place_center(fp, cx, cy, rot)
        else:
            x, y, rot = a
            place_center(fp, *kic(x, y), rot)
        r = crtyd(fp)
        if not occ.free(r, 0.0):
            print(f"  WARNING anchor {ref} overlaps another anchor")
        occ.add(r)
        placed.add(ref)

    # relative anchors: ("rel", parent, dx, dy, rot) -> footprint origin = parent origin + (dx, dy)
    # in KiCad mm (y down), parent at rotation 0. Used for hot loops placed by hand.
    for ref, a in getattr(P, "REL", {}).items():
        if ref not in fps or a[0] not in fps:
            print(f"  rel anchor {ref}: missing part")
            continue
        parent, dx, dy, rot = a
        pp = fps[parent].GetPosition()
        set_pose(fps[ref], pcbnew.ToMM(pp.x) + dx, pcbnew.ToMM(pp.y) + dy, rot)
        r = crtyd(fps[ref])
        if not occ.free(r, 0.0):
            print(f"  WARNING rel anchor {ref} overlaps a placed courtyard")
        occ.add(r)
        placed.add(ref)

    # parts at a pad of another part (P.NEAR): exact spot, else a small spiral at the same rotation
    for ref, (parent, pad, dx, dy, rot) in getattr(P, "NEAR", {}).items():
        if ref not in fps or parent not in fps:
            print(f"  near anchor {ref}: missing part")
            continue
        pp = next(p for p in fps[parent].Pads() if p.GetNumber() == pad).GetPosition()
        tx, ty = pcbnew.ToMM(pp.x) + dx, pcbnew.ToMM(pp.y) + dy
        ok = False
        for r in [0.0] + [0.25 * k for k in range(1, 17)]:
            n = 1 if r == 0 else max(8, int(2 * math.pi * r / 0.25))
            for k in range(n):
                a = 2 * math.pi * k / n
                place_center(fps[ref], tx + r * math.cos(a), ty + r * math.sin(a), rot)
                if occ.free(crtyd(fps[ref]), 0.0):
                    ok = True
                    break
            if ok:
                break
        if not ok:
            print(f"  WARNING near anchor {ref}: no free spot within 4 mm")
        occ.add(crtyd(fps[ref]))
        placed.add(ref)

    # net -> pads
    pads_by_net = {}
    for ref, fp in fps.items():
        for pad in fp.Pads():
            n = pad.GetNetname()
            if n:
                pads_by_net.setdefault(n, []).append((ref, pad))

    def ties(ref):
        """[(weight, (x, y))] targets from already-placed pads sharing a net with ref."""
        out = []
        fp = fps[ref]
        nets = {p.GetNetname() for p in fp.Pads() if p.GetNetname()}
        for n in nets:
            if n == "GND" or n.startswith("unconnected"):
                continue
            rail = n in RAILS
            for oref, pad in pads_by_net.get(n, []):
                if oref == ref or oref not in placed:
                    continue
                if rail and sheet_of(oref) != sheet_of(ref):
                    continue
                if rail and not oref[0] in "UQK":
                    continue
                w = 0.4 if rail else 1.0
                pos = pad.GetPosition()
                out.append((w / max(1, len(pads_by_net[n]) - 1) ** 0.5,
                            (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))))
        return out

    remaining = [r for r in fps if r not in placed]
    while remaining:
        best = None
        for ref in remaining:
            t = ties(ref)
            wsum = sum(w for w, _ in t)
            if best is None or wsum > best[0]:
                best = (wsum, ref, t)
        wsum, ref, t = best
        fp = fps[ref]
        if t:
            tx = sum(w * p[0] for w, p in t) / wsum
            ty = sum(w * p[1] for w, p in t) / wsum
        else:
            # no ties: near the centroid of its sheet's placed parts
            same = [fps[r] for r in placed if sheet_of(r) == sheet_of(ref)]
            if same:
                pts = [crtyd(f) for f in same]
                tx = sum((a + c) / 2 for a, b, c, d in pts) / len(pts)
                ty = sum((b + d) / 2 for a, b, c, d in pts) / len(pts)
            else:
                tx, ty = (bx0 + bx1) / 2, (by0 + by1) / 2
        regions = []
        for (x0, y0, x1, y1) in getattr(P, "REGIONS", {}).get(sheet_of(ref), []):
            kx0, ky1 = kic(x0, y0)
            kx1, ky0 = kic(x1, y1)
            regions.append((max(kx0, bx0 + EDGE), max(ky0, by0 + EDGE), min(kx1, bx1 - EDGE), min(ky1, by1 - EDGE)))
        ok = regions and place_near(fp, tx, ty, t, occ, regions)
        if not ok:
            print(f"  {ref}: no room in its region, placed on the open board")
            ok = place_near(fp, tx, ty, t, occ, [(bx0 + EDGE, by0 + EDGE, bx1 - EDGE, by1 - EDGE)])
        if not ok:
            print(f"  could not place {ref}")
        else:
            occ.add(crtyd(fp))
        placed.add(ref)
        remaining.remove(ref)

    # report
    area = W * H
    used = sum((r[2] - r[0]) * (r[3] - r[1]) for r in occ.rects)
    print(f"  placed {len(placed)} parts; courtyard occupancy {used / area:.0%} of {W:.0f} x {H:.0f} mm")


def _inside(rect, regions):
    return any(rect[0] >= a and rect[1] >= b and rect[2] <= c and rect[3] <= d for a, b, c, d in regions)


def place_near(fp, tx, ty, ties, occ, regions, rmax=60.0):
    """Spiral outward from (tx, ty); at each candidate try 4 rotations; among legal poses
    in the first ring that has any, take the one with the shortest pad-to-tie distance."""
    offsets = {}
    for rot in (0, 90, 180, 270):
        set_pose(fp, 0, 0, rot)
        x0, y0, x1, y1 = crtyd(fp)
        pads = [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), p.GetNetname())
                for p in fp.Pads()]
        offsets[rot] = ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, pads)
    tie_pts = [p for _, p in ties]
    r = 0.0
    while r <= rmax:
        cands = []
        n = max(1, int(2 * math.pi * r / STEP)) if r > 0 else 1
        for k in range(n):
            a = 2 * math.pi * k / n
            cx, cy = tx + r * math.cos(a), ty + r * math.sin(a)
            for rot, (ox, oy, w, h, pads) in offsets.items():
                rect = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                if not _inside(rect, regions):
                    continue
                if not occ.free(rect):
                    continue
                # pad distance to ties
                px0, py0 = cx - ox, cy - oy
                d = 0.0
                for x, y, _n in pads:
                    if tie_pts:
                        d += min(math.hypot(px0 + x - tx2, py0 + y - ty2) for tx2, ty2 in tie_pts)
                cands.append((d + r, rot, px0, py0))
        if cands:
            _, rot, px, py = min(cands)
            set_pose(fp, px, py, rot)
            return True
        r += STEP if r < 5 else STEP * 2
    return False

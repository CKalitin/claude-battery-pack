#!/usr/bin/env python3
"""Silkscreen pass on bms.kicad_pcb (run after routing): python3 silk.py

* Passives (R, C, L, TH, SG) keep their reference on F.Fab only (assembly drawing); the board
  is too dense for 0402 references on silk to be readable.
* Every other part (J, U, Q, D, K, TP) shows its reference on F.Silkscreen, 1.0 mm text,
  placed at the first spot around its courtyard that touches no pad, no other silk text and no
  board edge.
* A board title goes on silk.
"""
from __future__ import annotations

import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = next((a for a in sys.argv[1:] if not a.startswith("--")), None) or os.path.join(HERE, "..", "bms.kicad_pcb")
MM = pcbnew.FromMM
sys.path.insert(0, HERE)
import placement as P  # noqa: E402

KEEP = ("J", "U", "Q", "D", "K", "TP")
# connector function labels on silk (pin maps: sheet 2 and spec/requests/pcb-bms-minifit.md);
# re-runs find an earlier label by its exact text and move it.
CONN_LABELS = {
    "J201": "CELL FLEX", "J202": "SHUNT", "J203": "B+ LD+ GND CHS", "J204": "GV14 COIL",
    "J205": "LED 5V DATA", "J206": "CHG RELAY", "J207": "INV REMOTE", "J208": "BUTTON",
    "J209": "BOX NTC", "J601": "USB",
}


def rect(bb, pad=0.0):
    return (bb.GetLeft() - MM(pad), bb.GetTop() - MM(pad), bb.GetRight() + MM(pad), bb.GetBottom() + MM(pad))


def hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


RANK = {"J": 0, "K": 0, "U": 1, "Q": 2, "D": 3, "L": 3, "TP": 5}   # lower = keeps its silk


def samples(sh):
    """Points (nm) along a footprint silk shape, every ~0.1 mm, and its half line width."""
    import math
    hw = sh.GetWidth() / 2
    t = sh.GetShape()
    pts = []
    if t == pcbnew.SHAPE_T_SEGMENT:
        a, b = sh.GetStart(), sh.GetEnd()
        n = max(1, int(math.hypot(b.x - a.x, b.y - a.y) / MM(0.1)))
        pts = [(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n) for i in range(n + 1)]
    elif t in (pcbnew.SHAPE_T_CIRCLE, pcbnew.SHAPE_T_ARC):
        c = sh.GetCenter()
        r = sh.GetRadius()
        if t == pcbnew.SHAPE_T_CIRCLE:
            a0, a1 = 0.0, 2 * math.pi
        else:
            s0, e0 = sh.GetStart(), sh.GetEnd()
            a0 = math.atan2(s0.y - c.y, s0.x - c.x)
            sweep = sh.GetArcAngle().AsRadians()
            a1 = a0 + sweep
        n = max(4, int(abs(a1 - a0) * r / MM(0.1)))
        pts = [(c.x + r * math.cos(a0 + (a1 - a0) * i / n), c.y + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    else:                                       # rect / poly: its outline corners and edges
        bb = sh.GetBoundingBox()
        x0, y0, x1, y1 = bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()
        n = 20
        for i in range(n + 1):
            pts += [(x0 + (x1 - x0) * i / n, y0), (x0 + (x1 - x0) * i / n, y1),
                    (x0, y0 + (y1 - y0) * i / n), (x1, y0 + (y1 - y0) * i / n)]
    return pts, hw


def clean_footprint_silk(b, inner):
    """Delete footprint silk shapes that touch a pad (+0.15 mm), leave the board (0.5 mm inset) or
    cross another part's silk (+0.15 mm); of two crossing parts the lower-rank one keeps its line."""
    pads = [rect(p.GetBoundingBox(), 0.15) for fp in b.GetFootprints() for p in fp.Pads()
            if p.IsOnLayer(pcbnew.F_Cu) or p.HasHole()]
    items = []
    for fp in b.GetFootprints():
        pre = re.match(r"[A-Z]+", fp.GetReference()).group(0)
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() in ("PCB_SHAPE", "FP_SHAPE"):
                pts, hw = samples(g)
                items.append([fp, g, pts, hw, RANK.get(pre, 4)])
    cell = MM(1.0)
    from collections import defaultdict
    grid = defaultdict(list)
    for k, (_, _, pts, hw, _) in enumerate(items):
        for x, y in pts:
            grid[(int(x // cell), int(y // cell))].append(k)
    kill = set()
    for k, (fp, g, pts, hw, rk) in enumerate(items):
        m = hw + MM(0.0)
        bad = False
        for x, y in pts:
            if not (inner[0] < x < inner[2] and inner[1] < y < inner[3]):
                bad = True
                break
            if any(r[0] - m < x < r[2] + m and r[1] - m < y < r[3] + m for r in pads):
                bad = True
                break
        if bad:
            kill.add(k)
    for k, (fp, g, pts, hw, rk) in enumerate(items):
        if k in kill:
            continue
        for x, y in pts:
            near = set()
            cx, cy = int(x // cell), int(y // cell)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    near.update(grid[(cx + dx, cy + dy)])
            hitk = None
            for j in near:
                if j == k or j in kill or items[j][0] is fp:
                    continue
                lim = hw + items[j][3] + MM(0.15)
                if any((x - u) ** 2 + (y - v) ** 2 < lim * lim for u, v in items[j][2]):
                    hitk = j
                    break
            if hitk is not None:
                loser = k if (rk, -len(pts)) > (items[hitk][4], -len(items[hitk][2])) else hitk
                kill.add(loser)
                if loser == k:
                    break
    for k in kill:                       # moved to the assembly drawing, not deleted
        items[k][1].SetLayer(pcbnew.F_Fab)
    keep = [rect(items[k][1].GetBoundingBox(), 0.1) for k in range(len(items)) if k not in kill]
    return len(kill), len(items), keep


def main():
    b = pcbnew.LoadBoard(PCB)
    edge = b.GetBoardEdgesBoundingBox()
    inner = (edge.GetLeft() + MM(0.5), edge.GetTop() + MM(0.5), edge.GetRight() - MM(0.5), edge.GetBottom() - MM(0.5))
    TITLE = "Claude battery pack BMS  rev A  2026-11"
    old_titles = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetText() == TITLE]
    for fp in b.GetFootprints():                        # schematic fields: F.Fab, hidden
        for f in fp.GetFields():
            if not (f.IsReference() or f.IsValue()):
                f.SetLayer(pcbnew.F_Fab)
                f.SetVisible(False)
    if "--clean-lines" in sys.argv:
        removed, total, silk_lines = clean_footprint_silk(b, inner)
        print(f"  silk: {removed} of {total} footprint silk shapes moved to F.Fab (on pads, off board or crossing)")
    else:
        silk_lines = [rect(g.GetBoundingBox(), 0.1) for fp in b.GetFootprints() for g in fp.GraphicalItems()
                      if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() in ("PCB_SHAPE", "FP_SHAPE")]
    obstacles = list(silk_lines)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            obstacles.append(rect(p.GetBoundingBox(), 0.2))
    for v in b.GetTracks():
        if v.GetClass() == "PCB_VIA":
            obstacles.append(rect(v.GetBoundingBox(), 0.15))
    # other parts' bodies (F.Fab outline, else courtyard): a label inside one reads as that part's
    bodies = {}
    for fp in b.GetFootprints():
        fab = [g.GetBoundingBox() for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab
               and g.GetClass() in ("PCB_SHAPE", "FP_SHAPE")]
        if fab:
            bodies[fp.GetReference()] = (min(x.GetLeft() for x in fab), min(x.GetTop() for x in fab),
                                         max(x.GetRight() for x in fab), max(x.GetBottom() for x in fab))
        else:
            fp.BuildCourtyardCaches()
            bodies[fp.GetReference()] = rect(fp.GetCourtyard(pcbnew.F_CrtYd).BBox())
    placed = []
    moved = hidden = 0

    def try_spots(t, ref, cands, own_body_ok=False):
        for x, y in cands:
            t.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
            r = rect(t.GetBoundingBox(), 0.1)
            if not (r[0] > inner[0] and r[1] > inner[1] and r[2] < inner[2] and r[3] < inner[3]):
                continue
            if any(hit(r, o) for o in (obstacles[len(silk_lines):] if own_body_ok else obstacles)):
                continue
            if any(hit(r, o) for o in placed):
                continue
            if any(hit(r, bb) for k, bb in bodies.items() if k != ref):
                continue
            if own_body_ok and not (r[0] >= bodies[ref][0] and r[2] <= bodies[ref][2]
                                    and r[1] >= bodies[ref][1] and r[3] <= bodies[ref][3]):
                continue
            placed.append(r)
            return True
        return False

    def around(t, cb, g):
        cx, cy = cb.GetCenter().x, cb.GetCenter().y
        hy = t.GetBoundingBox().GetHeight() // 2 + MM(g)
        tw = t.GetBoundingBox().GetWidth() // 2 + MM(g)
        return [(cx, cb.GetTop() - hy), (cx, cb.GetBottom() + hy), (cb.GetLeft() - tw, cy),
                (cb.GetRight() + tw, cy), (cb.GetLeft() + tw, cb.GetTop() - hy),
                (cb.GetRight() - tw, cb.GetTop() - hy), (cb.GetLeft() + tw, cb.GetBottom() + hy),
                (cb.GetRight() - tw, cb.GetBottom() + hy), (cb.GetLeft() - tw, cb.GetTop()),
                (cb.GetRight() + tw, cb.GetTop()), (cb.GetLeft() - tw, cb.GetBottom()),
                (cb.GetRight() + tw, cb.GetBottom())]

    # connector function labels first (layout review m6; re-review m2: placed after the designators
    # they found no free spot for J201/J203/J206/J207)
    nlab = 0
    for ref, label in CONN_LABELS.items():
        fp = b.FindFootprintByReference(ref)
        if fp is None:
            continue
        fp.BuildCourtyardCaches()
        cb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        old = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetText() == label]
        t = old[0] if old else pcbnew.PCB_TEXT(b)
        t.SetText(label)
        t.SetLayer(pcbnew.F_SilkS)
        ok = False
        for size in (1.0, 0.8):
            t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
            t.SetTextThickness(MM(0.15 * size))
            for ang in (0, 90):
                t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
                for g in (0.15, 0.6, 1.2, 2.0, 3.0, 4.0):
                    if try_spots(t, ref, around(t, cb, g)):
                        ok = True
                        break
                if ok:
                    break
            if ok:
                break
        if not ok:
            t.SetLayer(pcbnew.F_Fab)
        else:
            nlab += 1
        if not old:
            b.Add(t)
    print(f"  silk: {nlab} of {len(CONN_LABELS)} connector labels placed")
    for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        t = fp.Reference()
        prefix = re.match(r"[A-Z]+", ref).group(0)
        if prefix not in KEEP:
            t.SetLayer(pcbnew.F_Fab)
            t.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5)))
            t.SetTextThickness(MM(0.08))
            hidden += 1
            continue
        t.SetLayer(pcbnew.F_SilkS)
        t.SetKeepUpright(True)
        fp.BuildCourtyardCaches()
        cb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        ok = False
        for size in (1.0, 0.8):                     # PCBWay / board rule: >= 0.8 mm
            t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
            t.SetTextThickness(MM(0.15 * size))
            for ang in (0, 90):
                t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
                for g in (0.15, 0.5, 1.0, 1.6):
                    if try_spots(t, ref, around(t, cb, g)):
                        ok = True
                        break
                if ok:
                    break
            if ok:
                break
        if not ok:                       # last try: on its own body, clear of pads, vias and other refs
            t.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
            t.SetTextThickness(MM(0.12))
            for ang in (0, 90):
                t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
                if try_spots(t, ref, [(cb.GetCenter().x, cb.GetCenter().y)], own_body_ok=True):
                    ok = True
                    break
        if ok:
            moved += 1
        else:
            t.SetLayer(pcbnew.F_Fab)     # no clean spot: assembly drawing only
            hidden += 1

    # board title (re-used on re-runs)
    title = old_titles[0] if old_titles else pcbnew.PCB_TEXT(b)
    title.SetText(TITLE)
    title.SetLayer(pcbnew.F_SilkS)
    title.SetTextSize(pcbnew.VECTOR2I(MM(1.2), MM(1.2)))
    title.SetTextThickness(MM(0.18))
    for d in old_titles[1:]:
        d.SetLayer(pcbnew.F_Fab)
    placed_title = False
    W, H = P.BOARD["w"], P.BOARD["h"]
    spots = [(x, -y) for y in [1.6 + 0.5 * k for k in range(int(H * 2) - 6)] for x in range(18, int(W) - 17, 2)]
    for fx, fy in spots:                             # nearest the bottom edge first
        title.SetPosition(pcbnew.VECTOR2I(edge.GetLeft() + MM(fx), edge.GetBottom() + MM(fy)))
        tr = rect(title.GetBoundingBox(), 0.1)
        if tr[0] > inner[0] and tr[2] < inner[2] and tr[1] > inner[1] and tr[3] < inner[3] \
                and not any(hit(tr, o) for o in obstacles + placed):
            placed_title = True
            break
    if not placed_title:
        title.SetLayer(pcbnew.F_Fab)
    if not old_titles:
        b.Add(title)
    print("  title on silk" if placed_title else "  title: no clear spot, on F.Fab")
    pcbnew.SaveBoard(PCB, b)
    print(f"  silk: {moved} references on silk, {hidden} on F.Fab only")


if __name__ == "__main__":
    main()

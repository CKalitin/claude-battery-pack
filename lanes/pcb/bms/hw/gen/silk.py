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
PCB = os.path.join(HERE, "..", "bms.kicad_pcb")
MM = pcbnew.FromMM
sys.path.insert(0, HERE)
import placement as P  # noqa: E402

KEEP = ("J", "U", "Q", "D", "K", "TP")


def rect(bb, pad=0.0):
    return (bb.GetLeft() - MM(pad), bb.GetTop() - MM(pad), bb.GetRight() + MM(pad), bb.GetBottom() + MM(pad))


def hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def main():
    b = pcbnew.LoadBoard(PCB)
    edge = b.GetBoardEdgesBoundingBox()
    inner = (edge.GetLeft() + MM(0.5), edge.GetTop() + MM(0.5), edge.GetRight() - MM(0.5), edge.GetBottom() - MM(0.5))
    obstacles = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            obstacles.append(rect(p.GetBoundingBox(), 0.2))
    for v in b.GetTracks():
        if v.GetClass() == "PCB_VIA":
            obstacles.append(rect(v.GetBoundingBox(), 0.15))
    placed = []
    moved = hidden = 0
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
        t.SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
        t.SetTextThickness(MM(0.15))
        t.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
        t.SetKeepUpright(True)
        fp.BuildCourtyardCaches()
        cb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        cx, cy = cb.GetCenter().x, cb.GetCenter().y
        hw, hh = cb.GetWidth() // 2, cb.GetHeight() // 2
        g = MM(0.9)
        cands = [(cx, cb.GetTop() - g), (cx, cb.GetBottom() + g), (cb.GetLeft() - g - MM(1.5), cy),
                 (cb.GetRight() + g + MM(1.5), cy), (cb.GetLeft(), cb.GetTop() - g), (cb.GetRight(), cb.GetTop() - g),
                 (cb.GetLeft(), cb.GetBottom() + g), (cb.GetRight(), cb.GetBottom() + g), (cx, cy)]
        ok = False
        for x, y in cands:
            t.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
            r = rect(t.GetBoundingBox(), 0.1)
            if not (r[0] > inner[0] and r[1] > inner[1] and r[2] < inner[2] and r[3] < inner[3]):
                continue
            if any(hit(r, o) for o in obstacles) or any(hit(r, o) for o in placed):
                continue
            placed.append(r)
            ok = True
            moved += 1
            break
        if not ok:
            t.SetLayer(pcbnew.F_Fab)     # no clean spot: assembly drawing only
            hidden += 1
    # board title
    title = pcbnew.PCB_TEXT(b)
    title.SetText("Claude battery pack BMS  rev A  2026-11")
    title.SetLayer(pcbnew.F_SilkS)
    title.SetTextSize(pcbnew.VECTOR2I(MM(1.2), MM(1.2)))
    title.SetTextThickness(MM(0.18))
    title.SetPosition(pcbnew.VECTOR2I(edge.GetLeft() + MM(70), edge.GetBottom() - MM(1.6)))
    tr = rect(title.GetBoundingBox(), 0.1)
    if not any(hit(tr, o) for o in obstacles + placed):
        b.Add(title)
    pcbnew.SaveBoard(PCB, b)
    print(f"  silk: {moved} references on silk, {hidden} on F.Fab only")


if __name__ == "__main__":
    main()

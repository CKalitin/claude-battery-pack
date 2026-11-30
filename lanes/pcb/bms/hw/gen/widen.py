#!/usr/bin/env python3
"""Widen necked tracks: python3 widen.py   (after route.py / finish.py, before silk.py)

Freerouting 2.6 routes a whole connection at the neck width (board minimum, 0.15 mm) when a net
has pads narrower than its class width, so +5V (PWR_2A, 0.8 mm) came back largely 0.15 mm.
This pass widens every track narrower than its class width, step by step down a ladder of widths,
and lets kicad-cli DRC (with zone refill, all rules incl. bms.kicad_dru) decide: each round, a track
that appears in any DRC violation drops one step; a track at the bottom of its ladder goes back to
its routed width. Tracks in no violation keep their width. Ends at 0 new violations.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as P  # noqa: E402
import route as R  # noqa: E402

LADDER = (2.0, 1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.25, 0.2, 0.15)   # 0.15: board minimum
MM = pcbnew.FromMM


def class_width(name):
    return P.NETCLASSES[name][0] if name in P.NETCLASSES else 0.2


def drc_items(path):
    out = os.path.join(R.WORK, "widen-drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--refill-zones", "--severity-error",
                    "-o", out, path], capture_output=True)
    d = json.load(open(out))
    bad = set()
    n = 0
    for v in d.get("violations", []):
        if v["severity"] != "error":
            continue
        n += 1
        for it in v.get("items", []):
            bad.add(it["uuid"])
    unc = len(d.get("unconnected_items", []))
    return bad, n, unc


def main():
    pcb = R.PCB
    b = pcbnew.LoadBoard(pcb)
    plan = {}                                           # uuid -> [original width, ladder list, index]
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA" or t.IsLocked():      # locked copper was sized by hand (floor.PRE)
            continue
        cw = class_width(t.GetNetClassName())
        w = pcbnew.ToMM(t.GetWidth())
        if w + 1e-6 < cw:
            steps = [x for x in LADDER if w + 1e-6 < x <= cw + 1e-6]
            if w + 1e-6 < 0.15:                         # Freerouting necks to the pad (0.1 mm at 0.5 mm pitch)
                steps = [x for x in steps if x > 0.15] + [0.15]
            if steps:
                plan[t.m_Uuid.AsString()] = [w, steps, 0]
    print(f"  widen: {len(plan)} tracks below their class width")
    base_bad, base_n, base_unc = drc_items(pcb)
    print(f"  baseline DRC: {base_n} errors, {base_unc} unconnected")
    for rnd in range(len(LADDER) + 2):
        b = pcbnew.LoadBoard(pcb)
        for t in b.GetTracks():
            u = t.m_Uuid.AsString()
            if u in plan:
                w0, steps, i = plan[u]
                t.SetWidth(MM(steps[i] if i < len(steps) else w0))
        pcbnew.SaveBoard(pcb, b)
        bad, n, unc = drc_items(pcb)
        moved = 0
        for u in list(plan):
            w0, steps, i = plan[u]
            if i < len(steps) and u in bad:
                plan[u][2] += 1
                moved += 1
        done = sum(1 for v in plan.values() if v[2] < len(v[1]))
        print(f"  round {rnd}: DRC {n} errors, {unc} unconnected; {moved} tracks step down; {done} widened")
        if moved == 0:
            break
    subprocess.run(["kicad-cli", "pcb", "drc", "--refill-zones", "--save-board", "-o",
                    os.path.join(R.WORK, "widen-final.rpt"), pcb], capture_output=True)   # store the refilled zones
    R.drc()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Copper report for review: python3 copper_report.py [OUT_DIR]

Writes OUT_DIR/nets.csv (per net: class, class width, narrowest track, track length per layer,
via count, pad count) and OUT_DIR/zones.csv (per zone: layer, net, filled area, islands), and
prints every net whose narrowest track is below its class width (necks), for the reviewer.
"""
from __future__ import annotations

import csv
import os
import sys
from collections import defaultdict

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "bms.kicad_pcb")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "route-work", "review")
mm = pcbnew.ToMM
sys.path.insert(0, HERE)
import placement as P  # noqa: E402


def main():
    os.makedirs(OUT, exist_ok=True)
    b = pcbnew.LoadBoard(PCB)
    ds = b.GetDesignSettings()
    lengths = defaultdict(lambda: defaultdict(float))
    minw = {}
    vias = defaultdict(int)
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == "PCB_VIA":
            vias[n] += 1
            continue
        lengths[n][b.GetLayerName(t.GetLayer())] += mm(t.GetLength())
        minw[n] = min(minw.get(n, 99), mm(t.GetWidth()))
    pads = defaultdict(int)
    ncls = {}
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname():
                pads[p.GetNetname()] += 1
                ncls[p.GetNetname()] = p.GetNetClassName()
    layers = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
    necks = []
    with open(os.path.join(OUT, "nets.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["net", "class", "class_width_mm", "min_track_mm"] + [f"len_{l}_mm" for l in layers] + ["vias", "pads"])
        for net in sorted(pads):
            cname = ncls[net]
            cw = P.NETCLASSES[cname][0] if cname in P.NETCLASSES else 0.2
            mw = minw.get(net)
            w.writerow([net, cname, cw, mw if mw is not None else ""] +
                       [round(lengths[net].get(l, 0), 1) for l in layers] + [vias[net], pads[net]])
            if mw is not None and mw + 1e-6 < cw:
                necks.append((net, cname, cw, mw))
    with open(os.path.join(OUT, "zones.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["layer", "net", "filled_area_mm2", "islands"])
        for z in b.Zones():
            if z.GetIsRuleArea():
                continue
            for lid in z.GetLayerSet().Seq():
                fp = z.GetFilledPolysList(lid)
                w.writerow([b.GetLayerName(lid), z.GetNetname(), round(fp.Area() / 1e12, 1), fp.OutlineCount()])
    print(f"  nets.csv, zones.csv -> {OUT}")
    print(f"  {len(necks)} nets have a track narrower than their class width (pad necks):")
    for n in necks:
        print("    ", *n)


if __name__ == "__main__":
    main()

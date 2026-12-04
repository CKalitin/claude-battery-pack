#!/usr/bin/env python3
"""Via-in-pad gate: no via drill (r 0.15) within 0.05 mm of any SMD pad. vip.py [board]"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else "led.kicad_pcb"); XY = lambda v: (round(v.x / 1e6 - 130, 2), round(350.9 - v.y / 1e6, 2))
smd = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]; bad = []
for t in b.GetTracks():
    if t.GetClass() != "PCB_VIA": continue
    c = t.GetPosition()
    for ref, p in smd:
        bb = p.GetBoundingBox(); dx = max(bb.GetLeft() - c.x, c.x - bb.GetRight(), 0); dy = max(bb.GetTop() - c.y, c.y - bb.GetBottom(), 0)
        if (dx * dx + dy * dy) ** .5 / 1e6 < .2: bad.append((ref, p.GetNumber(), t.GetNetname(), XY(c)))
print("via-in-pad:", len(bad), bad); sys.exit(bool(bad))

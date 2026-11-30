#!/usr/bin/env python3
"""stitch.py [PITCH=8] [x0,y0,x1,y1 board mm]: GND stitching vias (0.6/0.3) on a grid where every copper layer has room (B29, rev B). Fills pour islands
that have no via and gives layer changes a return path. Run after silk, before the gates. BMS_PCB."""
import os, sys
import pcbnew
P = os.environ["BMS_PCB"]; b = pcbnew.LoadBoard(P); pitch = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
MM = pcbnew.FromMM; net = b.FindNet("GND"); E = b.GetBoardEdgesBoundingBox()
items = [(t, t.GetNetname()) for t in b.GetTracks()] + [(p, p.GetNetname()) for f in b.GetFootprints() for p in f.Pads()]
hv = ("COIL", "RLY_X", "RLY_HV", "CHASSIS")
areas = [z for z in b.Zones() if z.GetIsRuleArea()]
zones = [z for z in b.Zones() if not z.GetIsRuleArea()]
def ok(pt):
    for z in areas:
        if z.Outline().Contains(pt) or z.Outline().Collide(pt, MM(.5)): return False
    for it, n in items:
        cls = it.GetNetClassName() if it.GetNetCode() else "Default"
        d = .3 + (.35 if n != "GND" else .15) + (1.0 if cls in hv else 0)
        if it.GetBoundingBox().GetInflated(MM(d)).Contains(pt):
            if it.HitTest(pt, MM(d)): return False
    return True
R = [float(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
n = 0; y = E.GetTop() + MM(4)
while y < E.GetBottom() - MM(3):
    x = E.GetLeft() + MM(4)
    while x < E.GetRight() - MM(3):
        for dx, dy in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)):
            pt = pcbnew.VECTOR2I(int(x + MM(dx)), int(y + MM(dy)))
            near = [v for v, nn in items if nn == "GND" and v.Type() == pcbnew.PCB_VIA_T and (v.GetPosition() - pt).EuclideanNorm() < MM(pitch * .6)]
            if near or (R and not (R[0] <= pt.x / 1e6 - 100 <= R[2] and R[1] <= pt.y / 1e6 - 100 <= R[3])): break
            if ok(pt):
                v = pcbnew.PCB_VIA(b); v.SetPosition(pt); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(net); b.Add(v); items.append((v, "GND")); n += 1; break
        x += MM(pitch)
    y += MM(pitch)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(P, b); print("stitch", n)

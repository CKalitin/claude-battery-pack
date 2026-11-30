#!/usr/bin/env python3
"""maskweb.py [BOARD] [--fix]: solder-mask web gate for BLACK mask (B24). PCBWay standard PCB, 1 oz: pad gap >= 0.22 mm
to keep the web in black (0.19 in green). --fix narrows the pitch-direction width of the 0.5 mm pitch parts by 0.02 mm.
Pad pairs of one footprint, different nets (same-net pairs may merge); the NPTH pegs of J601 aren't solder pads."""
import sys
import pcbnew
MM, mm = pcbnew.FromMM, pcbnew.ToMM
FIX = ("U401", "U302", "J201", "J601")
GAP = 0.2185                                             # 0.22 less polygon rounding
def poly(p):
    s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, pcbnew.F_Cu, 0, 2000, pcbnew.ERROR_INSIDE); return s
def main():
    a = [x for x in sys.argv[1:] if x != "--fix"]; path = a[0] if a else "bms.kicad_pcb"
    b = pcbnew.LoadBoard(path)
    if "--fix" in sys.argv:
        for r in FIX:
            for p in b.FindFootprintByReference(r).Pads():
                s = p.GetSize()
                if p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not p.GetNumber() or min(s.x, s.y) not in (MM(.3), MM(.6)): continue
                (p.SetSize(pcbnew.VECTOR2I(s.x - MM(.02), s.y)) if s.x < s.y else p.SetSize(pcbnew.VECTOR2I(s.x, s.y - MM(.02))))
        pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(path, b)
    P = [(p, poly(p)) for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(pcbnew.F_Mask) and p.IsOnLayer(pcbnew.F_Cu) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    bad = []
    for i, (p, s) in enumerate(P):
        for q, t in P[i + 1:]:
            d = p.GetPosition() - q.GetPosition()
            if abs(d.x) > MM(3) or abs(d.y) > MM(3) or p.GetNetCode() == q.GetNetCode() and p.GetNetname(): continue
            if s.Collide(t, MM(GAP)): bad.append(f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}/{q.GetParentFootprint().GetReference()}.{q.GetNumber()}")
    print(f"  maskweb: {len(bad)} pad gaps under 0.22 mm {bad[:8]}"); return bool(bad)
if __name__ == "__main__": sys.exit(main())

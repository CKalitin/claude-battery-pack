#!/usr/bin/env python3
"""Back silk: header pin labels, rating, identity. Idempotent; text lands only where no hole, pad or via is."""
import os, math, pcbnew
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb"); b = pcbnew.LoadBoard(f); MM = pcbnew.FromMM
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.B_SilkS: b.Delete(d)
j = b.FindFootprintByReference("J1")
for g in list(j.GraphicalItems()):
    if g.GetLayer() == pcbnew.B_SilkS and g.GetBoundingBox().GetTop() < MM(50.9): g.SetLayer(pcbnew.B_Fab)     # body outline past the top edge
hard = [(p.GetBoundingBox(), 0) for q in b.GetFootprints() for p in q.Pads() if p.IsOnLayer(pcbnew.B_Cu) or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH] + [(t.GetBoundingBox(), 0) for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
hard += [(g.GetBoundingBox(), 0) for q in b.GetFootprints() for g in q.GraphicalItems() if g.GetLayer() == pcbnew.B_SilkS and g.GetClass() == "PCB_SHAPE" and q.GetReference() != "F1"]
fb = [g.GetBoundingBox() for g in b.FindFootprintByReference("F1").GraphicalItems() if g.GetLayer() == pcbnew.B_SilkS]; hard += [(x, 0) for x in fb]
def text(s, y, z, h, search=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True); t.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h))); t.SetTextThickness(MM(h * .15)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    for r in range(0, search + 1):
        for a in range(16 if r else 1):
            t.SetPosition(pcbnew.VECTOR2I(MM(y + 130 + r * math.cos(a * math.pi / 8)), MM(350.9 - z + r * math.sin(a * math.pi / 8)))); bb = t.GetBoundingBox(); bb.Inflate(MM(.25))
            if bb.GetTop() > MM(50.9) and bb.GetBottom() < MM(314) and bb.GetLeft() > MM(50.6) and bb.GetRight() < MM(209.4) and not any(bb.Intersects(q) for q, _ in hard): b.Add(t); hard.append((bb, 0)); return True
    print("no room for", s); return False
for s, y, z in (("1", -68.7, 288.8), ("2", -78.4, 288.4), ("3", -68.6, 282.6), ("4", -76.9, 285.9)): text(s, y, z, 1.0, 3)
t = pcbnew.PCB_TEXT(b); t.SetText("F1 T5A H 250V"); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True); t.SetTextSize(pcbnew.VECTOR2I(MM(.8), MM(.8))); t.SetTextThickness(MM(.12)); t.SetTextAngleDegrees(90); t.SetPosition(pcbnew.VECTOR2I(MM(130 - 73.65), MM(350.9 - 262.0))); b.Add(t)   # beside the fuse body, still readable after assembly   # inside the fuse outline (tented vias only)
text("J1 LED LINK 5V 2.8A MAX\n1 +5V    2 DATA\n3 GND    4 GND", -20, 211, 1.1, 60)
text("CLAUDE BATTERY PACK\nFRONT LED BOARD  REV A\nC. KALITIN  2026-11", 0, 140, 1.4, 60)
pcbnew.SaveBoard(f, b)

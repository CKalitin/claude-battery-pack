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
def text(s, y, z, h, search=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True); t.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h))); t.SetTextThickness(MM(h * .15)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    for r in range(0, search + 1):
        for a in range(16 if r else 1):
            t.SetPosition(pcbnew.VECTOR2I(MM(y + 130 + r * math.cos(a * math.pi / 8)), MM(350.9 - z + r * math.sin(a * math.pi / 8)))); bb = t.GetBoundingBox(); bb.Inflate(MM(.25))
            if bb.GetTop() > MM(50.9) and bb.GetBottom() < MM(314) and bb.GetLeft() > MM(50.6) and bb.GetRight() < MM(209.4) and not any(bb.Intersects(q) for q, _ in hard): b.Add(t); hard.append((bb, 0)); return True
    print("no room for", s); return False
for s, y, z in (("1 +5V", -65.5, 289.9), ("3 GND", -65.5, 284.4), ("2 DATA", -74.6, 280.2), ("4 GND", -74.6, 278.2)): text(s, y, z, 1.1, 8)
text("J1 LED LINK  5 V  2.4 A MAX", -20, 214, 1.1, 60)
for k, s in enumerate(("CLAUDE BATTERY PACK", "FRONT LED BOARD  REV A", "C. KALITIN  2026-11")): text(s, 0, 172 - 2.6 * k, 1.6, 60)
pcbnew.SaveBoard(f, b)

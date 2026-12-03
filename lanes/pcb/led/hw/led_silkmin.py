#!/usr/bin/env python3
"""Raise every silk stroke and text on the LED board to >= 0.15 mm (rigid DFM review #8, 2026-12-03: fab minimum).
Last step of run_led.sh, since led_gen.py draws 0.12 mm silk. Usage: led_silkmin.py [board]"""
import os, sys
import pcbnew
f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb")
b = pcbnew.LoadBoard(f); W = pcbnew.FromMM(0.15); S = {pcbnew.F_SilkS, pcbnew.B_SilkS}; n = 0
def items():
    yield from b.GetDrawings()
    for fp in b.GetFootprints():
        yield fp.Reference(); yield fp.Value(); yield from fp.GraphicalItems()
for d in items():
    if d.GetLayer() not in S:
        continue
    if isinstance(d, (pcbnew.PCB_TEXT, pcbnew.PCB_FIELD)):
        if d.IsVisible() and d.GetTextThickness() < W: d.SetTextThickness(W); n += 1
    elif hasattr(d, "GetWidth") and 0 < d.GetWidth() < W:
        d.SetWidth(W); n += 1
if n: pcbnew.SaveBoard(f, b)
print("silk raised to 0.15 mm:", n)

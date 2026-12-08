#!/usr/bin/env python3
"""Fill every zone in a fresh process, report each copper zone's pieces and area. fill.py [board]"""
import os, sys, pcbnew
f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb"); b = pcbnew.LoadBoard(f)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for z in b.Zones():
    if not z.GetIsRuleArea(): print("zone", z.GetNetname(), z.GetLayerName(), "pieces", z.GetFilledPolysList(z.GetLayer()).OutlineCount(), "area mm2", round(z.GetFilledArea() / 1e12))
pcbnew.SaveBoard(f, b)

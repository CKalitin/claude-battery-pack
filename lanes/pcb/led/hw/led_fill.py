#!/usr/bin/env python3
"""Fill zones in a fresh process (filling the in-memory NewBoard ignored the NPTH holes)."""
import os, pcbnew
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "led.kicad_pcb"); b = pcbnew.LoadBoard(f); b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for z in b.Zones(): print(z.GetNetname(), z.GetLayerName(), "islands", z.GetFilledPolysList(z.GetLayer()).OutlineCount(), "area mm2", round(z.GetFilledArea() / 1e12))
pcbnew.SaveBoard(f, b)

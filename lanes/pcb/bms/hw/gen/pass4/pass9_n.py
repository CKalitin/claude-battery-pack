#!/usr/bin/env python3
"""Review pass 9 N1: put back the 1.0 mm LOAD_P B.Cu link. (N3 is a .kicad_dru rule, then refill.) pass9_n.py <in> <out>"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(100 + x), pcbnew.FromMM(100 + y))
t = pcbnew.PCB_TRACK(b); t.SetStart(V(196.8, 34.9)); t.SetEnd(V(198.0, 34.9)); t.SetWidth(pcbnew.FromMM(1.0)); t.SetLayer(pcbnew.B_Cu); t.SetNet(b.FindNet("/LOAD_P")); b.Add(t); pcbnew.SaveBoard(sys.argv[2], b)

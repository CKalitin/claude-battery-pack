#!/usr/bin/env python3
"""Pixel footprint -> led.pretty (lands from Inolux IN-PI20TAT v1.3 p 2)."""
import os, pcbnew
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, "led.pretty"); MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
os.makedirs(L, exist_ok=True); f = pcbnew.FOOTPRINT(None); f.SetFPID(pcbnew.LIB_ID("led", "IN-PI20TAT")); f.SetReference("LED**"); f.SetValue("IN-PI20TAT"); f.SetAttributes(pcbnew.FP_SMD)
for n, x, y in (("1", .65, .6), ("2", .65, -.6), ("3", -.65, -.6), ("4", -.65, .6)):
    p = pcbnew.PAD(f); p.SetNumber(n); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetSize(V(.8, .7)); p.SetLayerSet(pcbnew.PAD.SMDMask()); p.SetPosition(V(x, y)); f.Add(p)
q = pcbnew.PCB_SHAPE(f); q.SetShape(pcbnew.SHAPE_T_CIRCLE); q.SetLayer(pcbnew.F_SilkS); q.SetFilled(True); q.SetWidth(0); q.SetStart(V(1.45, .6)); q.SetEnd(V(1.57, .6)); f.Add(q)
for l, h, w in ((pcbnew.F_CrtYd, 1.25, .05), (pcbnew.F_Fab, 1.0, .1)):
    s = pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(l); s.SetWidth(MM(w)); s.SetStart(V(-h, -h)); s.SetEnd(V(h, h)); f.Add(s)
(pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP)).FootprintSave(L, f)
f = pcbnew.FOOTPRINT(None); f.SetFPID(pcbnew.LIB_ID("led", "SPT_5x20_pigtail")); f.SetReference("F**"); f.SetValue("SPT_5x20_pigtail"); f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
for n, y in (("1", -15.5625), ("2", 15.5625)):
    p = pcbnew.PAD(f); p.SetNumber(n); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(2, 2)); p.SetDrillSize(V(1, 1)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(0, y)); f.Add(p)
for l0, hw, hl, w in ((pcbnew.F_CrtYd, 3.2, 12.0, .05), (pcbnew.F_Fab, 2.7, 11.25, .1), (pcbnew.F_SilkS, 2.3, 11.25, .15)):
    s = pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(l0); s.SetWidth(MM(w)); s.SetStart(V(-hw, -hl)); s.SetEnd(V(hw, hl)); f.Add(s)
(pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP)).FootprintSave(L, f)
open(os.path.join(H, "fp-lib-table"), "w").write('(fp_lib_table\n  (version 7)\n  (lib (name "led")(type "KiCad")(uri "${KIPRJMOD}/led.pretty")(options "")(descr ""))\n)\n')

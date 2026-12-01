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
f = pcbnew.FOOTPRINT(None); f.SetFPID(pcbnew.LIB_ID("led", "Fuse_2410_Bel_0680H")); f.SetReference("F**"); f.SetValue("Fuse_2410_Bel_0680H"); f.SetAttributes(pcbnew.FP_SMD)   # lands 1.96 x 3.15, gap 2.95 (Bel 0680H p 4)
for n, x in (("1", -2.455), ("2", 2.455)):
    p = pcbnew.PAD(f); p.SetNumber(n); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetSize(V(1.96, 3.15)); p.SetLayerSet(pcbnew.PAD.SMDMask()); p.SetPosition(V(x, 0)); f.Add(p)
for l, hx, hy, w in ((pcbnew.F_CrtYd, 3.69, 1.83, .05), (pcbnew.F_Fab, 3.05, 1.27, .1)):
    s = pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(l); s.SetWidth(MM(w)); s.SetStart(V(-hx, -hy)); s.SetEnd(V(hx, hy)); f.Add(s)
for y in (-1.5, 1.5):
    s = pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.F_SilkS); s.SetWidth(MM(.15)); s.SetStart(V(-1.1, y)); s.SetEnd(V(1.1, y)); f.Add(s)
(pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP)).FootprintSave(L, f)
open(os.path.join(H, "fp-lib-table"), "w").write('(fp_lib_table\n  (version 7)\n  (lib (name "led")(type "KiCad")(uri "${KIPRJMOD}/led.pretty")(options "")(descr ""))\n)\n')

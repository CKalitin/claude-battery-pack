#!/usr/bin/env python3
"""Neck coupon: 9 samples (3 each of 0.08, 0.10, 0.12 x 3.0 mm) on F.Cu, 0.50 mm feeds 20 mm each side, pads for clip leads. Same stack, copper and
coverlay as the flex; order it with the flex fab before the flex itself. Writes coupon.kicad_pcb."""
import os, pcbnew
MM = pcbnew.FromMM; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "coupon.kicad_pcb")
b = pcbnew.NewBoard(OUT); b.SetCopperLayerCount(2); ds = b.GetDesignSettings(); ds.SetBoardThickness(MM(.2)); ds.m_TrackMinWidth = MM(.08); ds.m_MinClearance = MM(.15); ds.m_CopperEdgeClearance = MM(.25); ds.m_SolderMaskMinWidth = 0
P = lambda x, y: pcbnew.VECTOR2I(MM(100 + x), MM(100 + y))
W, H = 64.0, 60.0
for a, c in (((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(.05)); s.SetStart(P(*a)); s.SetEnd(P(*c)); b.Add(s)
def t(net, w, a, c):
    k = pcbnew.PCB_TRACK(b); k.SetStart(P(*a)); k.SetEnd(P(*c)); k.SetWidth(MM(w)); k.SetLayer(pcbnew.F_Cu); k.SetNet(net); b.Add(k)
for i in range(9):
    w = (.08, .10, .12)[i // 3]; y = 5 + 6 * i; net = pcbnew.NETINFO_ITEM(b, "S%d" % (i + 1)); b.Add(net)
    f = pcbnew.FOOTPRINT(b); f.SetReference("S%d" % (i + 1)); f.SetValue("%.2f" % w); f.SetPosition(P(W / 2, y)); f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.Value().SetLayer(pcbnew.F_Fab); f.Reference().SetLayer(pcbnew.F_SilkS); f.Reference().SetPosition(P(W / 2, y - 2)); f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(1), MM(1)))
    for n, x in (("1", 5.0), ("2", W - 5.0)):
        p = pcbnew.PAD(f); p.SetNumber(n); p.SetAttribute(pcbnew.PAD_ATTRIB_CONN); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetSize(pcbnew.VECTOR2I(MM(6), MM(3.6)))
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Mask); p.SetLayerSet(ls); p.SetPosition(P(x, y)); p.SetNet(net); f.Add(p)
    b.Add(f)
    t(net, .5, (5, y), (W / 2 - 1.5, y)); t(net, w, (W / 2 - 1.5, y), (W / 2 + 1.5, y)); t(net, .5, (W / 2 + 1.5, y), (W - 5, y))
pcbnew.SaveBoard(OUT, b); print("coupon 9 samples")

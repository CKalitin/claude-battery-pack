#!/usr/bin/env python3
"""Review pass 8 (chris-review-pass8-fuses.md) G1-G5, G7 edits. pass8_g.py <in> <out>"""
import sys, math, pcbnew
MM = pcbnew.FromMM; b = pcbnew.LoadBoard(sys.argv[1]); U = lambda v: round(v / 1e6 - 100, 3); V = lambda x, y: pcbnew.VECTOR2I(MM(100 + x), MM(100 + y)); F, B, I2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu
net = lambda n: b.FindNet(n)
def trk(n, l, w, *pts):
    for p, q in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(*p)); t.SetEnd(V(*q)); t.SetWidth(MM(w)); t.SetLayer(l); t.SetNet(net(n)); b.Add(t)
def rm(fn):
    n = 0
    for t in list(b.GetTracks()):
        if fn(t): b.Delete(t); n += 1
    return n
seg = lambda t: ((U(t.GetStart().x), U(t.GetStart().y)), (U(t.GetEnd().x), U(t.GetEnd().y)))
LI, BI = "Net-(J203-Pin_4)", "Net-(J203-Pin_2)"
# G1: BATT_IN pour; G2: wider under F201.1
pts = [(203.2, 23.8), (212.4, 23.8), (212.4, 31.2), (206.25, 31.2), (206.25, 42.6), (207.0, 43.3), (207.0, 52.2), (203.2, 52.2), (203.2, 42.6), (203.7, 42.1), (203.7, 31.2), (203.2, 31.2)]
for z in b.Zones():
    if z.GetNetname() == BI and not z.GetIsRuleArea():
        o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
        for p in pts: o.Append(V(*p))
for p in b.FindFootprintByReference("J203").Pads():
    if p.GetNumber() in "135" and p.GetNumber() != "": p.SetRemoveUnconnected(True); p.SetKeepTopBottom(True)
print("GND via in pocket removed", rm(lambda t: t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND" and math.dist(seg(t)[0], (206.95, 47.45)) < .05))
# G2: no-fill areas on F.Cu under the clip bases (F202 at its new y)
def nofill(x0, y0, x1, y1):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(F); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); o = z.Outline(); o.NewOutline()
    for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): o.Append(V(*p))
    b.Add(z)
nofill(187.4, 23.7, 194.85, 31.3)
# G3: F202 up 4 mm with its tracks and label
f = b.FindFootprintByReference("F202"); f.Move(V(0, -4) - V(0, 0))
for d in b.GetDrawings():
    if d.GetClass() == "PCB_TEXT" and d.GetText() == "2A T": d.Move(V(0, -4) - V(0, 0))
X = [187.745, 194.505, 204.095, 210.855]
nofill(187.4, 12.2, 194.85, 19.8); nofill(203.75, 12.2, 211.2, 19.8)
rm(lambda t: t.GetNetname() == LI and t.GetClass() != "PCB_VIA"); rm(lambda t: t.GetNetname() == "/LOAD_P" and t.GetClass() != "PCB_VIA" and t.GetLayer() == B and max(seg(t)[0][1], seg(t)[1][1]) < 35 and min(seg(t)[0][0], seg(t)[1][0]) > 187 )
trk(LI, B, 1.5, (209.56, 45.06), (206.2, 41.7), (205.2, 40.7), (205.2, 34.0), (207.475, 31.7), (207.475, 18.0), (205.475, 16.0), (X[2], 16.0)); trk(LI, B, 2.0, (X[2], 16.0), (X[3], 16.0))
trk("/LOAD_P", B, 2.0, (X[0], 16.0), (X[1], 16.0)); trk("/LOAD_P", B, 1.5, (X[1], 16.0), (198.0, 19.5), (198.0, 34.9))
# G4: X2
rm(lambda t: t.GetNetname() == "/GV14_X2" and t.GetClass() != "PCB_VIA" and t.GetLayer() == F and max(seg(t)[0][1], seg(t)[1][1]) > 27.6)
trk("/GV14_X2", F, 1.4, (181.2, 27.0), (181.2, 28.2)); trk("/GV14_X2", F, 1.0, (181.2, 28.2), (183.6, 30.6), (186.6, 30.6), (188.6, 32.6)); trk("/GV14_X2", F, 2.0, (188.6, 32.6), (188.6, 41.16), (192.5, 45.06))
# G5: +BATT via 0.1 mm away from LOAD_P, with its track ends
P0, P1 = V(198.6, 39.1), V(198.7, 39.1)
P0 = [t.GetPosition() for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "+BATT" and math.dist(seg(t)[0], (198.6, 39.1)) < .1][0]; P1 = pcbnew.VECTOR2I(P0.x + MM(.12), P0.y)
for t in b.GetTracks():
    if t.GetNetname() != "+BATT": continue
    if t.GetClass() == "PCB_VIA":
        if t.GetPosition() == P0: t.SetPosition(P1)
    else:
        if t.GetStart() == P0: t.SetStart(P1)
        if t.GetEnd() == P0: t.SetEnd(P1)
# G7: J206.5 round; AC_SENSE 0.2 mm further from REG2
for p in b.FindFootprintByReference("J206").Pads():
    if p.GetNumber() == "5": p.SetSize(pcbnew.VECTOR2I(MM(2.7), MM(2.7)))
print("AC_SENSE segs", rm(lambda t: t.GetNetname() == "/AC_SENSE" and t.GetLayer() == F and t.GetClass() != "PCB_VIA")); trk("/AC_SENSE", F, .25, (42.0, 19.94), (43.1, 20.5), (44.1, 21.5), (44.1, 22.6), (44.99, 23.7))
# section 4: two more GND vias by Q802
for x, y in ((179.5, 16.0), (183.5, 16.5)):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(net("GND")); s = v.GetEffectiveShape(); bad = [t.GetNetname() for t in b.GetTracks() if t.GetNetname() != "GND" and t.GetEffectiveShape().Collide(V(x, y), MM(.55))] + [p.GetNumber() for f_ in b.GetFootprints() for p in f_.Pads() if p.GetNetname() != "GND" and p.GetEffectiveShape(F).Collide(V(x, y), MM(.55))]
    print("via", x, y, "blocked " + str(bad) if bad else "added"); 
    if not bad: b.Add(v)
pcbnew.SaveBoard(sys.argv[2], b)

#!/usr/bin/env python3
"""swap0603.py: replace every footprint that differs from the schematic, in place, and make room (B25). BMS_PCB / BMS_WORK.

Same centre, rotation, nets, path; then the small parts relax apart until no courtyards overlap (big parts, connectors,
test pads and holes stay put). Prints how far each part moved."""
import json, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, pcb_build as B, route as R
MM, mm = pcbnew.FromMM, pcbnew.ToMM
comps, pinnet = B.export_netlist()
b = pcbnew.LoadBoard(R.PCB)
todo = []
for f in b.GetFootprints():
    r = f.GetReference()
    if r in comps and f.GetFPIDAsString() != comps[r]["footprint"]: todo.append(r)
nets = {n: i for n, i in b.GetNetsByName().items()}
for r in todo:
    f, c = b.FindFootprintByReference(r), comps[r]
    n = B.load_fp(c["footprint"]); n.SetReference(r); n.SetValue(c["value"])
    for k, v in c["fields"].items():
        if k not in ("Footprint", "Reference", "Value"): n.SetField(k, v)
    n.SetDNP(f.IsDNP()); n.SetExcludedFromBOM(f.IsExcludedFromBOM()); n.SetPath(f.GetPath())
    B.hide_fields(n); n.Value().SetLayer(pcbnew.F_Fab)
    b.Add(n); n.SetPosition(f.GetPosition()); n.SetOrientation(f.GetOrientation())
    for p in n.Pads():
        if (r, p.GetNumber()) in pinnet: p.SetNet(b.FindNet(pinnet[(r, p.GetNumber())]))
    n.Reference().SetTextSize(f.Reference().GetTextSize()); n.Reference().SetTextThickness(f.Reference().GetTextThickness())
    n.Reference().SetLayer(f.Reference().GetLayer()); n.Reference().SetVisible(f.Reference().IsVisible())
    n.Reference().SetPosition(f.Reference().GetPosition()); n.Reference().SetTextAngle(f.Reference().GetTextAngle())
    b.Delete(f)
for r, c in comps.items():                       # value / MPN changes without a footprint change
    f = b.FindFootprintByReference(r)
    if f and r not in todo:
        f.SetValue(c["value"])
        for k, v in c["fields"].items():
            if k not in ("Footprint", "Reference", "Value"): f.SetField(k, v)
        B.hide_fields(f)
print(len(todo), "replaced")
SMALL = re.compile(r"R_0603|C_0603|R_0805|C_0805|SOT-23|SOD-|LED_0603|C_1206|R_1206|TestPoint|SolderJumper")
class P: pass
ps = []
for f in b.GetFootprints():
    f.BuildCourtyardCaches(); bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if bb.GetWidth() <= 0: continue
    p = P(); p.f = f; p.r = f.GetReference(); p.x, p.y = mm(bb.Centre().x), mm(bb.Centre().y); p.w, p.h = mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2
    p.x0, p.y0 = p.x, p.y; n = f.GetFPIDAsString()
    p.m = 0.0 if not SMALL.search(n) or f.IsLocked() else {True: 1.0, False: .35}["0603" in n]
    if "TestPoint" in n: p.m = .5
    if re.match(r"H\d|FID|J|K|SG", p.r): p.m = 0.0
    ps.append(p)
E = b.GetBoardEdgesBoundingBox(); e = [mm(E.GetLeft()) + .3, mm(E.GetTop()) + .3, mm(E.GetRight()) - .3, mm(E.GetBottom()) - .3]
G = 0.02
for it in range(4000):
    worst = 0
    for i, a in enumerate(ps):
        for c in ps[i + 1:]:
            if a.m == 0 and c.m == 0: continue
            ox, oy = a.w + c.w + G - abs(a.x - c.x), a.h + c.h + G - abs(a.y - c.y)
            if ox <= 0 or oy <= 0: continue
            worst = max(worst, min(ox, oy)); k = a.m / (a.m + c.m)
            if ox < oy:
                s = 1 if a.x >= c.x else -1; a.x += s * ox * k * .6; c.x -= s * ox * (1 - k) * .6
            else:
                s = 1 if a.y >= c.y else -1; a.y += s * oy * k * .6; c.y -= s * oy * (1 - k) * .6
    for a in ps:
        if a.m: a.x = min(max(a.x, e[0] + a.w), e[2] - a.w); a.y = min(max(a.y, e[1] + a.h), e[3] - a.h)
    if worst < .015: break
print("iterations", it, "worst overlap", round(worst, 3))
mv = []
for a in ps:
    d = (a.x - a.x0, a.y - a.y0)
    if math.hypot(*d) > .005: a.f.Move(pcbnew.VECTOR2I(MM(round(d[0], 3)), MM(round(d[1], 3)))); mv.append((round(math.hypot(*d), 2), a.r))
mv.sort(reverse=True); print(len(mv), "moved", mv[:40])
R.fill(b); pcbnew.SaveBoard(R.PCB, b)

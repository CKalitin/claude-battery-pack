#!/usr/bin/env python3
"""B34: on-board B+ / LOAD+ fuses. pass7_fuse.py <in.kicad_pcb> <schematic.kicad_sch> <out.kicad_pcb>. Shifts the GV14 block 21 mm left, adds F201/F202, moves R1006 to J206-5."""
import sys, os, math, subprocess, tempfile, pcbnew, xml.etree.ElementTree as ET
IN, SCH, OUT = sys.argv[1:4]; MM = pcbnew.FromMM; b = pcbnew.LoadBoard(IN); U = lambda v: v / 1e6 - 100; V = lambda x, y: pcbnew.VECTOR2I(MM(100 + x), MM(100 + y)); F, B, I2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu
DX = -21.0; BX = (186.5, 8.5, 204.5, 30.6); inn = lambda x, y: BX[0] <= x <= BX[2] and BX[1] <= y <= BX[3]
BLK = ['C801', 'C802', 'D801', 'D802', 'Q801', 'Q802', 'Q803', 'R801', 'R802', 'R803', 'R804', 'R805', 'R806', 'R807', 'U801', 'U802']
def net(n):
    x = b.FindNet(n)
    if x is None: x = pcbnew.NETINFO_ITEM(b, n); b.Add(x)
    return x
# 1. rigid shift: parts, copper inside, and the ends of the straight feeders
for r in BLK: b.FindFootprintByReference(r).Move(V(DX - 100, -100) - V(-100, -100))
D = V(DX, 0) - V(0, 0); FEED = {"/BQ_DDSG", "/BQ_REG2", "/GV14_EN", "/SNS_GV14", "+5V"}; moved = cut = 0
for t in list(b.GetTracks()):
    s, e = t.GetStart(), t.GetEnd(); a, z = (U(s.x), U(s.y)), (U(e.x), U(e.y)); n = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        if inn(*a): t.SetPosition(s + D); moved += 1
        continue
    if inn(*a) and inn(*z): t.Move(D); moved += 1; continue
    if n in FEED:                                                   # feeders: right-hand ends slide left; a diagonal feeder slides whole
        ra, rz = a[0] > 174 and a[1] < 33, z[0] > 174 and z[1] < 33
        if n == "/BQ_DDSG" and t.GetLayer() == B and abs(a[1] - z[1]) > 1 and max(a[0], z[0]) > 180: t.Move(D); moved += 1; continue
        if n == "/BQ_REG2" and abs(a[1] - z[1]) > 1 and min(a[0], z[0]) > 174: t.Move(D); moved += 1; continue
        if n == "/BQ_DDSG" and t.GetLayer() == B: 
            if a[0] > 174: t.SetStart(s + D)
            if z[0] > 174: t.SetEnd(e + D)
            cut += 1; continue
        if ra: t.SetStart(s + D)
        if rz: t.SetEnd(e + D)
        cut += ra or rz
    elif n == "/GV14_X2" and not (inn(*a) and inn(*z)): b.Delete(t)  # re-laid below
for t in list(b.GetTracks()):                                        # the two 1.4 mm X2 legs that headed for the old exit
    if t.GetNetname() == "/GV14_X2" and t.GetClass() != "PCB_VIA" and abs(t.GetWidth() - MM(1.4)) < 10: b.Delete(t)
for z in b.Zones():
    if z.GetNetname() == "/8. CONTACTOR/GV14_MID" and not z.GetIsRuleArea(): z.Move(D)
# 2. old LOAD_P entry and AC_SENSE copper
LOAD_OLD = [((209.6, 45.1), (206.1, 41.6))]
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_VIA": continue
    a, z = (U(t.GetStart().x), U(t.GetStart().y)), (U(t.GetEnd().x), U(t.GetEnd().y))
    if t.GetNetname() == "/LOAD_P" and t.GetLayer() == B and max(a[0], z[0]) > 206: b.Delete(t)
    elif t.GetNetname() == "Net-(R1006-Pad2)": b.Delete(t)
def trk(n, l, w, *pts):
    for p, q in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(*p)); t.SetEnd(V(*q)); t.SetWidth(MM(w)); t.SetLayer(l); t.SetNet(net(n)); b.Add(t)
def via(n, x, y, d=.6, h=.3):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(h)); v.SetNet(net(n)); b.Add(v)
trk("/LOAD_P", B, 1.0, (196.8, 41.6), (186.0, 41.6))
def lab(x, y, tx):
    t = pcbnew.PCB_TEXT(b); t.SetText(tx); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(V(x, y)); t.SetTextSize(pcbnew.VECTOR2I(MM(.9), MM(.9))); t.SetTextThickness(MM(.13)); b.Add(t)
# 3. fuses
FP = "/usr/share/kicad/footprints/Fuse.pretty"; NM = "Fuseholder_Clip-5x20mm_Keystone_3517_Inline_P23.11x6.76mm_D1.70mm_Horizontal"; CX = 199.3; X = [CX - 11.555, CX - 4.795, CX + 4.795, CX + 11.555]
netlist = tempfile.mktemp(".xml"); subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", netlist, SCH], check=True, capture_output=True); root = ET.parse(netlist).getroot(); comps = {c.get("ref"): c for c in root.iter("comp")}
pin = {(k.get("ref"), k.get("pin")): x.get("name") for x in root.iter("net") for k in x.findall("node")}
for ref, y in (("F201", 27.5), ("F202", 20.0)):
    f = pcbnew.FootprintLoad(FP, NM); f.SetReference(ref); c = comps[ref]; f.SetValue(c.find("value").text); f.SetFPID(pcbnew.LIB_ID("Fuse", NM)); b.Add(f); f.SetPosition(V(CX + 11.555, y)); f.SetOrientationDegrees(180)      # pad 1 (connector side) at +x
    for p in f.Pads(): p.SetNet(net(pin[(ref, p.GetNumber())]))
    for p in f.Pads():
        if p.GetNumber() == "2" and ref == "F201": p.SetThermalGap(MM(.3)); p.SetLocalThermalSpokeWidthOverride(MM(1.8))
    for x in c.iter("field"):
        if x.get("name") in ("MPN", "Manufacturer", "Clip", "ClipQty", "Description", "Datasheet") and x.text: f.SetField(x.get("name"), x.text); f.GetField(x.get("name")).SetVisible(False)
    f.SetPath(pcbnew.KIID_PATH(c.find("sheetpath").get("tstamps").rstrip("/") + "/" + c.find("tstamps").text)); f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(.8), MM(.8))); f.Reference().SetTextThickness(MM(.12)); f.Value().SetVisible(False); f.Reference().SetKeepUpright(True); f.Reference().SetPosition(V(CX - 3.2, y - 3.3)); lab(CX + 2.6, y - 3.3, "5A T" if ref == "F201" else "2A T")
print("nets", {k: pin[k] for k in (("F201", "1"), ("F201", "2"), ("F202", "1"), ("F202", "2"), ("J203", "2"), ("J203", "4"))})
j = b.FindFootprintByReference("J203")
for p in j.Pads():
    if p.GetNumber() in ("2", "4"): p.SetNet(net(pin[("J203", p.GetNumber())]))
BI, LI = pin[("J203", "2")], pin[("J203", "4")]
# LOAD_IN on B.Cu, LOAD_P from the far clip
trk(LI, B, 1.5, (209.56, 45.06), (206.2, 41.7), (205.2, 40.7), (205.2, 34.0), (207.475, 31.7), (207.475, 22.0), (205.475, 20.0), (X[2], 20.0)); trk(LI, B, 2.0, (X[2], 20.0), (X[3], 20.0))
trk("/LOAD_P", B, 2.0, (X[0], 20.0), (X[1], 20.0)); trk("/LOAD_P", B, 1.5, (X[1], 20.0), (198.0, 23.5), (198.0, 34.9))
# BATT_IN pours on F and In2
def zone(n, l, pts, prio):
    z = pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(net(n)); z.SetLocalClearance(MM(.4)); z.SetMinThickness(MM(.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetAssignedPriority(prio); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); o = z.Outline(); o.NewOutline()
    for p in pts: o.Append(V(*p))
    b.Add(z)
for l in (F, I2): zone(BI, l, [(202.5, 25.7), (212.4, 25.7), (212.4, 29.3), (206.25, 29.3), (206.25, 41.9), (208.2, 43.0), (208.2, 52.2), (202.5, 52.2), (202.5, 43.0), (203.7, 41.9), (203.7, 29.3), (202.5, 29.3)], 30)
# X2 to J204
trk("/GV14_X2", F, 1.4, (181.2, 27.0), (181.2, 28.2), (183.9, 30.9), (186.5, 30.9), (188.0, 32.4)); trk("/GV14_X2", F, 2.0, (188.0, 32.4), (188.0, 40.56), (192.5, 45.06))
# 4. R1006 at J206-5; CHG_RLY_X moves 0.85 mm right to leave 1.25 mm to R1006's far via
r = b.FindFootprintByReference("R1006"); r.SetOrientationDegrees(0); r.SetPosition(V(45.9, 23.7)); N2 = "Net-(R1006-Pad2)"
for t in list(b.GetTracks()):
    n = t.GetNetname(); a, z = (U(t.GetStart().x), U(t.GetStart().y)), (U(t.GetEnd().x), U(t.GetEnd().y))
    if n == "/CHG_RLY_X" and t.GetLayer() == F and min(a[1], z[1]) < 22 and abs(t.GetWidth() - MM(.4)) < 10 and max(a[0], z[0]) > 49: b.Delete(t)
    if n != "/AC_SENSE": continue
    if t.GetClass() == "PCB_VIA" or t.GetLayer() == F or min(a[0], z[0]) > 60: t.SetNet(net(N2))     # old via at 61.5 and the F.Cu run are now after R1006
    else: b.Delete(t)
trk("/CHG_RLY_X", F, .4, (46.79, 15.94), (50.0, 19.15), (50.0, 22.6), (49.54, 26.0))
trk("/AC_SENSE", F, .25, (42.9, 20.5), (43.9, 21.5), (43.9, 22.6), (44.99, 23.7))
trk(N2, F, .2, (46.81, 23.7), (46.81, 23.24), (48.15, 21.9)); via(N2, 48.15, 21.9); trk(N2, B, .2, (48.15, 21.9), (48.35, 22.1), (61.22, 22.1)); trk(N2, F, .2, (78.09, 26.0), (78.09, 28.5))
# stitch vias (GND) that now sit under moved copper
new = [(t, t.GetEffectiveShape()) for t in b.GetTracks() if t.GetNetname() != "GND" and t.GetClass() != "PCB_VIA"]
gone = 0
for v in list(b.GetTracks()):
    if v.GetClass() == "PCB_VIA" and v.GetNetname() == "GND" and 140 < U(v.GetPosition().x) < 213:
        r0 = v.GetWidth(F) // 2 + MM(.22); hit = any(sh.Collide(v.GetPosition(), r0) for t, sh in new) or any(p.GetNetname() != "GND" and p.GetEffectiveShape(F).Collide(v.GetPosition(), r0) for f in b.GetFootprints() if f.GetReference() in BLK + ["F201", "F202"] for p in f.Pads())
        if hit: b.Delete(v); gone += 1
print("stitch vias removed", gone)
r.Reference().SetPosition(V(48.2, 22.5)); r.Reference().SetKeepUpright(True); q = b.FindFootprintByReference("Q1001").Reference(); q.SetPosition(V(47.6, 29.4))
for d in b.GetDrawings():
    if d.GetClass() == "PCB_TEXT" and d.GetText() == "CHG RELAY": d.Move(V(-2.5, 0) - V(0, 0))
pcbnew.SaveBoard(OUT, b); print("moved", moved, "cut", cut)

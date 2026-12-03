#!/usr/bin/env python3
"""dfm_gates.py: flex DFM gates (2026-12-03, from the DFM review MAJ-2, m1-m4). Exit 1 on any violation.
  python3 dfm_gates.py [board] [--plant N]   N = 1..11 plants one fault in memory (the file is never written) to prove that check fires.
Checks:  1 copper-to-outline >= 0.30 (J1 gold fingers >= 0.20)
         2 coverlay: webs between openings >= 0.50, opening-to-outline >= 0.50 unless the opening runs over the edge, no other-net copper in a pad opening
         3 stiffeners (User.1 FR4, User.2 PI): no material within 0.20 radially of any PTH drill (FR4 rings drilled 3.8 over the 3.4 PTH: registration, adversarial B4), >= 0.20 inside the outline (PI on the J1 tip excepted: flush)
         4 bend zones (User.3 pairs) +/- 2 mm: no via, pad, B.Cu or stiffener
         5 J1 tip vs FH12-12S-0.5SH: width 6.50 +/- 0.01 over the first 4.4 mm and <= 6.57 (FH12 slot D) over the first 4.5 mm (Hirose stiffener min; adversarial A3), 12 fingers 0.35 wide at 0.50 pitch, window from the tip to >= 3.90,
           fingers start <= 0.30 from the tip and run >= 0.10 under the coverlay, exposed contact >= 3.50
         6 inside-corner radius >= R_MIN everywhere outside the J1 tip/ear (closing test)
         7 tip/ear inside corners >= R_TIP
         8 neck time: fan-study/neck_time.py at the UPPER limit of the finished neck width stated in fab/README.md (special request 3) must be <= 100 ms
           (adiabatic, 3.3 V, every adjacent pair; adversarial A1), and the lower limit >= 0.0508 (2 mil fab minimum)"""
import sys, math, pcbnew
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from collections import defaultdict
R_MIN, R_SLOT, R_TIP = 0.95, 0.45, 0.45   # achieved: R 1.0 fillets at every corner; slot/notch ends (1.0 mm notches at T1/T3/T5) R 0.5; J1 tip/ear R 0.5 (tail.py)
args = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith("--") and sys.argv[i] != "--plant"]
PLANT = int(sys.argv[sys.argv.index("--plant") + 1]) if "--plant" in sys.argv else 0
B = pcbnew.LoadBoard(args[0] if args else "flex.kicad_pcb")
MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
def sp2shp(sps):
    ps = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i); hs = [[(sps.Hole(i, h).CPoint(k).x / 1e6, sps.Hole(i, h).CPoint(k).y / 1e6) for k in range(sps.Hole(i, h).PointCount())] for h in range(sps.HoleCount(i))]
        ps.append(Polygon([(o.CPoint(k).x / 1e6, o.CPoint(k).y / 1e6) for k in range(o.PointCount())], hs))
    return unary_union(ps)
def shp(item, layer):
    cl = item.GetSolderMaskExpansion(layer) if layer in (pcbnew.F_Mask, pcbnew.B_Mask) and item.GetClass() == "PAD" else 0     # the plotted coverlay opening
    s = pcbnew.SHAPE_POLY_SET(); item.TransformShapeToPolygon(s, layer, cl, 1000, pcbnew.ERROR_INSIDE); return sp2shp(s)
j1 = [f for f in B.GetFootprints() if f.GetReference() == "J1"][0]
# ---- planted faults (memory only)
if PLANT == 1:   # track 0.1 from the spine edge
    t = pcbnew.PCB_TRACK(B); t.SetStart(V(300, 87.3)); t.SetEnd(V(305, 87.3)); t.SetWidth(MM(.2)); t.SetLayer(pcbnew.F_Cu); B.Add(t)
if PLANT == 2:   # a second NTC pad opening 0.3 from TH3's
    th = [f for f in B.GetFootprints() if f.GetReference() == "TH3"][0]; p = list(th.Pads())[0]; q = pcbnew.PAD(p); q.SetPosition(p.GetPosition() + V(1.2, 0)); q.SetNetCode(0); th.Add(q)
if PLANT == 3:   # FR4 ring stiffener without its hole
    for d in list(B.GetDrawings()):   # drop T3's drill circle from its FR4 stiffener
        if d.GetLayer() == pcbnew.User_1 and d.GetShape() == pcbnew.SHAPE_T_CIRCLE and abs(d.GetCenter().x / 1e6 - 340) < .01: d.SetLayer(pcbnew.User_4)
if PLANT == 4:   # via in bend zone 1
    v = pcbnew.PCB_VIA(B); v.SetPosition(V(56.5, 37.5)); v.SetWidth(MM(.45)); v.SetDrill(MM(.2)); B.Add(v)
if PLANT == 5:   # one finger 0.30 wide
    p = [q for q in j1.Pads() if q.GetNumber() == "6"][0]; p.SetSize(V(4.0, .30))
if PLANT == 8:   # one FR4 ring stiffener shifted 0.5 toward the edge
    d = [d for d in B.GetDrawings() if d.GetLayer() == pcbnew.User_1 and d.GetShape() == pcbnew.SHAPE_T_POLY][0]; d.Move(V(0, .5))
if PLANT == 10:  # one FR4 ring stiffener hole back to 3.4 (no registration allowance)
    d = [d for d in B.GetDrawings() if d.GetLayer() == pcbnew.User_1 and d.GetShape() == pcbnew.SHAPE_T_CIRCLE][0]; d.SetEnd(d.GetCenter() + V(1.7, 0))
# PLANT 9: README neck tolerance read as 0.10 +/- 0.02 (the old text); PLANT 11: the ear starts 3.5 from the tip (the old outline)
# PLANT 6: a 1 x 1.1 sharp-cornered tab on the spine edge; PLANT 7: a sharp-cornered tab on the J1 ear (applied to the outline below)
ps = pcbnew.SHAPE_POLY_SET(); B.GetBoardPolygonOutlines(ps, True); OL = sp2shp(ps)
if PLANT in (6, 7):
    OL = OL.union(box(300, 86.9, 301, 88.0) if PLANT == 6 else box(5.0, 79.9, 5.6, 80.6))
if PLANT == 11:
    _x = OL.bounds[0]; _y = j1.GetPosition().y / 1e6; OL = OL.union(box(_x + 3.5, _y - 4.5, _x + 6, _y + 4.5))
EXT = OL.exterior; fails = defaultdict(list)
def fail(k, msg): fails[k].append(msg)
# ---- items per layer
def items(layer):
    out = []
    for t in B.GetTracks():
        if t.IsOnLayer(layer): out.append(("via" if t.GetClass() == "PCB_VIA" else "track", t.GetNetname(), shp(t, layer), t))
    for f in B.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(layer): out.append(("pad " + f.GetReference() + "." + p.GetNumber(), p.GetNetname(), shp(p, layer), p))
        for g in f.GraphicalItems():
            if g.GetLayer() == layer and g.GetClass() == "PCB_SHAPE": out.append(("shape " + f.GetReference(), "", shp(g, layer), g))
    for d in B.GetDrawings():
        if d.GetLayer() == layer and d.GetClass() == "PCB_SHAPE": out.append(("drawing", "", shp(d, layer) if layer not in (pcbnew.User_1, pcbnew.User_2) else None, d))
    return out
FC, BC = items(pcbnew.F_Cu), items(pcbnew.B_Cu)
# 1 copper to outline
for nm, L in (("F.Cu", FC), ("B.Cu", BC)):
    for k, n, g, _ in L:
        d = EXT.distance(g); lim = .20 if k.startswith("pad J1.") else .30
        if d < lim - 1e-4: fail(1, "%s %s %s %.3f < %.2f at %s" % (nm, k, n, d, lim, tuple(round(c, 2) for c in g.centroid.coords[0])))
# 2 coverlay
for ml, cl in ((pcbnew.F_Mask, FC), (pcbnew.B_Mask, BC)):
    op = [(k, n, g) for k, n, g, _ in items(ml) if g is not None and not g.is_empty]
    U = unary_union([g for _, _, g in op]); parts = list(getattr(U, "geoms", [U]))
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            d = parts[i].distance(parts[j])
            if d < .5 - 1e-4: fail(2, "web %.3f < 0.50 near %s" % (d, tuple(round(c, 2) for c in parts[i].centroid.coords[0])))
        d = EXT.distance(parts[i]); over = parts[i].difference(OL).area > 1e-4 or d < 1e-3
        if not over and d < .5 - 1e-4: fail(2, "opening-to-edge sliver %.3f near %s" % (d, tuple(round(c, 2) for c in parts[i].centroid.coords[0])))
    for k, n, g in op:
        if not k.startswith("pad ") or k.startswith("pad J1."): continue
        for k2, n2, g2, _ in cl:
            if n2 != n and g.buffer(-1e-3).intersects(g2): fail(2, "%s opening exposes %s %s" % (k, k2, n2))
# 3 stiffeners
pth = [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6, p.GetDrillSize().x / 1e6) for f in B.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
# vias under a stiffener are normal (tented, drilled before lamination); only component/ring PTHs need a hole
STF = []; HOLES = [Point(d.GetCenter().x / 1e6, d.GetCenter().y / 1e6).buffer(d.GetRadius() / 1e6, quad_segs=32) for d in B.GetDrawings() if d.GetLayer() == pcbnew.User_1 and d.GetClass() == "PCB_SHAPE" and d.GetShape() == pcbnew.SHAPE_T_CIRCLE]
for d in B.GetDrawings():
    if d.GetLayer() not in (pcbnew.User_1, pcbnew.User_2) or d.GetClass() != "PCB_SHAPE": continue
    if d.GetShape() != pcbnew.SHAPE_T_POLY: continue          # User.1 circles are the holes (convention, flex_gen.py)
    g = sp2shp(d.GetPolyShape())
    for h in HOLES:
        if g.contains(h): g = g.difference(h)
    STF.append(("FR4" if d.GetLayer() == pcbnew.User_1 else "PI", g))
x_tip = OL.bounds[0]; y_tip = j1.GetPosition().y / 1e6
TIPZ = box(x_tip - 1, y_tip - 3.26, x_tip + 3.0, y_tip + 3.26)
for nm, g in STF:
    for x, y, dr in pth:
        if g.intersects(Point(x, y).buffer(dr / 2 + .2 - 1e-3)): fail(3, "%s stiffener within 0.20 of the %.2f drill at %.2f,%.2f (hole < drill + 0.4)" % (nm, dr, x, y))
    out = g.difference(OL.buffer(-.2)); out = out.difference(TIPZ) if nm == "PI" else out
    if out.area > 1e-3: fail(3, "%s stiffener %.3f mm2 closer than 0.2 to the outline at %s" % (nm, out.area, tuple(round(c, 1) for c in out.centroid.coords[0])))
# 4 bend zones
bx = sorted(d.GetStart().x / 1e6 for d in B.GetDrawings() if d.GetLayer() == pcbnew.User_3)
assert len(bx) % 2 == 0 and bx, bx
for a, c in zip(bx[::2], bx[1::2]):
    z = box(a - 2, -1e3, c + 2, 1e3).intersection(OL)
    for k, n, g, _ in FC + BC:
        if (k == "via" or k.startswith("pad")) and g.intersects(z): fail(4, "%s %s in bend zone %.1f..%.1f" % (k, n, a, c))
    for k, n, g, _ in BC:
        if g.intersects(z): fail(4, "B.Cu %s %s in bend zone %.1f..%.1f" % (k, n, a, c))
    for nm, g in STF:
        if g.intersects(z): fail(4, "%s stiffener in bend zone %.1f..%.1f" % (nm, a, c))
# 5 J1 tip vs FH12-12S-0.5SH
for dx in [.05 + .05 * i for i in range(90)]:
    w = LineString([(x_tip + dx, y_tip - 10), (x_tip + dx, y_tip + 10)]).intersection(OL).length
    if dx <= 4.4 + 1e-6 and abs(w - 6.50) > .01: fail(5, "tip width %.3f at %.2f from the tip (6.50 +/- 0.01 to 4.4)" % (w, dx))
    if w > 6.57 + 1e-4: fail(5, "tip width %.3f at %.2f from the tip > FH12 slot 6.57 inside the first 4.5 mm" % (w, dx))
fp = sorted([(k, g) for k, n, g, _ in FC if k.startswith("pad J1.")], key=lambda r: r[1].bounds[1])
win = [g for k, n, g in [(k, n, g) for k, n, g, _ in items(pcbnew.F_Mask)] if g is not None and g.intersects(box(x_tip, y_tip - 3, x_tip + 1, y_tip + 3))]
if len(fp) != 12: fail(5, "%d fingers, need 12" % len(fp))
wx = max(g.bounds[2] for g in win) - x_tip if win else 0
if wx < 3.90: fail(5, "coverlay window ends %.3f from the tip (>= 3.90)" % wx)
if win and min(g.bounds[0] for g in win) > x_tip + 1e-3: fail(5, "window does not reach the tip")
for i, (k, g) in enumerate(fp):
    x0, y0, x1, y1 = g.bounds
    if abs((y1 - y0) - .35) > .005: fail(5, "%s width %.3f (0.35)" % (k, y1 - y0))
    if i and abs((y0 + y1) / 2 - sum(fp[i - 1][1].bounds[1::2]) / 2 - .5) > .005: fail(5, "%s pitch off 0.50" % k)
    if x0 - x_tip > .30: fail(5, "%s starts %.3f from the tip (<= 0.30)" % (k, x0 - x_tip))
    if x1 - x_tip < wx + .10: fail(5, "%s ends %.3f, < 0.10 under the coverlay" % (k, x1 - x_tip))
    if wx - (x0 - x_tip) < 3.50: fail(5, "%s exposed %.3f < 3.50" % (k, wx - (x0 - x_tip)))
# 6, 7 inside corners (closing test; slots narrower than 2 R are filled whole, so R_MIN is below the narrowest slot / 2)
EARZ = box(x_tip - 1, y_tip - 20, x_tip + 12, y_tip + 20)
for chk, r, zone, inside, amax in ((6, R_MIN, EARZ, False, 1.0), (6, R_SLOT, EARZ, False, 1e9), (7, R_TIP, EARZ, True, 1e9)):
    add = OL.buffer(r, quad_segs=64).buffer(-r, quad_segs=64).difference(OL)
    for g in getattr(add, "geoms", [add]):
        if g.area < 4e-3 or g.area > amax: continue      # < 4e-3: polygonisation noise; > amax: a whole slot filled at R_MIN, its end is checked at R_SLOT
        if g.intersects(zone) != inside: continue
        fail(chk, "inside corner sharper than R %.2f at %s (%.4f mm2)" % (r, tuple(round(c, 2) for c in g.centroid.coords[0]), g.area))
# 8 neck time at the README tolerance
import re, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "fan-study")); import neck_time
rd = open(os.path.join(HERE, "fab", "README.md")).read()
if PLANT == 9: rd = rd.replace("0.09 +0.015/-0.02 mm", "0.10 +0.02/-0.02 mm")
m = re.search(r"NK1-NK5[^\n]*?finished width ([0-9.]+) \+([0-9.]+)/-([0-9.]+) mm", rd)
nk = [f for f in B.GetFootprints() if f.GetReference().startswith("NK")]
if not m: fail(8, "no 'NK1-NK5 ... finished width W +a/-b mm' in fab/README.md")
elif len(nk) != 5: fail(8, "%d necks NK*, need 5" % len(nk))
else:
    w0, up, dn = map(float, m.groups()); wmax, wmin = w0 + up, w0 - dn
    art = {round(g.GetWidth() / 1e6, 3) for f in nk for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_Cu}
    if wmin < .0508 - 1e-6: fail(8, "neck lower limit %.3f below the 2 mil fab minimum" % wmin)
    for n, loop, I, t in neck_time.times(B, wmax, 3.3):
        if t > 100: fail(8, "%s opens in %.0f ms at %.3f mm (> 100 ms)" % (n, t, wmax))
    TIMES = "%.3f-%.3f mm (artwork %s): T4-T5 %.0f ms at the upper limit" % (wmin, wmax, sorted(art), neck_time.times(B, wmax, 3.3)[-1][3])
names = {1: "copper-to-outline", 2: "coverlay webs/openings", 3: "stiffener holes/inset", 4: "bend zones", 5: "J1 tip vs FH12", 6: "inside corners >= %.2f (slot ends %.2f)" % (R_MIN, R_SLOT), 7: "tip/ear corners >= %.2f" % R_TIP, 8: "neck time at README tolerance"}
for k in names: print("%-28s %s" % (names[k], "FAIL %d: %s" % (len(fails[k]), "; ".join(fails[k][:3])) if fails[k] else "ok"))
if "TIMES" in globals(): print("  neck " + TIMES)
sys.exit(1 if any(fails.values()) else 0)

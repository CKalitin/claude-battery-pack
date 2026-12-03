#!/usr/bin/env python3
"""flex_gen.py: sense flex as a KiCad board (flex.kicad_pcb). X = pack x (tail unrolled to the left), KiCad y = -pack y. F.Cu = the face that is UP on
the cell tops (contacts at J201, ring and NTC side); B.Cu = crossings and tabs only, none in the tail. /usr/bin/python3 (pcbnew + shapely)."""
import json, math, os
import pcbnew
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union, substring
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "flex.kicad_pcb")
OX, OY = 340.0, 100.0                                       # KiCad mm of (X 0, V 0)
MM = pcbnew.FromMM
P = lambda x, v: pcbnew.VECTOR2I(MM(OX + x), MM(OY - v))
tail = json.load(open(os.path.join(HERE, "tail.json")))
# ---- lanes: (net, width), top (+y) to bottom; offsets from the strip centre
L = [("CELL4", .5), ("CELL3", .5), ("CELL2", .5), ("CELL1", .5), ("CELL0", .5), ("GND6", .2), ("NTC1", .2), ("NTC2", .2), ("NTC3", .2), ("NTC4", .2), ("NTC5", .2), ("GND", .35)]
gaps = [.25, .25, .25, .25, .30, .30, .35, .35, .35, .35, .30]     # DFM m2 (2026-12-03): GND .35, last gap .30, stack shifted +0.025 so lanes and the 0.45 GND vias sit >= 0.3 from the 8 mm spine edge
tot = sum(w for _, w in L) + sum(gaps); off = {}; y = tot / 2
for k, (n, w) in enumerate(L):
    off[n] = y - w / 2 + .025; y -= w + (gaps[k] if k < 11 else 0)
W = dict(L)
assert tot <= 7.5, tot
# ---- geometry from tail.py, mirrored to X = -U - 135
import importlib.util, sys, types
src = open(os.path.join(HERE, "tail.py")).read().split("doc = ezdxf.new")[0].replace("import ezdxf\n", "")
ns = {}; exec(compile(src, "tail.py", "exec"), ns)
X = lambda u: -135.0 - u
cl = LineString([(X(u), v) for u, v in ns["cl"].coords])     # from (-135, 17) to the tip
m = lambda g: __import__("shapely.affinity", fromlist=["x"]).affine_transform(g, [-1, 0, 0, 1, -135.0, 0])
tail_out, stiff_tail = m(ns["outline"]), m(ns["stiff"])
UX = ns["ux"]; TIPX, NECK0, NECK1 = X(UX(ns["TIP"])), X(UX(-115)), X(UX(-112))
# ---- spine, tabs
SP_V, SP_X1 = 17.0, 120.0
TAPS = [("T1", "CELL0", "NTC1", -110.86, -26), ("T2", "CELL1", "NTC2", -73.91, 26), ("T3", "CELL2", "NTC3", 0.0, -26), ("T4", "CELL3", "NTC4", 73.91, 26), ("T5", "CELL4", "NTC5", 110.86, -31.0)]
DX, RU, TW = 7.0, 3.5, 4.0
TWT = {'T2': 2.0, 'T4': 2.0}      # short tabs: 2.0 mm legs, stiffener end 8.0 (tab_fe.py: 0.90 % at 0.72 mm, was 1.87 %)
FT = {t: dict(via=8.4, stiff=9.2, f=6.2) for t in ('T1', 'T2', 'T3', 'T4', 'T5')}
OFS = {t: ((.5, -.1, -.59) if t in TWT else (.9, -.2, -.9)) for t in FT}     # DFM m2: short-tab GND -.6 -> -.59 and .25 -> .20 wide (edge .69)
GW = {t: (.2 if t in TWT else .25) for t in FT}
CW = {t: (.38 if t in TWT else .5) for t in FT}                                  # DFM m2: short-tab C track .5 -> .38 so copper sits >= 0.3 from the 2.0 mm leg edge
tabs, ends, paths = [], [], {}
GDROP = {}
MIR = {'T5': -1}                  # T5 mirrored (MB-17: pack+ bar step at x 113..129): loop on the -x side, NTC/fuse on +x
def upath(xt, yt, m=1):
    s = 1 if yt > 0 else -1; DX_ = m * DX
    y0, yb = SP_V, (38.0 if s > 0 else -38.0)
    pts = [(xt + DX_, y0), (xt + DX_, yb)]
    pts += [(xt + DX_ / 2 + m * RU * math.cos(a), yb + s * RU * math.sin(a)) for a in [math.pi * k / 24 for k in range(25)]]
    return LineString(pts + [(xt, yt + s * 4.6)])
for t, c, n, xt, yt in TAPS:
    m = MIR.get(t, 1); p = upath(xt, yt, m); paths[t] = p
    tabs.append(p.buffer(TWT.get(t, TW) / 2, cap_style=2, join_style=1))
    if t in TWT: tabs.append(box(xt - 2, min(yt, yt + (1 if yt > 0 else -1) * FT[t]['stiff']), xt + 2, max(yt, yt + (1 if yt > 0 else -1) * FT[t]['stiff'])))
    sg = 1 if yt > 0 else -1
    ends.append(unary_union([Point(xt, yt).buffer(4.0), box(min(xt, xt - m * 9.0), yt - 3.0, max(xt, xt - m * 9.0), yt + 3.0), Polygon([(xt - m * 2, yt + sg * 6.0), (xt + m * 2, yt + sg * 6.0), (xt + m * 2, yt + sg * 2.0), (xt - m * 9, yt + sg * 2.0), (xt - m * 9, yt + sg * 3.0)])]))
spine = box(-135.5, SP_V - 4, SP_X1, SP_V + 4)
outline = unary_union([tail_out, spine] + tabs + ends).buffer(.4).buffer(-1.2).buffer(.8)
tip = box(TIPX, 24.5 - 3.25, TIPX + 1.0, 24.5 + 3.25)
outline = unary_union([outline, tip.intersection(tail_out)]).buffer(0)
assert outline.geom_type == "Polygon" and not outline.interiors, (outline.geom_type, len(getattr(outline, "interiors", [])))
OUTLINE_PRE_FILLET = outline
_add = outline.buffer(1.0, quad_segs=64).buffer(-1.0, quad_segs=64).difference(outline)
FILLETS = [g for g in getattr(_add, "geoms", [_add]) if g.area > 2e-3 and max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) <= 1.05 and g.bounds[0] > TIPX + 12]
outline = unary_union([outline] + [g.buffer(.002) for g in FILLETS]).buffer(0)
_add = outline.buffer(.95, quad_segs=64).buffer(-.95, quad_segs=64).difference(outline)
FILLETS += [g for g in getattr(_add, "geoms", [_add]) if g.area > 2e-3 and max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) <= 1.05 and g.bounds[0] > TIPX + 12]
outline = unary_union([outline] + [g.buffer(.002) for g in FILLETS]).buffer(0)    # DFM m1: R 1.0 at every concave corner except slot ends (they ARE the slot) and the J201 tip/ear (FH12 mouth)
assert outline.geom_type == "Polygon" and not outline.interiors
# ---- board
b = pcbnew.NewBoard(OUT); b.SetCopperLayerCount(2); ds = b.GetDesignSettings(); ds.SetBoardThickness(MM(.2))
ds.m_TrackMinWidth = MM(.1); ds.m_MinClearance = MM(.15); ds.m_CopperEdgeClearance = MM(.25); ds.m_HoleClearance = MM(.2); ds.m_ViasMinSize = MM(.45); ds.m_ViasMinAnnularWidth = MM(.1); ds.m_MinThroughDrill = MM(.2); ds.m_HoleToHoleMin = MM(.25); ds.m_SolderMaskMinWidth = 0
nc = ds.m_NetSettings.GetDefaultNetclass(); nc.SetClearance(MM(.15)); nc.SetTrackWidth(MM(.2)); nc.SetViaDiameter(MM(.45)); nc.SetViaDrill(MM(.2))
nets = {}
for n in ["CELL%d" % k for k in range(5)] + ["CELL%dR" % k for k in range(5)] + ["CELL%dN" % k for k in range(5)] + ["NTC%d" % k for k in range(1, 6)] + ["GND"]:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
N = lambda n: nets["GND" if n == "GND6" else n]
def poly_edge(g):
    co = list(g.exterior.coords)
    for a, c in zip(co, co[1:]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(.05)); s.SetStart(P(*a)); s.SetEnd(P(*c)); b.Add(s)
outline_s = outline.simplify(.01); poly_edge(outline_s)
def gpoly(g, layer):
    for q in (g.geoms if hasattr(g, "geoms") else [g]):
        sp = pcbnew.SHAPE_POLY_SET(); ch = pcbnew.SHAPE_LINE_CHAIN()
        for c in q.exterior.coords[:-1]: ch.Append(P(*c))
        ch.SetClosed(True); sp.AddOutline(ch)
        for h in q.interiors:
            hc = pcbnew.SHAPE_LINE_CHAIN()
            for c in h.coords[:-1]: hc.Append(P(*c))
            hc.SetClosed(True); sp.AddHole(hc)
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetLayer(layer); s.SetFilled(False); s.SetWidth(MM(.1)); s.SetPolyShape(sp); b.Add(s)
INSET = outline.buffer(-.22)                                                   # DFM m4: stiffener edges >= 0.2 inside the outline
TIPZ = box(TIPX - 1, 24.5 - 3.25, TIPX + 3.0, 24.5 + 3.25)                      # ...except the PI over the J201 tip: flush, cut with the outline
def trk(net, w, pts, layer):
    for a, c in zip(pts, pts[1:]):
        if math.dist(a, c) < 1e-6: continue
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(N(net)); b.Add(t)
def via(net, x, v):
    q = pcbnew.PCB_VIA(b); q.SetPosition(P(x, v)); q.SetWidth(MM(.45)); q.SetDrill(MM(.2)); q.SetNet(N(net)); b.Add(q)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
def offs(line, d):                                           # positive d = left of travel
    r = line.offset_curve(d, join_style=1, quad_segs=24); return list(r.coords)
# ---- tail lanes: travel is -x, so +y (top) is to the right of travel
end_u = cl.length; s_n0 = cl.project(Point(NECK0, 24.5))
body = substring(cl, 0, s_n0)
LT = [(n, {.5: .85}.get(w, w)) for n, w in L]; gt = [.25] * 11; tt_ = sum(w for _, w in LT) + sum(gt); offT = {}; y = tt_ / 2      # tail lanes: 0.85 mm taps in the 9.25 mm strip (no via here, so 0.25 gaps)
for k, (n, w) in enumerate(LT):
    offT[n] = y - w / 2; y -= w + (gt[k] if k < 11 else 0)
WTAIL = dict(LT); print("tail lanes total", round(tt_, 2)); S_TAP = 3.0, 26.0   # taper from spine to tail offsets over s 3..26 (from u = 0)
def lane_pts(line, n, s_end):
    out = []; s = 0.0
    while s < s_end:
        f = min(1, max(0, (s - S_TAP[0]) / (S_TAP[1] - S_TAP[0]))); f = f * f * (3 - 2 * f); o = off[n] + (offT[n] - off[n]) * f
        p = line.interpolate(s); q = line.interpolate(min(s + .05, line.length)); r = line.interpolate(max(s - .05, 0)); dx, dy = q.x - r.x, q.y - r.y; L_ = math.hypot(dx, dy)
        out.append((p.x - o * (-dy) / L_ * -1, p.y - o * dx / L_ * -1, f)); s += .5
    return out
for k, (n, w) in enumerate(L):
    pts = lane_pts(body, n, s_n0)
    o0 = [(p[0], p[1]) for p in pts]
    if abs(o0[0][1] - (17.0 + off[n])) > .3: o0 = [(2 * body.interpolate(i * .5).x - a, 2 * body.interpolate(i * .5).y - b_) for i, (a, b_) in enumerate(o0)]
    vf = 24.5 + 2.75 - .5 * k
    i0 = 0
    while i0 < len(o0) - 1:                                  # widths change along the taper: short runs
        j = i0 + 1; f = pts[i0][2]
        while j < len(o0) - 1 and abs(pts[j][2] - f) < .06: j += 1
        trk(n, round(w + (WTAIL[n] - w) * (pts[i0][2] + pts[j][2]) / 2, 3), o0[i0:j + 1], F); i0 = j
    wt = min(w, .30)
    trk(n, wt, [o0[-1], (NECK1, vf)], F); trk(n, wt, [(NECK1, vf), (TIPX + 3.8, vf)], F)
    f = pcbnew.FOOTPRINT(b) if k == 0 else f
# ---- J201 fingers: one footprint with 12 pads on F.Cu, coverlay open 3.8 mm from the tip
f = pcbnew.FOOTPRINT(b); f.SetReference("J1"); f.SetValue("FH12-12S-0.5SH tail"); f.SetPosition(P(TIPX, 24.5)); f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
for k, (n, w) in enumerate(L):
    p = pcbnew.PAD(f); p.SetNumber(str(k + 1)); p.SetAttribute(pcbnew.PAD_ATTRIB_CONN); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetSize(pcbnew.VECTOR2I(MM(4.0), MM(.35)))
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); p.SetLayerSet(ls); p.SetPosition(P(TIPX + 2.25, 24.5 + 2.75 - .5 * k)); p.SetNet(N(n)); f.Add(p)
f.Reference().SetLayer(pcbnew.F_Fab); f.Value().SetLayer(pcbnew.F_Fab); b.Add(f)
J1_WIN = 3.95                                                               # DFM m3: one straight coverlay edge 3.95 mm from the tip
# one coverlay window over all fingers (no web between 0.5 mm fingers), part of J1, mask bridging allowed there
f.SetAllowSolderMaskBridges(True)
q = pcbnew.PCB_SHAPE(f); q.SetShape(pcbnew.SHAPE_T_RECT); q.SetLayer(pcbnew.F_Mask); q.SetFilled(True); q.SetWidth(0); q.SetStart(P(TIPX - .2, 24.5 - 3.25)); q.SetEnd(P(TIPX + J1_WIN, 24.5 + 3.25)); f.Add(q)
# ---- spine lanes to their drops, tabs
for t, c, n, xt, yt in TAPS:
    s = 1 if yt > 0 else -1; p = paths[t]; m = MIR.get(t, 1)
    # offsets along the tab path: left of travel positive; NTC/GND end on the -x side
    q = {c: OFS[t][0] * s * m, n: OFS[t][1] * s * m, "GND": OFS[t][2] * s * m}; fv, fc = FT[t]['via'], FT[t]['f']
    drop = {}
    for net, d in q.items():
        pts = offs(p, d)
        if math.dist(pts[0], (xt + m * DX, SP_V)) > 3: pts = pts[::-1]
        if net == 'GND' and t in TWT: pts[-1] = (pts[-1][0], yt + s * 5.0)
        x0 = pts[0][0]; lane = SP_V + off["GND" if net == "GND" else net]
        drop[net] = x0
        if net == 'GND': GDROP[t] = x0
        via(net, x0, lane); trk(net, CW[t] if net == c else .2 if net == n else GW[t], [(x0, lane)] + (pts[1:-1] if net == c else pts[1:]), B)
        drop[net + "e"] = pts[-1]
        if net == c:
            ex = pts[-1][0]
            trk(net, CW[t], [pts[-2], (ex, yt + s * fv)], B)
            via(net, ex, yt + s * fv)                                           # B.Cu -> F.Cu over the stiffener, then the rated chip fuse (no fusible neck; Chris 2026-12-01)
            trk(net, .5, [(ex, yt + s * fv), (ex, yt + s * (fc + .83))], F); trk(net + "R", .8, [(ex, yt + s * (fc - .82)), (ex, yt + s * 3.0)], F)
            fu = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Fuse.pretty", "Fuse_0603_1608Metric"); fu.SetReference("F" + t[1]); fu.SetValue("MFU0603FF00500P500"); fu.SetPosition(P(ex, yt + s * fc)); fu.SetOrientationDegrees(90); b.Add(fu)
            for p_ in fu.Pads():
                near_ring = abs(OY - p_.GetPosition().y / 1e6 - yt) < fc
                p_.SetNet(N(net + "R" if near_ring else net))
            sg = 1 if ex > xt else -1; nx = xt + sg * (1.45 if t in TWT else 1.55)      # outer edge of the tab, beyond the fuse: no B.Cu under it
            trk(net + "R", .3, [(nx, yt + s * 3.0), (nx, yt + s * 4.0)], F); trk(net, .3, [(nx, yt + s * 7.2), (nx, yt + s * 7.6), (ex, yt + s * 8.4)], F)
            nk = pcbnew.FOOTPRINT(b); nk.SetReference("NK" + t[1]); nk.SetValue("fusible neck 0.10 x 3.0, net tie"); nk.SetPosition(P(nx, yt + s * 5.6)); nk.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); nk.Reference().SetLayer(pcbnew.F_Fab); nk.Value().SetLayer(pcbnew.F_Fab)
            for num, yy, nn in (("1", 4.0, net + "R"), ("2", 7.2, net)):
                pa = pcbnew.PAD(nk); pa.SetNumber(num); pa.SetAttribute(pcbnew.PAD_ATTRIB_SMD); pa.SetShape(pcbnew.PAD_SHAPE_RECT); pa.SetSize(pcbnew.VECTOR2I(MM(.3), MM(.2))); lsj = pcbnew.LSET(); lsj.AddLayer(pcbnew.F_Cu); pa.SetLayerSet(lsj); pa.SetPosition(P(nx, yt + s * yy)); pa.SetNet(N(nn)); nk.Add(pa)
            ln = pcbnew.PCB_SHAPE(nk); ln.SetShape(pcbnew.SHAPE_T_SEGMENT); ln.SetLayer(pcbnew.F_Cu); ln.SetWidth(MM(.10)); ln.SetStart(P(nx, yt + s * 4.0)); ln.SetEnd(P(nx, yt + s * 7.2)); nk.Add(ln); nk.AddNetTiePadGroup("1,2"); b.Add(nk)
            fu.Reference().SetLayer(pcbnew.F_Fab); fu.Value().SetLayer(pcbnew.F_Fab)
    # lanes
    for net in (c, n): trk(net, W[net], [(-135.0, SP_V + off[net]), (drop[net], SP_V + off[net])], F)
    # NTC 0603 at (xt - 6.4, yt)
    g = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Resistor_SMD.pretty", "R_0603_1608Metric"); g.SetReference("TH" + t[1]); g.SetValue("NCU18XH103F6SRB"); g.SetPosition(P(xt - m * 6.4, yt)); g.SetOrientationDegrees(90)
    b.Add(g); pads = {p_.GetNumber(): p_ for p_ in g.Pads()}
    for p_ in g.Pads(): p_.SetLocalSolderMaskMargin(MM(.1))                    # DFM m3: NTC coverlay opening +0.1 per side
    up, dn = sorted(g.Pads(), key=lambda p_: p_.GetPosition().y)     # up = smaller KiCad y
    a_, b_ = (up, dn)
    near = {"N": up if s > 0 else dn, "G": dn if s > 0 else up}
    near["N"].SetNet(N(n)); near["G"].SetNet(N("GND"))
    pn = (near["N"].GetPosition().x / 1e6 - OX, OY - near["N"].GetPosition().y / 1e6); pg = (near["G"].GetPosition().x / 1e6 - OX, OY - near["G"].GetPosition().y / 1e6)
    vn, vg = (xt - m * 4.75, pn[1]), (xt - m * 8.2, pg[1])
    en, eg = drop[n + "e"], drop["GNDe"]
    via(n, *vn); via("GND", *vg); trk(n, .2, [vn, pn], F); trk("GND", .25, [vg, pg], F)
    trk(n, .2, [en, (en[0], yt + s * 4.5), (xt - m * 4.75, yt + s * 2.35), (xt - m * 4.75, vn[1]), vn], B)
    trk("GND", .25, [eg, (eg[0], yt + s * (5.0 if t in TWT else 4.7)), (xt - m * 8.2, yt + s * 2.3), vg], B)
    # ring: PTH 3.4, pad 7 on both layers
    r = pcbnew.FOOTPRINT(b); r.SetReference(t); r.SetValue("M3 ring"); r.SetPosition(P(xt, yt)); r.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    pd = pcbnew.PAD(r); pd.SetNumber("1"); pd.SetAttribute(pcbnew.PAD_ATTRIB_PTH); pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE); pd.SetSize(pcbnew.VECTOR2I(MM(7), MM(7))); pd.SetDrillSize(pcbnew.VECTOR2I(MM(3.4), MM(3.4)))
    ls = pcbnew.LSET(); [ls.AddLayer(l) for l in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.F_Mask)]; pd.SetLayerSet(ls); pd.SetPosition(P(xt, yt)); pd.SetNet(N(c + "R")); pd.SetLocalSolderMaskMargin(MM(-.05)); r.Add(pd); r.Reference().SetLayer(pcbnew.F_Fab); r.Value().SetLayer(pcbnew.F_Fab); b.Add(r)   # ring coverlay opening 6.9: >= 0.5 coverlay to the R 4 edge
# GND lanes the whole spine; G6 tied to GND at the start of the spine on B.Cu
xe = paths["T5"].coords[0][0] + .9
GND_END = max(GDROP.values())                                                 # last GND drop (T5 is mirrored, so not its loop start + 0.9)
trk("GND", W["GND"], [(-135.0, SP_V + off["GND"]), (GND_END, SP_V + off["GND"])], F)
trk("GND6", W["GND6"], [(-135.0, SP_V + off["GND6"]), (-128.0, SP_V + off["GND6"])], F)
via("GND", -128.0, SP_V + off["GND6"]); via("GND", -128.0, SP_V + off["GND"]); trk("GND", .3, [(-128.0, SP_V + off["GND6"]), (-128.0, SP_V + off["GND"])], B)
# ---- stiffeners (User.1 = FR4 rings, User.2 = PI patches)
for t, c, n, xt, yt in TAPS:
    m = MIR.get(t, 1)
    gpoly(unary_union([Point(xt, yt).buffer(3.9), box(min(xt, xt - m * 8.8), yt - 2.8, max(xt, xt - m * 8.8), yt + 2.8), box(xt - 2, min(yt, yt + (1 if yt > 0 else -1) * FT[t]['stiff']), xt + 2, max(yt, yt + (1 if yt > 0 else -1) * FT[t]['stiff']))]).intersection(INSET), pcbnew.User_1)
    h = pcbnew.PCB_SHAPE(b); h.SetShape(pcbnew.SHAPE_T_CIRCLE); h.SetLayer(pcbnew.User_1); h.SetFilled(False); h.SetWidth(MM(.1)); h.SetCenter(P(xt, yt)); h.SetEnd(P(xt + 1.9, yt)); b.Add(h)   # MAJ-2 / adversarial B4: 3.8 hole (3.4 PTH + 0.2 radial for stiffener registration) in the FR4 at the ring PTH (KiCad polys keep no holes: a User.1 circle inside a User.1 outline is a hole)
    gpoly(box(xt + m * DX - 2.5, 13.2, xt + m * DX + 2.5, 20.8).intersection(INSET), pcbnew.User_2)
gpoly(unary_union([stiff_tail.intersection(INSET), stiff_tail.intersection(TIPZ)]), pcbnew.User_2); gpoly(box(-130, 13.2, -126, 20.8).intersection(INSET), pcbnew.User_2)
for u in (ns["U1"], ns["U2"], ns["U3"], ns["U4"]):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.User_3); s.SetWidth(MM(.1)); s.SetStart(P(X(u), 56)); s.SetEnd(P(X(u), 69)); b.Add(s)
def silk(t, x, v, ang=0, h=1.1):
    q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetLayer(pcbnew.F_SilkS); q.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h))); q.SetTextThickness(MM(h * .15)); q.SetTextAngleDegrees(ang); q.SetPosition(P(x, v)); b.Add(q)
# ---- assembly labels (F.Cu = UP face): each tab says its tap and cell, the tail says where it goes
for t, c, n, xt, yt in TAPS: silk("%s %s%s" % (t, c, " PACK-" if t == "T1" else " PACK+" if t == "T5" else ""), xt + MIR.get(t, 1) * 7.0, (9.0 if yt > 0 else -8.0) if yt < 0 else 31.5, 90, 1.0)
silk("PIN 1  CELL4", -250.0, 65.4, 0, 1.0); silk("J201 END   THIS SIDE FACES THE BOARD", -250.0, 62.5, 0, 1.0); silk("PIN 12  GND", -250.0, 59.6, 0, 1.0)   # printed on the contact face; lanes run CELL4 (top, +y) to GND (bottom)
for t, c, n, xt, yt in TAPS:                                                     # CUT mark: printed beside the neck, on the fuse side of the tab
    s_ = 1 if yt > 0 else -1; silk("CUT", xt - MIR.get(t, 1) * 1.0, yt + s_ * 6.4, 90, .8)
pcbnew.SaveBoard(OUT, b)
print("lanes total", round(tot, 2), "outline area", round(outline.area), "bbox", [round(v, 1) for v in outline.bounds], "outline vertices", len(outline_s.exterior.coords))

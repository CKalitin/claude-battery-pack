#!/usr/bin/env python3
"""Front LED board -> led.kicad_pcb. /usr/bin/python3 led_gen.py
Front view = F.Cu: X = pack y + 80 + 50, Y = 300.9 - pack z + 50. Geometry from cad/tower17.py (front grid, text mask, notches)."""
import heapq, math, os, sys, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "led.kicad_pcb"); FP = "/usr/share/kicad/footprints/"
MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y)); P = lambda y, z: V(y + 130.0, 350.9 - z)
# ---------- grid (tower17)
PT = 124.5 / 16; COLS, ROWS = 21, 34; G0 = -(COLS - 1) / 2 * PT; node = lambda k, j: (G0 + j * PT, 40.0 + k * PT)
FONT = {"W": ["10001", "10001", "10101", "10101", "01010"], "E": ["111", "100", "111", "100", "111"], "I": ["111", "010", "010", "010", "111"], "L": ["100", "100", "100", "100", "111"], "N": ["1001", "1101", "1011", "1001", "1001"]}
def mask():
    L = []
    for s in ("WE", "WILL", "WIN"):
        rows = [""] * 5
        for i, ch in enumerate(s):
            for r in range(5): rows[r] += ("0" if i else "") + FONT[ch][r]
        L.append(rows)
    th = 5 * len(L) + len(L) - 1; top = (ROWS - th) // 2 + th - 1; m = set()
    for li, bm in enumerate(L):
        c0 = (COLS - len(bm[0])) // 2
        m |= {(top - (li * 6 + r), c0 + c) for r in range(5) for c in range(len(bm[0])) if bm[r][c] == "1"}
    return m
SK = {(0, 0), (0, 20), (0, 10), (19, 0), (19, 20)} | mask()
LIT = {(k, j) for k in range(ROWS) for j in range(COLS) if (k, j) not in SK and (k + j) % 2 == 0}
DROP = {(32, 1)} | {(0, 1), (0, 9), (0, 11), (0, 19), (1, 10), (18, 1), (18, 19), (20, 1), (20, 19)}   # header pad; the nine that tower17 drops at the notches (main-battery)
AIR = [(k, j) for k in range(ROWS) for j in range(COLS) if (k, j) not in SK and (k + j) % 2 == 1 and (k, j) not in DROP and abs(node(k, j)[0]) + 4 <= 80]
assert len(LIT) == 309 and len(AIR) == 267, (len(LIT), len(AIR))
AIR = []                                                       # no air holes (Chris 2026-12-01, MB-13)
RODS = [(y, z) for y in (-72.0, 72.0) for z in (51.3, 142.3)]; ROD_R = 7.0   # steel rod ends 3.0 mm behind the board (main-battery): no B.Cu copper within 7.0, no via within 7.3
STAND = [(s * 6 * PT, 40 + k * PT) for s in (-1, 1) for k in (8, 16)]
HY, HZ = -57.4 - 2 * PT, 289.9                                 # y -72.96: clear of the GV14 (main-battery)
# ---------- chain: zigzag over row pairs, top to bottom
CHAIN = []
for p in range(ROWS // 2):
    a = 33 - 2 * p; seq = sorted([n for n in LIT if n[0] in (a, a - 1)], key=lambda n: (n[1], -n[0])); CHAIN += seq if p % 2 == 0 else seq[::-1]
_i = CHAIN.index((20, 20)); assert CHAIN[_i - 1:_i + 3] == [(21, 19), (20, 20), (18, 20), (19, 19)], CHAIN[_i - 2:_i + 4]
CHAIN[_i - 1:_i + 3] = [(20, 20), (21, 19), (19, 19), (18, 20)]      # the direct hop would have to pass behind the shell-screw notch
assert len(CHAIN) == 309 and len(set(CHAIN)) == 309
b = pcbnew.NewBoard(OUT); ds = b.GetDesignSettings(); b.SetCopperLayerCount(2); ds.SetBoardThickness(MM(1.6)); ds.m_TrackMinWidth = MM(.2); ds.m_MinClearance = MM(.2); ds.m_CopperEdgeClearance = MM(.4); ds.m_ViasMinSize = MM(.5); ds.m_MinThroughDrill = MM(.3); ds.m_HoleToHoleMin = MM(.25); ds.m_HoleClearance = MM(.25)
F, B = pcbnew.F_Cu, pcbnew.B_Cu; nets = {}
def net(n):
    if n not in nets: nets[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(nets[n])
    return nets[n]
G, V5, GIN = net("GND"), net("+5V"), net("GND_IN")
def trk(n, w, pts, l=F):
    for p, q in zip(pts[:-1], pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*p)); t.SetEnd(P(*q)); t.SetWidth(MM(w)); t.SetLayer(l); t.SetNet(n); b.Add(t)
def rod_hit(p, r=None): return any((p[0] - y) ** 2 + (p[1] - z) ** 2 < (r or ROD_R + .3) ** 2 for y, z in RODS)
_defer = []; FORCE = {(-77.16, 53.96): (-73.4, 59.6)}
def via(n, p, d=.6, h=.3):
    if rod_hit(p): _defer.append((n, p)); return
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(*p)); v.SetWidth(MM(d)); v.SetDrill(MM(h)); v.SetNet(n); b.Add(v)
def place_deferred():
    """vias that fell inside a rod circle: shortest straight F.Cu stub to a clear spot outside it, checked against every pad, track and via on F.Cu"""
    import shapely as sh
    for n, p in _defer:
        c = min(RODS, key=lambda q: math.dist(q, p)); other, near = [], []
        for f in b.GetFootprints():
            for q in f.Pads():
                if q.IsOnLayer(F) and q.GetNetCode() != n.GetNetCode():
                    bb = q.GetBoundingBox(); other.append(sh.box(bb.GetLeft() / 1e6 - 130, 350.9 - bb.GetBottom() / 1e6, bb.GetRight() / 1e6 - 130, 350.9 - bb.GetTop() / 1e6))
                    if q.GetNetname().startswith(("D", "/D")): near.append(other[-1])
        for t in b.GetTracks():
            if t.GetNetCode() != n.GetNetCode() and t.GetLayer() == F and t.GetClass() == "PCB_TRACK":
                a_, e_ = t.GetStart(), t.GetEnd(); other.append(sh.LineString([(a_.x / 1e6 - 130, 350.9 - a_.y / 1e6), (e_.x / 1e6 - 130, 350.9 - e_.y / 1e6)]).buffer(t.GetWidth() / 2e6))
        vs = [(v.GetPosition().x / 1e6 - 130, 350.9 - v.GetPosition().y / 1e6) for v in b.GetTracks() if v.GetClass() == "PCB_VIA"]
        dl = {}
        for f in b.GetFootprints():
            for q in f.Pads():
                if q.GetNetname().startswith(('D', '/D')) and q.GetNetname() not in ('DATA_IN', '/DATA_IN', 'DOUT_END'): dl.setdefault(q.GetNetname(), []).append((q.GetPosition().x / 1e6 - 130, 350.9 - q.GetPosition().y / 1e6))
        LINES = sh.union_all([sh.LineString(v) for v in dl.values() if len(v) == 2])
        U = sh.union_all(other); N2 = sh.union_all(near) if near else None; best = None
        for r in (ROD_R + .55, ROD_R + 1.0, ROD_R + 1.6, ROD_R + 2.4):
            for k in range(72):
                t = k * math.pi / 36; q = (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
                if abs(q[0]) > 78.4 or q[1] < 37.8 or any(math.dist(q, w) < .95 for w in vs) or U.distance(sh.Point(q)) < .3 + .25: continue
                st = sh.LineString([p, q]).buffer(.15)
                if U.distance(st) < .25: continue
                cost = math.dist(p, q) + (0 if N2 is None or N2.distance(sh.Point(q)) > 1.6 else 3) + (8 if LINES.distance(st) < .5 else 0)
                if best is None or cost < best[0]: best = (cost, q)
        if math.dist(p, (78.46, 53.96)) < .1:                 # two-segment stub, checked against every foreign copper (a straight one crossed LED271's +5 V)
            best = None
            for r in (ROD_R + .55, ROD_R + 1.0, ROD_R + 1.6, ROD_R + 2.4, ROD_R + 3.2):
                for k in range(72):
                    t = k * math.pi / 36; q = (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
                    if abs(q[0]) > 76.6 or q[1] < 50.5 or any(math.dist(q, w) < .95 for w in vs) or U.distance(sh.Point(q)) < .55: continue
                    for wx in [p[0] + .6 * i for i in range(-10, 11)]:
                        for wz in [p[1] + .6 * i for i in range(-10, 11)]:
                            if abs(wx) > 78.6: continue
                            st = sh.LineString([p, (wx, wz), q]).buffer(.15)
                            cost = math.dist(p, (wx, wz)) + math.dist((wx, wz), q) + (6 if LINES.distance(st) < .5 else 0)
                            if (best is None or cost < best[0]) and U.distance(st) >= .25: best = (cost, q, (wx, wz))
            if best: trk(n, .3, [p, best[2], best[1]]); v = pcbnew.PCB_VIA(b); v.SetPosition(P(*best[1])); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(n); b.Add(v); print("rod via 2seg", best); continue
            raise SystemExit("no 2-segment stub")
        if FORCE.get((round(p[0], 2), round(p[1], 2))): best = (0, FORCE[(round(p[0], 2), round(p[1], 2))])
        if best is None: raise SystemExit("no place for a via near a rod: %s %s" % (n.GetNetname(), p))
        trk(n, .3, [p, best[1]]); v = pcbnew.PCB_VIA(b); v.SetPosition(P(*best[1])); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(n); b.Add(v); print("rod via", n.GetNetname(), [round(x, 2) for x in p], "->", [round(x, 2) for x in best[1]], "stub", round(math.dist(p, best[1]), 2))
# ---------- outline + notches (tower17 _front_panel, half width 80)
def line(p, q, l=pcbnew.Edge_Cuts, w=.05):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(l); s.SetWidth(MM(w)); s.SetStart(P(*p)); s.SetEnd(P(*q)); b.Add(s)
te = abs(G0) - 5.0 - .4; zm = node(19, 0)[1]; Z0, Z1 = 36.0, 40 + 33 * PT + 6.6 - .118 * 25.4 / 2 - 1.0; n0 = 40 + 5.4
half = [(5.4, Z0), (te, Z0), (te, n0), (80, n0), (80, zm - 5.4), (te, zm - 5.4), (te, zm + 5.4), (80, zm + 5.4), (80, Z1)]
poly = [(5.4, n0)] + half + [(-y, z) for y, z in half[::-1]] + [(-5.4, n0)]
from shapely.geometry import Polygon as _Pg, Point as _Pt
_out = _Pg(poly); CUT = [n for n in AIR if not _out.buffer(-3.0).contains(_Pt(*node(*n)))]; AIR = [n for n in AIR if n not in CUT]
for n in CUT: _out = _out.difference(_Pt(*node(*n)).buffer(3.0, quad_segs=24))
_ext = list(_out.exterior.coords)[:-1]; assert _out.geom_type == "Polygon" and not _out.interiors, (_out.geom_type, len(_out.interiors))
for p, q in zip(_ext, _ext[1:] + _ext[:1]): line(p, q)
SMALL = {n for n in AIR if _out.exterior.distance(_Pt(*node(*n))) - 3.0 < 1.0}; print("holes merged into the outline", CUT, "holes 4.6 mm", sorted(SMALL)); poly = _ext
def npth(y, z, d, ref):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetPosition(P(y, z)); p = pcbnew.PAD(f); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(d, d)); p.SetDrillSize(V(d, d)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(P(y, z)); f.Add(p)
    f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
for i, n in enumerate(AIR): npth(*node(*n), 4.6 if n in SMALL else 6.0, "A%d" % i)
for i, (y, z) in enumerate(STAND): npth(y, z, 3.4, "H%d" % (i + 1))
# ---------- parts
def led(ref, y, z, nin, nout, rs=1):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue("SK6805-EC20"); f.SetFPID(pcbnew.LIB_ID("led", "IN-PI20TAT")); f.SetPosition(P(y, z)); f.SetAttributes(pcbnew.FP_SMD)
    for num, dx, dz, n in (("1", .65, -.6, V5), ("2", .65, .6, nout), ("3", -.65, .6, G), ("4", -.65, -.6, nin)):
        p = pcbnew.PAD(f); p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetSize(V(.8, .7)); p.SetLayerSet(pcbnew.PAD.SMDMask()); p.SetPosition(P(y + dx, z + dz)); p.SetNet(n); f.Add(p)
    for l, hw in ((pcbnew.F_SilkS, .12),):                               # pin-1 (VDD) dot, also in led.pretty
        q = pcbnew.PCB_SHAPE(f); q.SetShape(pcbnew.SHAPE_T_CIRCLE); q.SetLayer(l); q.SetFilled(True); q.SetWidth(MM(.0)); q.SetStart(P(y + 1.45, z - .6)); q.SetEnd(P(y + 1.45 + hw, z - .6)); f.Add(q)
    for l, h, w in ((pcbnew.F_CrtYd, 1.25, .05), (pcbnew.F_Fab, 1.0, .1)):
        s = pcbnew.PCB_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(l); s.SetWidth(MM(w)); s.SetStart(P(y - h, z + h)); s.SetEnd(P(y + h, z - h)); f.Add(s)
    f.Reference().SetLayer(pcbnew.F_Fab); f.Reference().SetTextSize(V(.5, .5)); f.Reference().SetTextThickness(MM(.08)); f.Value().SetVisible(False); b.Add(f)
    if rs < 0: f.SetOrientationDegrees(180)
def lib(l, n, ref, val, y, z, ang, netmap, back=False):
    f = pcbnew.FootprintLoad(FP + l + ".pretty", n); f.SetReference(ref); f.SetValue(val); f.SetFPID(pcbnew.LIB_ID(l, n)); b.Add(f); f.SetPosition(P(y, z)); f.SetOrientationDegrees(ang)
    if back: f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for p in f.Pads():
        if p.GetNumber() in netmap: p.SetNet(netmap[p.GetNumber()])
    f.Value().SetVisible(False); f.Reference().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab); f.Reference().SetTextSize(V(.5, .5)); f.Reference().SetTextThickness(MM(.08)); return f
D = [net("D%d" % (i + 1)) for i in range(310)]                     # D[i] = input of pixel i
CAPFLIP = {(20, 0), (18, 20), (31, 1), (1, 1), (1, 19), (1, 11), (30, 0)} | {(0, j) for j in range(2, 20, 2)}
VSHIFT = {(19, 19): -.9, (30, 0): 3.75}                                        # GND vias moved into the B.Cu pour beside the right notch             # cap on the far side: shell-screw notches, header pin
for i, n in enumerate(CHAIN):
    y, z = node(*n); last = i == 308; s = -1 if n == (20, 20) else 1 if ((33 - n[0]) // 2) % 2 == 0 else -1   # right-to-left row pairs: pixel turned 180 deg
    led("LED%d" % (i + 1), y, z, D[i], net("DOUT_END") if last else D[i + 1], s)
    if n == (32, 0):                                               # C1 away from the header pins; its GND stays above the GND_IN pour
        lib("Capacitor_SMD", "C_0603_1608Metric", "C%d" % (i + 1), "100n", y - .5, z - 3.5, 90, {"1": V5, "2": G})
        trk(G, .3, [(y - .65, z + .6), (y - .65, z + 1.6)]); via(G, (y - .65, z + 1.6)); trk(G, .3, [(y - .5, z - 2.725), (y - .5, z - 1.6)]); via(G, (y - .5, z - 1.6))
        trk(V5, .3, [(y + .65, z - .6), (y + .65, z - 3.6), (y - .5, z - 4.275)]); continue
    if n == (18, 0):                                               # no room above (notch) or below (edge): cap on the board side of the pixel
        lib("Capacitor_SMD", "C_0603_1608Metric", "C%d" % (i + 1), "100n", y + 2.25, z, 270, {"1": V5, "2": G})
        trk(V5, .2, [(y - .65, z + .6), (y - .65, z + 1.25), (y + 2.25, z + 1.25), (y + 2.25, z + .775)]); trk(G, .3, [(y + 2.25, z - .775), (y + 2.25, z - 1.9)]); via(G, (y + 2.25, z - 1.9)); trk(G, .3, [(y + .65, z - .6), (y + .65, z - 1.6)]); via(G, (y + .65, z - 1.6)); trk(V5, .3, [(y + 2.25, z + .775), (y + 3.5, z + .775), (y + 4.1, z - .5)]); continue
    fl = n in CAPFLIP; cz = z + s * (2.3 if fl else -2.1)
    lib("Capacitor_SMD", "C_0603_1608Metric", "C%d" % (i + 1), "100n", y, cz, 180 if s > 0 else 0, {"1": V5, "2": G})
    if n == (1, 9): trk(V5, .25, [(y + .65, z - .6), (y + 1.9, z - .6), (y + 2.8, z + .4)])
    if n == (18, 20): trk(V5, .25, [(y - .65, z + .6), (y - 2.2, z + .6), (y - 2.9, z - .3)])
    if n == (19, 1): trk(V5, .25, [(y - .65, z + .6), (y - .65, z + 1.29), (y + 1.9, z + 1.29)])
    if n == (20, 20): trk(G, .2, [(y + .65, z - .6), (y + .65, z - 1.25), (y - 1.6, z - 1.25)]); via(G, (y - 1.6, z - .95))
    gx = y - s * .775; gv = cz + (s if fl else -s) * 1.2
    vs = VSHIFT.get(n, 0.0); via(G, (gx + vs, gv)); trk(G, .3, [(gx, cz), (gx + vs, gv)])
    if fl: trk(G, .3, [(y - s * .65, z + s * .6), (y - s * .65, cz)])
    else: trk(V5, .4, [(y + s * .65, z - s * .6), (y + s * .775, cz)]); (via(G, (y - s * .65 + vs, z + s * 1.6)), trk(G, .3, [(y - s * .65, z + s * .6), (y - s * .65 + vs, z + s * 1.6)])) if n != (20, 20) else None
hdr = lib("Connector_Molex", "Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal", "J1", "0039300040", HY, HZ, 0, {"1": V5, "2": net("DATA_IN"), "3": GIN, "4": GIN}, back=True)
for p in hdr.Pads():
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(2.5, 2.5))
    if p.GetNumber() == "1": p.SetThermalGap(MM(.3)); p.SetLocalThermalSpokeWidthOverride(MM(1.2))
pk = {}
for p in hdr.Pads():
    q = p.GetPosition(); pk.setdefault(p.GetNumber() or "peg", (q.x / 1e6 - 130, 350.9 - q.y / 1e6))
off = (HY - (pk["1"][0] + pk["2"][0]) / 2, HZ - pk["1"][1]); hdr.Move(V(off[0], -off[1])); print("header", {p.GetNumber() or "peg": (round(p.GetPosition().x / 1e6 - 130, 2), round(350.9 - p.GetPosition().y / 1e6, 2)) for p in hdr.Pads()})
# ---------- input resistor, bulk caps (in the cells beside the board edge that have no air hole)
lib("Resistor_SMD", "R_1206_3216Metric", "R1", "820", -73.9, 293.8, 180, {"1": net("DATA_IN"), "2": D[0]})
for r, z in (("C310", node(29, 0)[1]), ("C311", node(33, 0)[1])): lib("Capacitor_SMD", "C_1206_3216Metric", r, "22u", node(0, 0)[0] + .1, z, 90, {"1": V5, "2": G}); 
for r, z in (("C310", node(29, 0)[1]), ("C311", node(33, 0)[1])):
    for p in b.FindFootprintByReference(r).Pads():
        if p.GetNetname() == "GND":
            q = p.GetPosition(); y, zz = q.x / 1e6 - 130, 350.9 - q.y / 1e6
            for dz in (-.5, .5): trk(G, .4, [(y, zz), (y + 1.5, zz + dz)]); via(G, (y + 1.5, zz + dz))
# ---------- GND fuse F1 (Bel 0680H5000-05, 2410 SMD on the front, vertical beside J1 pin 4; pad 1 = GND_IN on top). Lands: Bel 0680H p 4
FX, FZ = -77.45, 279.7
def fuse():
    f = pcbnew.FootprintLoad(os.path.join(HERE, "led.pretty"), "Fuse_2410_Bel_0680H"); f.SetReference("F1"); f.SetValue("5A 0680H5000-05"); f.SetFPID(pcbnew.LIB_ID("led", "Fuse_2410_Bel_0680H")); b.Add(f); f.SetPosition(P(FX, FZ)); f.SetOrientationDegrees(270)
    for p in f.Pads(): p.SetNet({"1": GIN, "2": G}[p.GetNumber()]); p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pz = {p.GetNumber(): 350.9 - p.GetPosition().y / 1e6 for p in f.Pads()}; assert pz["1"] > FZ > pz["2"], pz
    f.Value().SetVisible(False); f.Reference().SetLayer(pcbnew.F_Fab); f.Reference().SetTextSize(V(.5, .5)); f.Reference().SetTextThickness(MM(.08))
fuse()
FG = ((-79.0, 275.55), (-75.45, 275.55), (-75.45, 278.2), (-79.0, 278.2))                       # GND landing at F1 pin 2 (F.Cu), six vias to the plane; none in the pad
FI = ((-79.0, 281.2), (-75.9, 281.2), (-75.2, 283.2), (-69.65, 283.2), (-69.65, 285.6), (-76.0, 285.6), (-77.2, 283.6), (-79.0, 283.6))   # GND_IN (F.Cu only): J1.3, J1.4, F1 pin 1
FV = [(-78.7, 275.88), (-78.11, 275.88), (-77.52, 275.88), (-76.93, 275.88), (-76.34, 275.88), (-75.75, 275.88)]
for v in FV: via(G, v)
place_deferred()
# ---------- data chain: A* on a 0.2 mm grid, F.Cu only
GR = .2; NX, NZ = int(162 / GR) + 1, int(268 / GR) + 1; OY, OZ = -81.0, 34.0
ix = lambda y, z: (int(round((y - OY) / GR)), int(round((z - OZ) / GR))); xy = lambda c: (OY + c[0] * GR, OZ + c[1] * GR)
import numpy as np
occ = np.zeros((NX, NZ), dtype=np.int32)                            # 0 free, -1 blocked, n = net code
W, CL = .2, .24
def mark(y, z, hy, hz, code, r=0.0):                                # rectangle grown by clearance + half track (round if r)
    g = CL + W / 2; a, c = ix(y - hy - g, z - hz - g), ix(y + hy + g, z + hz + g)
    for i in range(max(a[0], 0), min(c[0], NX - 1) + 1):
        for k in range(max(a[1], 0), min(c[1], NZ - 1) + 1):
            p = xy((i, k))
            if r and math.hypot(p[0] - y, p[1] - z) > r + g: continue
            if not r and math.hypot(max(abs(p[0] - y) - hy, 0), max(abs(p[1] - z) - hz, 0)) > g: continue
            occ[i, k] = code if occ[i, k] in (0, code) else -1
from shapely.geometry import Polygon, Point
from shapely import prepared
import shapely
_y, _z = np.meshgrid(OY + np.arange(NX) * GR, OZ + np.arange(NZ) * GR, indexing="ij")
occ[~shapely.contains_xy(Polygon(poly).buffer(-.58), _y, _z)] = -1          # data traces: 0.5 mm from the edge (power copper 1.0, 2.0 at notches)
for _hy, _hz in STAND: occ[(_y - _hy) ** 2 + (_z - _hz) ** 2 < 5.2 ** 2] = -1
for f in b.GetFootprints():
    for p in f.Pads():
        q = p.GetPosition(); y, z = q.x / 1e6 - 130, 350.9 - q.y / 1e6; bb = p.GetBoundingBox(); hy, hz = bb.GetWidth() / 2e6, bb.GetHeight() / 2e6
        npthp = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
        if npthp: mark(y, z, hy + .1, hy + .1, -1, r=hy + .1)
        else: mark(y, z, hy, hz, p.GetNetCode())
for t in b.GetTracks():
    if t.GetClass() != "PCB_VIA" and t.GetLayer() == B: continue
    s0, e0 = t.GetStart(), t.GetEnd(); n = max(int(math.hypot(e0.x - s0.x, e0.y - s0.y) / 1e6 / .3), 1)
    for j in range(n + 1):
        y, z = (s0.x + (e0.x - s0.x) * j / n) / 1e6 - 130, 350.9 - (s0.y + (e0.y - s0.y) * j / n) / 1e6; r = t.GetWidth() / 2e6 if t.GetClass() != "PCB_VIA" else .3; mark(y, z, r, r, t.GetNetCode(), r=r)
for _n, _a, _c, _d, _e in ((G, -79.0, -74.95, 275.05, 278.2), (GIN, -79.0, -75.9, 281.2, 283.6), (GIN, -76.0, -69.65, 283.2, 285.6), (None, FX - 1.6, FX + 1.6, 278.2, 281.2)): mark((_a + _c) / 2, (_d + _e) / 2, (_c - _a) / 2, (_e - _d) / 2, _n.GetNetCode() if _n else -1)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
def route(code, s, t):
    S, T = ix(*s), ix(*t); m = 60                                       # search window: 12 mm round the two ends (bounds time and memory)
    x0, x1, z0, z1 = max(min(S[0], T[0]) - m, 0), min(max(S[0], T[0]) + m, NX - 1), max(min(S[1], T[1]) - m, 0), min(max(S[1], T[1]) + m, NZ - 1)
    ok = lambda c: x0 <= c[0] <= x1 and z0 <= c[1] <= z1 and (occ[c] in (0, code))
    h = lambda c: (lambda dx, dy: max(dx, dy) + .414 * min(dx, dy))(abs(c[0] - T[0]), abs(c[1] - T[1]))
    q = [(h(S), 0.0, S, -1)]; best = {(S, -1): 0.0}; par = {}
    while q:
        _, g, c, d = heapq.heappop(q)
        if best.get((c, d), 1e9) < g: continue
        if c == T:
            path = [(c, d)]
            while path[-1] in par: path.append(par[path[-1]])
            return [p[0] for p in path[::-1]]
        for nd, (dx, dy) in enumerate(DIRS):
            if d >= 0 and min((nd - d) % 8, (d - nd) % 8) > 1: continue
            n = (c[0] + dx, c[1] + dy)
            if not ok(n): continue
            ng = g + math.hypot(dx, dy) + (1.5 if d >= 0 and nd != d else 0)
            if ng < best.get((n, nd), 1e9): best[(n, nd)] = ng; par[(n, nd)] = (c, d); heapq.heappush(q, (ng + h(n), ng, n, nd))
    return None
pad = {}
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname().startswith("D") and p.GetNetname() != "DOUT_END": q = p.GetPosition(); pad.setdefault(p.GetNetname(), []).append((q.x / 1e6 - 130, 350.9 - q.y / 1e6))
base = occ.copy(); order = ["DATA_IN"] + ["D%d" % (i + 1) for i in range(309)]; hard, res, best_run = [], {}, None
for it in range(5):                                                 # nets that fail are routed first in the next pass
    occ[:] = base; res, fails = {}, []
    for nn in hard + [n for n in order if n not in hard]:
        a, c = pad[nn][:2]; code = net(nn).GetNetCode(); r = route(code, a, c)
        if not r: fails.append(nn); continue
        pts = [xy(p) for p in r]
        keep = [a, pts[0]] + [pts[i] for i in range(1, len(pts) - 1) if (round(pts[i + 1][0] - pts[i][0], 3), round(pts[i + 1][1] - pts[i][1], 3)) != (round(pts[i][0] - pts[i - 1][0], 3), round(pts[i][1] - pts[i - 1][1], 3))] + [pts[-1], c]
        res[nn] = [p for i, p in enumerate(keep) if i == 0 or math.dist(p, keep[i - 1]) > 1e-4]; keep = res[nn]
        for p, q in zip(keep, keep[1:]):
            m = max(int(math.dist(p, q) / .2), 1)
            for j in range(m + 1): mark(p[0] + (q[0] - p[0]) * j / m, p[1] + (q[1] - p[1]) * j / m, W / 2, W / 2, code, r=W / 2)
    print("pass", it, "failed", len(fails), fails[:12], flush=True)
    if best_run is None or len(fails) < len(best_run[1]): best_run = (dict(res), list(fails), occ.copy())
    if not fails: break
    hard = fails + [h for h in hard if h not in fails]
res, fails, occ[:] = best_run
for nn, keep in res.items(): trk(net(nn), W, keep)
occB = np.zeros((NX, NZ), dtype=np.int32); occB[~shapely.contains_xy(Polygon(poly).buffer(-1.1), _y, _z)] = -1
for _hy, _hz in STAND: occB[(_y - _hy) ** 2 + (_z - _hz) ** 2 < 5.2 ** 2] = -1
for _hy, _hz in RODS: occB[(_y - _hy) ** 2 + (_z - _hz) ** 2 < (ROD_R + .45) ** 2] = -1
occF, occ = occ, occB
for f in b.GetFootprints():
    for p in f.Pads():
        if p.IsOnLayer(B) or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            q = p.GetPosition(); bb = p.GetBoundingBox(); mark(q.x / 1e6 - 130, 350.9 - q.y / 1e6, bb.GetWidth() / 2e6 + .1, bb.GetHeight() / 2e6 + .1, -1 if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else p.GetNetCode())
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": q = t.GetPosition(); mark(q.x / 1e6 - 130, 350.9 - q.y / 1e6, .3, .3, t.GetNetCode(), r=.3)
    elif t.GetLayer() == B:
        s0, e0 = t.GetStart(), t.GetEnd(); n = max(int(math.hypot(e0.x - s0.x, e0.y - s0.y) / 1e6 / .3), 1)
        for j in range(n + 1): mark((s0.x + (e0.x - s0.x) * j / n) / 1e6 - 130, 350.9 - (s0.y + (e0.y - s0.y) * j / n) / 1e6, t.GetWidth() / 2e6, t.GetWidth() / 2e6, t.GetNetCode(), r=t.GetWidth() / 2e6)
occB = occ; occ = occF
def route2(code, s, t, m=150):
    S, T = ix(*s) + (0,), ix(*t) + (0,); OC = (occF, occB); lo = (min(S[0], T[0]) - m, min(S[1], T[1]) - m); hi = (max(S[0], T[0]) + m, max(S[1], T[1]) + m)
    ok = lambda c: 0 <= c[0] < NX and 0 <= c[1] < NZ and lo[0] <= c[0] <= hi[0] and lo[1] <= c[1] <= hi[1] and OC[c[2]][c[0], c[1]] in (0, code)
    vok = lambda c: all(0 <= c[0] + a < NX and 0 <= c[1] + e < NZ and o[c[0] + a, c[1] + e] == 0 for o in OC for a in (-2, -1, 0, 1, 2) for e in (-2, -1, 0, 1, 2))
    h = lambda c: math.hypot(c[0] - T[0], c[1] - T[1]); q = [(h(S), 0.0, S)]; best = {S: 0.0}; par = {}
    while q:
        _, g, c = heapq.heappop(q)
        if best.get(c, 1e9) < g: continue
        if c == T:
            path = [c]
            while path[-1] in par: path.append(par[path[-1]])
            return path[::-1]
        for n, w in [((c[0] + dx, c[1] + dy, c[2]), math.hypot(dx, dy)) for dx, dy in DIRS] + [((c[0], c[1], 1 - c[2]), 15.0)]:
            if not ok(n) or (n[2] != c[2] and not vok(n)): continue
            if g + w < best.get(n, 1e9): best[n] = g + w; par[n] = c; heapq.heappush(q, (g + w + h(n), g + w, n))
    return None
left = []
for nn in fails:
    a, c = pad[nn][:2]; code = net(nn).GetNetCode(); r = route2(code, a, c)
    if not r: left.append(nn); continue
    trk(net(nn), W, [a, xy(r[0])]); trk(net(nn), W, [xy(r[-1]), c]); i0 = 0
    for i in range(1, len(r)):
        if r[i][2] != r[i - 1][2]: via(net(nn), xy(r[i]))
        elif i == len(r) - 1 or r[i + 1][2] != r[i][2] or tuple(r[i + 1][k] - r[i][k] for k in (0, 1)) != tuple(r[i][k] - r[i - 1][k] for k in (0, 1)): pass
    for i in range(1, len(r)):
        if r[i][2] == r[i - 1][2]: trk(net(nn), W, [xy(r[i - 1]), xy(r[i])], B if r[i][2] else F)
    for c0 in r:
        occ = occB if c0[2] else occF; p = xy(c0); mark(p[0], p[1], W / 2, W / 2, code, r=W / 2)
    for i in range(1, len(r)):
        if r[i][2] != r[i - 1][2]:
            for occ in (occF, occB): mark(*xy(r[i]), .3, .3, code, r=.3)
occ = occF
print("two-layer fallback for", len(fails), "still open", left)
print("data total mm", round(sum(math.dist(p, q) for k in res.values() for p, q in zip(k, k[1:]))))
for i, (y, z) in enumerate(((-20.0, 292.89), (54.47 + 3.9, 292.89), (-7.0, 43.0))): pass
def fid(ref, y, z):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue("FID"); f.SetPosition(P(y, z)); f.SetAttributes(pcbnew.FP_SMD | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); p = pcbnew.PAD(f); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(1, 1)); ls = pcbnew.LSET(); ls.AddLayer(F); ls.AddLayer(pcbnew.F_Mask); p.SetLayerSet(ls); p.SetLocalSolderMaskMargin(MM(.5)); p.SetLocalClearance(MM(.8)); p.SetPosition(P(y, z)); f.Add(p); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
def clear_spot(y0, z0):
    for r in range(0, 160):
        for a in range(24 if r else 1):
            y, z = y0 + r * .4 * math.cos(a * math.pi / 12), z0 + r * .4 * math.sin(a * math.pi / 12); i, k = ix(y, z); n = int(1.6 / GR)
            if n <= i < NX - n and n <= k < NZ - n and not np.any(occ[i - n:i + n + 1, k - n:k + n + 1]): return y, z
for i, (y, z) in enumerate(((-70, 270), (70, 270), (-70, 70))):
    q = clear_spot(y, z); fid("FID%d" % (i + 1), *q); mark(q[0], q[1], 1.4, 1.4, -1, r=1.4); print("FID%d" % (i + 1), [round(v, 2) for v in q])
# ---------- pours
def zone(n, l, prio=0):
    z = pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(n); z.SetLocalClearance(MM(.3)); z.SetMinThickness(MM(.25)); z.SetThermalReliefGap(MM(.25)); z.SetThermalReliefSpokeWidth(MM(.35)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetAssignedPriority(prio)
    o = z.Outline(); o.NewOutline()
    
    _area = Polygon(poly).buffer(-1.0, join_style=2)
    for a0, a1, c0, c1 in ((te, 81, Z0 - 1, n0), (-81, -te, Z0 - 1, n0), (-5.4, 5.4, Z0 - 1, n0), (te, 81, zm - 5.4, zm + 5.4), (-81, -te, zm - 5.4, zm + 5.4)): _area = _area.difference(shapely.box(a0, c0, a1, c1).buffer(2.0) if c0 < 100 else shapely.union(shapely.box(a0, c0, a1, c1).buffer(.9), shapely.box(a0 - 2, c0 - 2, a1 + 2, c1)))   # 0.9 above both side notches: pixels (20, 0) and (20, 20) sit there (exception)
    if _area.geom_type != "Polygon": _area = max(_area.geoms, key=lambda g: g.area)
    for y, zz in _area.exterior.coords[:-1]: o.Append(P(y, zz))
    b.Add(z); return z
for _hy, _hz in STAND:
    k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); ls = pcbnew.LSET(); ls.AddLayer(F); ls.AddLayer(B); k.SetLayerSet(ls); o = k.Outline(); o.NewOutline()
    for t in range(48): o.Append(P(_hy + 5.05 * math.cos(t * math.pi / 24), _hz + 5.05 * math.sin(t * math.pi / 24)))
    b.Add(k)
for _hy, _hz in RODS:
    k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); ls = pcbnew.LSET(); ls.AddLayer(B); k.SetLayerSet(ls); o = k.Outline(); o.NewOutline()
    for t in range(96): o.Append(P(_hy + (ROD_R + .05) * math.cos(t * math.pi / 48), _hz + (ROD_R + .05) * math.sin(t * math.pi / 48)))
    b.Add(k)
zone(V5, F); zone(G, B)
for _n, _pts in ((GIN, FI), (G, FG)):
    kz = pcbnew.ZONE(b); kz.SetLayer(F); kz.SetNet(_n); kz.SetLocalClearance(MM(.3)); kz.SetMinThickness(MM(.25)); kz.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); kz.SetAssignedPriority(5); o = kz.Outline(); o.NewOutline()
    for y, zz in _pts: o.Append(P(y, zz))
    b.Add(kz)
k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); ls = pcbnew.LSET(); ls.AddLayer(F); k.SetLayerSet(ls); o = k.Outline(); o.NewOutline()   # nothing on F.Cu under the fuse body between its pads
for y, zz in ((FX - 1.6, 278.23), (FX + 1.6, 278.23), (FX + 1.6, 281.17), (FX - 1.6, 281.17)): o.Append(P(y, zz))
b.Add(k)
ds.m_MinResolvedSpokes = 1
# ---------- every track and via must touch only pads of its own net (KiCad re-labels copper that touches a pad, which hides a short)
bad = []
for t in b.GetTracks():
    for q in ([t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd(), pcbnew.VECTOR2I((t.GetStart() + t.GetEnd()).x // 2, (t.GetStart() + t.GetEnd()).y // 2)]):
        for f in b.GetFootprints():
            o = f.GetPosition()
            if abs(o.x - q.x) > MM(9) or abs(o.y - q.y) > MM(9): continue
            for p in f.Pads():
                if p.GetNetCode() and p.GetNetCode() != t.GetNetCode() and (t.GetClass() == "PCB_VIA" or p.IsOnLayer(t.GetLayer())) and p.HitTest(q): bad.append((f.GetReference(), p.GetNumber(), p.GetNetname(), t.GetNetname()))
print("copper on a foreign pad:", sorted(set(bad))); assert not bad
if __name__ == "__main__":
    pcbnew.SaveBoard(OUT, b); print("saved", len(LIT), len(AIR))

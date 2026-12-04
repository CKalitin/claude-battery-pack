#!/usr/bin/env python3
"""Front LED board REV C (617 pixels, 4 layers) -> led.kicad_pcb.   /usr/bin/python3 gen.py
Front view = F.Cu: X = pack y + 130, Y = 350.9 - pack z. Nodes from spec/c2_front_nodes.json (main-battery, MB-34), less (32, 1) under J1 pin 1.
Stack: F.Cu pixels, caps and data; In1.Cu GND plane; In2.Cu +5V plane; B.Cu J1, F1 (fuse, hand-fitted), GND_IN, a few data detours.
Order: parts -> data (A*, F.Cu, B.Cu fallback) -> power vias (preferred spots, ring search, then A* stubs) -> planes -> checks."""
import heapq, json, math, os, sys
import numpy as np, pcbnew, shapely
from shapely.geometry import Point, LineString, Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "led.kicad_pcb"); FP = "/usr/share/kicad/footprints/"
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y)); P = lambda y, z: V(float(y) + 130.0, 350.9 - float(z))
XY = lambda v: (v.x / 1e6 - 130.0, 350.9 - v.y / 1e6)                                     # KiCad point -> pack (y, z)
F, I1, I2, B = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
# ---------------- grid and nodes
PT = 124.5 / 16; COLS, ROWS = 21, 34; G0 = -(COLS - 1) / 2 * PT; node = lambda k, j: (G0 + j * PT, 40.0 + k * PT)
NJ = json.load(open(os.path.join(REPO, "spec", "c2_front_nodes.json")))
NODES = {(n["k"], n["j"]) for n in NJ["nodes"]} - {(32, 1)}          # (32, 1): J1 pin 1 sits 1.2 mm from the node (main-battery agreed 2026-12-04)
for n in NJ["nodes"]: assert math.dist(node(n["k"], n["j"]), (n["y"], n["z"])) < 1e-3, n
assert len(NODES) == 617, len(NODES)
STAND = [(s * 6 * PT, 40 + k * PT) for s in (-1, 1) for k in (8, 16)]
def _outline():
    te = abs(G0) - 5.0 - .4; zm = node(19, 0)[1]; Z0, Z1 = 36.0, 40 + 33 * PT + 6.6 - .118 * 25.4 / 2 - 1.0; n0 = 40 + 5.4
    half = [(5.4, Z0), (te, Z0), (te, n0), (80, n0), (80, zm - 5.4), (te, zm - 5.4), (te, zm + 5.4), (80, zm + 5.4), (80, Z1)]
    return Polygon([(5.4, n0)] + half + [(-y, z) for y, z in half[::-1]] + [(-5.4, n0)]), [box(-81, zm - 5.4, -te, zm + 5.4), box(te, zm - 5.4, 81, zm + 5.4), box(-81, 30, -te, n0), box(te, 30, 81, n0), box(-5.4, 30, 5.4, n0)]
RODS = [(y, z) for y in (-72.0, 72.0) for z in (51.3, 142.3)]; ROD_R = 7.05; ROD_V = 7.3
HY, HZ = -57.4 - 2 * PT, 289.9                                       # J1 centre between pins 1-2 (REV B, main-battery)
# ---------------- chain: one serpentine, top row first, right to left (the J1 corner forces it; see intent REV C)
s_of = lambda k: -1 if (33 - k) % 2 == 0 else 1                     # -1: right to left (pixel turned 180)
CHAIN = []
for k in range(33, -1, -1): CHAIN += sorted([n for n in NODES if n[0] == k], key=lambda n: s_of(k) * n[1])
assert len(CHAIN) == 617 and CHAIN[0] == (33, 20) and CHAIN[20] == (33, 0)
# ---------------- per pixel: rotation and decoupling mode
#  local pads at rot 0 (y right, z up): 1 VDD (+.65,-.6), 2 DOUT (+.65,+.6), 3 GND (-.65,+.6), 4 DIN (-.65,-.6)
#  'v': cap on the VDD side, VDD-cap track;  'g': cap on the GND side, GND-cap track (offsets in the rot-0 frame, turned with the pixel)
#  'cwA'/'cwB': pixel at -90 (row-turn pixels), cap above / below, offsets absolute
ROT, MODE, CSHIFT, XPLAN, RODOK = {}, {}, {}, {}, set()
for i, n in enumerate(CHAIN):
    s = s_of(n[0]); ROT[n] = 0 if s > 0 else 180; MODE[n] = "v"
for a, b_ in zip(CHAIN, CHAIN[1:]):
    if a[0] != b_[0] and a[1] == b_[1]:                                # vertical row turn
        if s_of(a[0]) > 0: ROT[a] = -90; MODE[a] = "cwA"; MODE[b_] = "g"          # right end: A turned, B's cap below (GND side)
        else: ROT[b_] = -90; MODE[b_] = "cwB"                                   # left end: A as is (cap above), B turned, cap below
def rot(v, a):
    c, s = round(math.cos(math.radians(a))), round(math.sin(math.radians(a))); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)
LOC = {"1": (.65, -.6), "2": (.65, .6), "3": (-.65, .6), "4": (-.65, -.6)}
def plan(n):
    """cap centre, cap pad-1 (+5V) direction (deg), links (pixel pad, cap pad), via groups [(net, [anchor tags], [preferred offsets])], all absolute offsets"""
    m, r = MODE[n], ROT[n]
    if m == "v":
        c, p1, links = (0, -2.1), (.775, -2.1), [("1", "1")]
        vg = [("+5V", ["C1"], [(.775, -3.3), (1.75, -2.1)]), ("GND", ["C2"], [(-.775, -3.3), (-1.75, -2.1)]), ("GND", ["L3"], [(-.65, 1.6), (-1.6, 1.3)])]
    elif m == "g":
        c, p1, links = (0, 2.3), (.775, 2.3), [("3", "2")]
        vg = [("+5V", ["C1"], [(.775, 3.5), (1.75, 2.3)]), ("GND", ["C2", "L3"], [(-.775, 3.5), (-1.75, 2.3)]), ("+5V", ["L1"], [(.65, -1.6), (1.6, -1.3)])]
    if m in ("v", "g"):
        f = lambda q: rot(q, r); c, p1 = f(c), f(p1); vg = [(net, t, [f(q) for q in qs]) for net, t, qs in vg]
    elif m == "cwA":
        c, p1, links = (0, 2.3), (-.775, 2.3), [("3", "2")]
        vg = [("+5V", ["C1"], [(-.775, 3.5), (-1.75, 2.3)]), ("GND", ["C2", "L3"], [(.775, 3.5)]), ("+5V", ["L1"], [(-.6, -1.65), (-1.8, -.65), (-1.6, -1.3)])]
    elif m == "cwB":
        c, p1, links = (0, -2.1), (-.775, -2.1), [("1", "1")]
        vg = [("+5V", ["C1"], [(-.775, -3.3), (-1.75, -2.1)]), ("GND", ["C2"], [(.775, -3.3), (1.75, -2.1)]), ("GND", ["L3"], [(.65, 1.65), (1.6, 1.3)])]
    elif m == "x":                                                       # hand-set (overrides.json): cap [dy, dz, pad-1 direction], links with bends, vias
        o = XPLAN[n]; c = tuple(o["cap"][:2]); a_ = math.radians(o["cap"][2]); p1 = (c[0] + .775 * math.cos(a_), c[1] + .775 * math.sin(a_))
        links = [tuple(l) for l in o["links"]]; vg = [(v[0], v[1], [tuple(q) for q in v[2]]) for v in o["vias"]]
    sh = CSHIFT.get(n, (0, 0)); c = (c[0] + sh[0], c[1] + sh[1]); p1 = (p1[0] + sh[0], p1[1] + sh[1])
    return c, math.degrees(math.atan2(p1[1] - c[1], p1[0] - c[0])), links, vg
def cap_rects(n):
    c, ang, _, _ = plan(n); y, z = node(*n); out = []
    for sgn in (1, -1):
        cx, cz = y + c[0] + sgn * .775 * math.cos(math.radians(ang)), z + c[1] + sgn * .775 * math.sin(math.radians(ang))
        hw, hh = (.45, .475) if abs(math.cos(math.radians(ang))) > .5 else (.475, .45); out.append(box(cx - hw, cz - hh, cx + hw, cz + hh))
    return out
def cap_ok(n):
    for r in cap_rects(n):
        if not _BRD0.buffer(-.95).contains(r) or any(nb.distance(r) < 1.0 for nb in _NOTCH0) or any(Point(s_).distance(r) < 5.3 for s_ in STAND): return False
        if any(math.dist(r.centroid.coords[0], j) < 2.1 for j in ((-70.86, 289.9), (-75.06, 289.9), (-70.86, 284.4), (-75.06, 284.4))): return False
    return True
_BRD0, _NOTCH0 = _outline(); SWAPPED = []
for n in CHAIN:
    if MODE[n] in ("v", "g") and not cap_ok(n):
        MODE[n] = "g" if MODE[n] == "v" else "v"; SWAPPED.append(n)
        if not cap_ok(n): print("no legal cap side for", n)
print("cap side swapped (edge/notch/J1):", SWAPPED)
OVR = json.load(open(os.path.join(HERE, "overrides.json"))) if os.path.exists(os.path.join(HERE, "overrides.json")) else {}
for key, o in OVR.get("pixels", {}).items():
    n = tuple(int(v) for v in key.split(","))
    if "rot" in o: ROT[n] = o["rot"]
    if "mode" in o: MODE[n] = o["mode"]
    if "shift" in o: CSHIFT[n] = tuple(o["shift"])
    if o.get("mode") == "x": XPLAN[n] = o
    if o.get("rod_ok"): RODOK.add(n)
for n in CHAIN:
    if not cap_ok(n): print("WARNING cap not legal", n, MODE[n], ROT[n])
# ---------------- board
b = pcbnew.NewBoard(OUT); ds = b.GetDesignSettings(); b.SetCopperLayerCount(4); ds.SetBoardThickness(MM(1.6))
ds.m_TrackMinWidth = MM(.2); ds.m_MinClearance = MM(.2); ds.m_CopperEdgeClearance = MM(.4); ds.m_ViasMinSize = MM(.5); ds.m_MinThroughDrill = MM(.3); ds.m_HoleToHoleMin = MM(.25); ds.m_HoleClearance = MM(.25)
nets = {}
def net(n):
    if n not in nets: nets[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(nets[n])
    return nets[n]
G, V5, GIN = net("GND"), net("+5V"), net("GND_IN")
def trk(n, w, pts, l=F):
    for p, q in zip(pts[:-1], pts[1:]):
        if math.dist(p, q) < 1e-4: continue
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*p)); t.SetEnd(P(*q)); t.SetWidth(MM(w)); t.SetLayer(l); t.SetNet(n); b.Add(t)
def mkvia(n, p, d=.6, h=.3):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(*p)); v.SetWidth(MM(d)); v.SetDrill(MM(h)); v.SetNet(n); b.Add(v); return v
# ---------------- outline (REV B / tower17 _front_panel, no air holes)
te = abs(G0) - 5.0 - .4; zm = node(19, 0)[1]; Z0, Z1 = 36.0, 40 + 33 * PT + 6.6 - .118 * 25.4 / 2 - 1.0; n0 = 40 + 5.4
half = [(5.4, Z0), (te, Z0), (te, n0), (80, n0), (80, zm - 5.4), (te, zm - 5.4), (te, zm + 5.4), (80, zm + 5.4), (80, Z1)]
poly = [(5.4, n0)] + half + [(-y, z) for y, z in half[::-1]] + [(-5.4, n0)]
for p, q in zip(poly, poly[1:] + poly[:1]):
    sg = pcbnew.PCB_SHAPE(b); sg.SetShape(pcbnew.SHAPE_T_SEGMENT); sg.SetLayer(pcbnew.Edge_Cuts); sg.SetWidth(MM(.05)); sg.SetStart(P(*p)); sg.SetEnd(P(*q)); b.Add(sg)
BRD = Polygon(poly)
NOTCH_U = None
NOTCH = [box(-81, zm - 5.4, -te, zm + 5.4), box(te, zm - 5.4, 81, zm + 5.4), box(-81, 30, -te, n0), box(te, 30, 81, n0), box(-5.4, 30, 5.4, n0)]
NOTCH_U = shapely.union_all(NOTCH)
def npth(y, z, d, ref):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetPosition(P(y, z)); p = pcbnew.PAD(f); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(d, d)); p.SetDrillSize(V(d, d)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(P(y, z)); f.Add(p)
    f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
for i, (y, z) in enumerate(STAND): npth(y, z, 3.4, "H%d" % (i + 1))
# ---------------- parts
def lib(path, n, ref, val, y, z, ang, netmap, back=False):
    f = pcbnew.FootprintLoad(path, n); f.SetReference(ref); f.SetValue(val); f.SetFPID(pcbnew.LIB_ID(os.path.basename(path).replace(".pretty", ""), n)); b.Add(f); f.SetPosition(P(y, z)); f.SetOrientationDegrees(ang)
    if back: f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for p in f.Pads():
        if p.GetNumber() in netmap: p.SetNet(netmap[p.GetNumber()])
    f.Value().SetVisible(False); f.Reference().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab); f.Reference().SetTextSize(V(.5, .5)); f.Reference().SetTextThickness(MM(.08)); return f
LEDLIB = os.path.join(HERE, "led.pretty"); CLIB = FP + "Capacitor_SMD.pretty"
D = [net("D%d" % (i + 1)) for i in range(617)]                          # D[i] = input of pixel i+1
PIX, CAPS, LINKS, VNEED = {}, {}, [], []
for i, n in enumerate(CHAIN):
    y, z = node(*n); f = lib(LEDLIB, "IN-PI20TAT", "LED%d" % (i + 1), "SK6805-EC20", y, z, ROT[n], {"1": V5, "2": net("DOUT_END") if i == 616 else D[i + 1], "3": G, "4": D[i]})
    pp = {p.GetNumber(): XY(p.GetPosition()) for p in f.Pads()}
    for k, v in LOC.items(): q = rot(v, ROT[n]); assert math.dist(pp[k], (y + q[0], z + q[1])) < 1e-3, (n, k, pp[k], q)
    c, ang, links, vg = plan(n)
    cf = lib(CLIB, "C_0603_1608Metric", "C%d" % (i + 1), "100n", y + c[0], z + c[1], ang - 180, {"1": V5, "2": G})
    cp = {p.GetNumber(): XY(p.GetPosition()) for p in cf.Pads()}
    PIX[n] = (i + 1, pp); CAPS[n] = cp
    for l_ in links: LINKS.append((V5 if l_[0] == "1" else G, [pp[l_[0]]] + [(y + q[0], z + q[1]) for q in (l_[2] if len(l_) > 2 else [])] + [cp[l_[1]]]))
    for nt, tags, prefs in vg:
        anchors = [cp[t[1]] if t[0] == "C" else pp[t[1]] for t in tags]
        VNEED.append((nt, anchors, [(y + q[0], z + q[1]) for q in prefs], "LED%d" % (i + 1)))
    if n in RODOK: RODOK.add("LED%d" % (i + 1))
for nt, pts in LINKS: trk(nt, .3, pts)
# J1 on the back (REV B position); F1 on the back below it (moved off the front: pixel (31, 0) now sits where it was)
hdr = lib(FP + "Connector_Molex.pretty", "Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal", "J1", "0039300040", HY, HZ, 0, {"1": V5, "2": net("DATA_IN"), "3": GIN, "4": GIN}, back=True)
for p in hdr.Pads():
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(2.5, 2.5))
    if p.GetNumber() == "1": p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)   # J1.1 solid into the In2 +5V plane (review REV C m3: the whole 5 V feed)
pk = {}
for p in hdr.Pads(): pk.setdefault(p.GetNumber() or "peg", XY(p.GetPosition()))
off = (HY - (pk["1"][0] + pk["2"][0]) / 2, HZ - pk["1"][1]); hdr.Move(V(off[0], -off[1]))
JP = {p.GetNumber() or "peg": XY(p.GetPosition()) for p in hdr.Pads()}; print("J1", {k: tuple(round(v, 2) for v in q) for k, q in JP.items()})
assert math.dist(JP["1"], (-70.86, 289.9)) < .02 and math.dist(JP["peg"], (-72.96, 297.2)) < .02, JP
FX, FZ = -72.96, 277.9
fu = lib(LEDLIB, "Fuse_2410_Bel_0680H", "F1", "5A 0680H5000-05", FX, FZ, 90, {"1": GIN, "2": G}, back=True)
FP_ = {p.GetNumber(): XY(p.GetPosition()) for p in fu.Pads()}
if FP_["1"][1] < FP_["2"][1]:
    fu.Flip(fu.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT); fu.SetOrientationDegrees(270); fu.Flip(fu.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT); FP_ = {p.GetNumber(): XY(p.GetPosition()) for p in fu.Pads()}
assert FP_["1"][1] > FP_["2"][1] and fu.IsFlipped(), FP_
for p in fu.Pads(): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
print("F1 pads", {k: tuple(round(v, 2) for v in q) for k, q in FP_.items()})
# R1 820R 1206 between the J1 pin rows (lane z 285.65...288.65), C310/C311 22 uF in cell centres
R1Z = 287.15
r1 = lib(FP + "Resistor_SMD.pretty", "R_1206_3216Metric", "R1", "820", HY, R1Z, 0, {"1": net("DATA_IN"), "2": D[0]})
RP = {p.GetNumber(): XY(p.GetPosition()) for p in r1.Pads()}; assert RP["1"][0] < RP["2"][0]
BULK = [("C618", (-66.14, 277.29)), ("C619", (-58.36, 277.29))]
for ref, (y, z) in BULK:
    cb = lib(FP + "Capacitor_SMD.pretty", "C_1206_3216Metric", ref, "22u", y, z, 0, {"1": V5, "2": G})
    q = {p.GetNumber(): XY(p.GetPosition()) for p in cb.Pads()}
    VNEED.append(("+5V", [q["1"]], [(q["1"][0], q["1"][1] + 1.45), (q["1"][0], q["1"][1] - 1.45)], ref)); VNEED.append(("GND", [q["2"]], [(q["2"][0], q["2"][1] - 1.45), (q["2"][0], q["2"][1] + 1.45)], ref))
    VNEED.append(("+5V", [q["1"]], [(q["1"][0], q["1"][1] - 1.45)], ref)); VNEED.append(("GND", [q["2"]], [(q["2"][0], q["2"][1] + 1.45)], ref))
trk(net("DATA_IN"), .3, [JP["2"], (JP["2"][0], R1Z + .9), RP["1"]])         # J1.2 straight down to R1.1
# B.Cu: GND_IN from J1.3/J1.4 to F1.1; GND landing at F1.2 with vias to In1
GIN_POLY = shapely.union_all([Point(JP["3"]).buffer(1.25), Point(JP["4"]).buffer(1.25), box(FX - 1.575, FP_["1"][1] - .9, FX + 1.575, JP["3"][1]), box(JP["4"][0], JP["3"][1] - 1.0, JP["3"][0], JP["3"][1])]).simplify(.02)
GL_POLY = box(FX - 2.6, FP_["2"][1] - 1.2, FX + 2.6, FP_["2"][1] + .98)
F1V = [(FX + sx * 2.05, FP_["2"][1] + dz) for sx in (-1, 1) for dz in (.55, -.45)]                 # beside pad 2, none in it
# ---------------- obstacle store (shapely, per layer) for vias and stubs
class Store:
    def __init__(s): s.items = {F: [], B: []}; s.vias = []
    def add(s, layer, geom, netname):
        for l in ([F, B] if layer == "all" else [layer]): s.items[l].append((geom, netname))
    def tree(s): s.T = {l: shapely.STRtree([g for g, _ in s.items[l]]) for l in (F, B)}
ST = Store()
def pad_geom(p, l):
    ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, l, 0, 5000, pcbnew.ERROR_INSIDE); o = ps.Outline(0)
    return Polygon([XY(o.CPoint(k)) for k in range(o.PointCount())])
HOLES = []
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: HOLES.append((XY(p.GetPosition()), p.GetDrillSize().x / 2e6)); ST.add("all", Point(XY(p.GetPosition())).buffer(p.GetDrillSize().x / 2e6 + .05), "#hole"); continue
        for l in (F, B):
            if p.IsOnLayer(l): ST.add(l, pad_geom(p, l), p.GetNetname())
ST.add(B, GIN_POLY, "GND_IN"); ST.add(B, GL_POLY, "GND")
SMDP = [pad_geom(p, l) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for l in (F, B) if p.IsOnLayer(l)]; SMDT = shapely.STRtree(SMDP)   # no via drill in any SMD pad, own net included
for t in b.GetTracks(): ST.add(t.GetLayer(), LineString([XY(t.GetStart()), XY(t.GetEnd())]).buffer(t.GetWidth() / 2e6), t.GetNetname())
# ---------------- data routing: A* on a 0.2 mm grid, F.Cu, B.Cu fallback (as REV B)
GR = .2; NX, NZ = int(162 / GR) + 1, int(268 / GR) + 1; OY, OZ = -81.0, 34.0
ix = lambda y, z: (int(round((y - OY) / GR)), int(round((z - OZ) / GR))); xy = lambda c: (OY + c[0] * GR, OZ + c[1] * GR)
_y, _z = np.meshgrid(OY + np.arange(NX) * GR, OZ + np.arange(NZ) * GR, indexing="ij")
W, CL = .2, .24
def mark(o, y, z, hy, hz, code, r=0.0, g=CL + W / 2):
    a, c = ix(y - hy - g, z - hz - g), ix(y + hy + g, z + hz + g); a = (max(a[0], 0), max(a[1], 0)); c = (min(c[0], NX - 1), min(c[1], NZ - 1))
    sy, sz = _y[a[0]:c[0] + 1, a[1]:c[1] + 1], _z[a[0]:c[0] + 1, a[1]:c[1] + 1]
    m = (np.hypot(sy - y, sz - z) <= r + g) if r else (np.hypot(np.maximum(abs(sy - y) - hy, 0), np.maximum(abs(sz - z) - hz, 0)) <= g)
    sub = o[a[0]:c[0] + 1, a[1]:c[1] + 1]; sub[m & (sub != 0) & (sub != code)] = -1; sub[m & (sub == 0)] = code
def mark_geom(o, geom, code, g=CL + W / 2):
    x0, z0, x1, z1 = geom.bounds; a, c = ix(x0 - g, z0 - g), ix(x1 + g, z1 + g); a = (max(a[0], 0), max(a[1], 0)); c = (min(c[0], NX - 1), min(c[1], NZ - 1))
    sy, sz = _y[a[0]:c[0] + 1, a[1]:c[1] + 1], _z[a[0]:c[0] + 1, a[1]:c[1] + 1]; m = shapely.contains_xy(geom.buffer(g), sy, sz)
    sub = o[a[0]:c[0] + 1, a[1]:c[1] + 1]; sub[m & (sub != 0) & (sub != code)] = -1; sub[m & (sub == 0)] = code
code_of = lambda name: net(name).GetNetCode() if name and not name.startswith("#") else -1
def base_grid(layer):
    o = np.zeros((NX, NZ), dtype=np.int32)
    o[~shapely.contains_xy(BRD.buffer(-.58), _y, _z)] = -1                    # data 0.5 from the edge
    for hy, hz in STAND: o[(_y - hy) ** 2 + (_z - hz) ** 2 < 5.2 ** 2] = -1
    if layer == B:
        for hy, hz in RODS: o[(_y - hy) ** 2 + (_z - hz) ** 2 < (ROD_V + .2) ** 2] = -1
    for gm, nm in ST.items[layer]: mark_geom(o, gm, code_of(nm))
    return o
FUSE_UNDER = box(FX - 1.6, FP_["2"][1] + .98, FX + 1.6, FP_["1"][1] - .98)
occ_F, occB = base_grid(F), base_grid(B); occF = occ_F; occB[shapely.contains_xy(FUSE_UNDER.buffer(.3), _y, _z)] = -1
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
def route(o, code, s, t, m=60):
    S, T = ix(*s), ix(*t)
    x0, x1, z0, z1 = max(min(S[0], T[0]) - m, 0), min(max(S[0], T[0]) + m, NX - 1), max(min(S[1], T[1]) - m, 0), min(max(S[1], T[1]) + m, NZ - 1)
    ok = lambda c: x0 <= c[0] <= x1 and z0 <= c[1] <= z1 and (o[c] in (0, code))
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
            n2 = (c[0] + dx, c[1] + dy)
            if not ok(n2): continue
            ng = g + math.hypot(dx, dy) + (1.5 if d >= 0 and nd != d else 0)
            if ng < best.get((n2, nd), 1e9): best[(n2, nd)] = ng; par[(n2, nd)] = (c, d); heapq.heappush(q, (ng + h(n2), ng, n2, nd))
    return None
def simplify(a, pts, c):
    keep = [a, pts[0]] + [pts[i] for i in range(1, len(pts) - 1) if (round(pts[i + 1][0] - pts[i][0], 3), round(pts[i + 1][1] - pts[i][1], 3)) != (round(pts[i][0] - pts[i - 1][0], 3), round(pts[i][1] - pts[i - 1][1], 3))] + [pts[-1], c]
    return [p for i, p in enumerate(keep) if i == 0 or math.dist(p, keep[i - 1]) > 1e-4]
def mark_path(o, keep, code, w=W):
    for p, q in zip(keep, keep[1:]):
        m = max(int(math.dist(p, q) / .2), 1)
        for j in range(m + 1): mark(o, p[0] + (q[0] - p[0]) * j / m, p[1] + (q[1] - p[1]) * j / m, w / 2, w / 2, code, r=w / 2)
pads_of = {}
for f in b.GetFootprints():
    for p in f.Pads():
        nm = p.GetNetname()
        if nm.startswith("D") and nm != "DOUT_END" and p.IsOnLayer(F): pads_of.setdefault(nm, []).append(XY(p.GetPosition()))
for nm_, anchors_, prefs_, who_ in VNEED:                              # keep each via's first-choice spot free of data (soft: released before vias go in)
    for q_ in prefs_:
        if BRD.buffer(-1.3).contains(Point(q_)) and NOTCH_U.distance(Point(q_)) >= 1.3 and min(math.dist(q_, r_) for r_ in RODS) > ROD_V: mark(occF, q_[0], q_[1], .3, .3, -1, r=.3, g=.2 + W / 2); break
order = ["D%d" % (i + 1) for i in range(617)]
base = occF.copy(); hard, best_run = [], None
for it in range(4):
    occF[:] = base; res, fails = {}, []
    for nn in hard + [n for n in order if n not in hard]:
        a, c = pads_of[nn][:2]; code = net(nn).GetNetCode(); r = route(occF, code, a, c, 60 if nn != "D1" else 150)
        if not r: fails.append(nn); continue
        res[nn] = simplify(a, [xy(p) for p in r], c); mark_path(occF, res[nn], code)
    print("data pass", it, "failed", len(fails), fails[:12], flush=True)
    if best_run is None or len(fails) < len(best_run[1]): best_run = (dict(res), list(fails), occF.copy())
    if not fails: break
    hard = fails + [h for h in hard if h not in fails]
res, fails, occF[:] = best_run
for nn, keep in res.items(): trk(net(nn), W, keep); [ST.add(F, LineString([p, q]).buffer(W / 2), nn) for p, q in zip(keep, keep[1:])]
def vok_grid(code):
    """cells where a 0.6 via of this net fits on both outer layers"""
    pass
def route2(code, s, t, m=150):
    S, T = ix(*s) + (0,), ix(*t) + (0,); OC = (occF, occB); lo = (min(S[0], T[0]) - m, min(S[1], T[1]) - m); hi = (max(S[0], T[0]) + m, max(S[1], T[1]) + m)
    ok = lambda c: 0 <= c[0] < NX and 0 <= c[1] < NZ and lo[0] <= c[0] <= hi[0] and lo[1] <= c[1] <= hi[1] and OC[c[2]][c[0], c[1]] in (0, code)
    vok = lambda c: all(0 <= c[0] + a < NX and 0 <= c[1] + e < NZ and o[c[0] + a, c[1] + e] in (0, code) for o in OC for a in (-2, -1, 0, 1, 2) for e in (-2, -1, 0, 1, 2)) and min(math.dist(xy(c), r_) for r_ in RODS) > ROD_V + .1 and not any(SMDP[k].distance(Point(xy(c))) < .2 for k in SMDT.query(Point(xy(c)).buffer(.3)))
    h = lambda c: math.hypot(c[0] - T[0], c[1] - T[1]); q = [(h(S), 0.0, S)]; best = {S: 0.0}; par = {}
    while q:
        _, g, c = heapq.heappop(q)
        if best.get(c, 1e9) < g: continue
        if c == T:
            path = [c]
            while path[-1] in par: path.append(par[path[-1]])
            return path[::-1]
        for n2, w in [((c[0] + dx, c[1] + dy, c[2]), math.hypot(dx, dy)) for dx, dy in DIRS] + [((c[0], c[1], 1 - c[2]), 15.0)]:
            if not ok(n2) or (n2[2] != c[2] and not vok(n2)): continue
            if g + w < best.get(n2, 1e9): best[n2] = g + w; par[n2] = c; heapq.heappush(q, (g + w + h(n2), g + w, n2))
    return None
DATA_VIAS = []
left = []
for nn in fails:
    a, c = pads_of[nn][:2]; code = net(nn).GetNetCode(); r = route2(code, a, c)
    if not r: left.append(nn); continue
    trk(net(nn), W, [a, xy(r[0])]); trk(net(nn), W, [xy(r[-1]), c])
    segs = []; cur = [r[0]]
    for i in range(1, len(r)):
        if r[i][2] != r[i - 1][2]:
            segs.append(cur); mkvia(net(nn), xy(r[i])); DATA_VIAS.append((xy(r[i]), nn)); cur = [r[i]]
        else: cur.append(r[i])
    segs.append(cur)
    for sg in segs:
        pts = [xy(p) for p in sg]; l = B if sg[0][2] else F
        if len(pts) > 1:
            k = simplify(pts[0], pts[1:-1] or [pts[0]], pts[-1]) if len(pts) > 2 else pts; trk(net(nn), W, k, l); mark_path(occB if l == B else occF, k, code)
            [ST.add(l, LineString([p, q]).buffer(W / 2), nn) for p, q in zip(k, k[1:]) if math.dist(p, q) > 1e-4]
    for p, _ in DATA_VIAS[-4:]:
        mark(occF, p[0], p[1], .3, .3, code, r=.3); mark(occB, p[0], p[1], .3, .3, code, r=.3)
for p, nn in DATA_VIAS: ST.vias.append((p, nn)); ST.add("all", Point(p).buffer(.3), nn)
print("data on two layers:", len(fails) - len(left), "still open:", left, "data mm", round(sum(math.dist(p, q) for k in res.values() for p, q in zip(k, k[1:]))))
# ---------------- power vias
EDGE_IN = BRD.buffer(-1.3)
RV = [ROD_V]; ROD_RELAXED = []                                         # rod ends: 7.3 first; main-battery 2026-12-04: corner vias may come to 6.3 (copper >= 6.0)
NL = [2.3]                                                                # notch rule for power copper: 2.0 first, then the listed 1.0 exception band
_P0 = BRD.buffer(-1.0, join_style=2).difference(NOTCH_U.buffer(2.0))
def _main(g): g = g.buffer(-.45); return max(g.geoms, key=lambda q: q.area) if g.geom_type != "Polygon" else g
CORE = {"+5V": _main(_P0.difference(shapely.union_all([Point(r_).buffer(6.0) for r_ in RODS]))), "GND": _main(_P0.difference(shapely.union_all([Point(r_).buffer(3.5) for r_ in RODS])))}
def via_ok(p, nm):
    if not EDGE_IN.contains(Point(p)) or NOTCH_U.distance(Point(p)) < NL[0]: return False
    if nm in CORE and (CORE[nm].distance(Point(p)) > (1.2 if NOTCH_U.distance(Point(p)) < 2.3 else 0)): return False   # must land on the main piece of its plane
    if any(math.dist(p, s) < 5.05 + .35 for s in STAND) or any(math.dist(p, r_) < (max(RV[0], 6.55) if nm == "+5V" else RV[0]) for r_ in RODS): return False   # +5V on In2 (rod keep-out 6.0): at 6.31 the via sat on a plane island cut off by GND antipads
    if any(math.dist(p, v) < .95 for v, _ in ST.vias): return False
    if any(SMDP[k].distance(Point(p)) < .2 for k in SMDT.query(Point(p).buffer(.3))): return False   # drill (r 0.15) + 0.05 off every SMD pad
    d = Point(p).buffer(.3)
    for l in (F, B):
        for k in ST.T[l].query(d.buffer(1.05)):
            gm, n2 = ST.items[l][k]
            if n2 == nm: continue
            lim = 1.0 if {nm, n2} == {"GND", "GND_IN"} else (.27 if n2 == "#hole" else .22)
            if gm.distance(d) < lim: return False
    return True
def track_ok(p, q, nm, w=.3):
    if math.dist(p, q) < 1e-6: return True
    ln = LineString([p, q]).buffer(w / 2)
    if not BRD.buffer(-1.0).contains(ln) or NOTCH_U.distance(ln) < NL[0] - .3 or any(Point(s).distance(ln) < 5.05 for s in STAND): return False
    for k in ST.T[F].query(ln.buffer(.3)):
        gm, n2 = ST.items[F][k]
        if n2 != nm and gm.distance(ln) < (1.0 if {nm, n2} == {"GND", "GND_IN"} else .22): return False
    for v, n2 in ST.vias:
        if n2 != nm and Point(v).buffer(.3).distance(ln) < .22: return False
    return True
def put_via(nm, p, anchor):
    v = mkvia(net(nm), p); ST.vias.append((p, nm)); g = Point(p).buffer(.3)
    for l in (F, B): ST.items[l].append((g, nm))
    if anchor is not None and math.dist(anchor, p) > .01:
        trk(net(nm), .3, [anchor, p]); ST.items[F].append((LineString([anchor, p]).buffer(.15), nm))
    ST.tree()
ST.tree()
for p in F1V: assert via_ok(p, "GND"), ("F1 GND via", p); put_via("GND", p, None)
deferred = []; RELAXED = []
def place_all(needs, out):
  for nm, anchors, prefs, who in needs:
    RV[0] = 6.3 if who in RODOK else ROD_V
    done = False
    for q in prefs:
        a = min(anchors, key=lambda t: math.dist(t, q))
        if via_ok(q, nm) and track_ok(a, q, nm): put_via(nm, q, a); done = True; break
    if not done:
        cand = sorted(((math.dist(a, (a[0] + r * math.cos(t), a[1] + r * math.sin(t))) + 0.0, a, (a[0] + r * math.cos(t), a[1] + r * math.sin(t))) for a in anchors for r in np.arange(.9, 3.21, .15) for t in np.arange(0, 2 * math.pi, math.pi / 16)), key=lambda c: c[0])
        for _, a, q in cand:
            if via_ok(q, nm) and track_ok(a, q, nm): put_via(nm, q, a); done = True; break
    if not done: out.append((nm, anchors, prefs, who))
    elif NL[0] < 2.3: RELAXED.append(who)
d1 = []; place_all(VNEED, d1); NL[0] = 1.3; place_all(d1, deferred); deferred = [(nm, a, w) for nm, a, _, w in deferred]
print("relaxed (1.0-2.0 mm from a notch):", RELAXED)
print("power vias placed", len(ST.vias) - len(DATA_VIAS), "deferred to stubs", len(deferred), [d[2] + ":" + d[0] for d in deferred][:20], flush=True)
# A* stubs (F.Cu, 0.3 mm) from a pad to the nearest spot where a via fits
occS = np.zeros((NX, NZ), dtype=np.int32); occS[~shapely.contains_xy(BRD.buffer(-1.15), _y, _z)] = -1
for hy, hz in STAND: occS[(_y - hy) ** 2 + (_z - hz) ** 2 < 5.25 ** 2] = -1
for gm in NOTCH: occS[shapely.contains_xy(gm.buffer(1.15), _y, _z)] = -1
for gm, nm in ST.items[F]: mark_geom(occS, gm, code_of(nm), g=.22 + .15)
def stub(nm, anchors):
    code = net(nm).GetNetCode(); q = []; best = {}; par = {}
    for a in anchors: S = ix(*a); best[S] = 0.0; q.append((0.0, S))
    heapq.heapify(q); n_ = 0
    while q:
        g, c = heapq.heappop(q); n_ += 1
        if best.get(c, 1e9) < g or g > 60: continue
        p = xy(c)
        if g > 3 and (via_ok(p, nm) or any(math.dist(p, v) < .15 for v, n3 in ST.vias if n3 == nm and min(math.dist(v, r_) for r_ in RODS) >= RV[0])):
            path = [c]
            while path[-1] in par: path.append(par[path[-1]])
            return [xy(t) for t in path[::-1]]
        for dx, dy in DIRS:
            n2 = (c[0] + dx, c[1] + dy)
            if not (0 <= n2[0] < NX and 0 <= n2[1] < NZ) or occS[n2] not in (0, code): continue
            ng = g + math.hypot(dx, dy)
            if ng < best.get(n2, 1e9): best[n2] = ng; par[n2] = c; heapq.heappush(q, (ng, n2))
    return None
still = []
deferred.sort(key=lambda d: -min(math.dist(d[1][0], r_) for r_ in RODS))
for nm, anchors, who in deferred:
    RV[0] = 6.3 if who in RODOK else ROD_V
    pth = stub(nm, anchors)
    if not pth: still.append((who, nm)); continue
    k = simplify(pth[0], pth[1:-1] or [pth[0]], pth[-1]) if len(pth) > 2 else pth
    a = min(anchors, key=lambda t: math.dist(t, k[0])); k = [a] + k[1:]
    hit_ = [v for v, n3 in ST.vias if n3 == nm and math.dist(k[-1], v) < .15]
    if hit_: k[-1] = hit_[0]
    trk(net(nm), .3, k); [ST.items[F].append((LineString([p_, q_]).buffer(.15), nm)) for p_, q_ in zip(k, k[1:]) if math.dist(p_, q_) > 1e-4]
    hit = [v for v, n3 in ST.vias if n3 == nm and math.dist(k[-1], v) < .15]
    if hit: k[-1] = hit[0]
    mark_path(occS, k, net(nm).GetNetCode(), w=.3)
    if not hit: put_via(nm, k[-1], None)
    mark(occS, k[-1][0], k[-1][1], .3, .3, net(nm).GetNetCode(), r=.3, g=.37)
    print("stub", who, nm, "mm %.1f" % sum(math.dist(p_, q_) for p_, q_ in zip(k, k[1:])))
if still:                                                                # last resort, corners only: vias at >= 6.3 mm from the rod centre (main-battery, 2026-12-04)
    RV[0] = 6.3; again = [(nm, a, w) for (w, nm) in still for (nm2, a, w2) in deferred if w2 == w and nm2 == nm]; still = []; seen = set()
    for nm, anchors, who in again:
        key = (who, nm, tuple(anchors[0]))
        if key in seen: continue
        seen.add(key); pth = stub(nm, anchors)
        if not pth: still.append((who, nm)); continue
        k = simplify(pth[0], pth[1:-1] or [pth[0]], pth[-1]) if len(pth) > 2 else pth
        a = min(anchors, key=lambda t: math.dist(t, k[0])); k = [a] + k[1:]
        hit = [v for v, n3 in ST.vias if n3 == nm and math.dist(k[-1], v) < .15]
        if hit: k[-1] = hit[0]
        trk(net(nm), .3, k); [ST.items[F].append((LineString([p_, q_]).buffer(.15), nm)) for p_, q_ in zip(k, k[1:]) if math.dist(p_, q_) > 1e-4]
        mark_path(occS, k, net(nm).GetNetCode(), w=.3)
        if not hit: put_via(nm, k[-1], None)
        mark(occS, k[-1][0], k[-1][1], .3, .3, net(nm).GetNetCode(), r=.3, g=.37); ROD_RELAXED.append((who, nm, [round(v, 2) for v in k[-1]], round(min(math.dist(k[-1], r_) for r_ in RODS), 2)))
    print("rod-relaxed vias (>= 6.3 mm):", ROD_RELAXED)
print("power vias with no place:", still)
# ---------------- fiducials (F.Cu 1 mm, mask 2 mm, 0.8 clearance)
def fid(ref, y, z):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue("FID"); f.SetPosition(P(y, z)); f.SetAttributes(pcbnew.FP_SMD | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); p = pcbnew.PAD(f); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(1, 1)); ls = pcbnew.LSET(); ls.AddLayer(F); ls.AddLayer(pcbnew.F_Mask); p.SetLayerSet(ls); p.SetLocalSolderMaskMargin(MM(.5)); p.SetLocalClearance(MM(.8)); p.SetPosition(P(y, z)); f.Add(p); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
ST.tree()
def clear_spot(y0, z0):
    for r in range(0, 200):
        for a in range(24 if r else 1):
            q = (y0 + r * .3 * math.cos(a * math.pi / 12), z0 + r * .3 * math.sin(a * math.pi / 12)); d = Point(q).buffer(2.2)
            if BRD.buffer(-2.0).contains(Point(q)) and not any(gm.intersects(d) for k in ST.T[F].query(d) for gm in [ST.items[F][k][0]]) and all(math.dist(q, v) > 2.6 for v, _ in ST.vias): return q
for i, (y, z) in enumerate(((-66, 262), (66, 262), (-66, 62))):
    q = clear_spot(y, z); fid("FID%d" % (i + 1), *q); ST.items[F].append((Point(q).buffer(1.4), "#fid")); ST.tree(); print("FID%d" % (i + 1), [round(v, 2) for v in q])
# ---------------- zones
def zone(n, l, outline, prio=0, clr=.3, conn=pcbnew.ZONE_CONNECTION_THERMAL):
    z = pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(n); z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(.25)); z.SetThermalReliefGap(MM(.3)); z.SetThermalReliefSpokeWidth(MM(.5)); z.SetPadConnection(conn); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetAssignedPriority(prio)
    o = z.Outline(); o.NewOutline()
    for y, zz in list(outline.exterior.coords)[:-1]: o.Append(P(y, zz))
    for h in outline.interiors:
        o.NewHole()
        for y, zz in list(h.coords)[:-1]: o.Append(P(y, zz), -1, o.HoleCount(0) - 1)
    b.Add(z); return z
PLANE = BRD.buffer(-1.0, join_style=2).difference(NOTCH_U.buffer(2.0))
_near = [Point(v).buffer(.9) for v, nm_ in ST.vias if NOTCH_U.distance(Point(v)) < 2.3]          # listed exception: plane reaches vias placed 1.0-2.0 mm from a notch
if _near: PLANE = PLANE.union(shapely.union_all(_near).buffer(.3).intersection(BRD.buffer(-1.0, join_style=2).difference(NOTCH_U.buffer(1.0)))).buffer(.01).buffer(-.01)
PLANE = max(PLANE.geoms, key=lambda g: g.area) if PLANE.geom_type != "Polygon" else PLANE
print("plane: vias reached inside the 2.0 notch band", len(_near))
zone(G, I1, PLANE); zone(V5, I2, PLANE)
zone(GIN, B, GIN_POLY, prio=5, conn=pcbnew.ZONE_CONNECTION_FULL); zone(G, B, GL_POLY, prio=5, conn=pcbnew.ZONE_CONNECTION_FULL)
def rule_area(layers, shape, vias=False):
    k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(not vias); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET(); [ls.AddLayer(l) for l in layers]; k.SetLayerSet(ls); o = k.Outline(); o.NewOutline()
    for y, zz in list(shape.exterior.coords)[:-1]: o.Append(P(y, zz))
    b.Add(k)
for hy, hz in STAND: rule_area([F, I1, I2, B], Point(hy, hz).buffer(5.05, quad_segs=12))
for hy, hz in RODS:
    rule_area([B], Point(hy, hz).buffer(ROD_R, quad_segs=24), vias=True)                            # B.Cu: 7.05 (vias checked by the gate: 7.3, corners >= 6.3)
    rule_area([I2], Point(hy, hz).buffer(6.0, quad_segs=24), vias=True)                             # In2 0.2 mm inside the back: 6.0 (main-battery 2026-12-04: outside the M6 nut corner circle 5.77)
    rule_area([I1, I2, B], Point(hy, hz).buffer(3.5, quad_segs=24))                                   # over the rod tip: no inner/back copper, no via (F.Cu pixels sit on the plate grid)
rule_area([B], FUSE_UNDER)                                                     # nothing on B.Cu under the fuse body
ds.m_MinResolvedSpokes = 1
# ---------------- corner surgery by the lower rod ends: In2 cannot reach the strip between the 6.0 rod keep-out and the edge, so these
# groups are fed on F.Cu instead. Deletes named copper (asserted to exist), then the hand links below; DRC (0 unconnected) proves the result.
def _near(a, q, tol=.03): return math.dist(a, q) < tol
def _drop(nm, pts):                                    # remove vias at, and F.Cu tracks with an endpoint at, any of pts (net nm)
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() != nm: continue
        e = [XY(t.GetPosition())] if t.GetClass() == "PCB_VIA" else [XY(t.GetStart()), XY(t.GetEnd())]
        if (t.GetClass() == "PCB_VIA" or t.GetLayer() == F) and any(_near(a, q) for a in e for q in pts): b.Remove(t); n += 1
    return n
def _chain(nm, start, stop):                           # remove the F.Cu path of net nm from via 'start' up to point 'stop' (a pad centre), via included
    pts, seen, n = [start], set(), 0
    while pts:
        p = pts.pop()
        if p in seen or _near(p, stop): continue
        seen.add(p)
        for t in list(b.GetTracks()):
            if t.GetNetname() != nm: continue
            if t.GetClass() == "PCB_VIA":
                if _near(XY(t.GetPosition()), p): b.Remove(t); n += 1
                continue
            a, c = XY(t.GetStart()), XY(t.GetEnd())
            if t.GetLayer() == F and (_near(a, p) or _near(c, p)): b.Remove(t); n += 1; pts.append(c if _near(a, p) else a)
    return n
_n = [_drop("+5V", [(-78.0, 54.0)]), _drop("GND", [(-78.4, 52.4), (-78.4, 51.0)]), _drop("GND", [(-78.2, 52.6), (-78.2, 50.8), (-78.0, 52.6)]), _chain("+5V", (65.4, 50.8), (75.81, 49.61))]
print("corner surgery removed", _n); assert all(_n), _n
_a, _c = (lambda r: XY(b.FindFootprintByReference(r).FindPadByNumber("1").GetPosition()))("C599"), XY(b.FindFootprintByReference("C558").FindPadByNumber("1").GetPosition())
assert abs(_a[0] - _c[0]) < .01, (_a, _c)
trk(V5, .3, [_a, _c]); mkvia(V5, (_a[0], 51.7))                                       # C599 +5V up to C558 +5V; via mid-way (6.6 mm from the rod, In2 reached from the north)
_g = XY(b.FindFootprintByReference("C580").FindPadByNumber("2").GetPosition())
_zb = [max(XY(t.GetStart())[1], XY(t.GetEnd())[1]) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname() == "GND" and t.GetLayer() == F
       and min(XY(t.GetStart())[0], XY(t.GetEnd())[0]) < _g[0] < max(XY(t.GetStart())[0], XY(t.GetEnd())[0]) and 50.8 < XY(t.GetStart())[1] < 52 and abs(XY(t.GetStart())[1] - XY(t.GetEnd())[1]) < .01]
assert len(_zb) == 1, _zb
trk(G, .3, [_g, (_g[0], _zb[0])])
_a, _c = (lambda r: XY(b.FindFootprintByReference(r).FindPadByNumber("2").GetPosition()))("C558"), XY(b.FindFootprintByReference("C559").FindPadByNumber("2").GetPosition())
assert abs(_a[1] - _c[1]) < .01 and _c[0] - _a[0] > 5, (_a, _c)
trk(G, .3, [_a, _c])                                                                    # C558/C599 GND east over the rod tip (F.Cu only) to the C559 GND group: no GND via fits in the strip                                                       # C580 GND up to the C579 GND line (the +5V detour that blocked it is gone)
# ---------------- two hand links by the lower rod ends (the via placer finds no plane-reaching spot there; DRC proves them)
def _pad(r, n): return XY(b.FindFootprintByReference(r).FindPadByNumber(n).GetPosition())
_a, _c = _pad("C599", "2"), _pad("C558", "2"); assert abs(_a[0] - _c[0]) < .01 and math.dist(_a, (-77.04, 49.88)) < .05, (_a, _c)
trk(G, .3, [_a, _c])                                                                    # C599 GND up to C558 GND (connected), clear column y -77.04
_a = _pad("C579", "1"); assert math.dist(_a, (75.81, 49.61)) < .05, _a
_c = _pad("C578", "1"); assert math.dist(_c, (75.61, 55.74)) < .05, _c
trk(V5, .3, [_a, (76.67, _a[1]), (76.67, 53.2)])                                       # C579/LED579 +5V north between C579.2 and the D579 track
trk(V5, .25, [(76.67, 53.2), (76.425, 53.42), (76.425, 55.3), _c])                      # 0.67 mm gap C578.2 | LED578.2: 0.25 mm neck (one pixel, < 40 mA); DRU exception "NECK579"
_k = pcbnew.ZONE(b); _k.SetIsRuleArea(True); _k.SetZoneName("NECK579"); 
for _f in (_k.SetDoNotAllowZoneFills, _k.SetDoNotAllowTracks, _k.SetDoNotAllowVias, _k.SetDoNotAllowPads, _k.SetDoNotAllowFootprints): _f(False)
_k.SetLayer(F); _o = _k.Outline(); _o.NewOutline()
for _y, _z in ((76.2, 53.0), (76.9, 53.0), (76.9, 55.6), (76.2, 55.6)): _o.Append(P(_y, _z))
b.Add(_k)
# ---------------- silk: drop footprint graphics that cross the outline or a hole (J1 body outline past the top edge, LED20 pin-1 ring over the J1 peg)
_holes = [p for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]
for f in b.GetFootprints():
    for g in list(f.GraphicalItems()):
        if g.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS) or g.GetClass() == "PCB_TEXT": continue
        if g.GetWidth() < MM(.15): g.SetWidth(MM(.15))                                    # silk >= 0.15 mm (review REV C m1)
        bb = g.GetBoundingBox(); c = [XY(pcbnew.VECTOR2I(x, y)) for x in (bb.GetLeft(), bb.GetRight()) for y in (bb.GetTop(), bb.GetBottom())]
        if not all(BRD.buffer(-.3).contains(Point(q)) for q in c) or any(box(min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c)).distance(Point(XY(h.GetPosition()))) < h.GetDrillSize().x / 2e6 + .3 for h in _holes): f.Remove(g); print("silk dropped", f.GetReference())
# ---------------- every track and via must touch only pads of its own net
bad = []
for t in b.GetTracks():
    for q in ([t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd(), pcbnew.VECTOR2I((t.GetStart() + t.GetEnd()).x // 2, (t.GetStart() + t.GetEnd()).y // 2)]):
        for f in b.GetFootprints():
            o = f.GetPosition()
            if abs(o.x - q.x) > MM(9) or abs(o.y - q.y) > MM(9): continue
            for p in f.Pads():
                if p.GetNetCode() and p.GetNetCode() != t.GetNetCode() and (t.GetClass() == "PCB_VIA" or p.IsOnLayer(t.GetLayer())) and p.HitTest(q): bad.append((f.GetReference(), p.GetNumber(), p.GetNetname(), t.GetNetname()))
print("copper on a foreign pad:", sorted(set(bad))[:10]); assert not bad
with open(os.path.join(HERE, "led_map.csv"), "w") as fh:
    fh.write("pixel,index,k,j,y_mm,z_mm,use\n")
    for i, n in enumerate(CHAIN): fh.write("%d,%d,%d,%d,%.3f,%.3f,%s\n" % (i + 1, i, n[0], n[1], *node(*n), "charge_bar" if n[0] == 33 else "matrix"))
pcbnew.SaveBoard(OUT, b); print("saved", len(CHAIN), "pixels; data fails", len(left), "power unplaced", len(still))

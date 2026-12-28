"""Worst-case gaps between bare conductors at different nodes, v17. Every rigid part may shift (dx, dy) and turn (th) as far as its fasteners' hole play lets it;
one linear program over ALL joints finds the smallest gap, so play a joint removes isn't counted twice. It is an achievable position (linear in the turn, which stays under 6 deg), less the cut and height tolerance;
0.0 means the parts can touch. Run after the STL export: worst_gaps17.py [--main]"""
import os, sys, math, itertools, json
import numpy as np, trimesh
from scipy.optimize import linprog
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.abspath(__file__)) + "/"; STL = R + "out_tower17/stl/"
CU_E, G10_E, G = 0.13, 0.23, 0.1                     # cut edge: copper laser +-.005 in, G10 waterjet +-.009 in (bay17.py's own note)
BEND = 0.38                                  # SCS bend +-.015 in (docs/structure.md)
COAT = 0.13                                  # coat up to .005 in per side
CELL_T = (-0.20, 0.15)                       # one cell against 36.35: thick 36.55 / thin 36.30 less 0.10 clamp loss (docs/cells.md, our eight)
STUD = 0.5                                   # stud weld position on the cell lid, UNCONFIRMED
sys.path[:0] = [R]
import bay17 as b
NA_SL = b.NODE_A_SL                           # the pack - bar's node-A hole is a slot along y (24 Dec)
P = dict(T1=b.T1, T2=b.T2, FOOT=b.FOOT, M10=(123., -2.), TOP=b.ST_MAIN, M2151=(b.X2151, b.Y2151), NB=b.NODE_B, NA=(-134., -59.), NC=(-45.5, -66.5), SBN=(-45.4, -47.), SBP=(-18.6, -47.),
         S1=b.ST_INV, S2=b.ST_CHG)
CX = [155.9 - 7.95 - .254 - 18.175 - (7 - k) * 36.604 for k in range(8)]
KEY = (b.KEY_X[0], b.KEY_Y0, b.KEY_Y1, b.KEY_FIT)
SO = [(-135., -27.), (-55., -72.), (40., -72.), (90., -73.), (86., -25.)]

def joints(strap=True, swell=0.0, pslot=2.5, stop=b.PL_STOP, aim=3.0):
    """(body a, body b, point, play x-, play x+, play y, round?) : |motion of a - motion of b| at the point."""
    J = []
    r = lambda a, b, p, c: J.append((a, b, p, c, c, c, True))
    s = lambda a, b, p, xm, xp, y: J.append((a, b, p, xm, xp, y, False))
    for k in range(7, -1, -1):                                     # stack grows from the front end plate rearward
        half = 0.5 if k == 7 else 1.0; up = f"cell{k+1}" if k < 7 else "EP"
        s(f"cell{k}", up, (CX[k], 0), -CELL_T[0] * half + swell / 8 * half, CELL_T[1] * half, 9.); s(f"cell{k}", "EP", (CX[k], 0), 9., 9., .5)
        J.append(("TH", f"cell{k}", "EP", 0.004))
    s("REP", "cell0", (CX[0], 0), .2, .15, 9.); s("REP", "EP", (-150, 0), 9., 9., .3); J.append(("TH", "REP", "EP", 0.004))
    def studs(bar, ks, y, slot):
        for k in ks:
            c = slot[k] if isinstance(slot, dict) else slot
            s(bar, f"cell{k}", (CX[k], y), c + .3 + STUD, c + .3 + STUD, .3 + STUD)
    studs("PPOS", (6, 7), -33.5, pslot); studs("PNEG", (0, 1), -33.5, 2.5)
    studs("BA", range(4), 33.5, {0: 0, 1: 1.5, 2: 1.5, 3: 1.5}); studs("BB", range(2, 6), -33.5, {2: 0, 3: 1.5, 4: 1.5, 5: 1.5}); studs("BC", range(4, 8), 33.5, {7: 0, 4: 1.5, 5: 1.5, 6: 1.5})
    for y in (-48., 55.): r("DECK", "EP", (151.9, y), .15 + .10)     # hole 4.3 on M4, tapped position 0.10
    s("DECK", "REP", (-149, 0), 9., .4, .3)
    for q in SO: r("PLATE", "DECK", q, .4)                          # 4.4 holes on M4, top and bottom of the standoff
    r("BFOOT", "PLATE", P["FOOT"], .25); r("INBAR", "BFOOT", P["FOOT"], .3); r("INBAR", "CONT", P["T1"], .3); r("RAIL", "CONT", P["T2"], .3)
    s("CONT", "PLATE", P["T1"], 1.2, 1.2, 1.2)
    r("B2151", "PLATE", P["M2151"], .25); r("RAIL", "B2151", P["M2151"], .265); r("BLK2", "B2151", P["M2151"], .165); J.append(("TH", "BLK2", "RAIL", math.radians(aim)))
    r("NRAIL", "BNB", P["NB"], .3); r("BNB", "PLATE", P["NB"], .25); r("SHUNT", "BNB", P["NB"], .3); r("SHUNT", "BNA", P["NA"], .3); s("PNEG", "BNA", P["NA"], .3, .3, .3 + NA_SL)
    r("SB", "RAIL", P["SBP"], .15); r("SB", "NRAIL", P["SBN"], .15); r("SB", "PLATE", P["SBP"], .5)
    r("BM10", "PPOS", P["M10"], .265); r("BLK5", "BM10", P["M10"], .165); J.append(("TH", "BLK5", "PPOS", math.radians(15 if not strap else 10)))
    if strap: r("STRAP", "BFOOT", P["FOOT"], .2); r("STRAP", "BLK5", P["TOP"], .3)
    else: J.append(("TH", "STRAP", "INBAR", 0.0)); r("STRAP", "INBAR", P["FOOT"], 0.0)
    r("CHASSIS", "EP", (0, 0), .5); J.append(("TH", "CHASSIS", "EP", .003)); r("CONV", "DECK", (0, 0), .4); J.append(("TH", "CONV", "DECK", .003))
    for q in ("BFOOT", "B2151", "BNB", "BNA", "BM10", "SB", "CONT"): J.append(("TH", q, "EP", .05 if q != "BM10" else .3))      # hex heads in pockets; round parts
    if stop:                                                    # G10 edge that catches the pack + riser: (x of edge, y)
        J.append(("STOPX", "BM10", "PLATE", (133.9, -2.), stop - 133.9 + G + G10_E))      # the M10 flange head (O21.8, z 246.8 to 249.8) meets the bay plate's strip edge
    if stop:                                                    # the G10 key beside the 5191 (bay17.g10_key): block side x 133.0 against the key's face; key play in its slot, cut edges of key and plate, block outline
        for y in KEY[1:3]: J.append(("STOPX", "BLK5", "PLATE", (133.0, y), KEY[0] - 133.0 + KEY[3] + 2 * G10_E + G))
    for n, a, b, c, play in (("L_pi", "BLK2", None, "S1", .2), ("L_pc", "BLK2", None, "S2", .2), ("L_nb", "BNB", None, "NB", .2), ("L_nc", "NRAIL", None, "NC", .25), ("L_na", "BNA", None, "NA", .2)):
        r(n, a, P[c], play); J.append(("TH", n, "PLATE", math.radians(aim)))
    return J

class Play:
    def moved(self, n, p, t=1.0):
        """points p of body n after the last solved worst-case motion, scaled by t (the set of allowed motions is convex and holds 0)"""
        if n not in self.ix: return p
        dx, dy, th = t * self.x[3 * self.ix[n]:3 * self.ix[n] + 3]; return p + np.c_[dx - th * p[:, 1], dy + th * p[:, 0], np.zeros(len(p))]
    def __init__(self, J):
        self.J = J; b = set()
        for j in J: b |= set(j[1:3]) if j[0] in ("TH", "STOPX") else set(j[:2])
        self.ix = {n: i for i, n in enumerate(sorted(b - {"EP"}))}; self.n = 3 * len(self.ix); A, B = [], []
        def row(a, b, p, nx, ny):
            v = np.zeros(self.n); self.add(v, a, p, nx, ny, 1); self.add(v, b, p, nx, ny, -1); return v
        for j in J:
            if j[0] == "TH":
                v = np.zeros(self.n)
                for n, sg in ((j[1], 1), (j[2], -1)):
                    if n in self.ix: v[3 * self.ix[n] + 2] = sg * .01
                A += [v, -v]; B += [j[3] * .01 * 100] * 2; A[-2] = v * 100; A[-1] = -v * 100
            elif j[0] == "STOPX": A.append(row(j[1], j[2], j[3], 1, 0)); B.append(j[4])
            else:
                a, b, p, xm, xp, y, rnd = j
                for nx, ny, c in ((1, 0, xp), (-1, 0, xm), (0, 1, y), (0, -1, y)): A.append(row(a, b, p, nx, ny)); B.append(c)
                if rnd:
                    for nx, ny in itertools.product((.7071, -.7071), repeat=2): A.append(row(a, b, p, nx, ny)); B.append(xp)
        self.A, self.b = np.array(A), np.array(B)
    def add(self, v, n, p, nx, ny, sg):
        if n in self.ix:
            i = 3 * self.ix[n]; v[i] += sg * nx; v[i + 1] += sg * ny; v[i + 2] += sg * (nx * -p[1] + ny * p[0])
    def move(self, a, pa, b, pb, n):
        """most negative n.(uA(pa) - uB(pb))"""
        self.x = None
        if a == b: return 0.0
        c = np.zeros(self.n); self.add(c, a, pa, n[0], n[1], 1); self.add(c, b, pb, n[0], n[1], -1)
        if not c.any(): return 0.0
        r = linprog(c, A_ub=self.A, b_ub=self.b, bounds=(None, None), method="highs")
        if r.status != 0: raise RuntimeError(f"{a}/{b}: LP {r.message}")
        self.x = r.x
        return r.fun

def samples(m, box=None, d=1.0):
    """vertices and surface points; the edges too (a cut plate's smallest gap runs along an edge)"""
    e = m.vertices[m.edges_unique]; L = np.linalg.norm(e[:, 1] - e[:, 0], axis=1); pts = [m.vertices]
    if box is not None:
        lo, hi = np.minimum(e[:, 0], e[:, 1]), np.maximum(e[:, 0], e[:, 1]); k = ((hi >= box[0]) & (lo <= box[1])).all(1); e, L = e[k], L[k]
    for (a, b), l in zip(e, L):
        if l > d: pts.append(a + np.linspace(0, 1, int(min(l / d, 400)) + 2)[1:-1, None] * (b - a))
    pts.append(m.sample(min(40000, int(m.area / 1.0)), seed=1)); q = np.vstack(pts)
    return q if box is None else q[((q >= box[0]) & (q <= box[1])).all(1)]

def worst(play, ma, a, mb, b, ea, eb, ez=0.5, reach=9.0, cands=8):
    """(nominal, worst, point on a, point on b). ea, eb: edge tolerance; ez: height tolerance between the two parts."""
    bx = lambda m: np.array([m.bounds[0] - reach, m.bounds[1] + reach]); far = lambda m, o: (m.bounds[0] > bx(o)[1]).any() or (m.bounds[1] < bx(o)[0]).any()
    if far(ma, mb): return None
    pa, pb = samples(ma, bx(mb)), samples(mb, bx(ma))
    if not len(pa) or not len(pb): return None
    rng = np.random.default_rng(0); cut = lambda q: q if len(q) <= 9000 else q[rng.choice(len(q), 9000, replace=False)]
    pa, pb = cut(pa), cut(pb)
    def near(qa, qb):
        d, i = cKDTree(qb).query(qa); return d, i
    d, i = near(pa, pb); g0 = float(d.min())
    if g0 > reach: return None
    loss = lambda n: (ea + eb) * math.hypot(n[0], n[1]) + ez * abs(n[2])
    k = int(d.argmin()); w = pa[k] - pb[i[k]]; best = [g0 - loss(w / max(g0, 1e-9)), pa[k], pb[i[k]]]
    ok = np.flatnonzero(d < g0 + 7); sel = [k]; dm = np.linalg.norm(pa[ok] - pa[k], axis=1)      # start points spread over the facing edges: the worst point is often a corner
    for _ in range(min(cands, len(ok)) - 1):
        q = int((dm - 1.2 * (d[ok] - g0)).argmax()); sel.append(int(ok[q])); dm = np.minimum(dm, np.linalg.norm(pa[ok] - pa[ok[q]], axis=1))
    for k in sel:
        p, q = pa[k], pb[i[k]]; dn = p - q
        for it in range(6):                                          # move to the allowed position that brings p and q closest, find the new closest pair there, repeat
            L = np.linalg.norm(dn)
            if L < 1e-6: break
            play.move(a, p, b, q, dn / L)
            if a == b or play.x is None: break
            old = best[0]; low = None
            for t in (.4, .7, .85, 1.0):
                A, B = play.moved(a, pa, t), play.moved(b, pb, t); e, j = near(A, B); m = int(e.argmin()); w = A[m] - B[j[m]]; g = e[m] - loss(w / max(e[m], 1e-9))
                if low is None or g < low[0]: low = (g, pa[m], pb[j[m]], w)
            if low[0] < best[0]: best = list(low[:3])
            p, q, dn = low[1:]
            if low[0] >= old - .03 and it > 0: break
        if best[0] <= 0.0: break                                       # it can touch: no need for more
    return g0, max(best[0], 0.0) if best[0] > -.05 else 0.0, np.round(best[1], 1).tolist(), np.round(best[2], 1).tolist()

# part -> (node, body, edge tolerance). ".f/.r": the front or rear pieces of a part drawn as one.  Nodes: see NAMES
C = CU_E
PARTS = {"bus_pack_pos": ("PACK+", "PPOS", C), "bs5191_strap": ("PACK+", "BLK5", G), "bs5191_fuse_0_bot": ("PACK+", "BLK5", G), "bolt_5191": ("PACK+", "BM10", G), "nut_5191_m10": ("PACK+", "BM10", .3),
    "bs5191_fuse_0_top": ("FUSED+", "BLK5", G), "bs5191_stud_0": ("FUSED+", "BLK5", G), "strap_main": ("FUSED+", "STRAP", C), "nut_strap_top": ("FUSED+", "BLK5", .3), "ring_pos_bplus": ("FUSED+", "BLK5", .3),
    "bus_mod_in": ("FUSED+", "INBAR", C), "bolt_foot": ("FUSED+", "BFOOT", G), "nut_foot": ("FUSED+", "BFOOT", .3), "hw_foot_disc": ("FUSED+", "BFOOT", .3), "hw_ct_stud_0": ("FUSED+", "CONT", G), "hw_ct_disc_0": ("FUSED+", "CONT", .3), "nut_ct_0": ("FUSED+", "CONT", G),
    "hw_ct_stud_1": ("RAIL+", "CONT", G), "hw_ct_disc_1": ("RAIL+", "CONT", .3), "nut_ct_1": ("RAIL+", "CONT", G), "bus_mod_pos": ("RAIL+", "RAIL", C), "bolt_2151": ("RAIL+", "B2151", G), "nut_2151_m10": ("RAIL+", "B2151", .3),
    "bs2151_strap": ("RAIL+", "BLK2", G), "bs2151_fuse_0_bot": ("RAIL+", "BLK2", G), "bs2151_fuse_1_bot": ("RAIL+", "BLK2", G), "sb175_contact_pos": ("RAIL+", "SB", G), "hw_sb_stud_pos": ("RAIL+", "SB", G), "hw_sb_nut_pos": ("RAIL+", "SB", .3),
    "bs2151_fuse_0_top": ("INV+", "BLK2", G), "bs2151_stud_0": ("INV+", "BLK2", G), "nut_2151_inv": ("INV+", "BLK2", .3), "lug_pos_inv": ("INV+", "L_pi", .2), "lug_pos_inv_b": ("INV+", "L_pi", .2), "ring_pos_load": ("INV+", "L_pi", .2),
    "bs2151_fuse_1_top": ("CHG+", "BLK2", G), "bs2151_stud_1": ("CHG+", "BLK2", G), "nut_2151_chg": ("CHG+", "BLK2", .3), "lug_pos_chg": ("CHG+", "L_pc", .2),
    "relay_tab_30": ("CHGOUT+", "DECK", .3), "relay_tab_87": ("CHG+", "DECK", .3), "relay_tab_85": ("COIL85", "DECK", .3), "relay_tab_86": ("COIL86", "DECK", .3),
    "bus_pack_neg": ("PACK-", "PNEG", C), "bolt_nodeA": ("PACK-", "BNA", G), "nut_nodeA": ("PACK-", "BNA", .3), "ring_neg_gnd": ("PACK-", "L_na", .2),
    "bus_mod_neg": ("RAIL-", "NRAIL", C), "bolt_nodeB": ("RAIL-", "BNB", G), "nut_nodeB": ("RAIL-", "BNB", .3), "sb175_contact_neg": ("RAIL-", "SB", G), "hw_sb_stud_neg": ("RAIL-", "SB", G), "hw_sb_nut_neg": ("RAIL-", "SB", .3),
    "lug_neg_inv": ("RAIL-", "L_nb", .2), "lug_neg_chg": ("RAIL-", "L_nb", .2), "lug_neg_inv_b": ("RAIL-", "L_nc", .2), "washer_nodeC": ("RAIL-", "NRAIL", .3), "screw_nodeC": ("RAIL-", "NRAIL", .1),
    "shunt_bar": ("SHUNT-", "SHUNT", C), "shunt_pcb": ("SHUNT-", "SHUNT", .2), "bus_A": ("MID1", "BA", C), "bus_B": ("MID2", "BB", C), "bus_C": ("MID3", "BC", C),
    "so_deck1": ("PE", "EPS", .1), "module_endplates": ("PE", "EPS", .1), "tnuts": ("PE", "EPS", .1), "rods": ("PE", "EP", .5), "rodnuts": ("PE", "EPS", .3), "screws_deck1": ("PE", "EPS", .2), "body_half_A": ("PE", "CHASSIS", BEND + COAT), "body_half_B": ("PE", "CHASSIS", BEND + COAT),
    "charger_npb360": ("PE", "CONV", .5), "screws_chg": ("PE", "CONV", .3), "inverter_nts400p": ("PE", "CONV", .5), "lid": ("PE", "CHASSIS", BEND + COAT), "bms_hdr_j1": ("SENSE", "DECK", .3)}
MAINS = {k: ("MAINS", "CHASSIS", 1.0) for k in ("w_a1_ac_in", "w_a2_ac_out", "plug_c13", "panel_outlet_hs_n", "panel_inlet_iec_c14")}
POSN = {"PACK+", "FUSED+", "RAIL+", "INV+", "CHG+", "CHGOUT+"}; NEGN = {"PACK-", "RAIL-", "SHUNT-"}
BY = [{"PACK+", "FUSED+"}, {"FUSED+", "RAIL+"}, {"PACK+", "RAIL+"}, {"RAIL+", "INV+"}, {"RAIL+", "CHG+"}, {"INV+", "CHG+"}, {"CHG+", "CHGOUT+"}, {"PACK+", "INV+"}, {"PACK+", "CHG+"}, {"PACK-", "RAIL-"}]
def rule(a, b):
    if a == b: return None
    s = {a, b}
    if "MAINS" in s: return 6.0, "mains"
    if "PE" in s: return 7.0, "chassis"
    if s & POSN and s & NEGN: return 10.0, "+ to -"
    if s in BY: return 2.0, "bypass"
    return 0.0, "info"

def load(which="stl", edit=None):
    M = {}
    for n in {**PARTS, **MAINS}:
        if os.path.exists(STL + n + ".stl"):
            m = trimesh.load(STL + n + ".stl"); M[n] = m
    if edit:
        for n, f in edit.items():
            if n != "inbar": M[n] = f(M[n])
    return M
def slab(pts, holes=(), z=(249.8, 252.975)):
    from shapely.geometry import Polygon, Point
    from shapely import constrained_delaunay_triangles as cdt
    p = Polygon(pts)
    for q, r in holes: p = p.difference(Point(q).buffer(r, 32))
    tri = [np.array(t.exterior.coords)[:3] for t in cdt(p).geoms]; F = []
    for t in tri: F += [np.c_[t, np.full(3, z[0])], np.c_[t, np.full(3, z[1])]]
    for ring in [p.exterior, *p.interiors]:
        c = np.array(ring.coords)
        for a, b in zip(c[:-1], c[1:]): F += [np.array([[*a, z[0]], [*b, z[0]], [*b, z[1]]]), np.array([[*a, z[0]], [*b, z[1]], [*a, z[1]]])]
    m = trimesh.Trimesh(np.array(F).reshape(-1, 3), np.arange(3 * len(F)).reshape(-1, 3)); m.merge_vertices(); return m

_SPL = {}
def pieces(n, m, body):
    if body != "EPS": return [(m, body)]
    if n not in _SPL:                                                 # front pieces sit on the fixed end plate, rear ones on the floating one
        c = m.split(only_watertight=False); _SPL[n] = [(trimesh.util.concatenate([x for x in c if (x.centroid[0] > 0) == f]), "EP" if f else "REP") for f in (True, False)]
    return _SPL[n]

def audit(M, J, only=None, margin=5.0):
    """rows (worst, nominal, limit, kind, part a, part b, point, point), smallest margin first. A pair at different nodes with no rule is reported as 'info'."""
    pl = Play(J); T = {k: v for k, v in {**PARTS, **MAINS}.items() if k in M}; out = []
    for a, b in itertools.combinations(T, 2):
        r = rule(T[a][0], T[b][0])
        if a[:6] == b[:6] and a.startswith("bs"): continue             # inside one bought fuse block
        if not r or (only and not only(a, b, r)): continue
        for (ma, ba), (mb, bb) in itertools.product(pieces(a, M[a], T[a][1]), pieces(b, M[b], T[b][1])):
            w = worst(pl, ma, ba, mb, bb, T[a][2], T[b][2], reach=r[0] + margin)
            if w: out.append((round(w[1], 2), round(w[0], 2), r[0], r[1], a, b, w[2], w[3]))
    return sorted(out, key=lambda q: q[0] - q[2])

def bypass(a, b, r): return r[1] == "bypass"
def main_fuse(a, b, r): return {PARTS.get(a, "?")[0], PARTS.get(b, "?")[0]} == {"PACK+", "FUSED+"}

FLOOR = {"bypass": 2.0, "chassis": 3.0, "+ to -": 7.0}       # worst case, no tape counted (24 Dec); clearance_v17.py keeps the nominal limits 7 and 10
SEEN = {("bus_mod_pos", "bs2151_stud_0"), ("bus_mod_pos", "bs2151_stud_1")}      # the model's stud ends lie inside the 2151's plastic foot; Blue Sea: isolated studs, may sit on a bus bar. Foot looked at on arrival (docs/build-plan section 4)
def check(M, J, only=lambda a, b, r: r[1] in FLOOR):
    """rows under their worst-case floor; empty = PASS"""
    return [q for q in audit(M, J, only, margin=8.0) if q[0] < FLOOR[q[3]] and (q[4], q[5]) not in SEEN]

def controls():
    """must fail: the in-bar of before 24 Dec (1.3 mm). Must pass: the same bar moved 12 mm away, so the check isn't failing everything."""
    pair = lambda a, b, r: {a, b} == {"bus_pack_pos", "bus_mod_in"}; J = joints(True)
    old = slab([(133.3, 6.), (133.3, -25.), (126., -30.), (126., -55.829), (152., -46.), (152., 6.)], [(P["T1"], 4.3), (P["FOOT"], 3.3)])
    M = {"bus_pack_pos": trimesh.load(STL + "bus_pack_pos.stl"), "bus_mod_in": old}
    bad = check(M, J, pair); assert bad and abs(bad[0][1] - 1.3) < .05 and bad[0][0] < 2.0, f"control 1 did not fail: {bad}"
    far = old.copy(); far.apply_translation((12, 0, 0)); M["bus_mod_in"] = far; assert not check(M, J, pair), "control 2 failed"
    print(f"controls ok: old in-bar nominal {bad[0][1]} mm, worst {bad[0][0]} mm -> FAIL as it must; bar 12 mm away -> PASS")

def main():
    controls(); M, J = load(), joints(True); rows = audit(M, J, lambda a, b, r: r[1] in FLOOR, margin=8.0)
    bad = [q for q in rows if q[0] < FLOOR[q[3]] and (q[4], q[5]) not in SEEN]
    print("worst-case gaps, all play used up [mm]: worst, nominal, floor, kind, parts")
    for k in FLOOR:
        for q in [q for q in rows if q[3] == k][:10 if k == "bypass" else 5]: print(f"  {q[0]:5.2f} {q[1]:5.2f} {FLOOR[k]:4.1f} {k:8s} {q[4]} / {q[5]}{'  (seen, see SEEN)' if (q[4], q[5]) in SEEN else ''}")
    print("worst-case gaps:", "FAIL " + str([q[4:6] for q in bad]) if bad else "PASS"); return not bad

if __name__ == "__main__":
    sys.exit(not main())

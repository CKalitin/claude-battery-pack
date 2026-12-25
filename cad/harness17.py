"""v17 harnesses (docs/harnesses.md) as real parts: device-end connectors, BMS-end Mini-Fit Jr plugs (J2-J9, one per
destination), wire bundles as tubes along top-down routes, lugs and rings on existing studs, inline ATM holders.
Naming: w_* wire tubes (insulated), plug_* connector bodies (insulated), lug_pos_/lug_neg_/ring_pos_/ring_neg_ bare
metal, fuseholder_*, ntc_probe, pe_ring.
Lengths: centre line of the modelled route from connector exit to connector exit (ring: from the ring barrel). Lid-mounted
ends get +150 mm service loop (W6). Connector dimensions are envelopes (UNCONFIRMED unless a datasheet is named).
Bundle radius r = 0.6 * d_wire * sqrt(n) + 0.3 (v16 rule); 10 AWG single r 2.9; mains 3 x 18 AWG UL1015 r 3.3."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "concepts", "contactor"))
from lib import tube, cyl_between
from build123d import Pos, Rot, Cylinder, Plane
import tower17 as t
import bay17 as b
from tower17 import box, cyl_z, cyl_x, cyl_y, Z_P1, CU, Z_D1, Z_D2, LID_IN

LOOP = 150.0
OD = {"26": 1.3, "22": 1.6, "20": 1.9, "18": 2.8}      # 18 AWG 600 V hook-up wire, 2.75-2.90 (Alpha 3075 in C02, CNC Tech in C17; was 1.85 thin-wall until 24 Dec); 26 / 22 / 20 AWG as bought
def rb(n, awg):
    return round(OD[awg] / 2 + 0.05, 2) if n == 1 else round(0.6 * OD[awg] * math.sqrt(n) + 0.3, 2)

def lug90(x, y, z, ang, off, h, r_ring=8.5, r_barrel=5.0, th=1.8, hole=4.2):
    """90 deg ring lug (outline UNCONFIRMED): ring on the stud at z, tongue at angle ang [deg] about z, barrel up at `off`.
    Returns (solid, barrel top point)."""
    a = math.radians(ang)
    bx, by = x + off * math.cos(a), y + off * math.sin(a)
    tongue = Pos(x, y, z) * (Rot(0, 0, ang) * box(0, off, -4.5, 4.5, 0, th))
    s = cyl_z(x, y, z, z + th, r_ring) + tongue + cyl_z(bx, by, z, z + h, r_barrel)
    s -= cyl_z(x, y, z - 1, z + th + 1, hole)
    return s, (bx, by, z + h)

def lugS(x, y, z, ang, L=30.0, r_ring=8.5, r_barrel=4.0, th=1.8, hole=4.2):
    """Straight ring lug pointing along its lead (outline UNCONFIRMED): no bend at the lug. Returns (solid, wire point, outward unit vector)."""
    a = math.radians(ang); u = (math.cos(a), math.sin(a))
    t0 = Pos(x, y, z) * (Rot(0, 0, ang) * box(0, L - 13.0, -4.5, 4.5, 0, th))
    ex, ey = x + L * u[0], y + L * u[1]
    s = cyl_z(x, y, z, z + th, r_ring) + t0 + Pos(x + (L - 7.0) * u[0], y + (L - 7.0) * u[1], z + r_barrel) * (Rot(0, 0, ang) * (Rot(0, 90, 0) * Cylinder(r_barrel, 14.0)))
    s -= cyl_z(x, y, z - 1, z + th + 1, hole)
    return s, (ex, ey, z + r_barrel), (u[0], u[1], 0.0)

def ring(x, y, z, ang, r_ring, hole, L=14.0, th=0.8, r_barrel=2.4):
    """Straight insulated ring terminal: bare ring + tongue (returned as metal), barrel (insulated). Returns (metal, barrel, end)."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    L = max(L, r_ring + 6.0)
    cu = cyl_z(x, y, z, z + th, r_ring) + Pos(x, y, z) * (Rot(0, 0, ang) * box(0, r_ring + 2.0, -2.5, 2.5, 0, th))
    cu -= cyl_z(x, y, z - 1, z + th + 1, hole)
    zb = z + th + r_barrel
    p0 = (x + d[0] * (r_ring + 2.0), y + d[1] * (r_ring + 2.0), zb)
    p1 = (x + d[0] * L, y + d[1] * L, zb)
    return cu, cyl_between(p0, p1, r_barrel), p1

# Panduit PN18 insulated rings, drawing A41543 rev 15A (06-15-26): hole centre to the housing's mouth M 17.0 (M3, #6), 17.8 (M4, #8), 21.3-21.8 (M8, 5/16"), all
# ± 1.5, modelled at the maximum. Housing: radius over the crimp, radius of the flared mouth, axis above the tongue's underside (⚠️ scaled, not dimensioned there).
PN_RB, PN_RM, PN_AX = 2.6, 3.1, 1.78
M3_L, M4_L, M8_L = 18.5, 19.3, 23.3
def housing(L, r0, zb):
    return cyl_between((r0, 0, zb), (L - 5.5, 0, zb), PN_RB) + cyl_between((L - 5.5, 0, zb), (L, 0, zb), PN_RM)
def pring(x, y, z, ang, L=M8_L, r_ring=5.9, hole=4.2, r0=10.7):
    """PN18 ring flat on a horizontal face at z. Returns (metal, housing, housing mouth centre)."""
    loc = Pos(x, y, z) * Rot(0, 0, ang); a = math.radians(ang)
    cu = cyl_z(0, 0, 0, 0.8, r_ring) + box(0, r0 + 0.2, -2.5, 2.5, 0, 0.8) - cyl_z(0, 0, -1, 2, hole)
    return loc * cu, loc * housing(L, r0, PN_RM), (x + L * math.cos(a), y + L * math.sin(a), z + PN_RM)
BARE_L, BARE_R, WRAP = 16.8, 2.0, 0.2
def bare_ring(x, y, z, ang, r_ring=5.95, hole=4.2):
    """C02's red B+ ring since 24 Dec (harness 1786): TE 34114, M8, no sleeve (170 C). TE C-34114 rev D3: hole centre to barrel end 15.70 max, barrel O3.58 max;
    modelled 16.8 and O4, on the safe side. Barrel starts 11.10 min from the hole centre (TE catalogue 65505 p. 13, C min), so the 17 mm washer clears it. Barrel in with the ring as bare metal; second part: two layers of Kapton round it. Returns (metal, Kapton, barrel mouth)."""
    loc = Pos(x, y, z) * Rot(0, 0, ang); a = math.radians(ang)
    cu = cyl_z(0, 0, 0, 0.8, r_ring) + box(0, 11.3, -2.5, 2.5, 0, 0.8) - cyl_z(0, 0, -1, 2, hole)
    bar = cyl_between((11.1, 0, BARE_R), (BARE_L, 0, BARE_R), BARE_R)
    tape = cyl_between((11.1, 0, BARE_R), (BARE_L, 0, BARE_R), BARE_R + WRAP) - cyl_between((11.0, 0, BARE_R), (BARE_L + 1, 0, BARE_R), BARE_R) - box(0, 30, -5, 5, -1, 0.0) - cu
    return loc * (cu + bar), loc * tape, (x + BARE_L * math.cos(a), y + BARE_L * math.sin(a), z + BARE_R)
def hring(key, k, u, L=M3_L, r_ring=3.2, hole=1.9):
    """PN18 ring on PE bond stud / screw `key` (tower17.bond_axes), k-th from the base (sheet, or the clinch-nut head); tongue along unit u
    (perpendicular to the stud). The housing never sinks into the sheet: on a flat plate the tongue bends up. Returns (bare metal, insulated housing,
    housing mouth centre, exit unit vector)."""
    c, n, _, _, b0 = t.bond_axes()[key]
    c, n, u = np.array(c, float), np.array(n, float), np.array(u, float) / np.linalg.norm(u)
    assert abs(float(u @ n)) < 1e-9
    nm_ = [r[0] for r in BOND_R[key]]
    rt = t.ring_t(nm_[k]); below = sum(t.ring_t(x) for x in nm_[:k])
    o = c + n * (b0 + below)
    loc = Plane(origin=tuple(o), x_dir=tuple(u), z_dir=tuple(n)).location
    cu = cyl_z(0, 0, 0, rt, r_ring) + box(0, 6.6, -2.5, 2.5, 0, rt) - cyl_z(0, 0, -1, rt + 1, hole)
    zb = max(PN_AX, PN_RM - b0 - below)
    return loc * cu, loc * housing(L, 6.6, zb), tuple(float(v) for v in (o + u * L + n * zb)), tuple(float(v) for v in u)

S2 = math.sqrt(0.5)
# w_pe_bf front ring (F2) tongue: down and 40 deg toward -y (review-pebond3 M2). At the old 15 deg toward +y, (0, 0.26, -0.966), its barrel bottom sat
# 0.5 mm below the body-B front top tab's top edge (z 314.35) and the barrel hit the tab as the pre-fitted front plate slid on (assembly_v17 plants it).
F2_ANG = 46.0
F2_RANGE = (44.0, 48.0)           # README / harnesses.md "46° (44-48°)" since 24 Dec: above 48 its longer sleeve overlaps F1's (0.5 mm at 54), so it is turned until the two sleeves lie side by side; 2.8 mm to the body tab at 44 (was 40, 35-45 with the short bare ring): both ends swept in assembly_v17 step 4 (review-pebond4 MINOR 7)
def f2_u(ang):
    return (0.0, -math.sin(math.radians(ang)), -math.cos(math.radians(ang)))
F2_U = f2_u(F2_ANG)
F2_U_OLD = (0, 0.26, -0.966)
# PE bond rings (tower17 BOND_*): stud -> [(part, barrel part, tongue direction, L, barrel r)] from the sheet outward
# All eight are Panduit PN18 insulated rings, one crimper for all (24 Dec 2026): M3 PN18-6R-C (W 6.4, hole 3.8), front stud PN18-8R-C (W 7.9, hole 4.3).
# Until then the M3 rings were 10-11 mm stubs from an unread TE part, and the front pair was the bare P18-8R-C (a CAD 125 tool for two crimps).
# RA1 points straight at the -y side wall (24 Dec): its 18.5 mm insulated sleeve pointing at the middle (+y) reached 10 mm into the fan's way down with deck 2 (assembly_v17 step 9).
BOND_R = {"F": [("pe_ring_F1", "w_pe_brl_F1", (0, -1, 0), M4_L), ("pe_ring_F2", "w_pe_brl_F2", F2_U, M4_L)],
          "RA": [("pe_ring_RA1", "w_pe_brl_RA1", (0, -1, 0), M3_L), ("pe_ring_RA2", "w_pe_brl_RA2", (0, 0, -1), M3_L)],
          "RB": [("pe_ring_RB", "w_pe_brl_RB", (0, 0, -1), M3_L)],
          "BF": [("pe_ring_BF", "w_pe_brl_BF", (S2, 0, -S2), M3_L)],
          "BR": [("pe_ring_BR", "w_pe_brl_BR", (-S2, 0, -S2), M3_L)],
          "AR": [("pe_ring_AR", "w_pe_brl_AR", (-S2, 0, -S2), M3_L)]}
def bond_rings():
    out, ends = {}, {}
    for key, rings in BOND_R.items():
        for k, (nm, bn, u, L) in enumerate(rings):
            m3 = t.BOND_SKU[key].startswith("S-M3")                    # wall + rear bonds: M3 ring on the clinch-nut screw
            cu, bar, e, d = hring(key, k, u, L=L, r_ring=3.2 if m3 else 3.95, hole=1.9 if m3 else 2.15)
            out[nm], out[bn] = cu, bar
            ends[nm] = (e, d)
    return out, ends

# A1 as routed at 0c8d3c58 (wire_router, rdp 0.15 mm), frozen 19 Dec (MB-47): the A1 PE breakout and the PE chassis lead tie to it.
PE_EXTRA = 20.0          # MB-47: the chassis lead's slack over the mains loop it rides with (PE is never the first lead to go taut)
STRIP, SLACK = 6.0, 10.0  # MB-47 lid PE leads: cut = route + 6 mm strip per crimped / soldered end + 10 mm slack (no loop: lid to lid)
A1_FROZEN = [(96.7, 50.0, 246.0), (100.7, 50.0, 246.0), (102.6, 50.2, 245.9), (106.2, 51.2, 245.3), (109.5, 52.8, 244.8), (111.2, 53.8, 244.8), (114.5, 55.7, 245.5), (116.1, 56.6, 246.1), (119.2, 58.3, 247.8), (123.6, 60.4, 251.5), (126.3, 61.5, 254.4), (128.8, 62.2, 257.7), (131.2, 62.5, 261.1), (133.3, 62.5, 264.6), (136.3, 61.6, 270.1), (138.8, 59.9, 275.5), (140.9, 57.1, 280.8), (142.7, 53.4, 285.7), (143.6, 50.5, 288.6), (144.4, 47.2, 291.1), (144.8, 45.4, 292.1), (145.6, 39.9, 294.9), (146.0, 36.6, 297.1), (146.3, 33.9, 299.8), (146.6, 30.1, 306.0), (146.7, 27.7, 308.2), (146.7, 24.7, 309.4), (146.7, 23.0, 309.7), (146.7, 19.0, 309.7)]

# The lid's earth stud (24 Dec): four Panduit PN18-8R-C rings, one 18 AWG lead each, stacked in the order of tower17.LID_RINGS from the lid down.
# Same ring and sleeve as hring(); no sleeve sinks into the lid (the tongue bends down), so the first two sleeves' axes are 3.1 off it.
def lid_rings():
    """Returns ({part: solid}, {lead: (sleeve mouth centre, exit unit vector)})."""
    out, ends = {}, {}
    for k, (sfx, lead, ang) in enumerate(t.LID_RINGS):
        u = np.array((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0.0)); n = np.array((0.0, 0.0, -1.0)); below = k * t.LID_RING_T
        o = np.array((*t.LID_BOND, t.LID_IN)) + n * below
        loc = Plane(origin=tuple(o), x_dir=tuple(u), z_dir=tuple(n)).location
        cu = cyl_z(0, 0, 0, t.LID_RING_T, 3.95) + box(0, 6.6, -2.5, 2.5, 0, t.LID_RING_T) - cyl_z(0, 0, -1, t.LID_RING_T + 1, 2.15)
        zb = max(PN_AX, PN_RM - below)
        out[f"lid_pe_ring_{sfx}"], out[f"lid_pe_barrel_{sfx}"] = loc * cu, loc * housing(M4_L, 6.6, zb)
        ends[lead] = (tuple(float(v) for v in (o + u * M4_L + n * zb)), tuple(float(v) for v in u))
    return out, ends

PATHS_F = os.path.join(HERE, "harness17_paths.json")
PATHS = json.load(open(PATHS_F)) if os.path.exists(PATHS_F) else {}

def rdp(pts, tol):
    """Ramer-Douglas-Peucker: the routed path as few straight segments (checks only)."""
    p = np.array(pts, float)
    def go(i, j):
        if j <= i + 1:
            return []
        d = p[j] - p[i]; v = p[i + 1:j] - p[i]; t_ = np.clip(v @ d / (d @ d), 0, 1); e = np.linalg.norm(v - t_[:, None] * d, axis=1); k = int(e.argmax())
        return go(i, i + 1 + k) + [i + 1 + k] + go(i + 1 + k, j) if e[k] > tol else []
    return [tuple(map(float, p[k])) for k in [0] + go(0, len(p) - 1) + [len(p) - 1]]

def spline_tube(pts, r):
    """Smooth cable: one surface lofted through circles set square to the routed path, the seam carried along without twist (24 Dec 2026).
    Before, OCC swept one circle along a spline: the start circle sat up to 15 deg off square, some cables came out torn (open meshes, 109,000 triangles)
    and one boolean on them could take minutes. Every loft is checked: valid, closed mesh, volume within 5 %, and no surface point further than 0.25 mm
    outside the true radius; station spacings are tried until one passes, else the truest is used and named in the log."""
    from scipy.interpolate import CubicSpline
    from scipy.spatial import cKDTree
    import trimesh
    from build123d import Solid
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir, gp_Circ
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire
    p = np.array(pts, float); p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; cs = CubicSpline(s, p); L = s[-1]
    axis = cKDTree(cs(np.linspace(0, L, max(200, int(L / 0.15))))); best = None
    for st, ruled in ((3.0, False), (2.0, False), (1.5, False), (4.0, False), (1.0, False), (1.0, True)):
        u = np.linspace(0, L, max(4, int(round(L / st)) + 1)); c = cs(u); T = cs(u, 1); T /= np.linalg.norm(T, axis=1)[:, None]
        x = np.cross(T[0], np.eye(3)[np.abs(T[0]).argmin()]); b = BRepOffsetAPI_ThruSections(True, ruled, 1e-4); b.CheckCompatibility(False)
        for ci, ti in zip(c, T):
            x = x - (x @ ti) * ti; x /= np.linalg.norm(x)
            b.AddWire(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*map(float, ci)), gp_Dir(*map(float, ti)), gp_Dir(*map(float, x))), r)).Edge()).Wire())
        try:
            b.Build(); so = Solid(b.Shape())
            if not so.is_valid: continue
            v, f = so.tessellate(0.05, 0.2)
        except Exception:
            continue
        m = trimesh.Trimesh([[q.X, q.Y, q.Z] for q in v], f); m.merge_vertices()
        out = float(axis.query(m.vertices)[0].max()) - r; dv = abs(m.volume / (math.pi * r * r * L) - 0.988)          # 0.988: the facets' share of a true circle
        if not m.is_watertight: continue
        if best is None or out + 10 * dv < best[0]: best = (out + 10 * dv, so, out, dv)
        if out < 0.25 and dv < 0.05: return so
    if best is None:
        raise RuntimeError(f"spline_tube: no valid cable for the path from {pts[0]} to {pts[-1]}")
    print(f"spline_tube: cable from {[round(float(q)) for q in pts[0]]}, r {r}: drawn up to {best[2]:.2f} mm too thick, volume {100 * best[3]:.0f} % off")
    return best[1]

# exit directions: (from the start terminal, from the end terminal), both pointing away from the terminal; straight lead [mm]
PX, NX, PY, NY, PZ, NZ = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)
R2 = math.sqrt(0.5)
DIRS = {"w_p1a": (PZ, PY, 11), "w_p1b": (PY, PZ, 4), "w_p2": (PZ, PZ, 11), "w_p3": (NX, PZ, 4), "w_p4": (NX, PZ, 5), "w_p3b": (NX, PZ, 4), "w_p4b": (NX, PZ, 5), "w_h1_shunt": (PZ, NY, 5),
        "w_h2_bplus_a": (NY, NY, 4), "w_h2_load_a": (PX, NY, 3),
        "w_h2_gnd": (PY, NY, 5), "w_h2b_chassis": (NY, NX, 4), "w_h3_coil": ((0.35, -0.35, 0.87), NY, 4), "w_h3_relay_86": (PY, PY, 5), "w_h3_relay_85": (PY, PY, 5),
        "w_h5_acsense_a": (PY, PY, 5), "w_h3_cn301": (PY, NX, 5), "w_h4_btn": (NZ, NX, 6), "w_h4_led": (NY, PZ, 5),
        "w_h6_fan": ((0.6, 0.0, 0.8), PZ, 3), "w_h7_coax": (NX, PX, 3), "w_a1_ac_in": (PX, PY, 3), "w_a1_pe": (PX, NY, 3), "w_a2_ac_out": (PZ, NZ, 5),
        "w_a2_l": (PZ, NZ, 2), "w_a2_n": (PZ, NZ, 2), "w_a2_fg": (PZ, NZ, 2),
        "w_a3_pe_in": (NY, (0.811, 0.0, 0.585), 3), "w_a3_pe_out": (NZ, NY, 3), "w_a3_pe_ch": (NY, NY, 3),
        "w_pe_bf": ((S2, 0, -S2), F2_U, 2.0), "w_pe_la": ((-S2, 0, -S2), NZ, 3), "w_pe_lb": ((-S2, 0, -S2), NZ, 3)}

LOAD_ANG = float(os.environ.get("LOAD_ANG", 52.0))                 # LOAD+ ring stays on the inverter stud: behind the 30 A charger fuse a blown fuse would look like a finished precharge
P3B_ANG = float(os.environ.get("P3B_ANG", 203.0))                  # second inverter + ring on the inner 2151 stud [deg]
PP45_Y = (1.2, -6.4)                                            # red pair, black pair: scaled 22.7 and 15.1 mm from the inverter's -y edge (SPEC p. 6)
ARCS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness17_arcs.json")))      # corner points of the 10 AWG power leads (route_arcs.py)
DRESSED = set()          # leads with a modelled dressed route (corner polyline + true arcs): the router keeps them as built
def spl(P, n=80):
    """dressed lead as one smooth curve through P (bend radius and gaps checked when P was searched, 24 Dec)."""
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return [tuple(map(float, x)) for x in CubicSpline(q, P)(np.linspace(0, q[-1], n))]
def fillet(P, R, h=1.0):
    """Dressed route: straight runs between the corner points P, every interior corner replaced by an arc of radius R [mm] (the bend
    the installer forms). Asserts each run is long enough for both neighbouring arcs, so the arcs never shrink below R."""
    P = [np.array(p, float) for p in P]; n_ = len(P); T, TH = [0.0] * n_, [0.0] * n_
    for i in range(1, n_ - 1):
        u = P[i] - P[i - 1]; u /= np.linalg.norm(u); v = P[i + 1] - P[i]; v /= np.linalg.norm(v)
        TH[i] = math.acos(max(-1.0, min(1.0, float(u @ v)))); T[i] = R * math.tan(TH[i] / 2)
    for i in range(n_ - 1):
        assert T[i] + T[i + 1] <= np.linalg.norm(P[i + 1] - P[i]) + 1e-6, f"fillet: run {i} {P[i]} -> {P[i + 1]} shorter than its two arcs"
    out = [P[0]]
    for i in range(1, n_ - 1):
        a, b_, c = P[i - 1], P[i], P[i + 1]; th = TH[i]
        if th < 1e-3:
            out.append(b_); continue
        u = (b_ - a) / np.linalg.norm(b_ - a); v = (c - b_) / np.linalg.norm(c - b_); t_ = T[i]
        nn = v - u; nn /= np.linalg.norm(nn); cen = b_ + nn * (R / math.cos(th / 2)); e0, e1 = b_ - u * t_ - cen, b_ + v * t_ - cen
        for s_ in np.linspace(0, 1, max(2, int(R * th / h) + 1) + 1):
            out.append(cen + math.sin((1 - s_) * th) / math.sin(th) * e0 + math.sin(s_ * th) / math.sin(th) * e1)
    out.append(P[-1]); q = [out[0]]
    for p_ in out[1:]:
        a = q[-1]; m = int(np.linalg.norm(p_ - a) / h)
        q += [a + (p_ - a) * j / (m + 1) for j in range(1, m + 1)] + [p_]
    return [tuple(round(float(c), 3) for c in x) for x in q]

def aimed(name, pts):
    """waypoints with true straight leads at both ends."""
    if name not in DIRS:
        return pts
    d0, d1, L = DIRS[name]
    a = tuple(p + L * d for p, d in zip(pts[0], d0)); b_ = tuple(p + L * d for p, d in zip(pts[-1], d1))
    mid = [q for q in pts[1:-1] if math.dist(q, pts[0]) > 1.6 * L and math.dist(q, pts[-1]) > 1.6 * L]
    return [pts[0], a] + mid + [b_, pts[-1]]

BUNDLES = [("w_p1b", "w_p3", "w_p3b"), ("w_p4", "w_p4b"), ("w_h3_relay_86", "w_h3_relay_85"), ("w_a3_pe_in", "w_a3_pe_out", "w_a1_pe", "w_a3_pe_ch"), ("w_a2_ac_out", "w_a2_l", "w_a2_n", "w_a2_fg")]      # PE leads meet on the lid's earth stud; A2 splits at its lug tie

def same_group(a, b):
    """wires that touch by design (splices, a cable splitting, shared terminal)."""
    g = [("w_h5_acsense_a", "w_p1a")]
    return any(any(a.startswith(x) for x in k) and any(b.startswith(x) for x in k) for k in g)

def length(pts):
    return sum(math.dist(a, c) for a, c in zip(pts[:-1], pts[1:]))

COAX = (3.1380, [[51.29, -30.41, 301.04], [18.18, -40.33, 321.1], [51.69, -17.27, 328.84], [33.92, 4.73, 330.94]])      # (turns, corner points from the coil to the U.FL), searched 24 Dec: 285 mm, 2.3 mm or more to every part
def coax_path(R=9.0, pitch=1.5):
    """Antenna coax from the ESP32 U.FL to the jack tail: a dressed run (bends R 8), then a coil of radius R whose last turn leaves straight up into the tail."""
    (x, y), z, u = t.ANT_XY, t.ANT_TAIL_Z, (t.ESP_UFL[0], t.ESP_UFL[1], t.ESP_UFL[2] + 0.9)
    n, C = COAX; e = 2 * math.pi * n; k = int(e * R)
    coil = [(x - pitch * a / (2 * math.pi), y + R - R * math.cos(a), z - R * math.sin(a)) for a in np.linspace(0, e, k)]
    return [tuple(q) for q in fillet([coil[-1]] + C + [u], 8.0)][::-1] + coil[-2::-1]

REG = {}
def routes():
    """waypoint routes for wire_router: name -> dict(pts, r, rmin)."""
    REG.clear(); build(solids=False)
    return dict(REG)

def build(solids=True):
    p, H = {}, []
    def wire(name, pts, r):
        od = 2 * r
        pts = [tuple(map(float, q)) for q in pts] if name in DRESSED else aimed(name, [tuple(map(float, q)) for q in pts])
        REG[name] = dict(pts=pts, r=r, dressed=name in DRESSED, rmin=(3.0 if od > 5 else 4.0) * od, lead=DIRS.get(name, (0, 0, 6))[2],
                         ends=(np.array(pts[0]), np.array(pts[-1]), np.array(DIRS[name][0], float), np.array(DIRS[name][1], float)) if name in DIRS else ())
        if name in PATHS:
            q = PATHS[name]["pts"]
            if max(math.dist(q[0], pts[0]), math.dist(q[-1], pts[-1])) < 0.6:          # ends unchanged since routing
                if solids:
                    p[name] = tube(rdp(q, 0.25), r) if os.environ.get("V17_WIRES") == "poly" and name not in DRESSED else spline_tube(q, r)      # dressed arcs: the cylinder+sphere union goes invalid, the sweep does not      # poly: fast booleans for the checks
                return PATHS[name]["length"]
            print(f"harness17: {name} ends moved, re-run wire_router.py")
        if solids:
            p[name] = spline_tube(pts, r) if name in DRESSED else tube(pts, r)      # dressed routes: swept (a cylinder+sphere union of the arcs goes invalid)
        return length(pts)
    def rec(hid, run, L, lid=False, note="", loop=False, extra=0.0):
        H.append(dict(id=hid, run=run, model=L, lid=lid, note=note, loop=loop, extra=extra))
    zb = b.Z_SHT                                   # shunt bar top
    zf = b.ZF                                      # MRBF top face
    J = {n: t.jgeom(n)[2] for n in t.BMS_J}
    for n in t.BMS_J:
        p[f"plug_{n}"] = t.jgeom(n)[1]

    # ------------------------------------------------ lugs and rings on existing studs
    # node B: two straight Panduit PN10-56R-D (drawing A41186 rev 14: hole to sleeve end 24.1, width 13.2; thickness 1.3, sleeve OD 8.4 ⚠️ assumed).
    # The Klauke 41R8 up-turned rings are designed out (19 Dec: no stockist). C12 points at the front corner (345 deg); C14 at 103 deg rises
    # round the rear end of deck 2 (notch deleted 20 Dec).
    PN10 = dict(L=24.1, r_ring=6.6, r_barrel=4.2, th=1.02, hole=4.2)         # A41186 rev 14 (24 Dec); sleeve OD not on the drawing ⚠️ measure one
    # 24 Dec: the inverter fuse is on the inner 2151 stud, the charger fuse on the outer one. Before, the inverter's 147 deg lug lay over the charger fuse and it could not lift out.
    lc, topP1b, dP1b = lugS(*b.ST_CHG, zf, 240.0, **PN10)                 # 240: 1.6 mm clear of the inverter fuse's lift-out, then along the wall to -x
    li2, topP3b, dP3b = lugS(*b.ST_INV, zf, P3B_ANG, **PN10)              # upper Powerpole; at least 53 deg from the other ring
    ln2, topP2, dP2 = lugS(*b.NODE_B, zb, 345.0, **PN10)
    ln4, topP4, dP4 = lugS(*b.NODE_B, zb + 1.02, 110.0, **PN10)          # 110 max: the shunt PCB; 57 min: the SB175 housing. 53 deg apart fits sleeves up to 9.2 OD
    # second wires (24 Dec): TB1 is 2 x 2, each pair of sockets behind its own 40 A fuse; one ring per wire, stacked upright on the same studs
    li, topP3, dP3 = lugS(*b.ST_INV, zf + 1.02, 147.0, **PN10)            # 147: straight into the wire slot, 2.0 to the inverter (143.5 min); lower Powerpole
    ln4b, topP4b, dP4b = lugS(*b.NODE_C, b.Z_P1, -16.0, L=22.3, r_ring=4.7, r_barrel=4.2, th=1.02, hole=2.15)            # PN10-8R-L (A41186 rev 14: M 22.3, W 9.4, hole 4.3); turned 16 deg off the + rail: 10.8 mm to it, 8.7 to the wall (24 Dec); sleeve OD ⚠️
    p["lug_pos_inv_b"], p["lug_neg_inv_b"] = li2, ln4b
    for _n, _d in (("w_p1b", dP1b), ("w_p3", dP3), ("w_p2", dP2), ("w_p4", dP4), ("w_p3b", dP3b), ("w_p4b", dP4b)):
        DIRS[_n] = (DIRS[_n][0], _d, DIRS[_n][2])
    p["lug_pos_chg"], p["lug_pos_inv"], p["lug_neg_chg"], p["lug_neg_inv"] = lc, li, ln2, ln4
    cu, bar, e_gnd = pring(*b.NODE_A, zb, 90.0)
    p["ring_neg_gnd"], p["w_ring_gnd"] = cu, bar
    cu, bar, e_load = pring(*b.ST_INV, zf + 2.04, LOAD_ANG)                  # M8 (5/16 in) ring: Blue Sea 2151 terminal stud is M8
    DIRS["w_h2_load_a"] = ((math.cos(math.radians(LOAD_ANG)), math.sin(math.radians(LOAD_ANG)), 0.0), NY, 3)
    p["ring_pos_load"], p["w_ring_load"] = cu, bar
    cu, bar, e_bp = bare_ring(*b.ST_MAIN, b.ZF + CU, -90.0)                # M8 ring under the strap-top nut (same node as the foot, clear of the contactor ear)
    p["ring_pos_bplus"], p["w_ring_bplus"] = cu, bar

    # ------------------------------------------------ device-end connectors
    dz = t.Z_D2 - 276.3002
    # Positions scaled off SPEC p. 6 (4.01 px/mm, drawing tolerance ±1 mm), 24 Dec. Until then red and black were swapped and CN301 / CN500 7 to 8 mm out.
    # TB1 is 2 x 2 Powerpoles, one above the other, black nearer the -y edge (photo IMG_2200).
    di = dz + t.INV_SP; zpp = t.Z_INVB + 1.6                                                       # inverter PCB top; housings stand on it ⚠️
    for q, y_ in (("pos", PP45_Y[0] + 0.15), ("neg", PP45_Y[1] - 0.15)):                              # 7.9 apart, a housing width (scaled: 7.6)
        p[f"plug_pp45_{q}"] = box(-111.0, -86.0, y_ - 3.95, y_ + 3.95, zpp, zpp + 15.8)             # 2 x Anderson 1327 housing 7.9 x 7.9 x 24.6
    # CN100, CN301, CN500 stand on the inverter's PCB, header fronts level with its edge (Chris's photos IMG_2199 / 2200, 24 Dec); mated sizes: JST eXH p. 2, eVH p. 1
    p["plug_cn100"] = box(-86.0, -80.25, 28.5, 37.5, zpp, zpp + 9.8)                              # JST XHP-3, top entry: goes on from above, under the cover's edge
    p["plug_cn301"] = box(-88.8, -86.0, 38.35, 45.65, zpp, zpp + 6.1)                             # JST XHP-2, side entry: 14.3 mated, header 11.5, so 2.8 stands out
    p["plug_cn500"] = box(89.5, 100.0, 44.65, 68.35, zpp, zpp + 16.5)                             # JST VHR-6N, top entry: goes on from above, under the cover's edge
    # L-com ACPWRC-C13LR, drawing rev C (24 Dec): 41.9 behind the flange, 12.7 to one side and 22.8 to the cord side, 18.8 high, locking collar 9 wide; with the
    # charger's earth pin up the cord leaves toward +y. It needs 18.5 mm to pull out and has 10 (5191), so it goes in at step 2 and stays.
    yc, zc = t.CHG_C14
    p["plug_c13"] = (box(t.CHG_X1, t.CHG_X1 + 24.0, yc - 12.7, yc + 12.7, zc - 9.5, zc + 9.3) + box(t.CHG_X1 + 16.3, t.CHG_X1 + 41.9, yc - 12.7, yc + 22.8, zc - 9.5, zc + 9.3)
                     + box(t.CHG_X1, t.CHG_X1 + 9.0, yc - 15.0, yc + 15.0, zc - 11.8, zc + 9.3))
    p["plug_led"] = box(t.XL0 - 12.9, t.XL0 - 3.0, -77.4, -68.6, 303.85, 318.0)
    RELAY_BACK = {"30": 25.7, "87": 25.7, "85": 22.6, "86": 22.6}      # receptacle back end from the tab root (10 AWG / 22 AWG barrels)
    for n, (x, yr, z) in t.RELAY_PINS.items():                  # relay on its side on deck 2 (19 Dec): tabs point +y; 6.3 straight receptacles pushed on along -y
        nar = 3.15 if n in ("30", "87") else 3.05                                              # 22 Dec, real sizes: W 9.2, H 6.3 (DNF10-250, pins 30/87) / 6.1 (22 AWG, 85/86)
        hx, hz = (nar, 4.6) if n in t.RELAY_TAB_ALONG_A else (4.6, nar)
        p[f"plug_relay_{n}"] = box(x - hx, x + hx, yr + 0.5, yr + RELAY_BACK[n], z - hz, z + hz) - box(x - hx + 1.05, x + hx - 1.05, yr, yr + 8.5, z - hz + 1.05, z + hz - 1.05)

    # ------------------------------------------------ DC power (10 AWG fine strand, r 2.9)
    # Dressed routes (20 Dec): straight runs and true arcs, centre line R 17.4 = 3 x OD everywhere. Corner points from route_arcs.py.
    R10 = 2.23                                                     # CNC Tech 1332-10, OD 3.68 ⚠️ (4.45 allowed for tolerance), 22 Dec
    dz = t.Z_D2 - 276.3002                                       # deck-2 devices: positions were read at z_d2 276.3
    (x30, y30, z30), (x87, y87, z87) = t.RELAY_PINS["30"], t.RELAY_PINS["87"]; yb = y30 + 25.7          # receptacle back ends (wires leave +y)
    E = {"w_p1a": (t.CHG_VPOS, (x30, yb, z30)), "w_p1b": ((x87, yb, z87), topP1b), "w_p2": (t.CHG_VNEG, topP2),
         "w_p3": ((-111.0, PP45_Y[0], zpp + 3.95), topP3), "w_p4": ((-111.0, PP45_Y[1], zpp + 3.95), topP4),
         "w_p3b": ((-111.0, PP45_Y[0], zpp + 11.85), topP3b), "w_p4b": ((-111.0, PP45_Y[1], zpp + 11.85), topP4b)}      # lower sockets, then upper
    for hid, n, run in (("P1a", "w_p1a", "charger TB V+ -> relay pin 30"), ("P1b", "w_p1b", "relay pin 87 -> 2151 charger stud"), ("P2", "w_p2", "charger TB V- -> shunt node B"),
                        ("P3", "w_p3", "inverter TB1 (PP45 red) -> 2151 inverter stud"), ("P4", "w_p4", "inverter TB1 (PP45 black) -> shunt node B"),
                        ("P3", "w_p3b", "inverter TB1 upper red -> 2151 inverter stud, second ring"), ("P4", "w_p4b", "inverter TB1 upper black -> negative rail, M4 screw")):
        a_, b_ = E[n]
        if n in ARCS and max(math.dist(ARCS[n][0], a_), math.dist(ARCS[n][-1], b_)) < 0.1:
            DRESSED.add(n); pts = fillet([a_] + ARCS[n][1:-1] + [b_], 3 * 2 * R10)
        else:
            print(f"harness17: {n} ends moved, re-run route_arcs.py"); DRESSED.discard(n); pts = [a_, b_]
        rec(hid, run, wire(n, pts, R10))

    # ------------------------------------------------ H1 shunt: Chris's new 8-wire harness, soldered to the module PCB -> J2 (Mini-Fit Jr 2x4)
    pts = [(-107.25, -37.5, zb + 7.0), (-106.0, -39.0, 285.0), (-98.0, -46.0, 310.0), (-84.0, -50.0, 325.0), (J["j2"][0], -47.0, J["j2"][2]), J["j2"]]
    rec("H1", "shunt module PCB (solder) -> J2", wire("w_h1_shunt", pts, rb(8, "22")))

    # ------------------------------------------------ H2 power taps: B+ and LOAD+ -> J3 (right), node A GND + chassis -> JG (left), 18 AWG, fused at the source
    j3 = J["j3"]
    xl, xb, xg = j3[0] + 4.2, j3[0], j3[0] - 4.2      # as on the ordered board (bms.kicad_pcb J203: pin 4 LOAD+ x 94.15, pin 2 B+ 89.95, pin 6 GND 85.75); LOAD+ and GND were drawn swapped until 24 Dec
    # fuses are on the BMS board (Chris 2026-12-01: nothing on the wire); every unfused run <= 178 mm (W3)
    a = [e_bp, (122.0, 3.5, 288.5), (116.0, 1.5, 296.0), (111.0, 3.5, 304.0), (109.5, 4.5, 311.0), (109.0, -4.0, 316.5), (106.0, -18.0, 316.0), (100.0, -30.0, 316.0), (94.0, -40.0, 317.0), (xb, -48.0, 324.0), (xb, -44.0, 329.5), (xb, j3[1], j3[2])]    # tied to BMS post (105, 7) in ties17; 6 mm clear of the coax and the LED bundle
    rec("H2", "B+: strap-top ring -> J3-2 (5 A fuse on the board)", wire("w_h2_bplus_a", a, rb(1, "18")))
    DRESSED.add("w_h2_load_a")
    a = spl([e_load, tuple(np.array(e_load) + 2.0 * np.array(DIRS["w_h2_load_a"][0])), (64.4, -24.9, 285.3), (78.3, -27.4, 285.6), (90.3, -32.2, 291.0), (90.4, -53.0, 314.9), (xl, j3[1] - 5.0, j3[2]), (xl, j3[1], j3[2])])      # between the inverter and the charger fuse, whose lift-out space stays free
    rec("H2", "LOAD+: 2151 inverter-stud ring -> J3-4 (2 A fuse on the board)", wire("w_h2_load_a", a, rb(1, "18")))
    # 24 Dec: along the -y side at z 290-318, over node B and beside the coil pair, 1.3 mm or more to everything. The old lane beside the inverter (y -25) had no room for the real 2.8 mm wire.
    DRESSED.add("w_h2_gnd"); g0_, g1_ = np.array(e_gnd, float), np.array((xg, j3[1], j3[2]), float); d0_, d1_ = (np.array(x, float) for x in DIRS["w_h2_gnd"][:2])
    a = spl([tuple(g0_), tuple(g0_ + 3.0 * d0_), (-137.6, -25.2, 263.9), (-140.6, -39.2, 289.9), (-100.5, -53.5, 289.4), (-49.2, -65.3, 303.4), (-22.1, -67.9, 305.7), (20.7, -73.1, 315.4), (59.0, -74.8, 318.1), (88.8, -64.1, 319.8), tuple(g1_ + 5.0 * d1_), tuple(g1_)], 200)
    rec("H2", "GND: node-A ring -> J3-6", wire("w_h2_gnd", a, rb(1, "18")))

    # H2b: IMD chassis reference, J3-4 -> M4 ring on the rear plate's -y PE bond stud (bare thread, BOND_PLATE["RA"])
    BR_, BE = bond_rings()
    p.update(BR_)
    e_rc = BE["pe_ring_RA1"][0]
    hx, hy = t.BMS_HOLE_XY[0]
    cu, bar, e_ch = pring(hx, hy, t.Z_BMST, 180.0, M3_L, 3.2, 1.9, 6.6)                  # M3 ring on the plated hole H201 (chassis); tongue toward -x
    p["ring_chassis_bms"], p["w_ring_chassis_bms"] = cu, bar                                       # (was -y until 2026-12-04: that end needed a hairpin, 1.8 x OD)
    # Dressed route (24 Dec): out of the RA1 ring toward the -y wall, back round toward the middle and into the H201 ring along +x; R 6.0 = 3.5 x OD, 2.5 mm to every part.
    DRESSED.add("w_h2b_chassis")
    a = spl([e_rc, (e_rc[0], e_rc[1] - 2.0, e_rc[2]), (-156.1, -76.8, 325.0), (-140.6, -63.0, 327.4), (-130.4, -30.5, 326.1), (e_ch[0] - 4.0, e_ch[1], e_ch[2]), e_ch], 140)
    rec("H2b", "BMS plated hole H201 (M3 ring) -> chassis ring (rear plate -y PE stud)", wire("w_h2b_chassis", a, rb(1, "22")))

    # ------------------------------------------------ H3 outputs: GV14 flying leads -> J4; relay coil + AC sense -> J6; CN301 -> J7
    j4 = J["j4"]
    # X1/X2 leave the cap rim 90 deg from A1-A2 (Sensata p. 3): inverted and turned 45 deg that is +x -y
    pts = [(b.CT[0] + 29.95 * 0.7071, b.CT[1] - 29.95 * 0.7071, Z_P1 + 5.0), (145.0, -75.5, 264.0), (144.0, -76.5, 292.0), (136.0, -76.5, 314.0), (116.0, -74.5, 326.0), (98.0, -72.0, 327.0), (60.0, -71.0, 325.0), (28.0, -60.0, 328.0), (18.0, -46.0, 330.0), j4]
    rec("H3", "GV14 flying leads (38 cm) -> J4", wire("w_h3_coil", pts, rb(2, "20")), note="GV14 lead 380 mm: not cut")
    j6 = J["j6"]
    for n, dx in (("86", -4.2), ("85", 4.2)):      # J206 on the ordered board: pin 1 (86) x -67.2, pin 5 (AC sense) -63.0, pin 3 (85) -58.8
        xp, yp, zq = t.RELAY_PINS[n]; yq = yp + 22.6
        pts = [(j6[0] + dx, j6[1], j6[2]), (-88.0, 63.0, 322.0), (-106.0, 66.0, 320.5), (-118.0, 64.0, 315.0), (xp, yq + 9.0, zq + 7.0), (xp, yq + 4.0, zq), (xp, yq, zq)]      # crosses above the P1b arc
        rec("H3", f"J6 -> relay pin {n}", wire(f"w_h3_relay_{n}", pts, rb(1, "22")))
    # H5: relay pin 30 is pack + whenever the relay is closed -> fused at the source (W3), 1 A ATM in an ATM-FHID (2026-11-29)
    a = [(j6[0], j6[1], j6[2]), (j6[0], 66.0, 321.0), (-78.0, 70.0, 322.0), (-100.0, 69.0, 321.0), (-112.0, 66.0, 317.0), (-121.0, 62.0, 303.0), (x30 + 2.0, yb + 9.0, z30 + 6.0), (x30 + 2.0, yb + 4.0, z30 + 0.2), (x30 + 2.0, yb, z30 + 0.2)]
    rec("H5", "J6-5 -> relay pin 30, crimped with C10 in one DNF10-250 (AC sense; 100 k on the board, behind the 30 A MRBF)", wire("w_h5_acsense_a", a, rb(1, "22")))
    j7 = J["j7"]
    pts = [j7, (j7[0] - 2.0, 62.0, 321.0), (-87.0, 60.0, 316.0), (-100.0, 50.0, 308.0), (-97.0, 48.5, 292.0), (-93.8, 42.0, zpp + 3.05), (-88.8, 42.0, zpp + 3.05)]
    rec("H3", "J7 -> inverter CN301", wire("w_h3_cn301", pts, rb(2, "22")))

    # ------------------------------------------------ H4: button (lid) -> J8, LED board -> J5, box NTC -> J9
    j8, j5 = J["j8"], J["j5"]
    pts = [(-120.0, -47.0, LID_IN - 30.0), (-121.0, -46.0, 296.0), (-122.0, -34.0, 302.0), (-125.0, -10.0, 316.0), (-127.0, j8[1], j8[2]), j8]
    rec("H4", "lid button -> J8", wire("w_h4_btn", pts, rb(2, "22")), lid=True)
    pts = [j5, (102.8, -42.0, 328.5), (106.0, -50.0, 322.0), (116.0, -52.0, 319.0), (130.0, -50.0, 319.0), (144.0, -56.0, 321.0), (151.0, -66.0, 324.0), (t.XL0 - 8.0, -72.96, 326.0), (t.XL0 - 8.0, -72.96, 318.0)]
    rec("H4", "J5 -> LED board header", wire("w_h4_led", pts, rb(3, "22")))

    # ------------------------------------------------ H6 fan -> CN100, H7 antenna
    pts = [(t.FAN_X0 + t.FAN40[1], 30.0, 306.0), (-147.5, 30.0, 309.0), (-142.0, 30.0, 311.0), (-122.0, 32.0, 311.0), (-106.0, 33.0, 306.0), (-92.0, 33.0, 303.0), (-83.1, 33.0, zpp + 9.8)]      # over the charger relay (top z 306.2, MB-48)
    rec("H6", "80 mm fan -> inverter CN100", wire("w_h6_fan", pts, rb(2, "26")), note="fan's own leads (length unread ⚠️)")
    # H7 (MB-53, 24 Dec 2026): TE Linx CSI-RGFB-300-UFFR, U.FL to the RP-SMA jack in the lid (tower17.ant_parts), 1.13 mm coax, 300 +/- 4.5
    # from the U.FL plug to the jack hex = 285 free + 15 rigid tail. The slack that lets the lid stand on edge beside the pack is coiled under the jack
    # and held by one cable tie, snipped to open the lid. r 0.6 modelled (OD 1.13 + margin).
    DRESSED.add("w_h7_coax")
    rec("H7", "ESP32 U.FL -> RP-SMA jack in the lid (Linx CSI-RGFB-300-UFFR)", wire("w_h7_coax", coax_path(), 0.6), lid=True, note="bought pigtail 300 mm; not cut")

    # ------------------------------------------------ mains (UL 1015 18 AWG, own front corner, never bundled with LV)
    # MB-47 (19 Dec): A1 is frozen as routed at 0c8d3c58 (rdp 0.15 of the router's path, bends >= 3 x its 6.6 bundle OD): the A1 PE conductor
    # breaks out of it and the PE chassis lead is tied to it, so the router must not move it under them.
    DRESSED.add("w_a1_ac_in")
    # 24 Dec: the C13's cord leaves sideways (+y), so the three conductors go side by side, one above the other, between the (115, 74) post and the wall (R 8 = 2.9 x OD
    # each), then close into the bundle and climb to the frozen path above z 280.
    ry, rx = 80.8, 123.5
    if solids:
        from build123d import Compound
        p["w_a1_ac_rib"] = Compound([spline_tube(fillet([(t.CHG_X1 + 29.1, yc + 22.9, zc + dz_), (t.CHG_X1 + 29.1, ry, zc + dz_), (rx, ry, zc + dz_)], 7.8), 1.45) for dz_ in (-2.95, 0.0, 2.95)])
    pts = fillet([(rx + 0.1, ry - 0.6, zc), (138.0, ry - 0.6, zc)] + [q for q in A1_FROZEN if q[2] > 280.0][:2], 13.2)[:-1] + [q for q in A1_FROZEN if q[2] > 280.0][1:]          # the joint is rounded too (24 Dec: a 12 deg corner there tore the swept cable's mesh)
    rec("A1", "charger C13 -> lid C14 inlet (L / N / PE; PE leaves the bundle by the inlet for the lid's earth stud)", wire("w_a1_ac_in", pts, 3.3) + 41.0, lid=True, note="41 mm of it side by side past the post")
    # A2 (MB-47, 19 Dec): C16's L / N / FG are SOLDERED straight onto the Qualtek 738W-X2/35 lugs (no WAGO, no splice, no tails; Chris: "Delete the
    # fucking part"). The 3-wire bundle leaves CN500 upward, turns out under the inverter cover's edge (+x), runs over A1 at z 293.5 (A1 >= 2.5 below) and turns up under the outlet centre (x 148.5, y 57.5);
    # the three leads leave it at z 295.5-300 and are tied together at z 300.8 (ties17 "w_a2_lugs": <= 14-18 mm of lead to each lug tip, Chris
    # via the lead: "within 20 mm"), then S-bend (R 9.2 = 3.2 x OD) onto the lugs' inner faces: L / N lugs face +y (x 142.5 / 152.5, y 55.4),
    # the G lug -y (x 147.5, y 42.6). L and N lugs and their first 10 mm of lead are under Qualtek Q2-F3X-1/4 heat-shrink (tower17 panel_outlet_hs_*).
    # Bundle R 6 = 2.1 x the conductor OD that bends (as before; the 6.6 envelope is 0.9 x ⚠️). +150 service loop (lid) not modelled.
    DRESSED.update(("w_a2_ac_out", "w_a2_l", "w_a2_n", "w_a2_fg"))
    pts = fillet([(94.75, 56.5, zpp + 16.5), (94.75, 56.5, 304.5), (108.0, 56.5, 304.5), (128.0, 56.5, 293.5), (148.5, 57.5, 293.5), (148.5, 57.5, 300.0)], 6.0)
    rec("A2", "inverter CN500 -> under the lid NEMA 5-15R (3 conductors to the lug tie)", wire("w_a2_ac_out", pts, 3.3), lid=True)
    zl = LID_IN - t.CONNS["outlet_nema515"][4]                      # outlet body bottom (lug roots)
    lg = t.OUTLET_LUGS
    for nm, p0, end in (("w_a2_l", (147.3, 58.0, 299.5), (lg["l"][0] + 1.75, lg["l"][1], zl - 6.0)),
                        ("w_a2_n", (149.7, 58.0, 299.5), (lg["n"][0] - 1.75, lg["n"][1], zl - 6.0)),
                        ("w_a2_fg", (148.5, 56.5, 295.5), (lg["g"][0], lg["g"][1] + 1.75, zl - 5.5))):
        a_ = (p0[0], p0[1], p0[2] + (2.5 if nm != "w_a2_fg" else 6.5))   # FG rises straight past the lug tie (z 300.9) before it turns to the G lug
        b_ = (end[0], end[1], end[2] - (5.5 if nm != "w_a2_fg" else 6.0))
        rec("A2", f"C16 {nm[-1].upper() if nm != 'w_a2_fg' else 'FG'}: lug tie -> outlet {'L' if nm == 'w_a2_l' else 'N' if nm == 'w_a2_n' else 'G'} lug (soldered)",
            wire(nm, fillet([p0, a_, b_, end], 9.2), 1.45), note="part of C16; its lid loop is on A2")
    # Lid earth leads (24 Dec): four 18 AWG leads, each with its own PN18-8R-C ring on the lid's FH-M4-12 stud (lid_rings()). No loops on the two that stay on
    # the lid (Chris: "I don't think you need that much wire"). Every bend R 10.5 (3.6 x OD; bends17 measures the stored path a little lower, so 9.2 fails its
    # gate), 3 mm or more straight at each end, 1.0 clear of every other part. Corner points from a random search with local refinement against the whole model:
    #   inlet PE lug -> out to +x, along the outlet's front side, round its +y corner -> ring;
    #   outlet G lug (-y face) -> down, -x / -y under the inlet's rear edge, up -> ring;
    #   A1's PE conductor leaves the A1 bundle by the inlet -> down past the inlet's rear edge, up -> ring (rides with A1);
    #   chassis lead: front stud ring F1 (sleeve end, -y) -> down to A1, along it (touching; tied to it, ties17 "w_a3_pe_ch"), under the C16 bundle, up behind
    #   the outlet -> ring. The only lid-to-body earth lead; its cut carries the 150 mm lid loop + 20, so its slack exceeds A1's (PE goes taut last).
    LR_, LE = lid_rings(); p.update(LR_)
    e_in = np.array((152.5, 26.0, LID_IN - 24.0)); u_in = np.array((0.811, 0.0, 0.585))
    (sx, sy, z), _ = BE["pe_ring_F1"]
    DRESSED.update(("w_a3_pe_in", "w_a3_pe_out", "w_a3_pe_ch", "w_a1_pe"))
    gp = (lg["g"][0], lg["g"][1] - 1.75, zl - 5.5)
    R_PE = 10.5
    end = lambda lead, s_: [tuple(np.array(LE[lead][0]) + s_ * np.array(LE[lead][1])), LE[lead][0]]          # last corner s_ out from the sleeve's mouth, then the mouth
    rec("A3", "PE: inlet PE lug -> lid earth stud", wire("w_a3_pe_in", fillet([tuple(e_in), tuple(e_in + 12.7 * u_in), (164.0, 67.6, 325.9)] + end("w_a3_pe_in", 10.4), R_PE), 1.45), extra=2 * STRIP + SLACK, note="stays on the lid, no loop")
    rec("A3", "PE: outlet G lug (soldered, with C16 FG) -> lid earth stud", wire("w_a3_pe_out", fillet([gp, (gp[0], gp[1], 299.3), (128.5, 26.1, 305.7), (118.9, 2.0, 324.7)] + end("w_a3_pe_out", 12.7), R_PE), 1.45), extra=2 * STRIP + SLACK, note="stays on the lid, no loop")
    rec("A1", "charger PE: leaves the A1 bundle by the inlet -> lid earth stud (rides with A1)", wire("w_a1_pe", fillet([(146.0, 36.6, 297.1), (146.6, 31.1, 302.6), (130.9, 9.8, 309.6)] + end("w_a1_pe", 16.0), R_PE), 1.45), extra=STRIP + SLACK, note="tail of A1's PE conductor past the bundle")
    rec("A3", "PE chassis lead: front stud F1 -> along A1 (tied) -> lid earth stud (+150 lid loop + 20)", wire("w_a3_pe_ch", fillet([(sx, sy, z), (sx, 47.3, z), (156.3, 31.4, 309.0), (150.5, 34.9, 301.9), (148.9, 48.6, 291.8), (149.2, 64.6, 286.7)] + end("w_a3_pe_ch", 20.6), R_PE), 1.45), lid=True, extra=PE_EXTRA + 2 * STRIP, note=f"+150 lid loop + {PE_EXTRA:.0f} over A1's + 2 x 6 strip")
    # PE bond jumpers, 18 AWG green/yellow, ring both ends (hard rule 15): body B front stud -> front PE stud; body A / B rear studs -> rear plate studs
    e0, e1 = BE["pe_ring_BF"][0], BE["pe_ring_F2"][0]
    # Dressed route (24 Dec, real ring length and wire OD): from the wall nut down along the wall, under the outlet body (x <= 162.5, y 59-64, z >= 300.5),
    # toward the middle and up to the front ring in one curve, R 9.5 = 3.4 x OD, 0.8 to every part.
    p0_ = np.array(e1, float) + 3.0 * np.array(F2_U, float); p1_ = np.array(e0, float) + 3.0 * np.array((S2, 0, -S2)); DRESSED.add("w_pe_bf")
    pts = spl([e0, tuple(p1_), (152.3, 78.1, 283.9), (153.8, 59.2, 285.9), (161.5, 50.1, 301.7), (170.5, 54.6, 305.8), tuple(p0_), e1])
    rec("A3", "PE bond: body B front clinch-nut screw -> front-plate PE stud", wire("w_pe_bf", pts, rb(1, "18")))
    for nm, sg, r0, r1 in (("w_pe_la", -1, "pe_ring_AR", "pe_ring_RA2"), ("w_pe_lb", 1, "pe_ring_BR", "pe_ring_RB")):
        e0, e1 = BE[r0][0], BE[r1][0]
        pts = [e0, (e0[0] - 5.0, sg * 82.0, 286.5), (-150.0, sg * 82.0, 286.0), (-157.5, sg * 81.5, 290.0), (-162.3, sg * 79.0, 300.0), (-162.2, sg * 70.0, 296.5), (-161.8, sg * 58.0, 294.0), (e1[0], sg * 50.5, 297.0), e1]
        # wall band, then behind the flex tail (x >= -159.1) along the rear plate face, under the top body tabs (|y| >= 72.8, z >= 306.3)
        rec("A3", f"PE bond: body {'A' if sg < 0 else 'B'} rear clinch-nut screw -> rear-plate {'-y' if sg < 0 else '+y'} stud", wire(nm, pts, rb(1, "18")))
    if solids:
        import ties17
        p.update(ties17.solids())
    return p, H

def table(H):
    rows = []
    for h in H:
        L = h["model"] + (LOOP if h["lid"] and not h["loop"] else 0.0) + h.get("extra", 0.0)          # loop=True: the 150 mm service loop is in the modelled route; extra: PE slack over the mains it rides with (MB-47)
        rows.append((h["id"], h["run"], round(h["model"]), ("loop" if h["loop"] else "+150") if h["lid"] else "", int(math.ceil(L / 10.0) * 10), h["note"]))
    return rows

if __name__ == "__main__":
    _, H = build()
    for r in table(H):
        print(f"{r[0]:4s} {r[1]:58s} model {r[2]:4d} {r[3]:5s} -> {r[4]:4d} mm  {r[5]}")

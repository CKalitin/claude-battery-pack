"""Folds every scs_dxf/*.dxf the way SendCutSend will and compares it with the 3D part's STL, both ways:
every edge and hole of the flat must lie on the model, and every model edge must exist in the flat.
Added 24 Dec 2026: body_half_A's two floor tabs were 11.25 mm too short in the DXF while the model was right.
Usage: foldcheck17.py [dxf_dir] [part ...]   Prints FAIL lines for run_summary.py; exit 1 on any."""
import math, os, sys
import ezdxf, numpy as np, trimesh
from ezdxf import path as ezpath
from itertools import permutations, product
from scipy.spatial import cKDTree
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, polygonize
HERE = os.path.dirname(os.path.abspath(__file__)); IN = 25.4
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../versions/v17-option-d/scs_dxf")
STL = os.path.join(HERE, "out_tower17/stl")
AL, CU = (0.063 * IN, 0.035 * IN, 0.42), (0.125 * IN, 0.050 * IN, 0.34)                 # T, inside radius, K (SCS)
BENT = {"body_half_A": AL, "body_half_B": AL, "lid": AL, "chg_bracket": AL, "bus_pack_pos": CU, "bus_pack_neg": CU, "strap_main": CU}
JOG = ("bus_pack_pos", "bus_pack_neg", "strap_main")                                      # second bend goes the other way
MODEL = {"module_endplate": "module_endplates", "mylar_spacer": "g10_spacers", "chg_bracket": "chg_brackets"}    # several solids: first one
TOL, REV = 0.30, 0.60                                                                     # mm: tap drills are drawn up to 0.2 under
def load(f):
    lines, circ, bend = [], [], []
    for e in ezdxf.readfile(f).modelspace():
        if "BEND" in e.dxf.layer.upper(): bend.append((np.array(e.dxf.start)[:2], np.array(e.dxf.end)[:2])); continue
        if e.dxftype() == "CIRCLE": circ.append((e.dxf.center.x, e.dxf.center.y, e.dxf.radius)); continue
        lines.append(LineString([(round(p.x, 3), round(p.y, 3)) for p in ezpath.make_path(e).flattening(0.02)]))
    P = sorted(polygonize(lines), key=lambda p: -Polygon(p.exterior).area)
    return Polygon(P[0].exterior), [Polygon(p.exterior) for p in P[1:]], circ, bend
def folder(name, outer, bend):
    """list of (point on line, unit normal away from the root, moved polygon, angle, half allowance)"""
    if not bend: return [], None
    T, R, K = BENT[name]; root = None; out = []
    side = {}
    for i, (a, b) in enumerate(bend):
        u = (b - a) / np.linalg.norm(b - a); cut = LineString([a - 0.2 * u, b + 0.2 * u]).buffer(1e-4, cap_style=2)
        side[i] = sorted(getattr(outer.difference(cut), "geoms", [outer]), key=lambda g: g.area)
    big = max(range(len(bend)), key=lambda i: np.linalg.norm(bend[i][1] - bend[i][0]))
    # root: the panel holding the most area that no bend line crosses
    cuts = outer
    for (a, b) in bend:
        u = (b - a) / np.linalg.norm(b - a); cuts = cuts.difference(LineString([a - 0.2 * u, b + 0.2 * u]).buffer(1e-4, cap_style=2))
    root = max(cuts.geoms, key=lambda g: g.area).representative_point()
    for i, (a, b) in enumerate(bend):
        mv = [g for g in side[i] if not g.contains(root)]
        assert len(mv) == 1, (name, i, len(mv))
        n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a); c = np.array(mv[0].representative_point().coords[0])
        if (c - a) @ n < 0: n = -n
        deg = 90 if name not in ("body_half_A", "body_half_B", "lid") or np.linalg.norm(b - a) < 20 else 30
        out.append([a, n, mv[0], math.radians(deg), i, (b - a) / np.linalg.norm(b - a), np.linalg.norm(b - a)])
    out.sort(key=lambda q: q[2].area)                                                     # leaf first
    if name in JOG:                                                                       # joggle: opposite signs; both on one side of the root, or one each side
        same = out[0][2].distance(out[1][2]) < 1e-2 and (out[1][2].contains(out[0][2].representative_point()))
        out[0][3] *= -1 if same else 1
        if not same: out[1][3] *= -1
    return out, (T, R, K)
def fold(pts, off, F, mat, sign=1):
    P = np.c_[pts, np.full(len(pts), off)].astype(float)
    if not F: return P
    T, R, K = mat; flat = shapely.points(np.asarray(pts))
    for (a, n, mv, ang, _, ud, LB) in F:
        s = sign if ang > 0 else -sign; A = abs(ang); BA = A * (R + K * T)
        u0 = (np.asarray(pts) - a) @ n
        al = (np.asarray(pts) - a) @ ud                                                      # the bend works only over its own length; past it, everything it carries
        ins = (shapely.distance(mv, flat) < 2e-3) | ((np.abs(u0) <= BA / 2) & (al > -0.05) & (al < LB + 0.05))
        for i in np.where(ins)[0]:
            u = (P[i, :2] - a) @ n + BA / 2; w = P[i, 2] if s > 0 else T - P[i, 2]; base = P[i, :2] - n * u
            f = min(max(u0[i] + BA / 2, 0) / BA, 1) * A; r = R + T                       # face w = 0 is outside the bend, w = T inside
            rho = r - w; ex = u - BA if f >= A - 1e-12 else 0
            U = rho * math.sin(f) + ex * math.cos(f); W = r - rho * math.cos(f) + ex * math.sin(f)
            P[i, :2] = base + n * U; P[i, 2] = W if s > 0 else T - W
    return P
def rots():
    for p in permutations(range(3)):
        for sg in product((1, -1), repeat=3):
            M = np.zeros((3, 3)); M[range(3), p] = sg
            if np.linalg.det(M) > 0: yield M
def ring(g, step):
    n = max(8, int(g.length / step)); return [g.interpolate(i / n, True).coords[0] for i in range(n)] + list(g.coords)
def check(name):
    outer, inner, circ, bend = load(os.path.join(D, name + ".dxf"))
    m = trimesh.load(os.path.join(STL, MODEL.get(name, name) + ".stl"))
    if name in MODEL: m = max(m.split(), key=lambda q: q.volume)
    F, mat = folder(name, outer, bend)
    T = mat[0] if mat else float(min(m.extents))
    pts, lab = [], []
    for k, g in enumerate([outer] + inner):
        q = ring(g.exterior, 0.4); pts += q; lab += [("outline" if k == 0 else "cut-out", *(round(float(c), 2) for c in g.centroid.coords[0]))] * len(q)
    for (x, y, r) in circ:
        k = max(16, int(2 * math.pi * r / 0.4)); pts += [(x + r * math.cos(2 * math.pi * i / k), y + r * math.sin(2 * math.pi * i / k)) for i in range(k)]
        lab += [(f"hole {2 * r:.2f}", round(x, 2), round(y, 2))] * k
    pts = np.array(pts); best = None
    sq = 0.415 * (mat[0] + mat[1]) + 0.2 if mat else 0                                    # some models draw the outside of a bend square: its corner stands this far off the real radius
    zone = np.zeros(len(pts), bool)
    for (a, n, mv, ang, _, ud, LB) in F:
        al = (pts - a) @ ud; zone |= (np.abs((pts - a) @ n) <= mat[0] + mat[1] + 1.0) & (al > -1.5) & (al < LB + 1.5)
    for sign in ((1, -1) if F else (1,)):                                                 # the DXF doesn't say which way it bends: try both, report the one that fits
        both = np.r_[fold(pts, 0.0, F, mat, sign), fold(pts, T, F, mat, sign)]
        for M in rots():                                                                  # place by bounding box; a mirrored part can't match
            q = both @ M.T; ext = np.ptp(q, axis=0)
            if np.abs(ext - m.extents).max() > 25: continue
            t = m.bounds.mean(0) - (q.max(0) + q.min(0)) / 2
            d = cKDTree(q + t).query(m.vertices)[0]; key = np.minimum(d, 2.0).mean()
            if best is None or key < best[0] - 1e-4: best = (key, M, t, d, sign)
    if best is None: print(f"  fold {name}: FAIL, size {np.ptp(both, axis=0).round(1)} against the model's {m.extents.round(1)}"); return False
    _, M, t, rev, sign = best
    fwd = trimesh.proximity.closest_point(m, fold(pts, T / 2, F, mat, sign) @ M.T + t)[1]
    fwd = np.where(zone, np.maximum(fwd - sq, 0), fwd); REV_ = max(REV, sq)
    bad = {}; g_ = {}
    for i, l in enumerate(lab): g_.setdefault(l, []).append(fwd[i])
    for l, v in g_.items():                                                               # a tapped hole is smaller than the model's M4: an even gap all round is right, a shifted one isn't
        if max(v) > (TOL if not l[0].startswith("hole") else 0.6) or (l[0].startswith("hole") and max(v) - min(v) > TOL): bad[l] = max(v)
    miss = m.vertices[rev > REV_]
    ok = not bad and not len(miss)
    print(f"  fold {name}: {len(circ)} holes, {len(bend)} bends{(", first " + ("UP" if sign * F[-1][3] > 0 else "DOWN") + " seen from the DXF side") if F else ""}; flat to model {fwd.max():.2f} mm (max {TOL}), model to flat {rev.max():.2f} mm (max {REV_:.1f}) {'OK' if ok else 'FAIL'}")
    for k, v in list(bad.items())[:8]: print(f"    FAIL {name}: {k} is {v:.2f} mm off the model")
    if len(miss): print(f"    FAIL {name}: {len(miss)} model corners missing in the flat, at {np.unique(miss.round(1), axis=0)[:6].tolist()}")
    return ok
if __name__ == "__main__":
    N = sys.argv[2:] or sorted(f[:-4] for f in os.listdir(D) if f.endswith(".dxf"))
    from multiprocessing import Pool
    with Pool(2) as p: r = p.map(check, N, chunksize=1)
    print(f"fold check: {sum(r)} of {len(N)} flats match the model: {'PASS' if all(r) else 'FAIL'}"); sys.exit(not all(r))

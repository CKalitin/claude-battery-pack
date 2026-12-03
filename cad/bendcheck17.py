"""DFM for every bent SCS flat (Chris MB-17, review pass 11 M5). Per bend line:
 1. ends: the bend must stop at an outline edge or in a relief: probes 0.5 mm past each end, and across the whole relief
    depth on both sides of the line (t + R + 0.5 mm, SCS relief rule t + R + .02 in), must lie outside the part;
 2. features: every hole and inner cut-out (slot) edge must be >= half the bend die from the bend line
    (5052 .063: die 0.472 in -> 6.0 mm; 1/8 in copper: 8.0 mm, rule used since v16).
Usage: bendcheck17.py [dxf ...]; exit 1 on any FAIL. Proven on the unrelieved bus_pack_pos of 2026-12-03 (fails) and the
pass-11 findings M1-M4 (fail)."""
import glob, os, sys
import numpy as np
import ezdxf
from ezdxf import path
from shapely.geometry import Point, LineString
from shapely.ops import polygonize, unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
MAT = {"body_half_A": (1.6, 0.89, 6.0), "body_half_B": (1.6, 0.89, 6.0), "lid": (1.6, 0.89, 6.0), "chg_bracket": (1.6, 0.89, 6.0)}   # SCS R .035 in
CU = (3.175, 1.27, 8.0)                                    # t, inside R, min feature-to-bend distance
def mat(name):
    return MAT.get(name, CU)
def loops(m):
    segs = []
    for e in m:
        if e.dxf.layer.upper() == "BEND":
            continue
        try:
            pts = [(round(q.x, 2), round(q.y, 2)) for q in path.make_path(e).flattening(0.02)]
        except Exception:
            continue
        if len(pts) > 1:
            segs.append(LineString(pts))
    polys = sorted(polygonize(unary_union(segs)), key=lambda p: -p.area)
    if not polys or polys[0].area < 1.0:
        return None, []
    from shapely.geometry import Polygon
    shell = Polygon(polys[0].exterior); inner = [p for p in polys[1:] if shell.contains(p.representative_point())]      # polygonize already cuts holes out of the outer polygon
    return shell.difference(unary_union(inner)) if inner else shell, inner
def check(f):
    name = os.path.basename(f)[:-4]; m = ezdxf.readfile(f).modelspace(); t_, r_, dmin = mat(name); P, inner = loops(m); out = []
    for e in m:
        if e.dxf.layer.upper() != "BEND" or e.dxftype() != "LINE":
            continue
        a, b = np.array([e.dxf.start.x, e.dxf.start.y]), np.array([e.dxf.end.x, e.dxf.end.y]); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]])
        rel = t_ + r_ + 0.5; bad = []
        if P is None:
            bad.append("no outline")
        else:
            core = P.buffer(-0.01)
            for nm, E in (("start", a - 0.5 * u), ("end", b + 0.5 * u)):
                pts = [E + k * n for k in np.linspace(-rel, rel, 13)]
                inside = [k for k, p in zip(np.linspace(-rel, rel, 13), pts) if core.contains(Point(*p))]
                if inside:
                    bad.append(f"{nm}: material {min(abs(k) for k in inside):.1f} mm from the line within the relief zone (need relief {rel:.1f})")
            seg = LineString([tuple(a), tuple(b)])
            for q in list(P.exterior.coords)[:-1]:                       # outline corners inside the bend's span and within half a die (audit 2026-12-03 F1)
                v = np.array(q) - a; along = float(v @ u); L_ = float(np.linalg.norm(b - a)); off = abs(float(v @ n))
                if 0.5 < along < L_ - 0.5 and 0.05 < off < dmin - 0.05:
                    bad.append(f"outline corner ({q[0]:.1f},{q[1]:.1f}) {off:.2f} mm from the line inside its span (need {dmin:.1f})")
            for h in inner:
                d = h.exterior.distance(seg)
                if d < dmin - 0.05:
                    c = h.centroid; bad.append(f"feature at ({c.x:.1f},{c.y:.1f}) {d:.2f} mm from the line (need {dmin:.1f})")
        out.append((tuple(np.round(a, 1)), tuple(np.round(b, 1)), bad))
    return out
if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, "..", "versions", "v17-option-d", "scs_dxf", "*.dxf")))
    fail = 0
    for f in files:
        for (a, b, bad) in check(f):
            for x in bad:
                fail += 1; print(f"  {os.path.basename(f)}: bend {tuple(float(v) for v in a)}-{tuple(float(v) for v in b)}: {x} FAIL")
    print(f"--- bend DFM (ends, reliefs, features near bends): {'PASS' if not fail else 'FAIL'} ({len(files)} flats)")
    sys.exit(1 if fail else 0)

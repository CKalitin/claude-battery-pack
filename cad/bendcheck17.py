"""Every bend line in every SCS flat must run from outline edge to outline edge (a full-width bend) or stop at a relief:
probes 0.5 mm beyond each end of the bend line must lie OUTSIDE the part. A bend that stops inside material tears or bulges
(Chris caught one on bus_pack_pos, MB-17, 2026-12-03). Usage: bendcheck17.py [dxf ...]; exit 1 on any FAIL."""
import glob, os, sys
import ezdxf
from ezdxf import path
from shapely.geometry import Polygon, Point
from shapely.ops import polygonize, unary_union
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__))
def part_polygon(m):
    segs = []
    for e in m:
        if e.dxf.layer.upper() == "BEND":
            continue
        try:
            pts = [(round(q.x, 2), round(q.y, 2)) for q in path.make_path(e).flattening(0.02)]      # snap: line ends from different writers differ in the last digits
        except Exception:
            continue
        if len(pts) > 1:
            segs.append(LineString(pts))
    polys = list(polygonize(unary_union(segs)))
    if polys and max(p.area for p in polys) < 1.0: return None
    if not polys:
        return None
    outer = max(polys, key=lambda p: p.area)
    holes = [p for p in polys if p is not outer and outer.contains(p.representative_point())]
    return outer.difference(unary_union(holes)) if holes else outer
def check(f):
    m = ezdxf.readfile(f).modelspace(); P = part_polygon(m); out = []
    for e in m:
        if e.dxf.layer.upper() != "BEND" or e.dxftype() != "LINE":
            continue
        a, b = e.dxf.start, e.dxf.end; dx, dy = b[0] - a[0], b[1] - a[1]; L = (dx * dx + dy * dy) ** 0.5; ux, uy = dx / L, dy / L
        bad = ['no outline'] if P is None else [nm for nm, (x, y) in (("start", (a[0] - 0.5 * ux, a[1] - 0.5 * uy)), ("end", (b[0] + 0.5 * ux, b[1] + 0.5 * uy))) if P is not None and P.buffer(-0.01).contains(Point(x, y))]
        out.append((round(a[0], 1), round(a[1], 1), round(b[0], 1), round(b[1], 1), bad))
    return out
if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, "..", "versions", "v17-option-d", "scs_dxf", "*.dxf")))
    fail = 0
    for f in files:
        for (x0, y0, x1, y1, bad) in check(f):
            if bad:
                fail += 1; print(f"  {os.path.basename(f)}: bend ({x0},{y0})-({x1},{y1}) ends inside material at {', '.join(bad)} FAIL (no relief)")
    print(f"--- bend reliefs: {'PASS' if not fail else 'FAIL'} ({len(files)} flats)")
    sys.exit(1 if fail else 0)

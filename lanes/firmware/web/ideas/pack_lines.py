"""Turns the v17 CAD (versions/v17-option-d/web3d/pack.glb, main-battery's export) into a small line drawing for the dashboard.
Every outline is the real part's silhouette plus its visible sharp edges, seen from the front right. Only the vertical and forward gaps
between layers (LIFT, OUT) are invented, to open the pack up. Run: ~/.venvs/cad/bin/python pack_lines.py OUT.json"""
import json, math, os, re, sys
import numpy as np, trimesh
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, linemerge
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
A, E = math.radians(-50), math.radians(30)
C = np.array([math.cos(E) * math.cos(A), math.cos(E) * math.sin(A), math.sin(E)])           # towards the viewer
RT = np.array([-math.sin(A), math.cos(A), 0]); UP = np.cross(C, RT)
LAYER = [("cells", 0, 0, ["cell_%d" % k for k in range(1, 9)] + ["bus_A", "bus_B", "bus_C"]),
         ("bay", 95, 0, ["bus_pack_neg", "bus_pack_pos", "shunt_bar", "bus_mod_neg", "bus_mod_in", "bs5191_body", "bs5191_fuse_0_body", "strap_main", "contactor_gv141bax", "bus_mod_pos", "bs2151_body", "sb175_housing"]),
         ("top", 270, 0, ["charger_npb360", "inverter_nts400p", "bms_pcb"]),
         ("front", 0, 150, ["ledboard_f"])]
s = trimesh.load(os.path.join(R, "versions/v17-option-d/web3d/pack.glb")); M = {}
for n in s.graph.nodes_geometry:
    T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); m.merge_vertices(merge_norm=True, merge_tex=True); M[n] = m
def p2(P, dz, dx): P = np.atleast_2d(P) + [dx, 0, dz]; return np.c_[P @ RT, -(P @ UP)]
def rings(g): return [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
def path(c, close): return "M" + "L".join("%d %d" % (round(x), round(y)) for x, y in c) + ("Z" if close else "")
out = []
for lay, dz, dx, names in LAYER:
    for n in sorted(names, key=lambda n: float(M[n].bounds.mean(0) @ C)) if lay == "cells" else names:
        m = M[n]; q = p2(m.vertices, dz, dx); front = m.face_normals @ C > 1e-3
        poly = unary_union([Polygon(q[f]).buffer(.15) for f in m.faces[front]]).simplify(1.2)
        fill = "".join(path(g.exterior.coords[:-1], 1) + "".join(path(h.coords[:-1], 1) for h in g.interiors if Polygon(h).area > 60) for g in rings(poly))
        adj, ang, ed = m.face_adjacency, m.face_adjacency_angles, m.face_adjacency_edges
        keep = (ang > .6) & front[adj].all(1); L = [LineString(q[e]) for e in ed[keep] if np.linalg.norm(q[e[0]] - q[e[1]]) > .3]
        lm = linemerge(L) if L else None; lines = [] if lm is None else [lm] if lm.geom_type == "LineString" else list(lm.geoms)
        big = 26 if lay != "cells" else 12
        out.append({"n": n, "l": lay, "f": fill, "e": "".join(path(l.simplify(1).coords, 0) for l in lines if l.length > big)})
pt = lambda x, y, z, dz=0, dx=0: [round(float(v), 1) for v in p2([x, y, z], dz, dx)[0]]
# taps, NTCs and the current path: docs/dashboard-model.md (main-battery, 2026-12-24)
T = [(-108.94, -26), (-72.16, 26), (1.4, -26), (74.96, 26), (111.74, -31)]
N = [(-115.9, -26), (-78.9, 26), (-5, -26), (68.9, 26), (118.7, -31)]
px = json.load(open(os.path.join(R, "cad/led_pixels17.json")))
led = [[*pt(px["x"], y, z, 0, 150), round((z - 40) / 7.78125)] for y, z in px["px"]]
pts = dict(taps=[pt(x, y, 197) for x, y in T], ntc=[pt(x, y, 197) for x, y in N], shunt=pt(-107, -59, 256, 95), contactor=pt(125, -47, 309, 95), sb175=pt(-32, -47, 342, 95),
           charger=pt(-30, 31, 271, 270), inverter=pt(7, 28, 310, 270), bms=pt(2, 12, 323, 270), board=pt(60, 12, 323, 270), led=pt(170, 0, 301, 0, 150),
           flow=[pt(111.7, -31, 197), pt(111.7, -31, 253, 95), pt(123, 0, 253, 95), pt(123, 32, 279, 95), pt(133, 12, 283, 95), pt(139, -30, 253, 95), pt(125, -47, 253, 95), pt(116, -57, 253, 95), pt(58, -47, 262, 95), pt(-19, -47, 262, 95)],
           ret=[pt(-45, -47, 256, 95), pt(-80.5, -59, 256, 95), pt(-134, -59, 256, 95), pt(-109, -46, 253, 95), pt(-109, -26, 197)])
json.dump(dict(parts=out, pts=pts, led=led), open(sys.argv[1], "w"), separators=(",", ":"))
xs = [v for o in out for v in map(int, re.findall(r"-?\d+(?= -?\d)", o["f"]))]; print(os.path.getsize(sys.argv[1]), "bytes", len(out), "parts", min(xs), max(xs), {k: v for k, v in pts.items()})
for o in out: print(o["n"], len(o["f"]), len(o["e"]), end=" | ")

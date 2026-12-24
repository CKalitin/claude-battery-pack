"""Turns the v17 CAD (versions/v17-option-d/web3d/pack.glb, main-battery's export) into a small line drawing for the dashboard.
Every outline is the real part's silhouette plus its visible sharp edges, seen from the front right. Only the vertical and forward gaps
between layers (BAY, TOP, OUT) are invented, to open the pack up. Run: ~/.venvs/cad/bin/python pack_lines.py OUT.json"""
import json, math, os, re, sys
import numpy as np, trimesh
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, linemerge
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
A, E = math.radians(-50), math.radians(30)
C = np.array([math.cos(E) * math.cos(A), math.cos(E) * math.sin(A), math.sin(E)])           # towards the viewer
RT = np.array([-math.sin(A), math.cos(A), 0]); UP = np.cross(C, RT)
BAY, TOP, OUT = 80, 215, 95                                                                     # invented gaps, mm
LAYER = [("cells", 0, 0, ["cell_%d" % k for k in range(1, 9)] + ["bus_A", "bus_B", "bus_C"]),
         ("bay", BAY, 0, ["bus_pack_neg", "bus_pack_pos", "shunt_bar", "bus_mod_neg", "bus_mod_in", "bs5191_body", "bs5191_fuse_0_body", "strap_main", "contactor_gv141bax", "bus_mod_pos", "bs2151_body", "sb175_housing"]),
         ("top", TOP, 0, ["charger_npb360", "inverter_nts400p", "bms_pcb"]),
         ("front", 0, OUT, ["ledboard_f"])]
s = trimesh.load(os.path.join(R, "versions/v17-option-d/web3d/pack.glb")); M = {}
for n in s.graph.nodes_geometry:
    T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); m.merge_vertices(merge_norm=True, merge_tex=True); M[n] = m
def p2(P, dz, dx): P = np.atleast_2d(P) + [dx, 0, dz]; return np.c_[P @ RT, -(P @ UP)]
def rings(g): return [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
def path(c, close): return "M" + "L".join("%d %d" % (round(x), round(y)) for x, y in c) + ("Z" if close else "")
out, POLY = [], {}
for lay, dz, dx, names in LAYER:
    for n in sorted(names, key=lambda n: float(M[n].bounds.mean(0) @ C)) if lay == "cells" else names:
        m = M[n]; q = p2(m.vertices, dz, dx); front = m.face_normals @ C > 1e-3
        poly = unary_union([Polygon(q[f]).buffer(.15) for f in m.faces[front]]).simplify(1.2)
        fill = "".join(path(g.exterior.coords[:-1], 1) + "".join(path(h.coords[:-1], 1) for h in g.interiors if Polygon(h).area > 60) for g in rings(poly))
        adj, ang, ed = m.face_adjacency, m.face_adjacency_angles, m.face_adjacency_edges
        keep = (ang > .6) & front[adj].all(1); L = [LineString(q[e]) for e in ed[keep] if np.linalg.norm(q[e[0]] - q[e[1]]) > .3]
        lm = linemerge(L) if L else None; lines = [] if lm is None else [lm] if lm.geom_type == "LineString" else list(lm.geoms)
        big = 26 if lay != "cells" else 12
        POLY[n] = poly
        out.append({"n": n, "l": lay, "f": fill, "e": "".join(path(l.simplify(1).coords, 0) for l in lines if l.length > big)})
pt = lambda x, y, z, dz=0, dx=0: [round(float(v), 1) for v in p2([x, y, z], dz, dx)[0]]
# taps, NTCs and the current path: docs/dashboard-model.md (main-battery, 2026-12-24)
T = [(-108.94, -26), (-72.16, 26), (1.4, -26), (74.96, 26), (111.74, -31)]
N = [(-115.9, -26), (-78.9, 26), (-5, -26), (68.9, 26), (118.7, -31)]
px = json.load(open(os.path.join(R, "cad/led_pixels17.json")))
led = [[*pt(px["x"], y, z, 0, OUT), round((z - 40) / 7.78125)] for y, z in px["px"]]
pts = dict(taps=[pt(x, y, 197) for x, y in T], ntc=[pt(x, y, 197) for x, y in N], shunt=pt(-149, -76, 256, BAY), contactor=pt(152, 41, 283, BAY), sb175=pt(-60, -60, 338, BAY),
           charger=pt(-122, -17, 235, TOP), inverter=pt(100, 79, 300, TOP), board=pt(-105, 45, 323, TOP), led=pt(170, 0, 36, 0, OUT), face=[pt(-148 + 74 * g + 37, -65, 104) for g in range(4)],
           # centreline of the real copper, in the order main-battery gives; "cells" runs over the poles: pair 1 -, bus_A, bus_B, bus_C, pair 4 +
           cells=[pt(x, y, 198) for x, y in [(-111, -33), (-111, 33), (-37, 33), (-37, -33), (37, -33), (37, 33), (111, 33), (111, -33)]],
           up=[pt(111, -33, 198)] + [pt(*v, BAY) for v in [(111, -33, 198), (120, -33, 198), (120, -19, 198), (120, -19, 253), (123, 30, 255), (123, 30, 283), (144, 24, 283), (144, 5, 283), (144, 5, 254), (144, -38, 254), (130, -44, 254)]],
           out=[pt(*v, BAY) for v in [(116, -57, 253), (112, -48, 253), (-19, -48, 253)]],
           ret=[pt(*v, BAY) for v in [(-45, -52, 253), (-80, -59, 256), (-134, -59, 256)]],
           down=[pt(*v, BAY) for v in [(-134, -59, 256), (-117, -52, 253), (-117, -52, 198), (-111, -33, 198)]] + [pt(-111, -33, 198)])
CU = {"bus_A", "bus_B", "bus_C", "bus_pack_neg", "bus_pack_pos", "shunt_bar", "bus_mod_neg", "bus_mod_in", "bus_mod_pos", "strap_main"}
for o in out: o["c"] = int(o["n"] in CU)
for k in range(1, 8, 2):                                                                       # a parallel pair is one block with a faint seam
    a, b = (next(o for o in out if o["n"] == "cell_%d" % j) for j in (k, k + 1)); A2, B2 = POLY[a["n"]], POLY[b["n"]]
    seam = B2.boundary.intersection(A2.buffer(1.5)); seam = linemerge(seam) if seam.geom_type.startswith("Multi") else seam
    a["f"] = "".join(path(g.exterior.coords[:-1], 1) for g in rings(unary_union([A2.buffer(.6), B2.buffer(.6)]).simplify(1.2)))
    a["e"] += b["e"] + "".join(path(l.simplify(1).coords, 0) for l in (seam.geoms if hasattr(seam, "geoms") else [seam]) if l.length > 5); a["n"] = "pair_%d" % ((k + 1) // 2); out.remove(b)
B = [v for o in out for v in [list(map(int, re.findall(r"-?\d+", o["f"])))]]
json.dump(dict(parts=out, pts=pts, led=led, box=[min(min(v[::2]) for v in B), min(min(v[1::2]) for v in B), max(max(v[::2]) for v in B), max(max(v[1::2]) for v in B)]), open(sys.argv[1], "w"), separators=(",", ":"))
xs = [v for o in out for v in map(int, re.findall(r"-?\d+(?= -?\d)", o["f"]))]; ys = [v for o in out for v in map(int, re.findall(r"(?<=\d )-?\d+", o["f"]))]; print(os.path.getsize(sys.argv[1]), "bytes", len(out), "parts", "x", min(xs), max(xs), "y", min(ys), max(ys))
for o in out: print(o["n"], len(o["f"]), len(o["e"]), end=" | ")

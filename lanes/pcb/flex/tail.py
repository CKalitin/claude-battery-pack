#!/usr/bin/env python3
"""Sense-flex tail, flat pattern (developed): U = length along x/z/x (0 at pack x -135), V = pack y. Writes tail.dxf, tail.json, tail.svg.
Path from main-battery 2026-11-30. VIEW: U x V points to -z on the cell tops and to +z at J201, so the reader sees the face that is DOWN on the cell tops (ring side) and UP at J201
(stiffener and "THIS SIDE UP"). The J201 contacts are on the FAR face; EXPOSED is drawn as seen through the flex. Mirror about the U axis for a copper-face view."""
import json, math
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
import ezdxf
R_IN, T = 7.0, 0.30; RN = R_IN + T / 2                # inside radius, neutral axis
ARC = math.pi / 2 * RN
D_INS = 3.5                                           # insertion depth, PLACEHOLDER: measure a real FH12 (not in the catalog pages)
MOUTH = -104.5                                        # pack x of the FH12 front face (F.Fab 0.5 mm in from the board edge at -105)
TIP = MOUTH + D_INS
ZB, ZT, XV = 197.55, 324.05, -159.0                   # neutral planes: cell-top run, top shelf, vertical run
XB = XV + RN; SLACK = 2.6                             # bend tangent x; spare length, in the vertical run
U1 = -135 - XB; U2 = U1 + ARC; U3 = U2 + (ZT - ZB - 2 * RN) + SLACK; U4 = U3 + ARC
ux = lambda x: U4 + (x - XB)                          # last horizontal run
uz = lambda z: U2 + (z - ZB - RN)
YV, XC, RC = 62.5, -138.0, 10.0                      # lane centre, top cross-run x, corner radius
TH = math.radians(106)                                # each corner of the flat S turns 106 deg: the run leans back 16 deg, so it fits behind the fixed spine end
DY = abs(17.0 - YV); LS = (DY - 2*RC*(1-math.cos(TH)))/math.sin(TH); DXS = 2*RC*math.sin(TH) + LS*math.cos(TH); tt = RC*math.tan(TH/2)
S0 = 0.8                                               # straight after the spine end, so the lanes leave it square
DXS += S0
P = [(0, 17.0), (S0 + tt, 17.0), (DXS - tt, YV), (ux(XC), YV), (ux(XC), 24.5), (ux(TIP), 24.5)]
W, WN = 9.25, 6.5
def fillet(pts, r):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        v1 = ((a[0]-b[0]), (a[1]-b[1])); v2 = ((c[0]-b[0]), (c[1]-b[1])); l1, l2 = math.hypot(*v1), math.hypot(*v2)
        v1 = (v1[0]/l1, v1[1]/l1); v2 = (v2[0]/l2, v2[1]/l2); ang = math.acos(max(-1, min(1, v1[0]*v2[0]+v1[1]*v2[1])))
        d = r / math.tan(ang/2); p, q = (b[0]+v1[0]*d, b[1]+v1[1]*d), (b[0]+v2[0]*d, b[1]+v2[1]*d)
        bis = (v1[0]+v2[0], v1[1]+v2[1]); L = math.hypot(*bis); h = r / math.sin(ang/2); o = (b[0]+bis[0]/L*h, b[1]+bis[1]/L*h)
        a0, a1 = math.atan2(p[1]-o[1], p[0]-o[0]), math.atan2(q[1]-o[1], q[0]-o[0]); da = (a1-a0+math.pi) % (2*math.pi) - math.pi
        out += [(o[0]+r*math.cos(a0+da*k/32), o[1]+r*math.sin(a0+da*k/32)) for k in range(33)]
    return out + [pts[-1]]
cl = LineString(fillet(P, RC))
uN0, uN1 = ux(-115), ux(-112)
body = cl.buffer(W/2, cap_style=2, join_style=1)
body = body.intersection(box(-1, -60, uN0, 90))
neck = Polygon([(uN0, 24.5-W/2), (uN1, 24.5-WN/2), (ux(TIP), 24.5-WN/2), (ux(TIP), 24.5+WN/2), (uN1, 24.5+WN/2), (uN0, 24.5+W/2)])
EAR = 4.5                                             # half width: overlaps the housing side walls (slot half 3.29, body half 5.05)
L_STRAIGHT = 5.0                                      # adversarial DFM A3 (2026-12-03): tip straight 6.50 for >= 4.5 mm (Hirose stiffener min), so the ear never enters the 6.57 slot;
EARF = TIP - L_STRAIGHT                               # ear front edge 5.0 mm behind the tip edge (its R 0.5 root fillet ends at 4.5). Was MOUTH (3.5 from the tip).
ear = box(ux(EARF-2.5), 24.5-EAR, ux(EARF), 24.5+EAR)
tab = box(ux(-111.0), 24.5, ux(MOUTH-2.5+1.0), 24.5+3.25+9.0)
tab = tab.buffer(-1).buffer(1)
outline = unary_union([body, neck, ear, tab]).buffer(0)
outline = outline.buffer(0.5).buffer(-1.0).buffer(0.5)  # R0.5 inside corners, R0.5 outside
tip_sq = box(ux(TIP)-1.0, 24.5-WN/2, ux(TIP), 24.5+WN/2); ear_sq = box(ux(EARF)-1.0, 24.5-EAR, ux(EARF), 24.5+EAR)
outline = unary_union([outline, tip_sq, ear_sq])
stiff = unary_union([box(ux(-111.5), 24.5-WN/2, ux(TIP), 24.5+WN/2), ear, box(ux(-111.0), 24.5, ux(MOUTH-1.5), 24.5+3.25+8.5)]).intersection(outline)
doc = ezdxf.new("R2010"); doc.units = 4; m = doc.modelspace()
for n, c in (("OUTLINE", 7), ("BEND", 1), ("STIFFENER", 3), ("EXPOSED", 2), ("CENTRELINE", 8), ("MARK", 5)): doc.layers.add(n, color=c)
def poly(g, layer):
    for q in (g.geoms if hasattr(g, "geoms") else [g]): m.add_lwpolyline(list(q.exterior.coords), close=True, dxfattribs={"layer": layer})
poly(outline, "OUTLINE"); poly(stiff, "STIFFENER"); m.add_lwpolyline(list(cl.coords), dxfattribs={"layer": "CENTRELINE"})
BENDS = [("bend 1 start", U1), ("bend 1 end", U2), ("bend 2 start", U3), ("bend 2 end", U4)]
for n, u in BENDS: m.add_line((u, YV - 6), (u, YV + 6), dxfattribs={"layer": "BEND"})
for k in range(12):
    v = 24.5 - 2.75 + 0.5 * k; poly(box(ux(TIP)-3.5, v-.175, ux(TIP), v+.175), "EXPOSED")
m.add_line((ux(MOUTH), 24.5-WN/2), (ux(MOUTH), 24.5+WN/2), dxfattribs={"layer": "MARK"})
m.add_text("THIS SIDE UP AT J201", height=1.0, dxfattribs={"layer": "MARK"}).set_placement((U2 + 40, YV - .5))
m.add_text("1", height=1.0, dxfattribs={"layer": "MARK"}).set_placement((ux(-110.5), 24.5+1.9))
doc.saveas("tail.dxf")
info = dict(centreline_length=round(cl.length, 2), centreline_unfilleted=round(LineString(P).length, 2), flat_u=round(ux(TIP), 2), bends={n: round(u, 2) for n, u in BENDS}, area_mm2=round(outline.area, 1),
            bbox=[round(v, 2) for v in outline.bounds], tip_x=TIP, mouth_x=MOUTH, D_INS_placeholder=D_INS, u_of_x_minus112=round(uN1, 2), valid=outline.is_valid, pieces=1 if outline.geom_type == "Polygon" else len(outline.geoms),
            flat_S_corner_deg=106, slack=SLACK, vertical_neutral_x=XV, straight_before_bend1=round(U1-DXS,2), straight_after_bend2=round(ux(XC)-RC-U4,2), min_corner_radius_centreline=10.0)
json.dump(dict(info, outline=[[round(a, 3), round(b, 3)] for a, b in outline.exterior.coords]), open("tail.json", "w")); print(json.dumps(info, indent=1))
x0, y0, x1, y1 = outline.bounds
path = lambda g: "M" + " L".join(f"{a:.2f},{-b:.2f}" for a, b in g.exterior.coords) + "Z"
open("tail.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-5} {-y1-5} {x1-x0+10} {y1-y0+10}" width="1200"><rect x="{x0-5}" y="{-y1-5}" width="400" height="200" fill="white"/><path d="{path(outline)}" fill="#e8b25a" stroke="black" stroke-width=".2"/><path d="{path(stiff)}" fill="#3a7" fill-opacity=".5"/>' + "".join(f'<line x1="{u}" x2="{u}" y1="{-y1-3}" y2="{-y0+3}" stroke="red" stroke-width=".3" stroke-dasharray="2,1"/>' for _, u in BENDS) + "</svg>")

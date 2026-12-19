"""Variant (19 Dec, 41R8 design-out): P2 bottom at 315-345, P4 top at 45-105 through a notch in deck 2 (deck2, w_p1b, w_p3, tie_shelf skipped: they move). Was: Can node B take two straight PN10-56R-D rings instead of the two Klauke 41R8s? (Chris, MB-44, 18 Dec: "Can we delete this? just use a ring terminal?")
Replaces the 12 Dec bounding-box sweep (nodeb_straight_ring_sweep.py) with solids from the full v17 build.
Ring: Panduit PN10-56R-D (drawing A41186 rev 14): hole 8.4, width 13.2, hole to sleeve end 24.1, thickness 1.3 (⚠️ assumed), sleeve OD 8.4 (⚠️ assumed).
Wire after the sleeve: 10 AWG UL3321 OD 4.45, a bend of radius R up to vertical, then a riser to z 285 (above deck 2's top, 276.3).
Each angle 0..345 deg (15 deg steps) is tested alone, for the bottom ring (P2, z = shunt bar top) and the top ring (P4, 1.3 higher), at R = 9 (2 x OD) and 13.4 (3 x OD).
Checks per angle: solid interference with every part except the shunt bar it sits on, the nut and the Klauke lugs and wires it replaces;
bare ring metal to + copper >= 10 and to chassis >= 7 (clearance_v17 rules). Then every clear pair (bottom, top) is checked against each other.
Run: heavy-run --alone ~/.venvs/cad/bin/python cad/checks/nodeb_pn10_straight.py"""
import os, sys, math, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import tower17 as t, bay17 as b
from tower17 import cyl_z, box
from build123d import Pos, Rot, Cylinder, Torus, Box
import clearance_v17 as C

TH, RW, HOLE, SL_END, SL_R, WR = 1.3, 6.6, 4.2, 24.1, 4.2, 2.225
X0, Y0 = b.NODE_B
def ring(ang, z, R):
    a = math.radians(ang); u = (math.cos(a), math.sin(a))
    metal = cyl_z(X0, Y0, z, z + TH, RW) + Pos(X0, Y0, z) * (Rot(0, 0, ang) * box(0, 12.0, -RW, RW, 0, TH))
    metal -= cyl_z(X0, Y0, z - 1, z + TH + 1, HOLE)
    zc = z + SL_R                                                     # sleeve axis (sleeve rests on the tongue plane)
    sleeve = Pos(X0 + 11.0 * u[0], Y0 + 11.0 * u[1], zc) * (Rot(0, 0, ang) * (Rot(0, 90, 0) * Pos(0, 0, (SL_END - 11.0) / 2) * Cylinder(SL_R, SL_END - 11.0)))
    # wire: from the sleeve end, quarter bend of radius R turning up, then a riser to z 285
    ex, ey = X0 + SL_END * u[0], Y0 + SL_END * u[1]
    bend = None
    n = 8
    for i in range(n):                                                # bend as short cylinders along the arc
        t0 = (i + 0.5) / n * math.pi / 2
        r = R * math.sin(t0); dz = R * (1 - math.cos(t0))
        seg = Pos(ex + r * u[0], ey + r * u[1], zc + dz) * (Rot(0, 0, ang) * (Rot(0, 90 - math.degrees(t0), 0) * Cylinder(WR, R * math.pi / 2 / n + 0.6)))
        bend = seg if bend is None else bend + seg
    rx, ry = ex + R * u[0], ey + R * u[1]
    riser = cyl_z(rx, ry, zc + R, 285.0, WR)
    return metal, sleeve + bend + riser

p = t.build()
SKIP = {"deck2", "w_p1b", "w_p3", "tie_shelf", "lug_neg_chg", "lug_neg_inv", "w_p2", "w_p4", "shunt_bar", "nut_nodeB", "bolt_nodeB"}
near = {}
for n, s in p.items():
    bb = s.bounding_box()
    if bb.max.X < X0 - 60 or bb.min.X > X0 + 60 or bb.max.Y < Y0 - 60 or bb.min.Y > Y0 + 60 or bb.max.Z < b.Z_SHT - 8 or bb.min.Z > 290:
        continue
    near[n] = s
print("parts near node B:", sorted(near))
def hits(shape):
    sb0 = shape.bounding_box(); out = []
    for n, s in near.items():
        if n in SKIP:
            continue
        sb = s.bounding_box()
        if sb0.min.X > sb.max.X or sb.min.X > sb0.max.X or sb0.min.Y > sb.max.Y or sb.min.Y > sb0.max.Y or sb0.min.Z > sb.max.Z or sb.min.Z > sb0.max.Z:
            continue
        r = shape & s
        if r is not None and r.volume > 0.05:
            out.append(n)
    return out
bbs = {k: v.bounding_box() for k, v in p.items()}

for R in (9.0, 13.4):
    for lvl, z, angs in (("P2 bottom", b.Z_SHT, (315, 330, 345)), ("P4 top", b.Z_SHT + TH, (45, 60, 75, 90, 105))):
        for ang in angs:
            m, w = ring(ang, z, R)
            h = hits(m + w)
            if not h:
                q = dict(p); q["_ring"] = m; bq = dict(bbs); bq["_ring"] = m.bounding_box()
                d1 = C.mind(q, bq, ["_ring"], C.sel(p, C.POS), 60); d2 = C.mind(q, bq, ["_ring"], C.sel(p, C.CHASSIS), 25)
                if d1 and d1[0][0] < 10: h.append(f"+copper {d1[0][0]:.1f}")
                if d2 and d2[0][0] < 7: h.append(f"chassis {d2[0][0]:.1f}")
            a = math.radians(ang); rx, ry = X0 + (SL_END + R) * math.cos(a), Y0 + (SL_END + R) * math.sin(a)
            print(f"R {R:4.1f} {lvl:9s} {ang:3d} deg riser ({rx:.1f},{ry:.1f}): {'CLEAR' if not h else ', '.join(h)}", flush=True)
    for a2 in (315, 330, 345):
        for a4 in (45, 60, 75, 90, 105):
            m2, w2 = ring(a2, b.Z_SHT, R); m4, w4 = ring(a4, b.Z_SHT + TH, R)
            x = (w2 & (m4 + w4)); y = (w4 & m2)
            v = (x.volume if x is not None else 0) + (y.volume if y is not None else 0)
            print(f"R {R}: pair P2 {a2} / P4 {a4}: {'CLEAR' if v < 0.05 else f'overlap {v:.2f} mm3'}", flush=True)

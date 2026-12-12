"""Klauke 41R8 (90 deg up-turned M8 ring, 10 AWG) placed at shunt node B in place of the modelled lug90s (pcb ask, 2026-12-12).
P2 (charger -) bottom at 90 deg, P4 (inverter -) on top at 47 deg, same as harness17. Checks: solid interference of the two
Klauke lugs with every part (and each other), bare copper to + copper (>= 10 mm) and to chassis (>= 7 mm), and how the
wire end moves. STEP: Klauke's own (2020-09-18), pcb-work/makers/dl/klauke-41R8/41R8.stp: hole at origin, ring in x-z,
faces y = +-0.70, barrel rising +y, barrel axis at z = -16.25.
Run: heavy-run --alone ~/.venvs/cad/bin/python cad/checks/nodeb_klauke_41R8.py"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import tower17 as t, bay17 as b, harness17 as h
from build123d import import_step, Pos, Rot
import clearance_v17 as C

STEP = "/home/claude/pcb-work/makers/dl/klauke-41R8/41R8.stp"
K = import_step(STEP)
TH = 1.40
def place(ang, zbot):
    return Pos(*b.NODE_B, zbot + 0.70) * Rot(0, 0, ang - 90.0) * Rot(90, 0, 0) * K
p = t.build()
old = {k: p[k].bounding_box() for k in ("lug_neg_chg", "lug_neg_inv")}
zb = b.Z_SHT
p["lug_neg_chg"] = place(90.0, zb)
p["lug_neg_inv"] = place(47.0, zb + TH)
for k in ("lug_neg_chg", "lug_neg_inv"):
    bb = p[k].bounding_box(); print(f"{k}: old bbox {old[k].min} {old[k].max}\n   new bbox {bb.min} {bb.max}")
# barrel top points (wire entry) vs the modelled ones
for k, ang, z0, (o, hh) in (("P2", 90.0, zb, (17.0, 24.0)), ("P4", 47.0, zb + TH, (17.5, 22.2))):
    a = math.radians(ang); new = (b.NODE_B[0] + 16.25 * math.cos(a), b.NODE_B[1] + 16.25 * math.sin(a), z0 + 0.70 + 14.8)
    oldz = (zb if k == "P2" else zb + 1.8) + hh
    print(f"{k} wire entry: new ({new[0]:.2f}, {new[1]:.2f}, {new[2]:.2f}); modelled ({b.NODE_B[0] + o * math.cos(a):.2f}, {b.NODE_B[1] + o * math.sin(a):.2f}, {oldz:.2f})")
# interference
SKIP_OWN = {"lug_neg_chg": ("w_p2",), "lug_neg_inv": ("w_p4",)}
bad = []
for k in ("lug_neg_chg", "lug_neg_inv"):
    L = p[k]; lb = L.bounding_box()
    for n, s in p.items():
        if n == k or n in SKIP_OWN[k]:
            continue
        sb = s.bounding_box()
        if lb.min.X > sb.max.X or sb.min.X > lb.max.X or lb.min.Y > sb.max.Y or sb.min.Y > lb.max.Y or lb.min.Z > sb.max.Z or sb.min.Z > lb.max.Z:
            continue
        r = L & s
        v = r.volume if r is not None else 0.0
        if v > 0.01:
            bad.append((k, n, round(v, 3)))
print("INTERFERENCE:", bad if bad else "none")
# own wire vs the other lug (the old barrel space): report
for k, w in (("lug_neg_chg", "w_p4"), ("lug_neg_inv", "w_p2")):
    r = (p[k] & p[w]) if w in p else None
    v = r.volume if r is not None else 0.0
    print(f"{k} vs {w}: {v:.3f} mm3")
# clearance
bbs = {k: v.bounding_box() for k, v in p.items()}
L2 = ["lug_neg_chg", "lug_neg_inv"]
r1 = C.mind(p, bbs, L2, C.sel(p, C.POS), 60); r2 = C.mind(p, bbs, L2, C.sel(p, C.CHASSIS), 25)
print("+ copper (rule >= 10):", [(round(d, 2), a, bb) for d, a, bb in r1[:3]])
print("chassis (rule >= 7):", [(round(d, 2), a, bb) for d, a, bb in r2[:3]])
d12 = p["lug_neg_chg"].distance_to(p["lug_neg_inv"]); print(f"lug to lug distance {d12:.2f} (touching = same node, fine)")
# P2 barrel to P4 tongue gap, measured on the solids below the P4 plane top
from tower17 import cyl_z
a = math.radians(90.0); bar2 = p["lug_neg_chg"] & cyl_z(b.NODE_B[0] + 16.25 * math.cos(a), b.NODE_B[1] + 16.25 * math.sin(a), zb + TH + 0.01, zb + 20, 3.6)
print(f"P2 barrel (above its own plane) to P4 lug: {bar2.distance_to(p['lug_neg_inv']):.2f} mm")
ok = not bad and (not r1 or r1[0][0] >= 10) and (not r2 or r2[0][0] >= 7)
print("RESULT:", "PASS" if ok else "FAIL")

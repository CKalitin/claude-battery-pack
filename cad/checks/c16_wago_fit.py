"""C16 L/N joints: two WAGO 221-412 lever connectors (13.1 x 8.3 x 18.6 mm, WAGO data sheet 10.12.2026 p. 3 per pcb) between the
NEMA outlet's 14 AWG solid IDC tails (60 mm) and the A2 18 AWG leads. pcb picked them 10 Dec; main-battery's fit OK then was a
1 mm voxel map of the 4 Dec STLs, not a solid check and not the 6 mm mains rule. This sweeps placements near the outlet against the
current full v17 build: solid interference with every part (A2 itself allowed: it ends in them), mains clearance >= 6 mm to LV wiring
and pack copper (clearance_v17 rule 7), and tail reach (straight-line distance from the outlet's -y tail exit <= 45 mm of the 60 mm).
Each placement is a pair: side by side along x or along y, standing (18.6 along z) or lying (18.6 along x or y).
Run: heavy-run ~/.venvs/cad/bin/python -u cad/checks/c16_wago_fit.py [step_mm]   (not --alone: ~0.5 GB; the 4 mm grid of 14,784 placements ran > 5.7 h, 16 Dec)"""
import os, sys, math, itertools, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import tower17 as t
import clearance_v17 as C
from tower17 import box
from build123d import Compound

W, Hh, D = 13.1, 8.3, 18.6                       # width, height, depth (wire-entry axis)
GAP = 0.8
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 8
T0 = time.time()
p = t.build()
print(f"build done {time.time() - T0:.0f} s", flush=True)
ox, oy, _, sy, dep, _ = t.CONNS["outlet_nema515"]
TAIL = (ox, oy - sy / 2 - 1.5, t.LID_IN - 27.0)     # centre of the modelled tail block on the outlet's -y face
bbs = {k: v.bounding_box() for k, v in p.items()}
OWN = ("w_a2", "panel_outlet")                    # A2 ends in the WAGOs; the outlet tails enter them (only the outlet's tail block may touch)
LVCU = C.sel(p, C.LV) + C.sel(p, C.POS) + C.sel(p, C.NEG)

def pair(cx, cy, cz, along, stand):
    """two bodies; 'along' = axis the pair is spaced on; stand = depth along z, else depth along the other horizontal axis."""
    dims = {}
    if stand:
        dz = D
        dx, dy = (W, Hh) if along == "x" else (Hh, W)
    else:
        dz = Hh
        dx, dy = (W, D) if along == "x" else (D, W)
    s = (dx if along == "x" else dy) + GAP
    out = []
    for k in (-0.5, 0.5):
        x = cx + (k * s if along == "x" else 0); y = cy + (k * s if along == "y" else 0)
        out.append(box(x - dx / 2, x + dx / 2, y - dy / 2, y + dy / 2, cz - dz / 2, cz + dz / 2))
    return Compound(out), (dx, dy, dz)

def clash(c):
    cb = c.bounding_box(); hit = []
    for n, s in p.items():
        if n.startswith(("w_a2",)):
            continue
        sb = bbs[n]
        if cb.min.X >= sb.max.X or sb.min.X >= cb.max.X or cb.min.Y >= sb.max.Y or sb.min.Y >= cb.max.Y or cb.min.Z >= sb.max.Z or sb.min.Z >= cb.max.Z:
            continue
        try:
            r = c & s
            v = r.volume if r is not None else 0.0
        except ValueError:                        # OCC null shape on a few spline wires (16 Dec crash at ~1,450/1,468): count as a clash
            v = 1.0
            print(f"    boolean failed with {n}: counted as clash", flush=True)
        if v > 0.01:
            hit.append(n)
    return hit

def mains_gap(c, cut=8.0):
    cb = c.bounding_box(); best = (float("inf"), "")
    for n in LVCU:
        sb = bbs[n]
        g = max(sb.min.X - cb.max.X, cb.min.X - sb.max.X, sb.min.Y - cb.max.Y, cb.min.Y - sb.max.Y, sb.min.Z - cb.max.Z, cb.min.Z - sb.max.Z, 0)
        if g > cut:
            continue
        d = c.distance_to(p[n])
        if d < best[0]:
            best = (d, n)
    return best

res = []
cands = [q for q in itertools.product(range(110, 166, STEP), range(-20, 76, STEP), range(288, 330, STEP), ("x", "y"), (True, False))
         if math.dist(q[:3], TAIL) <= 45]
print(f"{len(cands)} placements within tail reach, grid {STEP} mm", flush=True)
for i, (cx, cy, cz, along, stand) in enumerate(cands):
    if i % 100 == 0:
        print(f"  {i}/{len(cands)}  {time.time() - T0:.0f} s  ok so far {sum(r[0] >= 6 for r in res)}", flush=True)
    c, (dx, dy, dz) = pair(cx, cy, cz, along, stand)
    reach = math.dist((cx, cy, cz), TAIL)
    if cz + dz / 2 > t.LID_IN - 0.5:
        continue
    if clash(c):
        continue
    d, n = mains_gap(c)
    res.append((d, cx, cy, cz, along, stand, reach, n))
    if d >= 6.0:
        print(f"    OK ({cx}, {cy}, {cz}) along {along} {'standing' if stand else 'lying'}: mains gap {d:.1f} to {n}, reach {reach:.0f}", flush=True)
res.sort(key=lambda r: (-min(r[0], 12), r[6]))
print(f"outlet tail exit {TAIL}; {len(res)} clash-free placements")
for d, cx, cy, cz, along, stand, reach, n in res[:20]:
    print(f"  centre ({cx}, {cy}, {cz}) pair along {along}, {'standing' if stand else 'lying'}: mains gap {d:.1f} mm to {n}; tail reach {reach:.0f} mm")
# the 10 Dec placements
for lab, args in (("10 Dec side by side (131, 56, 304.5)", (131, 56, 304.5, "x", True)), ("10 Dec end to end (131, 49.5, 304)", (131, 49.5, 304, "y", True))):
    c, _ = pair(*args)
    print(f"{lab}: clash {clash(c) or 'none'}; mains gap {mains_gap(c)[0]:.1f} mm to {mains_gap(c)[1]}")
ok = [r for r in res if r[0] >= 6.0]
print("RESULT:", f"PASS ({len(ok)} placements meet >= 6 mm)" if ok else "FAIL (no clash-free placement with >= 6 mm)")

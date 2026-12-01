import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cooling_D as c, cooling_fan as f, tower17 as t
H = t.rear_holes(); zs = sorted({round(z, 1) for _, z in H}); print("rear grid z", zs[0], "to", zs[-1], "rows", len(zs), "pitch", round(t.PITCH, 2))
def cnt(zc, r, zmax): return len([1 for (y, z) in H if math.hypot(y, z - zc) <= r and z <= zmax])
yn = sorted({round(y, 2) for y, _ in H}); g = [(y, zs[-1] + t.PITCH * k) for y in yn for k in range(1, 8)]      # extra rows on the same grid
for zc in (277.0, 270.0):
    r = 57.0; old = cnt(zc, r, 999); ext = [(y, z) for (y, z) in g if math.hypot(y, z - zc) <= r and z <= 332.0]
    for nm, n in (("today's grid", old), ("plus rows to z 332", old + len(ext))):
        for fan, cfm, pa in (("NF-A12x15", 55.44, 15.0),):
            Rin = c.R_area(c.CD * n * math.pi * 6.1 ** 2 / 4 * 1e-6, 1.0); keep = c.R_rear; c.R_rear = c.R(len(H) - old, c.A_HOLE, f.K)
            for sp in (1.0, 0.5):
                q, qf, pb = f.solve(cfm * sp * 0.0283168 / 60, pa * sp * sp, Rin, "solid", True); print(f"centre z {zc:.0f}, {nm}: {n} inlet holes, {fan} at {sp:.0%}: {c.air(q):.1f} CFM, rise {c.P / (c.RHO * c.CP * q + c.UA):.1f} K")
            c.R_rear = keep
    print("   extra rows needed", len({round(z,1) for _, z in ext}), "holes", len(ext))
print("lid inner", t.LID_IN, "wall tabs", [(round(y,1), round(z,1)) for y, z in t.SCREW_YZ], "handle slot z", round(t.PZ1 - t.SLOT_TOP - t.SLOT_H, 1), "to", round(t.PZ1 - t.SLOT_TOP, 1), "plate top", round(t.PZ1, 1))

"""Side load (pack on its side, 1 g): front end of the shell floor + tray, cropped (x > 70, z < 90). End plate = rigid lever: bolt tension at y +46,
foot edge bearing at y -75, sideways shear at the bolts. Shell end face held by the front plate (fixed): a stiff-plate assumption. Floor and tray bonded."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fe, numpy as np
import tower17 as t
from build123d import Box, Pos, Compound
M = 30.1e3 / 2; V = 21.3 * 9.81 / 2                 # N mm, N on one end (1 g)
crop = Pos((t.XF + 70) / 2, 0, 40) * Box(t.XF - 70 + 2, 400, 160)
body = t.body_half(-1) + t.body_half(1)
tray = t.cell_tray()
s = (body + tray) & crop
sol = max(s.solids(), key=lambda q: q.volume)
print("solids", len(s.solids()), "volume", [round(q.volume) for q in s.solids()], flush=True)
m = fe.mesh(sol, float(sys.argv[1]) if len(sys.argv) > 1 else 5.0)
X = m["X"]; xb = t.ep_x[1]
sc = [(y, z) for (y, z) in t.SCREW_YZ if z < 90]
print("screws used:", sc)
fix = [(fe.nodes(m, lambda p, y=y, z=z: (p[:, 0] > t.XF - 6.0) & ((p[:, 1] - y) ** 2 + (p[:, 2] - z) ** 2 < 6.0 ** 2)), (1, 2, 3)) for (y, z) in sc]
print([len(f[0]) for f in fix])
zin = t.ZS + t.T
def near(x, y, r=6.0): return lambda p: ((p[:, 0] - x) ** 2 + (p[:, 1] - y) ** 2 < r * r) & (p[:, 2] > t.ZS - 1) & (p[:, 2] < t.Z_TRAY + 0.5)
def nl(pred, vec):
    ns = fe.nodes(m, pred); return {n: np.array(vec) / len(ns) for n in ns}
arm = 46.0 + 75.0; F = M / arm
loads = [nl(near(xb, 46.0), (0, V / 2, F)), nl(near(xb, -46.0), (0, V / 2, 0)), nl(near(xb, -75.0, 4.0), (0, 0, -F))]
u, sig, *_ = fe.solve(m, 70300.0, 0.33, 2.68e-9, fix, loads=loads)
us = m["used"]
def rows(sv): return sv
vm = sig
print(f"moment {M/1e3:.1f} N m + {V:.0f} N per end: bolt pull {F:.0f} N; max |u| {np.linalg.norm(u[us], axis=1).max():.3f} mm; lift at the bolt {u[fe.nodes(m, near(xb, 46.0))][:,2].mean():.3f}, at the foot {u[fe.nodes(m, near(xb, -75.0, 4.0))][:,2].mean():.3f} mm")
dz = u[fe.nodes(m, near(xb, 46.0))][:, 2].mean() - u[fe.nodes(m, near(xb, -75.0, 4.0))][:, 2].mean()
print(f"rotation {dz/arm*1e3:.2f} mrad -> lean at z 300: {dz/arm*300:.2f} mm; von Mises 99.5% {np.percentile(vm[us],99.5):.0f} MPa, max {vm[us].max():.0f} (singular at fixed edge/bolt)")

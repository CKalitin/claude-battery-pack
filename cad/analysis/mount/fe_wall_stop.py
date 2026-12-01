"""Side stop (D52): deck-1 corner pushes a wall through a rubber bumper (pack on its side). One body half, front end (x > 40), held at its plate screws.
Unit load 1000 N outward on the bumper footprint, linear; scale by g. Also the module lean if only the floor held it is in fe_side2.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fe, numpy as np
import tower17 as t
from build123d import Box, Pos
h = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
b = t.body_half(1) & (Pos((t.XF + 40) / 2, 0, 160) * Box(t.XF - 40 + 2, 400, 360))
sol = max(b.solids(), key=lambda q: q.volume); print("solids", len(b.solids()), round(sol.volume), flush=True)
m = fe.mesh(sol, h); X = m["X"]; print("nodes", len(m["used"]), flush=True)
px, r, hh, pz = t.SIDE_PAD
if len(sys.argv) > 3: px, pz = float(sys.argv[2]), float(sys.argv[3])
if len(sys.argv) > 4: r = float(sys.argv[4])
fix = []
for (y, z) in t.SCREW_YZ:
    if y <= 0: continue
    n = fe.nodes(m, lambda p, y=y, z=z: (p[:, 0] > t.XF - 6.0) & ((p[:, 1] - y) ** 2 + (p[:, 2] - z) ** 2 < 6.0 ** 2)); fix.append((n, (1, 2, 3))); print("screw", y, z, len(n))
cut = fe.nodes(m, lambda p: p[:, 0] < 40.2); fix.append((cut, (1,)))                      # cropped edge: x held (symmetry-like), free in y, z
n = fe.nodes(m, lambda p: ((p[:, 0] - px) ** 2 + (p[:, 2] - pz) ** 2 < r * r) & (p[:, 1] > t.W / 2 - t.T - 0.05) & (p[:, 1] < t.W / 2 - t.T + 0.05)); print("pad nodes", len(n))
P = 1000.0
u, sig, *_ = fe.solve(m, 70300.0, 0.33, 2.68e-9, fix, loads=[{k: np.array((0, P / len(n), 0)) for k in n}])
us = m["used"]
print(f"pad push {P:.0f} N: wall moves {u[n][:, 1].mean():.2f} mm at the pad (max {u[n][:,1].max():.2f}); max anywhere {np.linalg.norm(u[us],axis=1).max():.2f}")
s = sig[us]; 
print(f"von Mises 99.5 % {np.percentile(s,99.5):.0f} MPa, 99.9 % {np.percentile(s,99.9):.0f}, max {s.max():.0f} (point/edge singularities) per 1000 N; 5052-H32 yield 193 (code)")

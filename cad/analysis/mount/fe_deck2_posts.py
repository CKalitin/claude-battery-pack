"""Deck 2 (.125 G10) on its 4 M4 posts after the rear posts moved for the 80 mm fan (D54): old vs new post positions, and deck 1 under the new ones.
Masses: inverter 1.1 kg ⚠️ (NTS-400P sheet not re-read), BMS + harness 0.35 ⚠️. Posts pinned (no nut stiffness). Screws M4 nylon not modelled."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fe, numpy as np, tower17 as t
g = 9810.; G10 = (18.6e3, .15, 1.85e-9)
OLD = [(-150.0, -17.0), (-150.0, 38.0)] + list(t.D2_POST_XY[2:])
m = fe.mesh(t.deck2(), 6.0, curv=4)
pt = lambda x, y, r=4.2: fe.nodes(m, lambda X: np.hypot(X[..., 0] - x, X[..., 1] - y) < r)
for nm, posts in (("new posts", t.D2_POST_XY), ("old posts on the new deck (rear edge moved, so nearest nodes only)", OLD)):
    ms = [(pt(x, y), 1.1e-3 / 4) for (x, y) in t.INV_SCREW_XY] + [(pt(x, y), 0.35e-3 / 4) for (x, y) in t.BRIDGE_POST_XY]
    fix = [(pt(x, y), (1, 2, 3)) for (x, y) in posts if len(pt(x, y))]
    if len(fix) < 4: print(nm, "only", len(fix), "posts land on the deck: skipped"); continue
    loads = [{n: np.array((0, 0, -mt * g / len(ns))) for n in ns} for ns, mt in ms]
    u, s = fe.solve(m, *G10, fix, loads, body=(0, 0, -g)); i = m["used"]; fr = fe.solve(m, *G10, fix, modes=2, masses=ms)
    print(f"{nm}: 1 g sag {-u[i, 2].min():.2f} mm; 5 g sag {-5 * u[i, 2].min():.2f}; 5 g stress {5 * np.percentile(s[i], 99.5):.0f} MPa; f {[round(x) for x in fr]} Hz", flush=True)

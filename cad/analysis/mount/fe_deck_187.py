"""Deck 1 on four corner posts only (v16-lite): .125 vs .187 G10. Same masses as fe_deck_supports.py, charger on 4 spread points (its base lies on the deck)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fe, numpy as np, tower17 as t
from build123d import scale
g = 9810.; G10 = (18.6e3, .15, 1.85e-9)
CH = [(x, y) for x in (t.CHG_X0 + 15, t.CHG_X1 - 15) for y in (t.CHG_Y0 + 8, t.CHG_Y1 - 8)]
SO = [(x, y) for x in t.ep_x for y in t.so_ys(x)]
for nm, f_ in ((".125 in", 1.0), (".187 in", 0.187 / 0.125), (".250 in", 2.0)):
    d = scale(t.deck1(), by=(1, 1, f_)); m = fe.mesh(d, 7.0, curv=4)
    pt = lambda x, y, r=4.2: fe.nodes(m, lambda X: np.hypot(X[..., 0] - x, X[..., 1] - y) < r); ms = []
    def add(pts, kg, r=4.2):
        for (x, y) in pts: ms.append((pt(x, y, r), kg * 1e-3 / len(pts)))
    add(CH, 1.3, 6.0); add(t.BAY_SO_XY, 2.1); add(t.D2_POST_XY, 1.9); add([t.RELAY_SCREW_XY], .06)
    fix = [(pt(x, y), (1, 2, 3)) for (x, y) in SO]
    loads = [{n: np.array((0, 0, -mt * g / len(ns))) for n in ns} for ns, mt in ms]
    u, s = fe.solve(m, *G10, fix, loads, body=(0, 0, -g)); i = m["used"]; fr = fe.solve(m, *G10, fix, modes=2, masses=ms)
    print(f"{nm}: 1 g sag {-u[i, 2].min():.2f} mm; 5 g sag {-5 * u[i, 2].min():.2f}; 5 g stress {5 * np.percentile(s[i], 99.5):.0f} MPa; f {[round(x) for x in fr]} Hz", flush=True)

"""Is the whole vehicle inside the picture in every frame? python frame.py WORK: margins in LEDs of the followed vehicle (hull, fins, flaps), smallest per scene."""
import sys, pathlib
import numpy as np
W = pathlib.Path(sys.argv[1]); h = open(W / 'frames.txt').readline().split(); f = np.loadtxt(W / 'frames.txt', skiprows=1); g = lambda k: f[:, h.index(k)]
S, T, th, s = g('scene'), g('T'), np.radians(g('th')), g('s'); L = np.where(g('type') == 1, 124.4, np.where(g('type') == 2, 72.3, 52.1)); U, V = [], []
for a, r in ((0, 4.5), (0, -4.5), (1, 0), (.12, 8), (.12, -8)) + (('fin', 10), ('fin', -10)):          # fins at 58.5 m of the booster
    d = np.where(g('type') == 3, .8 * L, 58.5) if a == 'fin' else a * L; q = np.where(g('type') == 3, 7. * np.sign(r), r) if a == 'fin' else r
    U.append((g('x') + d * np.cos(th) + q * np.sin(th) - g('x0')) / s); V.append((g('z0') - g('z') - d * np.sin(th) + q * np.cos(th)) / s)
U, V = np.array(U), np.array(V); M = np.array([U.min(0), 21 - U.max(0), V.min(0), 34 - V.max(0)])
for k in range(5):
    m = M[:, S == k]; print('scene', k, ', '.join(f'{n} {m[i].min():.1f} (T {T[S == k][m[i].argmin()]:.1f})' for i, n in enumerate(('left', 'right', 'top', 'bottom'))))
b = np.where(M.min(0) < 1)[0]; print(len(b), 'frames with less than 1 LED of margin', [(int(S[i]), round(T[i], 1)) for i in b[::max(1, len(b) // 12)]])

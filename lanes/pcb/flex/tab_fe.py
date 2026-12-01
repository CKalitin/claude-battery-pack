#!/usr/bin/env python3
"""Tab compliance: 3D frame FE (linear, 6 dof/node) of one U-loop tab, clamped at the spine edge, imposed displacement at the stiffener end.
tab_fe.py   E 4 GPa, t 0.20 mm, G = E/2.6. Linear: no large deflection, no buckling (buckling load from the same model is reported by geometric stiffness)."""
import numpy as np, math
from shapely.geometry import LineString
E, NU, T = 4000., .3, .20
def path(xt, yt, yb=38., DX=7., RU=3.5, st=9.2, taper=None):
    s = 1 if yt > 0 else -1; y0 = 21. if s > 0 else 13.
    y0 = 17 + 4 * s; pts = [(xt + DX, y0), (xt + DX, s * yb)] + [(xt + DX / 2 + DX / 2 * math.cos(a), s * yb + s * RU * math.sin(a)) for a in np.linspace(0, math.pi, 41)] + [(xt, yt + s * st)]
    return LineString(pts)
def solve(line, w, n=240):
    P = np.array([line.interpolate(d).coords[0] for d in np.linspace(0, line.length, n + 1)]); N = n + 1; K = np.zeros((6 * N, 6 * N)); A = w * T; Iz = T * w**3 / 12; Iy = w * T**3 / 12; J = w * T**3 / 3 * (1 - .63 * T / w); G = E / (2 * (1 + NU)); els = []
    for i in range(n):
        d = P[i + 1] - P[i]; L = np.hypot(*d); c, s = d / L; k = np.zeros((12, 12))
        def put(ix, M): k[np.ix_(ix, ix)] += M
        put([0, 6], E * A / L * np.array([[1, -1], [-1, 1]])); put([3, 9], G * J / L * np.array([[1, -1], [-1, 1]]))
        b = lambda I: E * I / L**3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
        put([1, 5, 7, 11], b(Iz)); S = np.diag([1, -1, 1, -1]); put([2, 4, 8, 10], S @ b(Iy) @ S)
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); Tm = np.kron(np.eye(4), R); ix = list(range(6 * i, 6 * i + 12)); K[np.ix_(ix, ix)] += Tm.T @ k @ Tm; els.append((ix, Tm, k, L))
    return P, K, els
def run(line, w, disp):
    P, K, els = solve(line, w); nd = K.shape[0]; fix = list(range(6)) + list(range(nd - 6, nd)); u = np.zeros(nd); u[nd - 6:nd - 3] = disp; fr = [i for i in range(nd) if i not in set(fix)]
    u[fr] = np.linalg.solve(K[np.ix_(fr, fr)], -K[np.ix_(fr, fix)] @ u[fix]); f = K @ u; m = 0; mz = 0
    for ix, Tm, k, L in els:
        q = k @ (Tm @ u[ix]); Iz = T * w**3 / 12; Iy = w * T**3 / 12
        for o in (0, 6):
            ax = abs(q[o]) / (E * w * T); ez = abs(q[o + 5]) * (w / 2) / (E * Iz); ey = abs(q[o + 4]) * (T / 2) / (E * Iy); m = max(m, ax + ez + ey); mz = max(mz, ez)
    return m * 100, f[nd - 6:nd - 3]
def buckle(line, w, disp):
    """critical factor on the imposed in-plane displacement: geometric stiffness from axial force, shear neglected (flat-strip approx.)"""
    P, K, els = solve(line, w); nd = K.shape[0]; fix = list(range(6)) + list(range(nd - 6, nd)); u = np.zeros(nd); u[nd - 6:nd - 3] = disp; fr = [i for i in range(nd) if i not in set(fix)]
    u[fr] = np.linalg.solve(K[np.ix_(fr, fr)], -K[np.ix_(fr, fix)] @ u[fix]); KG = np.zeros_like(K)
    for ix, Tm, k, L in els:
        q = k @ (Tm @ u[ix]); Fx = q[6]; kg = np.zeros((12, 12)); M = Fx / (30 * L) * np.array([[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L], [-36, -3 * L, 36, -3 * L], [3 * L, -L * L, -3 * L, 4 * L * L]]); S = np.diag([1, -1, 1, -1]); kg[np.ix_([2, 4, 8, 10], [2, 4, 8, 10])] += S @ M @ S; KG[np.ix_(ix, ix)] += Tm.T @ kg @ Tm
    import scipy.linalg as sl
    out = [i for i in fr if i % 6 in (2, 3, 4)]; w_ = sl.eigvals(K[np.ix_(out, out)], -KG[np.ix_(out, out)]); w_ = np.real(w_[np.abs(np.imag(w_)) < 1e-6]); w_ = w_[w_ > 1e-6]; return min(w_) if len(w_) else float("nan")
if __name__ == "__main__":
    S = {"T2": (-73.91, 26.), "T5": (110.86, -26.)}
    for nm, kw, w in (("T2", dict(st=4.6), 4.), ("T2", {}, 4.), ("T2", dict(st=8.0), 4.), ("T2", {}, 2.0), ("T2", dict(st=8.0), 2.0), ("T2", dict(st=8.0, yb=39.0), 2.0), ("T2", dict(st=8.0), 2.4), ("T5", {}, 4.), ("T5", {}, 2.0)):
        l = path(*S[nm], **kw); d = .72 if nm == "T2" else 1.06; r = {}
        for a, v in (("x+", (d, 0, 0)), ("y", (0, .2, 0)), ("z", (0, 0, .5))): r[a] = run(l, w, v)
        b = buckle(l, w, (d, 0, 0)), buckle(l, w, (-d, 0, 0))
        print(nm, kw, "w", w, "free", round(l.length, 1), "| x %.2f: strain %.2f %% force %.1f,%.1f N" % (d, r["x+"][0], *r["x+"][1][:2]), "| y .2: %.2f %% %.1f N" % (r["y"][0], r["y"][1][1]), "| z .5: %.2f %%" % r["z"][0], "| buckles at x%.2f / %.2f of d" % b)

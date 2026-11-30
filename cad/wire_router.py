"""Harness router: turns the collision-free waypoint routes of harness17 into smooth splines.
Each wire is an elastic band: minimise bending energy + a little length, with a hard-ish penalty when the insulation comes closer than
CLEAR to any part (distance field, 1 mm voxels, from out_tower17/stl) or to another wire, and when the bend radius drops under RMIN x OD.
The first and last LEAD mm stay straight along the connector axis. Result: cad/harness17_paths.json (control points), used by harness17.
Run after run_tower17.py: ~/.venvs/cad/bin/python wire_router.py"""
import os, sys, json, glob, math, time
import numpy as np
from scipy import ndimage, optimize
from scipy.spatial import cKDTree
import pyvista as pv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
STL = os.path.join(HERE, "out_tower17", "stl")
LO, HI = np.array([-168., -90., 222.]), np.array([178., 90., 338.]); VX = 1.0
H, CLEAR, WCLEAR = 2.0, 0.9, 0.35
LEADDEF = 6.0
TW = 0.01
SLACK = {'w_p1a': 1.13, 'w_p1b': 1.0, 'w_p3': 1.0, 'w_p4': 1.0, 'w_a2_ac_out': 1.1, 'w_a3_pe_out': 1.25, 'w_a3_pe_in': 1.0, 'w_h2_load_b': 1.2, 'w_h2_bplus_b': 1.09, 'w_h1_shunt': 1.0, 'w_h3_cn301': 1.15, 'w_h4_btn': 0.97, 'w_h2_bplus_a': 0.97, 'w_p2': 1.0}

def obstacle_field(skip):
    dims = np.ceil((HI - LO) / VX).astype(int) + 1; occ = np.zeros(dims, bool); rng = np.random.default_rng(0)
    for f in sorted(glob.glob(os.path.join(STL, "*.stl"))):
        n = os.path.basename(f)[:-4]
        if n.startswith(skip): continue
        m = pv.read(f); b = np.array(m.bounds)
        if b[5] < LO[2] - 2: continue
        tri = m.faces.reshape(-1, 4)[:, 1:]; P = np.asarray(m.points, float); a, bb, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
        keep = (np.maximum(np.maximum(a[:, 2], bb[:, 2]), c[:, 2]) > LO[2] - 1); a, bb, c = a[keep], bb[keep], c[keep]
        if not len(a): continue
        ar = 0.5 * np.linalg.norm(np.cross(bb - a, c - a), axis=1); N = np.maximum(1, np.ceil(ar * 5)).astype(int); idx = np.repeat(np.arange(len(a)), N)
        u, v = rng.random(len(idx)), rng.random(len(idx)); fl = u + v > 1; u[fl], v[fl] = 1 - u[fl], 1 - v[fl]
        q = a[idx] + u[:, None] * (bb - a)[idx] + v[:, None] * (c - a)[idx]; q = np.vstack([q, a, bb, c])
        k = np.round((q - LO) / VX).astype(int); ok = ((k >= 0) & (k < dims)).all(1); k = k[ok]
        if not len(k): continue
        lo, hi = k.min(0), k.max(0) + 1; sub = np.zeros(hi - lo, bool); sub[tuple((k - lo).T)] = True
        if not n.startswith(("body_half", "lid")): sub = ndimage.binary_fill_holes(sub)
        occ[tuple(slice(l, h) for l, h in zip(lo, hi))] |= sub
    d = ndimage.distance_transform_edt(~occ, sampling=VX) - 0.5 - (ndimage.distance_transform_edt(occ, sampling=VX) - 0.0)
    return d.astype(np.float32)

class Field:
    def __init__(self, d): self.d = d; self.g = [x.astype(np.float32) for x in np.gradient(d, VX)]
    def __call__(self, p):
        c = ((p - LO) / VX).T; v = ndimage.map_coordinates(self.d, c, order=1, mode="nearest")
        return v, np.stack([ndimage.map_coordinates(g, c, order=1, mode="nearest") for g in self.g], 1)

def resample(pts, h=H):
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(5, int(round(s[-1] / h)) + 1)
    t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)

def radius(p):
    a, b, c = p[:-2], p[1:-1], p[2:]; l1, l2, l3 = (np.linalg.norm(x, axis=1) for x in (b - a, c - b, c - a))
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); return l1 * l2 * l3 / np.maximum(2 * ar, 1e-9)

def relax(p, r, rmin, F, others, att, lead, ends, iters=800, L0=None):
    """Adam on the node positions; penalties ramp up. lead nodes stay on the connector axes."""
    n = len(p); k = min(max(2, int(round(lead / H)) + 1), max(1, (n - 3) // 2)); p = p.copy(); hs = np.linalg.norm(np.diff(p, axis=0), axis=1).mean()
    if ends:
        for i in range(k): p[i] = ends[0] + ends[2] * hs * i; p[n - 1 - i] = ends[1] + ends[3] * hs * i
    i_ = np.arange(n); sw = np.clip((i_ - k + 1) / 3.0, 0, 1) * np.clip((n - k - i_) / 3.0, 0, 1)
    h0 = (L0 or hs * (n - 1)) / (n - 1)
    var = slice(k, n - k); q = p; m1 = np.zeros_like(q); m2 = np.zeros_like(q)
    if n - 2 * k < 1: return q
    for it in range(iters):
        f = it / iters; w = 0.3 + 0.7 * f; lr = 0.35 * (1 - f) ** 1.5 + 0.004
        g = np.zeros_like(q); d2 = q[:-2] - 2 * q[1:-1] + q[2:]; d1 = np.diff(q, axis=0); L = np.linalg.norm(d1, axis=1) + 1e-9; Lm = L.mean()
        kk = 18.0 * d2; c = np.linalg.norm(d2, axis=1); o = np.maximum(0, c - Lm * Lm / rmin); kk = kk + (200 * w * o / np.maximum(c, 1e-9))[:, None] * d2
        g[:-2] += kk; g[1:-1] -= 2 * kk; g[2:] += kk
        t_ = TW * d1 + (2.0 * (L - Lm) / L)[:, None] * d1 + (60.0 * min(0.0, Lm - h0) / h0) * d1; g[1:] += t_; g[:-1] -= t_
        v, gv = F(q); o = np.maximum(0, r + CLEAR - v) * sw; g -= (45 * w * o)[:, None] * gv
        if others is not None:
            tree, R, O = others; dn, ii = tree.query(q, k=5, distance_upper_bound=r + 6.0); ok = np.isfinite(dn); jj = np.where(ok, ii, 0)
            oo = np.where(ok, np.maximum(0, r + R[jj] + WCLEAR - np.where(ok, dn, 0)), 0); dv = q[:, None] - O[jj]
            g -= (sw * 1.0)[:, None] * ((40 * w * oo / np.maximum(np.where(ok, dn, 1), 1e-6))[..., None] * dv).sum(1)
        if att is not None:
            dd_, ia = att[0].query(q); m_ = (dd_ < 25) * sw; g += (0.01 * m_)[:, None] * (q - att[1][ia])
        m1 = 0.9 * m1 + 0.1 * g; m2 = 0.99 * m2 + 0.01 * g * g
        st = lr * m1 / (np.sqrt(m2) + 1e-6); q[var] -= st[var]
    return q

def main(rounds=5):
    import harness17 as h
    h.PATHS = {}                                       # waypoints, not old splines
    W = h.routes(); t0 = time.time()
    f = os.path.join(HERE, "out_tower17", "sdf.npy")
    d = np.load(f) if os.environ.get('SDF_CACHE') and os.path.exists(f) else obstacle_field(("w_", "antenna", "tie_"))
    np.save(f, d); F = Field(d); print(f"field {d.shape} in {time.time() - t0:.0f} s", flush=True)
    P, L0s = {}, {}
    for n, w in W.items():
        p = resample(w["pts"]); P[n] = p
        L0s[n] = np.linalg.norm(np.diff(np.array(w['pts']), axis=0), axis=1).sum() * SLACK.get(n, 0.8)
    for it in range(rounds):
        mv = 0.
        for n, w in W.items():
            oth = [(P[m], W[m]["r"]) for m in W if m != n and not h.same_group(n, m)]
            O = np.vstack([a for a, _ in oth]); R = np.concatenate([np.full(len(a), b) for a, b in oth]); tr = cKDTree(O)
            old = P[n]; g_ = [P[m] for grp in h.BUNDLES if n in grp for m in grp if m != n]; att = (cKDTree(np.vstack(g_)), np.vstack(g_)) if g_ else None
            q = relax(resample(old), w["r"], w["rmin"], F, (tr, R, O), att, w.get("lead", LEADDEF), w["ends"], 700 if it < rounds - 1 else 1500, L0s[n])
            P[n] = q; mv = max(mv, np.abs(resample(q)[: len(old)] - old[: len(resample(q))]).max() if len(q) == len(old) else 9)
        print(f"round {it}: max move {mv:.2f} mm, {time.time() - t0:.0f} s", flush=True)
    out = {}
    for n, w in W.items():
        q = P[n]; v, _ = F(q); k = max(3, int(w.get("lead", LEADDEF) / H) + 2); mid = v[k:-k] - w["r"] if len(q) > 2 * k else np.array([9.])
        oth = [(P[m], W[m]["r"]) for m in W if m != n and not h.same_group(n, m)]; O = np.vstack([a for a, _ in oth]); R = np.concatenate([np.full(len(a), b) for a, b in oth])
        dd = np.sqrt(((q[k:-k, None] - O[None]) ** 2).sum(2)) - R[None] - w["r"] if len(q) > 2 * k else np.array([[9.]])
        L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); rr = radius(q).min()
        i_ = int(radius(q).argmin()) + 1
        print(f"{n:20s} L {L:5.0f}  min bend R {rr:5.1f} ({rr / (2 * w['r']):4.1f} x OD)  clearance part {mid.min():5.2f}  wire {dd.min():5.2f}  at {np.round(q[i_]).astype(int).tolist()} node {i_}/{len(q)} cl at {np.round(q[k:-k][int(mid.argmin())]).astype(int).tolist() if len(q) > 2 * k else 0}", flush=True)
        out[n] = dict(pts=[[round(float(a), 3) for a in x] for x in q], r=w["r"], length=round(float(L), 1), rbend=round(float(rr), 1))
    json.dump(out, open(os.path.join(HERE, "harness17_paths.json"), "w"), indent=0)
if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)

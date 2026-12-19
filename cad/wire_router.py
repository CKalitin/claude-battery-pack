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
LO, HI = np.array([-168., -90., 222.]), np.array([178., 90., 343.]); VX = 1.0
H, CLEAR, WCLEAR = 2.0, 0.9, 0.35
LEADDEF = 6.0
TW = 0.01
# straight trunk lines the wires are pulled onto (tidy, parallel runs; cable ties every 50 mm)
GUIDES = {"w_p1b": ((-104, -26.4, 286.2), (2, -26.4, 286.2)), "w_p3": ((-104, -26.4, 279.8), (2, -26.4, 279.8)), "w_h2_gnd": ((-104, -26.4, 290.4), (2, -26.4, 290.4))}
SLACK = {'w_pe_bf': 1.0, 'w_h7_coax': 1.02, 'w_p1a': 1.0, 'w_p1b': 1.0, 'w_p3': 1.0, 'w_p4': 1.05, 'w_a2_ac_out': 1.0, 'w_h1_shunt': 1.2, 'w_h3_cn301': 1.18, 'w_h4_btn': 1.15, 'w_p2': 1.05, 'w_h2_load_a': 1.0, 'w_h3_coil': 1.08, 'w_h2_gnd': 0.94, 'w_h4_led': 1.2, 'w_h2_bplus_a': 1.0}

KEEPOUT = [(-157.0, -147.0, 43.2, 52.8, 222.0, 334.0),            # driver to the rear +y deck-1 screw
           (59.0, 83.9, -61.5, -32.5, 306.0, 341.0),                    # 2151 inverter-fuse lift-out (owner rule; 2026-12-01)
           (112.5, 153.0, -19.4, 42.0, 283.0, 341.0),                   # Z-strap lift-out (service disconnect)
           (-153.0, -133.0, 44.0, 78.0, 222.0, 252.0)]                  # fingers to the charger-relay wing nut, under the relay from -y (MB-45 B)
                                                                        # (no zone for the hand above them: only P1a could cross it, and its relay end is still free then)
def obstacle_field(skip, only=None, zones=()):
    dims = np.ceil((HI - LO) / VX).astype(int) + 1; occ = np.zeros(dims, bool); rng = np.random.default_rng(0)
    for f in sorted(glob.glob(os.path.join(STL, "*.stl"))):
        n = os.path.basename(f)[:-4]
        if n.startswith(skip) or (only and not n.startswith(only)): continue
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
    for (a, b_, c, e, f_, g_) in zones:
        i0, i1 = np.round((np.array([a, c, f_]) - LO) / VX).astype(int), np.round((np.array([b_, e, g_]) - LO) / VX).astype(int)
        occ[tuple(slice(max(0, l), h_ + 1) for l, h_ in zip(i0, i1))] = True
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

RAW = ("w_h7_coax",)                                         # thin coax: plain spline through its waypoints
def raw(pts):
    from scipy.interpolate import CubicSpline
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; cs = CubicSpline(s, p); return cs(np.linspace(0, s[-1], max(8, int(s[-1] / H))))
MAINS = ("w_a1_ac_in", "w_a1_pe", "w_a2_ac_out", "w_a2_l", "w_a2_n", "w_a2_fg", "w_a3_pe_in", "w_a3_pe_out", "w_a3_pe_ch")
FREE = ("w_h4_led", "w_a1_pe", "w_h7_coax", "w_a3_pe_in", "w_a3_pe_out", "w_a3_pe_ch", "w_h2b_chassis", "w_h6_fan", "w_pe_bf", "w_pe_la", "w_pe_lb")          # leads that end in the front / rear zones
COPPER = ("bus_", "strap_main", "bs2151_", "bs5191_", "lug_", "ring_pos", "ring_neg", "shunt_", "bolt_", "nut_", "hw_", "sb175_contact", "relay_tab", "plug_j", "plug_cn1", "plug_cn3", "plug_led", "fuseholder", "ntc", "bms_")
def relax(p, r, rmin, F, others, att, lead, ends, iters=800, L0=None, guide=None, F2=None, box=None, n_=''):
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
            tree, R, O = others; dn, ii = tree.query(q, k=5, distance_upper_bound=r + 14.0); ok = np.isfinite(dn); jj = np.where(ok, ii, 0)
            oo = np.where(ok, np.maximum(0, r + R[jj] + WCLEAR - np.where(ok, dn, 0)), 0); dv = q[:, None] - O[jj]
            g -= (sw * 1.0)[:, None] * ((40 * w * oo / np.maximum(np.where(ok, dn, 1), 1e-6))[..., None] * dv).sum(1)
        if att is not None:
            dd_, ia = att[0].query(q); m_ = (dd_ < 25) * sw; g += (0.01 * m_)[:, None] * (q - att[1][ia])
        if guide is not None:
            a_, b_ = (np.array(x, float) for x in guide); d_ = b_ - a_; u_ = (q - a_) @ d_ / (d_ @ d_); in_ = ((u_ > 0) & (u_ < 1)) * sw
            g += ((0.6 if n_ == 'w_h7_coax' else 0.12) * in_)[:, None] * (q - (a_ + u_[:, None] * d_))
        if F2 is not None:
            v2, g2 = F2(q); o2 = np.maximum(0, r + 6.4 - v2) * sw; g -= (45 * w * o2)[:, None] * g2
        if box is not None:
            lim = np.array([box[0] - r, box[1] - r, 1e9]); ex = np.maximum(0, np.abs(q) - lim) * np.sign(q); g += 45 * w * ex * (sw > 0)[:, None]
        m1 = 0.9 * m1 + 0.1 * g; m2 = 0.99 * m2 + 0.01 * g * g
        st = lr * m1 / (np.sqrt(m2) + 1e-6); q[var] -= st[var]
    return q

def main(rounds=5):
    import harness17 as h
    ONLY = set(filter(None, os.environ.get("ROUTE_ONLY", "").split(",")))      # e.g. ROUTE_ONLY=w_p2,w_p4: re-route these, keep every other wire's spline as it is
    KEEP = {n: v for n, v in h.PATHS.items() if ONLY and n not in ONLY}
    h.PATHS = {}                                       # waypoints, not old splines
    W = h.routes(); t0 = time.time()
    f = os.path.join(HERE, "out_tower17", "sdf.npy")
    d = np.load(f) if os.environ.get('SDF_CACHE') and os.path.exists(f) else obstacle_field(("w_", "tie_"))
    np.save(f, d); F = Field(d); print(f"field {d.shape} in {time.time() - t0:.0f} s", flush=True)
    fk = f.replace('sdf', 'sdf_k'); dk = np.load(fk) if os.environ.get('SDF_CACHE') and os.path.exists(fk) else obstacle_field(("w_", "tie_"), zones=KEEPOUT); np.save(fk, dk); FK = Field(dk)
    f2 = f.replace('sdf', 'sdf_cu'); d2_ = np.load(f2) if os.environ.get('SDF_CACHE') and os.path.exists(f2) else obstacle_field(('w_', 'tie_'), COPPER); np.save(f2, d2_); F2 = Field(d2_)
    P, L0s = {}, {}
    for n, w in W.items():
        p = np.array(KEEP[n]["pts"]) if n in KEEP else (raw(w["pts"]) if n in RAW else resample(w["pts"])); P[n] = p
        L0s[n] = np.linalg.norm(np.diff(np.array(w['pts']), axis=0), axis=1).sum() * SLACK.get(n, 0.8)
    for it in range(rounds):
        mv = 0.
        for n, w in W.items():
            if n in RAW or w.get("dressed") or n in KEEP: continue          # dressed routes (harness17.fillet) are kept as built: true arcs, no relaxing
            oth = [(P[m], W[m]["r"]) for m in W if m != n and not h.same_group(n, m)]
            O = np.vstack([a for a, _ in oth]); R = np.concatenate([np.full(len(P[m]), W[m]['r'] + (6.0 if (m in MAINS) != (n in MAINS) else 0.0)) for m in W if m != n and not h.same_group(n, m)]); tr = cKDTree(O)
            old = P[n]; g_ = [P[m] for grp in h.BUNDLES if n in grp for m in grp if m != n]; att = (cKDTree(np.vstack(g_)), np.vstack(g_)) if g_ else None
            q = relax(resample(old), w["r"], w["rmin"], F if n in MAINS or n in ("w_h2_bplus_a", "w_h4_btn") else FK, (tr, R, O), att, w.get("lead", LEADDEF), w["ends"], 700 if it < rounds - 1 else 1500, L0s[n], GUIDES.get(n), F2 if n in MAINS else None, None if n in FREE else (154.6, 78.2), n)
            P[n] = q; mv = max(mv, np.abs(resample(q)[: len(old)] - old[: len(resample(q))]).max() if len(q) == len(old) else 9)
        print(f"round {it}: max move {mv:.2f} mm, {time.time() - t0:.0f} s", flush=True)
    out = {}
    for n, w in W.items():
        q = P[n]; v, _ = F(q); k = max(3, int(w.get("lead", LEADDEF) / H) + 2); mid = v[k:-k] - w["r"] if len(q) > 2 * k else np.array([9.])
        oth = [(P[m], W[m]["r"]) for m in W if m != n and not h.same_group(n, m)]; O = np.vstack([a for a, _ in oth]); R = np.concatenate([np.full(len(a), b) for a, b in oth])
        dd = np.sqrt(((q[k:-k, None] - O[None]) ** 2).sum(2)) - R[None] - w["r"] if len(q) > 2 * k else np.array([[9.]])
        L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); rr = radius(q).min()
        i_ = int(radius(q).argmin()) + 1
        ext = f" copper {(F2(q[k:-k])[0].min() - w['r']):.1f}" if n in MAINS and len(q) > 2 * k else ""
        print(ext, end="")
        print(f"{n:20s} L {L:5.0f}  min bend R {rr:5.1f} ({rr / (2 * w['r']):4.1f} x OD)  clearance part {mid.min():5.2f}  wire {dd.min():5.2f}  at {np.round(q[i_]).astype(int).tolist()} node {i_}/{len(q)} cl at {np.round(q[k:-k][int(mid.argmin())]).astype(int).tolist() if len(q) > 2 * k else 0}", flush=True)
        if n in KEEP:
            out[n] = KEEP[n]; continue
        out[n] = dict(pts=[[round(float(a), 3) for a in x] for x in q], r=w["r"], length=round(float(L), 1), rbend=round(float(rr), 1))
    json.dump(out, open(os.path.join(HERE, "harness17_paths.json"), "w"), indent=0)
if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)

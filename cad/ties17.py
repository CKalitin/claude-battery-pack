"""Cable ties: placement (python ties17.py -> harness17_ties.json) and solids (harness17.build calls solids()).
2.5 mm ties every 50 mm, heads up (Chris's "It Must Be Beautiful" post). Shelf ties loop through hole pairs in deck 2 (tower17.tie_holes).
A tie takes every parallel wire within reach; if its ring would touch anything it slides along the bundle (up to +-20 mm), else it is dropped and reported."""
import glob, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "harness17_ties.json")
BUNDLES = ["w_p1b", "w_h1_shunt", "w_h2_gnd", "w_h2b_chassis", "w_h3_relay_86", "w_h3_coil", "w_h4_led", "w_h4_btn", "w_a1_ac_in", "w_h3_cn301"]
SINGLE = ("w_p1b", "w_h2_gnd", "w_h2b_chassis", "w_h3_relay_86")          # one conductor (the A3 PE leads run in separate lanes since 2026-12-04: no ties): a lone tie does nothing
W, TH, STEP, SLIDE = 2.5, 1.0, 50.0, 20.0

def smooth(pts, step=1.0):
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    u = np.linspace(0, s[-1], max(8, int(s[-1] / step)))
    return np.stack([np.interp(u, s, p[:, k]) for k in range(3)], 1), s[-1]

def frame(t):
    up = np.array([0, 0, 1.0]) - t * t[2]
    if np.linalg.norm(up) < 0.3: up = np.array([0, 1.0, 0]) - t * t[1]
    up /= np.linalg.norm(up)
    return up, np.cross(t, up)

def hull2(members, n=48):
    """members: (u, v, r) circles -> convex outline (n points) and centre."""
    c = np.mean([m[:2] for m in members], axis=0); a = np.linspace(0, 2 * math.pi, 361)[:-1]; pts = []
    for u, v, r in members:
        k = 1 / math.cos(math.pi / 16); pts += [(u + k * r * math.cos(x), v + k * r * math.sin(x)) for x in np.linspace(0, 2 * math.pi, 17)[:-1]]      # circumscribed
    from scipy.spatial import ConvexHull
    P = np.array(pts); P = P[ConvexHull(P).vertices]
    return P

def offset(P, d):
    c = P.mean(0); out = []
    n = len(P)
    for i in range(n):
        e1 = P[i] - P[i - 1]; e2 = P[(i + 1) % n] - P[i]
        n1 = np.array([e1[1], -e1[0]]) / (np.linalg.norm(e1) + 1e-9); n2 = np.array([e2[1], -e2[0]]) / (np.linalg.norm(e2) + 1e-9)
        b = n1 + n2; b /= np.linalg.norm(b) + 1e-9; out.append(P[i] + b * d / max(0.6, b @ n1))
    return np.array(out)

def place():
    import vtk
    sys.path.insert(0, HERE); import tower17 as t
    D = json.load(open(os.path.join(HERE, "harness17_paths.json"))); PT = {n: smooth(w["pts"])[0] for n, w in D.items()}; R = {n: w["r"] for n, w in D.items()}
    obs = []
    for f in glob.glob(os.path.join(HERE, "out_tower17", "stl", "*.stl")):
        n = os.path.basename(f)[:-4]
        if n in D or n.startswith(("tie_", "lid", "screws_panel", "screws_lid", "body_half", "cell")) and not n.startswith("lid"): continue
        r = vtk.vtkSTLReader(); r.SetFileName(f); r.Update(); b = r.GetOutput().GetBounds()
        if b[5] < 235: continue
        d = vtk.vtkImplicitPolyDataDistance(); d.SetInput(r.GetOutput()); obs.append((n, b, d))
    out, rep = [], []
    def samples(c, T, up, sd, P):
        Q = offset(P, TH + 0.2); q = np.vstack([Q, (Q + np.roll(Q, 1, 0)) / 2]); S = [c + T * k + up * a[1] + sd * a[0] for a in q for k in (-W / 2, 0, W / 2)]
        top = P[:, 1].max() + TH; m0 = P[:, 0].mean()
        return np.array(S + [c + T * k + sd * (m0 + j) + up * (top + h) for k in (-1.6, -0.8, 0, 0.8, 1.6) for j in (-1.5, -0.75, 0, 0.75, 1.5) for h in (0.0, 0.9, 1.8)])      # dense: a 1.7 mm wire slipped between corner samples (2026-12-01)
    def clash(S, mem, c, skip=()):
        if not any(m.startswith('w_a') for m in mem) and (np.abs(S[:, 0]).max() > 155.7 or np.abs(S[:, 1]).max() > 78.7): return 'footprint'
        if S[:, 2].max() > t.LID_IN - 1.3 and not any(m.startswith('w_a') for m in mem): return 'lid'
        for m in PT:
            if m in mem: continue
            d = np.linalg.norm(PT[m] - c, axis=1)
            if d.min() > 25: continue
            q = PT[m][d < 25]
            if (np.linalg.norm(S[:, None] - q[None], axis=2).min() - R[m]) < 0.3: return m
        for n, b, d in obs:
            if n.startswith(skip): continue
            if not ((S > np.array(b[::2]) - .2) & (S < np.array(b[1::2]) + .2)).all(1).any(): continue
            if min(d.EvaluateFunction(*x) for x in S) < 0.1: return n
        return None
    def add(name, c, T, mem2, mem, extra=None, skip=()):
        up, sd = frame(T)
        P = hull2(mem2); S = samples(c, T, up, sd, P); hit = clash(S, mem, c, skip)
        return hit, dict(name=name, c=c.tolist(), T=T.tolist(), up=up.tolist(), sd=sd.tolist(), P=P.tolist(), mem=list(mem))
    done = {n: [] for n in PT}
    # shelf ties: straight down through the deck hole pairs
    zb = t.Z_DECK2 - 0.2
    for x in t.TIE_X:
        c = np.array([x, -26.4, t.Z_D2 + 6.0]); T = np.array([1.0, 0, 0]); up, sd = frame(T); mem2, mem = [], []
        for n in PT:
            i = int(np.abs(PT[n][:, 0] - x).argmin()); q = PT[n][i]
            if abs(q[0] - x) < 1 and -33 < q[1] < -22 and t.Z_D2 < q[2] < t.Z_D2 + 27 and n in ("w_p1b", "w_p3", "w_p3b", "w_h2_gnd", "w_p4", "w_p4b"):
                mem.append(n); mem2 += [((e - c) @ sd, (e - c) @ up, R[n]) for e in PT[n][i - 2:i + 3]]
        for y in (-23.55, -29.45):                                    # strands through the Ø3.2 holes (tie 1.0 thick, hole centre 0.7 outside)
            for z in (zb, t.Z_D2):
                v = np.array([x, y, z]) - c; mem2.append((v @ sd, v @ up, 0.01))
        hit, d = add("shelf", c, T, mem2, mem, skip=("deck2",))
        out.append(d); rep.append(f"shelf x {x}: {mem} hit {hit}")
        for n in mem: done[n].append(c)
    # B+ lead (unfused ahead of the board): tied to BMS post (105, 7)
    n = "w_h2_bplus_a"; i = int((np.abs(PT[n][:, 2] - 311.5) + 5 * np.maximum(0, np.hypot(PT[n][:, 0] - 105.0, PT[n][:, 1] - 7.0) - 6.0)).argmin()); c = np.array([(105.0 + PT[n][i][0]) / 2, PT[n][i][1], 311.5]); T = np.array([0.0, 0, 1.0]); up, sd = frame(T)
    mem2 = [((e - c) @ sd, (e - c) @ up, R[n]) for e in PT[n] if abs(e[2] - 311.5) < 3.0 and np.linalg.norm(e - PT[n][i]) < 8.0] + [((np.array([105.0, 7.0, 311.5]) - c) @ sd, (np.array([105.0, 7.0, 311.5]) - c) @ up, 3.2)]
    hit, d = add("post_bplus", c, T, mem2, [n], skip=("bms_posts",)); out.append(d); rep.append(f"post_bplus hit {hit}"); done[n].append(c)
    # MB-47 (19 Dec): two placed ties. "w_a2_lugs": C16 L / N / FG together where they leave the A2 bundle, <= 20 mm of lead from each outlet
    # lug (soldered joints: no flexing at the solder wick). "w_a3_pe_ch": the PE chassis lead tied to A1 where it runs along A1's +x side, so the
    # chassis lead leaves the pack with the mains bundle when the lid comes off.
    a1d = np.array((0.09, -0.80, 0.59)); a1d /= np.linalg.norm(a1d)                          # A1's direction where the two lie side by side (y 38 to 50)
    for nm, c0, T0, mem in (("w_a2_lugs", (148.5, 57.6, 300.9), (0.0, 0.0, 1.0), ("w_a2_l", "w_a2_n", "w_a2_fg")),
                            ("w_a3_pe_ch", (147.1, 44.5, 293.6), tuple(a1d), ("w_a1_ac_in", "w_a3_pe_ch"))):
        if not all(m in PT for m in mem): rep.append(f"{nm}: members missing"); continue
        c = np.array(c0, float); T = np.array(T0, float); T /= np.linalg.norm(T); up, sd = frame(T); mem2 = []
        for m in mem:
            q = PT[m]; dd = np.abs((q - c) @ T) + 0.2 * np.linalg.norm(q - c, axis=1); i = int(dd.argmin())
            mem2 += [((e - c) @ sd, (e - c) @ up, R[m]) for e in q[max(0, i - 2):i + 3]]
        hit, d = add(nm, c, T, mem2, list(mem) + (["w_a2_ac_out"] if nm == "w_a2_lugs" else [])); d["mem"] = list(mem); out.append(d)      # the lug tie sits where its own cable splits: the unsplit bundle is not an obstacle; rep.append(f"{nm} hit {hit}")
        for m in mem: done[m].append(c)
    for n in BUNDLES:
        p = PT[n]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = s[-1]; k = 1 if n == "w_h3_cn301" else max(1, int((L - 40) // STEP) + 1);      # CN301 lead: one mid-run tie, a second would sit in plug J6's path
        off = (L - STEP * (k - 1)) / 2
        for j in range(k):
            ok = None
            for sl in sorted(np.arange(-SLIDE, SLIDE + .1, 2.0), key=abs):
                i = int(np.searchsorted(s, off + STEP * j + sl))
                if i < 14 or i > len(p) - 15: continue
                c = p[i]; T = p[i + 2] - p[i - 2]; T /= np.linalg.norm(T); up, sd = frame(T); mem2, mem = [((e - c) @ sd, (e - c) @ up, R[n]) for e in p[i - 2:i + 3]], [n]
                if any(np.linalg.norm(c - o) < 22 for o in done[n]): ok = "near"; continue
                for m in PT:
                    if m == n: continue
                    a = np.abs((PT[m] - c) @ T); dd = np.linalg.norm(PT[m] - c, axis=1); ii = int((a * 3 + dd).argmin()); q = PT[m][ii]
                    if ii < 3 or ii > len(PT[m]) - 4: continue
                    tt = PT[m][ii + 2] - PT[m][ii - 2]; tt /= np.linalg.norm(tt)
                    if dd[ii] < R[n] + R[m] + 2.0 and abs(tt @ T) > 0.93 and not (m.startswith("w_a") ^ n.startswith("w_a")):
                        mem.append(m); mem2 += [((e - c) @ sd, (e - c) @ up, R[m]) for e in PT[m][ii - 2:ii + 3]]
                hit, d = add(n, c, T, mem2, mem)
                if hit is None: ok = d; break
                ok = ok if isinstance(ok, dict) else f"blocked by {hit}"
            if isinstance(ok, dict) and len(ok["mem"]) == 1 and n in SINGLE: ok = "one conductor: no tie"
            if isinstance(ok, dict):
                out.append(ok)
                for m in ok["mem"]: done[m].append(np.array(ok["c"]))
            rep.append(f"{n} #{j}: " + (f"ok {ok['mem']}" if isinstance(ok, dict) else str(ok)))
    json.dump(out, open(F, "w"), indent=0); print("\n".join(rep)); print(len(out), "ties")
    bad = [r_ for r_ in rep if " hit " in r_ and not r_.endswith("hit None")]          # placed ties can't slide: a hit is a failure (24 Dec: one was only printed)
    print("placed ties: " + ("FAIL " + "; ".join(bad) if bad else "PASS"))

def solids():
    """name -> Compound, one per bundle (tie_<bundle>)."""
    if not os.path.exists(F): return {}
    from build123d import Plane, Vector, Polyline, make_face, extrude, Box, Compound, Location
    g = {}
    for d in json.load(open(F)):
        pl = Plane(origin=tuple(d["c"]), x_dir=tuple(d["sd"]), z_dir=tuple(d["T"]))
        P = np.array(d["P"])
        if np.dot(np.cross(d["T"], d["sd"]), d["up"]) < 0: P = (P * [1, -1])[::-1]
        def prism(Q, w):
            return extrude(make_face(Polyline(*[tuple(q) for q in Q], close=True)), w / 2, both=True)
        s = prism(offset(P, TH + 0.2), W) - prism(offset(P, 0.2), W + 1)
        sg = 1 if np.dot(np.cross(d["T"], d["sd"]), d["up"]) > 0 else -1
        top = P[:, 1].max() if sg > 0 else P[:, 1].min()
        s = s + Location((P[:, 0].mean(), top + sg * (TH + 0.75), 0)) * Box(3.0, 2.0, 3.2)
        g.setdefault("tie_" + d["name"], []).append(pl.location * s)
    return {k: Compound([x for s in v for x in s.solids()]) for k, v in g.items()}

if __name__ == "__main__":
    place()

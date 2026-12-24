"""Find dressed routes for the five 10 AWG power leads: straight runs joined by true arcs of 3 x OD (R 17.4 mm on the centre line).
The elastic router (wire_router.py) traded bend radius against clearance and left bends of 1.4 to 2.9 x OD. Here the radius is fixed and the
corner points are searched (differential evolution) for clearance to every part (saved distance field) and to the
mains, earth and other power wires; the thin signal wires (w_h*) are re-laid round the result by wire_router.py.
Writes harness17_arcs.json (corner points), which harness17 turns into routes with fillet().
Run after run_tower17.py --export and one wire_router.py pass: ~/.venvs/cad/bin/python route_arcs.py [rounds] [wire,wire]"""
import json, math, os, sys, time
import numpy as np
from multiprocessing import get_context
Pool = get_context("spawn").Pool        # not fork/forkserver: numba and VTK threads are running by then, and forked workers hung on their locks (24 Dec)
from scipy.optimize import differential_evolution
from scipy.spatial import cKDTree
from numba import njit
import wire_router as wr, harness17 as h
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get("ROUTE_OUT", os.path.join(HERE, "harness17_arcs.json"))
R, r = 13.4, 2.23                    # 22 Dec: real wire CNC Tech 1332-10, OD 3.68 (allow 4.45), bend 3 x 4.45
TRUNK = {"w_p3": (-27.0, 283.8), "w_p3b": (-27.0, 288.9), "w_p1b": (-27.0, 294.0)}        # straight tied run, stacked in the 12.8 mm slot between the SB175 (y -34.3) and the inverter (y -21.5): y, z
FREE = {"w_p4": (3, 0), "w_p4b": (4, 0), "w_p3b": (3, 2), "w_p2": (4, 0), "w_p1a": (1, 0), "w_p3": (3, 2), "w_p1b": (3, 2)}      # free corners before / after the trunk
for q in filter(None, os.environ.get("ROUTE_FREE", "").split(",")):      # try a lead without its straight run: ROUTE_FREE=w_p3b:5 (five free corners)
    TRUNK.pop(q.split(":")[0], None); FREE[q.split(":")[0]] = (int(q.split(":")[1]), 0)
LEAD = {"w_p1a": 1.0, "w_p1b": 1.0}; LEAD0 = {"w_p1a": 10.8, "w_p2": 10.8}      # LEAD0: straight between the charger block's barriers
#                             # straight run before the first arc [mm]
LO, HI = np.array([-151.0, -75.0, 226.0]), np.array([151.0, 75.0, 333.0])
W = h.routes(); D = json.load(open(os.path.join(HERE, "harness17_paths.json")))
_d = np.load(os.path.join(HERE, "out_tower17", "sdf_k.npy"))
# space that a lead must leave free: ROUTE_TOOLS=x:y:r:z,... (tool: centre, radius, z from) or x0:x1:y0:y1:z,... (box, z from)
TOOLS = [tuple(map(float, q.split(":"))) for q in os.environ.get("ROUTE_TOOLS", "").split(",") if q]
if TOOLS:
    _x, _y, _z = np.meshgrid(*[np.arange(k, dtype=np.float32) + o for k, o in zip(_d.shape, wr.LO)], indexing="ij")
    for q in TOOLS:
        if len(q) == 4: e_ = np.hypot(_x - q[0], _y - q[1]) - q[2]
        else:
            dx, dy = np.maximum(q[0] - _x, _x - q[1]), np.maximum(q[2] - _y, _y - q[3]); e_ = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)
        _d = np.minimum(_d, np.where(_z > q[-1], e_, 99.0).astype(_d.dtype))
F = wr.Field(_d); G = {}

def corners(n, v):
    a, b, da, db = W[n]["ends"]; k0, k1 = FREE[n]; P = [a, a + da * v[0]]; i = 2
    P += [v[i + 3 * j:i + 3 * j + 3] for j in range(k0)]; i += 3 * k0
    if n in TRUNK:
        y, z = TRUNK[n]; P += [np.array([v[i], y, z]), np.array([v[i + 1], y, z])]; i += 2
    P += [v[i + 3 * j:i + 3 * j + 3] for j in range(k1)]
    return [np.asarray(p, float) for p in P + [b + db * v[1], b]]

def arcs(P, h_=2.5):
    """points along the filleted polyline, and how much the runs are too short for R [mm]"""
    n = len(P); U = [(P[i + 1] - P[i]) / (np.linalg.norm(P[i + 1] - P[i]) + 1e-9) for i in range(n - 1)]; L = [np.linalg.norm(P[i + 1] - P[i]) for i in range(n - 1)]
    T, TH = [0.0] * n, [0.0] * n
    for i in range(1, n - 1):
        TH[i] = math.acos(max(-1, min(1, float(U[i - 1] @ U[i])))); T[i] = R * math.tan(min(TH[i], 2.9) / 2)
    short = sum(max(0.0, T[i] + T[i + 1] - L[i]) for i in range(n - 1)); Q = [P[0][None]]
    for i in range(1, n - 1):
        a, c, th = P[i] - U[i - 1] * T[i], P[i] + U[i] * T[i], TH[i]; prev = Q[-1][-1]
        m = max(1, int(np.linalg.norm(a - prev) / h_)); Q.append(prev + (a - prev) * (np.arange(1, m + 1) / m)[:, None])
        if th > 1e-2:
            nn = U[i] - U[i - 1]; nn /= np.linalg.norm(nn); ce = P[i] + nn * R / math.cos(th / 2); s = np.linspace(0, 1, max(2, int(R * th / h_)) + 1)[1:, None]
            Q.append(ce + np.sin((1 - s) * th) / math.sin(th) * (a - ce) + np.sin(s * th) / math.sin(th) * (c - ce))
    prev = Q[-1][-1]; m = max(1, int(np.linalg.norm(P[-1] - prev) / h_)); Q.append(prev + (P[-1] - prev) * (np.arange(1, m + 1) / m)[:, None])
    return np.vstack(Q), short, T

def bounds(n):
    k0, k1 = FREE[n]; b = [(3, 60), (3, 60)]; e = W[n]["ends"]; lo = np.maximum(LO, np.minimum(e[0], e[1]) - 60); hi = np.minimum(HI, np.maximum(e[0], e[1]) + 60)
    if n in TRUNK:
        A = [(-151, -40), (-75, 75), (262, 333)] * k0 + [(-110, -50), (-40, 40)] + [(-20, 90), (-75, 0), (262, 310)] * k1
    else:
        A = list(zip(lo, hi)) * k0
    return b + A

@njit(cache=True, fastmath=True)
def tri(d, x, y, z):
    a, b, c = (x - -168.0) , (y - -90.0), (z - 222.0)
    a = min(max(a, 0.0), d.shape[0] - 1.001); b = min(max(b, 0.0), d.shape[1] - 1.001); c = min(max(c, 0.0), d.shape[2] - 1.001)
    i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k
    return ((d[i, j, k] * (1 - a) + d[i + 1, j, k] * a) * (1 - b) + (d[i, j + 1, k] * (1 - a) + d[i + 1, j + 1, k] * a) * b) * (1 - c) + \
           ((d[i, j, k + 1] * (1 - a) + d[i + 1, j, k + 1] * a) * (1 - b) + (d[i, j + 1, k + 1] * (1 - a) + d[i + 1, j + 1, k + 1] * a) * b) * c

@njit(cache=True, fastmath=True)
def fast(P, fp, fw, v0, v1, ld, l0):
    """cost() on the two distance fields, compiled"""
    n = len(P); U = np.zeros((n - 1, 3)); L = np.zeros(n - 1); T = np.zeros(n); TH = np.zeros(n); c_ = 0.0
    for i in range(n - 1):
        e = P[i + 1] - P[i]; L[i] = np.sqrt((e * e).sum()) + 1e-9; U[i] = e / L[i]
    for i in range(1, n - 1):
        TH[i] = math.acos(max(-1.0, min(1.0, (U[i - 1] * U[i]).sum()))); T[i] = R * math.tan(min(TH[i], 2.9) / 2)
    sh = max(0.0, T[1] + l0 - v0) + max(0.0, T[n - 2] + ld - v1); tot = 0.0
    for i in range(n - 1):
        sh += max(0.0, T[i] + T[i + 1] - L[i]); tot += L[i]
    for i in range(1, n - 1): tot += R * TH[i] - 2 * T[i]
    s = 0.0; H_ = 2.0
    for i in range(n - 1):
        a = P[i] + U[i] * T[i]; l = max(0.0, L[i] - T[i] - T[i + 1]); m = max(1, int(l / H_)); arc = R * TH[i + 1] if i < n - 2 else 0.0; ma = int(arc / H_) + 1 if arc > 0.2 else 0
        nn = np.zeros(3); ce = np.zeros(3)
        if ma:
            nn = U[i + 1] - U[i]; nn = nn / np.sqrt((nn * nn).sum()); ce = P[i + 1] + nn * R / math.cos(min(TH[i + 1], 2.9) / 2)
        for k in range(m + ma):
            if k < m:
                q = a + U[i] * (l * (k + 0.5) / m); st = s + l * (k + 0.5) / m; w = l / m
            else:
                t = (k - m + 0.5) / ma; th = TH[i + 1]; e0 = P[i + 1] - U[i] * T[i + 1] - ce; e1 = P[i + 1] + U[i + 1] * T[i + 1] - ce
                q = ce + (math.sin((1 - t) * th) * e0 + math.sin(t * th) * e1) / max(math.sin(th), 1e-3); st = s + l + arc * t; w = arc / ma
            ex = max(abs(q[0]) + r - 154.6, abs(q[1]) + r - 78.2, 0.0); c_ += 6 * ex * w
            if st > 7 and st < tot - 7:
                g = max(0.0, 1.2 - (tri(fp, q[0], q[1], q[2]) - r)); c_ += 2 * g * w * (3 if g > 0.3 else 1)
                g = max(0.0, 0.6 - (tri(fw, q[0], q[1], q[2]) - r)); c_ += 2 * g * w * (3 if g > 0.25 else 1)
        s += l + arc
    return c_ + 60 * sh + 0.03 * tot

def fcost(v, n):
    return fast(np.array(corners(n, v)), F.d, G["w"], v[0], v[1], LEAD.get(n, 3.0), LEAD0.get(n, LEAD.get(n, 3.0)))

def wire_field(others):
    """distance from every voxel to the nearest other wire's surface [mm]"""
    d = np.full(F.d.shape, 30.0, np.float32); X = np.stack(np.meshgrid(*[np.arange(k, dtype=np.float32) for k in d.shape], indexing="ij"), -1).reshape(-1, 3) + wr.LO
    for rad in sorted({y for _, y in others}):
        t = cKDTree(np.vstack([x for x, y in others if y == rad])); d = np.minimum(d, (t.query(X, distance_upper_bound=25.0)[0] - rad).clip(-9, 30).reshape(d.shape).astype(np.float32))
    return d

def run(a):
    n, seed = a; G["w"] = np.load(TMPF, mmap_mode=None)
    hist = []
    def flat(intermediate_result):                    # stop once the best has gained under 0.5 % in 250 generations
        hist.append(float(intermediate_result.fun)); return len(hist) > 400 and hist[-250] - hist[-1] < 0.005 * hist[-1]
    x = differential_evolution(fcost, bounds(n), args=(n,), popsize=20, maxiter=2500, tol=1e-7, seed=seed, mutation=(0.4, 0.9), recombination=0.8, polish=False, callback=flat)
    q, _, T = arcs(corners(n, x.x), 1.0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; mid = (s > 7) & (s < s[-1] - 7); Wf = wr.Field(G["w"])
    P = corners(n, x.x); short = sum(max(0.0, T[i] + T[i + 1] - np.linalg.norm(P[i + 1] - P[i])) for i in range(len(P) - 1)); cp = F(q)[0][mid] - r; cw = Wf(q)[0][mid] - r
    return x.fun, x.x.tolist(), dict(L=round(float(s[-1])), short=round(float(short), 2), part=round(float(cp.min()), 2), at=np.round(q[mid][int(cp.argmin())]).tolist(), wire=round(float(cw.min()), 2), wat=np.round(q[mid][int(cw.argmin())]).tolist(),
                                    out=round(float(np.maximum(0, np.abs(q) + r - np.array([154.6, 78.2, 1e9])).max()), 2)), q
TMPF = os.path.join(HERE, "out_tower17", f"sdf_w{os.environ.get('ROUTE_TAG', '')}.npy")

if __name__ == "__main__":
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 2; names = sys.argv[2].split(",") if len(sys.argv) > 2 else list(FREE)
    sol = {k: [np.array(p) for p in v] for k, v in json.load(open(OUT)).items()} if os.path.exists(OUT) else {}; Q = {n: arcs(v, 1.0)[0] for n, v in sol.items()}; t0 = time.time()
    with Pool(int(os.environ.get("ROUTE_PROCS", "6"))) as pool:
        for it in range(rounds):
            for n in names:
                others = [(wr.resample(D[m]["pts"], 1.5), D[m]["r"]) for m in D if m not in FREE and (os.environ.get("ROUTE_ALL") or not m.startswith("w_h")) and not h.same_group(n, m)] + [(Q[m], r) for m in Q if m != n]
                np.save(TMPF, wire_field(others)); res = sorted(pool.map(run, [(n, 10 * it + s) for s in range(int(os.environ.get("ROUTE_SEEDS", "6")))], chunksize=1), key=lambda x: x[0])
                f, v, info, q = res[0]; sol[n] = corners(n, v); Q[n] = q
                print(f"{time.time() - t0:4.0f} s round {it} {n} cost {f:.1f} {info}  other seeds {[round(x[0], 1) for x in res[1:]]}", flush=True)
                json.dump({k: [[round(float(c), 2) for c in p] for p in x] for k, x in sol.items()}, open(OUT, "w"), indent=0)

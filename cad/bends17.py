"""Tightest bend of every routed lead as R / OD (3-point radius on 4 mm chords), worst first (inner wire of a loose bundle). Rule: >= 3 x OD. Leads < 60 mm between two fixed connectors can't reach it without more length."""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# loose bundles bend wire by wire (no jacket): insulation OD of one wire [mm], est. ⚠️ (18 AWG UL1015 2.8, 20 AWG 2.0, 22 AWG 1.7); a single conductor uses its own OD
WIRE = {"w_a1_ac_in": 2.8, "w_a2_ac_out": 2.8, "w_h1_shunt": 1.7, "w_h4_led": 1.7, "w_h4_btn": 1.7, "w_h3_cn301": 1.7, "w_h3_coil": 2.0}
def rmin(p, r, h=4.0):
    p = np.array(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(4, int(s[-1] / 1.0)); u = np.linspace(0, s[-1], n); q = np.stack([np.interp(u, s, p[:, k]) for k in range(3)], 1)
    k = max(1, int(h / (u[1] - u[0]))); best = (1e9, 0)
    for i in range(k, n - k):
        a, b, c = q[i - k], q[i], q[i + k]; ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(c - a); A = np.linalg.norm(np.cross(b - a, c - a)) / 2
        if A > 1e-6: best = min(best, (ab * bc * ca / (4 * A), u[i]))
    return best[0], best[1], s[-1]
if __name__ == "__main__":
    D = json.load(open(os.path.join(HERE, "harness17_paths.json"))); R = []
    for n, w in D.items():
        rr, at, L = rmin(w["pts"], w["r"]); od = WIRE.get(n, 2 * w["r"]); ri = rr - (w["r"] - od / 2); R.append((ri / od, n, ri, at, L, od / 2))
    R.sort()
    print(f"{'lead':18s} {'R/OD':>6s} {'R mm':>6s} {'OD mm':>6s} {'at mm of':>9s} {'L mm':>6s}")
    for x, n, rr, at, L, r in R: print(f"{n:18s} {x:6.1f} {rr:6.1f} {2*r:6.1f} {at:9.0f} {L:6.0f}{'  <3' if x < 3 else ''}")
    print(sum(1 for x in R if x[0] < 3), "of", len(R), "under 3 x OD")

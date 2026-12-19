"""Tightest bend of every routed lead as R / OD (3-point radius on 4 mm chords), worst first (inner wire of a loose bundle). Rules for PE leads: centre-line R >= 3 x OD (Chris, "It Must Be Beautiful", skills/mech-design/LESSONS.md 15) AND inside R >= 2.5 x OD (review floor). Leads < 60 mm between two fixed connectors can't reach it without more length."""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# loose bundles bend wire by wire (no jacket): insulation OD of one wire [mm], est. ⚠️ (18 AWG UL1015 2.8, 20 AWG 2.0, 22 AWG 1.7); a single conductor uses its own OD
WIRE = {"w_a1_ac_in": 2.8, "w_a2_ac_out": 2.8, "w_a2_l": 2.9, "w_a2_n": 2.9, "w_a2_fg": 2.9, "w_h1_shunt": 1.7, "w_h4_led": 1.7, "w_h4_btn": 1.7, "w_h3_cn301": 1.7, "w_h3_coil": 2.0}
def rmin(p, r, h=4.0):
    p = np.array(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(4, int(s[-1] / 1.0)); u = np.linspace(0, s[-1], n); q = np.stack([np.interp(u, s, p[:, k]) for k in range(3)], 1)
    k = max(1, int(h / (u[1] - u[0]))); best = (1e9, 0)
    for i in range(k, n - k):
        a, b, c = q[i - k], q[i], q[i + k]; ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(c - a); A = np.linalg.norm(np.cross(b - a, c - a)) / 2
        if A > 1e-6: best = min(best, (ab * bc * ca / (4 * A), u[i]))
    return best[0], best[1], s[-1]
# Radius is the INSIDE of the bend (centre-line R minus the wire's own OD/2, or minus the bundle radius for the inner wire of a loose bundle), the
# way IPC/WHMA-A-620 measures it (review-pebond6 MINOR 3; was the centre line until 2026-12-04 ⚠️ A-620 table not re-read).
# PE / bond leads (review-pebond5 MAJOR 2): a broken strand bundle at a bare ring barrel opens the series PE chain with nothing to show it, so EVERY
# PE lead FAILS below 3 x OD on the CENTRE LINE (Chris's rule from his post "It Must Be Beautiful": wires are splines with bend R >= 3 x OD;
# LESSONS.md 15; D59) or below 2.5 x OD on the INSIDE (review floor, below) unless
# EXCEPT names the lead with a MODELLED dressed route that justifies it (none today). Since 2026-12-04 every PE lead is a dressed route
# (harness17.fillet, lid leads with their 150 mm service loops modelled). Positive controls, both must FAIL: the 2336165 w_pe_bf route (1.0 x OD at
# the P18-8R-C barrel mouth, pc_w_pe_bf_2336165.json) and the 69f08e1 w_a3_pe_lid route (0.87 x OD at the lid ring, pc_w_a3_pe_lid_69f08e1.json; that
# lead was deleted by MB-47, its saved route stays as a control).
PE = ("w_pe_", "w_a3_pe_", "w_a1_pe", "w_h2b", "w_a2_fg")      # w_a2_fg: the inverter FG, an earth conductor soldered on the outlet G lug (MB-47)
GATED = PE                  # all PE leads: bond jumpers, A1 / A3 PE leads and the H2b IMD chassis reference (was bond jumpers only until 2026-12-04)
EXCEPT = {}
# Second floor for STATIC PE leads, measured to the INSIDE of the bend (review-pebond6 MINOR 3, team lead 2026-12-04): 2.5 x OD. Chris's 3 x OD is
# kept on the centre line (all PE leads 3.1-3.4 x OD) and checked as well (D59); on the inside the leads are 2.61-2.94: every dressed route already sits at its single-radius limit (shortest
# run between two corners) and a per-corner radius search did not lift w_h2b_chassis past 2.90 within the time box. The leads are dressed once and
# never flexed; the install mandrels (>= 9 / 6 mm, harnesses.md) give 3.1 / 3.5 x OD inside. IPC/WHMA-A-620 practice for static single wire is
# quoted as >= 2-3 x OD ⚠️ (A-620 table not read: paywalled; the 620F TOC only). Inside figures per lead: harnesses.md.
PE_FLOOR = 2.5             # inside R / OD (review floor)
PE_CL = 3.0                # centre-line R / OD (Chris's rule, D59)
def pe_gate(D):
    bad, out = 0, []
    for n, w in sorted(D.items()):
        if not n.startswith(PE): continue
        rr, at, L = rmin(w["pts"], w["r"]); od = WIRE.get(n, 2 * w["r"]); ri = rr - w["r"]; ok = (ri / od >= PE_FLOOR and rr / od >= PE_CL) or n in EXCEPT; g = n.startswith(GATED); bad += g and not ok
        out.append(f"  PE lead {n}: min bend R inside {ri:.1f} mm = {ri / od:.2f} x OD, centre line {rr / od:.2f} x OD at {at:.0f} of {L:.0f} mm " + ('OK' if ok else f'FAIL (< {PE_FLOOR} x OD inside or < {PE_CL} x OD centre line)' if g else 'not gated'))
    return bad, out
if __name__ == "__main__":
    D = json.load(open(os.path.join(HERE, "harness17_paths.json"))); R = []
    for n, w in D.items():
        rr, at, L = rmin(w["pts"], w["r"]); od = WIRE.get(n, 2 * w["r"]); ri = rr - w["r"]; R.append((ri / od, n, ri, at, L, od / 2))
    R.sort()
    print("R/OD is the INSIDE radius; '<2.5' marks a lead under the PE inside floor (non-PE leads are not gated)")
    print(f"{'lead':18s} {'R/OD':>6s} {'R mm':>6s} {'OD mm':>6s} {'at mm of':>9s} {'L mm':>6s}")
    for x, n, rr, at, L, r in R: print(f"{n:18s} {x:6.1f} {rr:6.1f} {2*r:6.1f} {at:9.0f} {L:6.0f}{'  <2.5' if x < PE_FLOOR else ''}")
    print(sum(1 for x in R if x[0] < PE_FLOOR), "of", len(R), f"under {PE_FLOOR} x OD inside")
    b, o = pe_gate(D); print(f"--- PE / bond lead bend gate (centre line >= {PE_CL} x OD, Chris's rule; inside >= {PE_FLOOR} x OD, review floor; D59)"); print("\n".join(o))
    for fx, what in (("pc_w_pe_bf_2336165.json", "w_pe_bf as routed at 2336165 (1.0 x OD at the barrel mouth)"), ("pc_w_a3_pe_lid_69f08e1.json", "w_a3_pe_lid as routed at 69f08e1 (0.87 x OD at the lid ring)")):
        pc = json.load(open(os.path.join(HERE, fx))); r = pe_gate(pc)[0] > 0; b += not r
        print(f"  positive control: {what} -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    import harness17 as hz                      # review-pebond6 MINOR 3: a 3.1 x OD CENTRE-LINE arc (inside 2.6 x OD) must fail the inside-radius gate
    od = 1.96; pc = {"w_pe_pc29": dict(pts=hz.fillet([(0, 0, 0), (40, 0, 0), (40, 40, 0)], 2.9 * od), r=od / 2)}; r = pe_gate(pc)[0] > 0; b += not r
    print(f"  positive control: 2.9 x OD centre-line arc (inside 2.4 x OD; a centre-line gate at {PE_FLOOR} would pass it) -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    # centre-line rule on its own (D59): with r >= OD/2 the inside floor implies it (inside 2.5 -> centre >= 3.0), so it guards bad r / OD data: a
    # 2.9 x OD centre-line arc with r entered as 0 passes the inside floor (2.9) and must FAIL Chris's 3 x OD
    pc = {"w_pe_pccl": dict(pts=hz.fillet([(0, 0, 0), (40, 0, 0), (40, 40, 0)], 2.9 * od), r=0.0)}; WIRE["w_pe_pccl"] = od; r = pe_gate(pc)[0] > 0; b += not r
    print(f"  positive control: 2.9 x OD centre-line arc with r = 0 (inside floor passes; Chris's {PE_CL} x OD centre-line rule must catch it) -> {'rejected (expected)' if r else 'accepted: CHECK BROKEN, FAIL'}")
    print("PE lead bends:", "PASS" if not b else f"FAIL ({b})")

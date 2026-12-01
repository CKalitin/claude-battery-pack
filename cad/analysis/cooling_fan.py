"""MB-13 (2026-12-01): fan size x front path, same network as cooling_D.py. Front: 'perf' = holes through LED board + diffuser (today);
'solid' = no holes, air only round the board edges (2.0 mm gap behind the front plate, laminar + orifice). Fan curves from distributor/maker listings (⚠️)."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cooling_D as c, tower17 as t
FANS = [("Sunon MF40201VX 40x20 (now)", 10.8, 72.2, 18.5, 27.5), ("Sunon MF50151VX-1000U 50x15", 18.6, 77.2, 23.0, None), ("Sunon MF60151VX-1000U 60x15", 30.4, 55.0, 28.0, 36.2),
        ("Noctua NF-A6x15 PWM 60x15", 13.77, 23.8, 28.0, 19.8), ("Noctua NF-A6x25 PWM 60x25", 17.19, 21.4, 28.0, 19.3)]
K = 1 / c.CD ** 2
def R_fan(bore):   # the plate's own grid (pitch 7.8, holes 6.1) in front of the bore
    n = len([1 for (y, z) in t.rear_holes() if math.hypot(y - t.FAN_Y, z - t.FAN_Z) <= bore]); n = max(n, int(math.pi * bore ** 2 / t.PITCH ** 2))
    return c.R_area(c.CD * n * math.pi * 6.1 ** 2 / 4 * 1e-6, 1.0), n
A_slot = 2.0e-3 * (2 * 0.264 + 0.163); LAM = 12 * 1.8e-5 * 0.045 / (2.0e-3 ** 2) / A_slot     # Pa per m3/s in the 2 mm gap, 45 mm mean path
R_solid = 1.5 * K * c.RHO / 2 / A_slot ** 2 + c.R(len(t.front_holes()), c.A_HOLE, K)
def solve(Q0, P0, Rin, front, rear):
    dp = lambda q: P0 * max(0.0, 1 - (q / Q0) ** 1.4); lo, hi = 0.0, P0
    def qf(pb):
        if front == "perf": return math.sqrt(pb / c.R_front)
        a = 0.0; b = math.sqrt(pb / R_solid)
        for _ in range(60):
            m = (a + b) / 2
            (a, b) = (m, b) if LAM * m + R_solid * m * m < pb else (a, m)
        return a
    for _ in range(100):
        pb = (lo + hi) / 2; q = qf(pb) + (math.sqrt(pb / c.R_rear) if rear else 0)
        (lo, hi) = (pb, hi) if dp(q) - Rin * q * q > pb else (lo, pb)
    return qf(pb) + (math.sqrt(pb / c.R_rear) if rear else 0), qf(pb), pb
if __name__ == "__main__":
    print(f"{'fan':32s} {'front':6s} {'rear grid':9s} {'CFM':>6s} {'front CFM':>9s} {'share':>6s} {'dT mixed K':>10s} {'pb Pa':>6s} {'inlet holes':>11s}")
    for nm, cfm, pa, bore, db in FANS:
        Rin, n = R_fan(bore)
        for front in ("perf", "solid"):
            for rear in (True, False):
                q, qf, pb = solve(cfm * 0.0283168 / 60, pa, Rin, front, rear)
                print(f"{nm:32s} {front:6s} {'open' if rear else 'blanked':9s} {c.air(q):6.1f} {c.air(qf):9.2f} {qf / q * 100:5.0f}% {c.P / (c.RHO * c.CP * q + c.UA):10.1f} {pb:6.2f} {n:11d}")

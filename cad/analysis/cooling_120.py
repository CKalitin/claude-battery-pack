"""MB-13: 120 mm fan on the rear plate. Same network as cooling_fan.py ('solid' LED board). Rear holes Ø6.1 in front of the fan, grid pitch t.PITCH; the rest of the rear grid is the exhaust."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cooling_D as c, cooling_fan as f, tower17 as t
FANS = [("Sunon 50x15 MF50151VX", 18.6, 77.2, 23.0), ("Sunon 60x15 MF60151VX", 30.4, 55.0, 28.0), ("Noctua NF-A12x15 PWM 120x15", 55.4, 15.0, 57.0), ("Noctua NF-A12x25 PWM 120x25", 60.1, 22.9, 57.0)]
N_TOT = len(t.rear_holes())
for nm, cfm, pa, bore in FANS:
    n = int(math.pi * bore ** 2 / t.PITCH ** 2) if bore > 30 else f.R_fan(bore)[1]
    for d in (4.8, 6.1):
        Rin = c.R_area(c.CD * n * math.pi * d ** 2 / 4 * 1e-6, 1.0)
        old = c.R_rear; c.R_rear = c.R(N_TOT - n - 21 + 21, c.A_HOLE, f.K)
        q, qf, pb = f.solve(cfm * 0.0283168 / 60, pa, Rin, "solid", True); q50, _, _ = f.solve(cfm * 0.5 * 0.0283168 / 60, pa * 0.25, Rin, "solid", True); c.R_rear = old
        print(f"{nm:30s} inlet {n} x {d}: full speed {c.air(q):5.1f} CFM, box rise {c.P / (c.RHO * c.CP * q + c.UA):5.1f} K; at half speed {c.air(q50):5.1f} CFM, {c.P / (c.RHO * c.CP * q50 + c.UA):5.1f} K; pb {pb:.2f} Pa")
print("rear holes total", N_TOT, "pitch", round(t.PITCH, 2))

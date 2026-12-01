#!/usr/bin/env python3
"""How bright is one pixel seen through the diffuser? Monte Carlo photon walk (numpy). visible.py
Stack (spec/interface.md 5, mm): LED face 0.65 above the board; diffuser back 3.0 above the board; diffuser 3.0 thick (scatter parameter set by its total transmission T, unknown for this sheet: 0.30-0.60 tried); 2.5 air; front plate 3.175 with 4.8 mm holes, hole centred on the pixel.
Light: SK6805-EC20 lumens from its sheet (R 0.13-0.5, G 0.25-1.0, B 0.06-0.25), Inolux from its mcd x pi (same Lambertian relation as the SK sheet: 3.14 lm/cd)."""
import numpy as np, sys
rng = np.random.default_rng(1)
def slab(T, n=200000, d=3.0, led_z=0.65, gap=3.0, rboard=.08):
    """returns exit radius samples (weights=1) for photons leaving the diffuser front, and the fraction that gets out"""
    mus = max((1 / T - 1) / (.75 * d), 1e-3)                      # diffusion estimate of reduced scattering for total T
    z0 = gap - led_z; u = rng.random(n); cost = np.sqrt(u); ph = 2 * np.pi * rng.random(n); sint = np.sqrt(1 - cost**2)
    x = z0 * sint / cost * np.cos(ph); y = z0 * sint / cost * np.sin(ph); z = np.zeros(n)                           # position inside the slab, z measured from its back
    dx, dy, dz = sint * np.cos(ph), sint * np.sin(ph), cost.copy()
    out = np.zeros(n, bool); dead = np.zeros(n, bool); xo = np.zeros(n); yo = np.zeros(n)
    for step in range(4000):
        act = ~(out | dead)
        if not act.any(): break
        s = -np.log(rng.random(act.sum())) / mus
        i = np.where(act)[0]; nx = x[i] + dx[i] * s; ny = y[i] + dy[i] * s; nz = z[i] + dz[i] * s
        fr = nz >= d; t = np.where(fr, (d - z[i]) / np.where(dz[i] == 0, 1e-9, dz[i]), 0); xo[i[fr]] = (x[i] + dx[i] * t)[fr]; yo[i[fr]] = (y[i] + dy[i] * t)[fr]; out[i[fr]] = True
        bk = nz <= 0; j = i[bk]; refl = rng.random(len(j)) < rboard; dead[j[~refl]] = True                        # out of the back: board/standoff mask absorbs, a few percent come back
        rj = j[refl]; x[rj], y[rj], z[rj] = nx[bk][refl], ny[bk][refl], 0.; c = np.sqrt(rng.random(len(rj))); p = 2 * np.pi * rng.random(len(rj)); dz[rj] = c; dx[rj] = np.sqrt(1 - c**2) * np.cos(p); dy[rj] = np.sqrt(1 - c**2) * np.sin(p)
        k = i[~fr & ~bk]; m = ~fr & ~bk; x[k], y[k], z[k] = nx[m], ny[m], nz[m]; c = 2 * rng.random(len(k)) - 1; p = 2 * np.pi * rng.random(len(k)); q = np.sqrt(1 - c**2); dx[k], dy[k], dz[k] = q * np.cos(p), q * np.sin(p), c
    return np.hypot(xo[out], yo[out]), xo[out], yo[out], out.mean()
R_HOLE, D_TO_FRONT, PITCH = 2.4, 2.5 + 3.175, 7.78125
def lum(lm, r, frac_out):
    """luminance [cd/m2] on the diffuser face averaged over the 4.8 mm hole, Lambertian exit (view factor of the hole ignored on axis)"""
    e = (r < R_HOLE).mean() * frac_out * lm / (np.pi * (R_HOLE * 1e-3) ** 2); return e / np.pi
AMB = [("dim room 100 lux", 100), ("office 500 lux", 500), ("bright window 2000 lux", 2000), ("daylight shade 10 000 lux", 10000), ("direct sun 100 000 lux", 100000)]
F = R_HOLE**2 / (R_HOLE**2 + D_TO_FRONT**2)                                # share of ambient that reaches the diffuser through the recessed hole
PARTS = (("SK6805-EC20", .44, 1.10, 1.75), ("Inolux", 550e-3 * np.pi, 775e-3 * np.pi, 1000e-3 * np.pi))
if __name__ == "__main__":
    for T in (.30, .45, .60):
        r, xo, yo, fr = slab(T)
        print("\nT = %.2f: %.0f %% of the light leaves the front; %.0f %% of that inside the 4.8 mm hole" % (T, fr * 100, (r < R_HOLE).mean() * 100))
        cx = sum(np.mean(np.hypot(xo - a, yo - b) < R_HOLE) for a, b in ((PITCH, PITCH), (-PITCH, PITCH), (PITCH, -PITCH), (-PITCH, -PITCH)))
        print("   4 lit neighbours' spill into an off hole: %.1f %% of a lit hole" % (100 * cx / max((r < R_HOLE).mean(), 1e-9)))
        for nm, lo, mid, hi in PARTS:
            Ls = [lum(l, r, fr) for l in (lo, mid, hi)]; print("   %-12s full white: %.0f / %.0f / %.0f cd/m2 (min / mid / max bin); 10 W cap, all 309 lit (37 %%): %.0f / %.0f / %.0f" % (nm, *Ls, *[x * .37 for x in Ls]))
            print("      lit/unlit at the cap, mid bin: " + "; ".join("%s %.1f" % (a.split()[0], (Ls[1] * .37 + (1 - T) * E * F / np.pi) / ((1 - T) * E * F / np.pi)) for a, E in AMB))

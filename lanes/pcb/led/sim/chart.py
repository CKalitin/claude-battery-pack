import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, visible as v
T = .45; r, xo, yo, fr = v.slab(T); fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=150); lux = np.geomspace(50, 2e5, 80); C = {"SK6805-EC20": "#1f77b4", "Inolux": "#d62728"}
for nm, lo, mid, hi in v.PARTS:
    f = lambda l: (v.lum(l, r, fr) * .37 + (1 - T) * lux * v.F / np.pi) / ((1 - T) * lux * v.F / np.pi); ax.plot(lux, f(mid), color=C[nm], lw=2, label=nm + ", typical"); ax.fill_between(lux, f(lo), f(hi), color=C[nm], alpha=.15)
ax.set_xscale("log"); ax.set_yscale("log"); ax.axhline(3, color="0.4", ls="--", lw=1); ax.text(60, 3.2, "3:1 (my rule of thumb for easy to read)", color="0.35", fontsize=8)
for n, E in v.AMB: ax.axvline(E, color="0.85", lw=1, zorder=0); ax.text(E, ax.get_ylim()[0] * 1.05, n, rotation=90, fontsize=7, va="bottom", ha="right", color="0.4")
ax.set_xlabel("room light on the front [lux]"); ax.set_ylabel("lit hole / unlit hole brightness"); ax.set_title("All 309 pixels lit at the 10 W cap, diffuser transmission 45 % (assumed)", fontsize=10); ax.legend(frameon=False); fig.tight_layout(); fig.savefig("visible.png")

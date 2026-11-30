"""− riser when the module grows rearward: force on the two cell poles (EVE limit 700 N each).
Fixed-guided beam, upper bound: shunt end fixed, cell end translates. Elastic-perfectly-plastic C110."""
import math
b, th = 22.5, 3.175           # riser width, thickness [mm]
h = 249.8 - 209.0             # free height pack bar top -> node-A flange [mm] (approx. from tower17/bay17 levels)
E, sy = 115e3, (220.0, 310.0) # C110 half hard yield, low / high [MPa] (assumed)
I = b * th ** 3 / 12; k = 12 * E * I / h ** 3; W = b * th ** 2 / 4
A_s, L_rod = 20.1, 313.0
stretch = 30e3 / 4 / (A_s * 205e3) * L_rod * 1e0
print(f"k elastic {k:.0f} N/mm; rod stretch at EVE 30 kN {stretch:.2f} mm; bow ≈ {0.13 * 30 / 2.94:.2f} mm (0.13 mm at 300 kgf, linear)")
for d in (0.5, 1.0, stretch + 0.13 * 30 / 2.94 * 0.5, 2.85):
    for s in sy:
        Fy = 2 * W * s / h
        F = min(k * d, Fy)
        print(f"move {d:.2f} mm, yield {s:.0f} MPa: F {F:.0f} N total, {F / 2:.0f} N per pole of 2 ({'plastic, bends once' if k * d > Fy else 'elastic'}); limit 700 N per pole: {'OK' if F / 2 < 700 else 'OVER'}")

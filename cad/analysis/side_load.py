"""Pack on its side, 1 g lateral: module + decks as a rigid body on the floor (rotational spring from floor-sheet bending), with and without a
lateral stop at the rods (rear, z 154) / panel screws (front). Hand model, ± 50 %; flags only."""
import math
m_mod, z_mod = 17.5, 118.0          # cells + plates + rods [kg], CoG above floor seam [mm] (est.)
m_top, z_top = 3.8, 265.0           # charger, inverter, contactor, bay, BMS, decks (est.)
g = 9.81
M0 = (m_mod * z_mod + m_top * z_top) * g / 1000     # N m at 1 g about the floor
t, b, L, E = 1.6, 150.0, 41.0, 70e3                 # floor sheet 5052 .063, effective width, bolt y46 -> wall bend y87, 5052
I = b * t ** 3 / 12
a = 92.0                                            # bolt pair spacing in y (2 x 46)
F = M0 * 1e3 / a                                    # N per side
d = F * L ** 3 / (12 * E * I); s = (F * L / 2) / (b * t ** 2 / 6)
rot = 2 * d / a
print(f"moment {M0:.1f} N m, floor: {F:.0f} N/side, local deflection {d:.2f} mm, stress {s:.0f} MPa, lean at z 300: {rot * 300:.1f} mm, yield at ≈ {193 / s:.1f} g")
# lateral stop at z_s in the middle of the height: statically indeterminate, stop takes most of it because the plates are stiff in plane
k_floor = F / d * a ** 2 / 2 / 1e3 * 1e3             # N mm / rad per 2 bolts pairs, coarse
for zs in (100, 154, 165):
    k = F / d                                        # per-side line stiffness N/mm
    Kth = k * a ** 2 / 2                             # N mm/rad, floor rotational
    Ks = 20e3                                        # N/mm, plate-edge lateral stiffness (est.)
    th = M0 * 1e3 / (Kth + Ks * zs ** 2)
    R = Ks * zs * th
    print(f"stop at z {zs}: lean at z 300 {th * 300:.2f} mm, stop force {R:.0f} N, floor stress {s * th * 2 / rot / 1:.0f} MPa (vs {s:.0f})")

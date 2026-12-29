"""Flight of the film: point mass in a vertical plane with real masses, thrust, drag and gravity, solved so that it meets the published event times.
x: metres from the pad axis, positive to the right (downrange), z: height above ground of the engine end. Angle th: vehicle axis (tail to nose), 90 = upright, 0 = nose to the right.
python flight.py  -> prints the numbers;  imported by story.py"""
import numpy as np
from scipy.optimize import least_squares, brentq
G0, RE, D = 9.80665, 6371e3, 9.0
A = np.pi * D * D / 4
# --- vehicle, t, m, N (sources in README.md)
L_BOOST, L_STACK = 72.3, 124.4; L_SHIP = L_STACK - L_BOOST
M_BOOST, P_BOOST, M_SHIP, P_SHIP, M_LOAD = 275e3, 3650e3, 130e3, 1600e3, 48e3
F_SL, F_VAC, ISP = 250e3 * G0, 275e3 * G0, 350.0       # Raptor 3
F_SHIP = 26.48e6
Z_DECK, Z_BASE = 14.1, 15.4                             # launch mount deck, engine end of the booster on it
Z_ARM = 95.0; Z_CATCH_B, Z_CATCH_S = Z_ARM - 62.0, Z_ARM - 38.0   # arms; engine end of booster and ship when hanging: estimates
T_IGN, T_DELUGE, T_MECO, T_SEP, T_BB0, T_BB1, T_LB, T_CATCH = -3., -17., 138., 140., 145., 182., 364., 389.

def air(z):                                            # US standard atmosphere 1976 to 86 km, then exponential
    b = [(0, 288.15, -6.5e-3, 101325.), (11e3, 216.65, 0, 22632.), (20e3, 216.65, 1e-3, 5474.9), (32e3, 228.65, 2.8e-3, 868.02), (47e3, 270.65, 0, 110.91), (51e3, 270.65, -2.8e-3, 66.939), (71e3, 214.65, -2e-3, 3.9564)]
    if z > 86e3: p = .3734 * np.exp(-(z - 86e3) / 5600); T = 187.
    else:
        z = max(z, 0); h0, T0, l, p0 = [q for q in b if q[0] <= z][-1]
        T = T0 + l * (z - h0); p = p0 * (T / T0) ** (-G0 / (287.05 * l)) if l else p0 * np.exp(-G0 * (z - h0) / (287.05 * T0))
    return p, p / (287.05 * T), np.sqrt(1.4 * 287.05 * T)
def cd(M): return np.interp(M, [0, .7, 1.05, 1.5, 3, 6], [.3, .3, .55, .45, .3, .25])
def grav(z, vx): return G0 * (RE / (RE + z)) ** 2 - vx * vx / (RE + z)
sm = lambda u: (lambda u: u * u * u * (10 - 15 * u + 6 * u * u))(np.clip(u, 0, 1))
DT = .04

def ascent(thr, pf, k1=1.25):
    m = M_BOOST + P_BOOST + M_SHIP + P_SHIP + M_LOAD; x, z, vx, vz, t = 0., Z_BASE, 0., 0., T_IGN; o = []
    while t < T_SEP - 1e-6:
        p, rho, c = air(z); v = np.hypot(vx, vz)
        k = np.interp(t, [-3, -1.2, 0], [0, .6, 1]) if t < 0 else np.interp(t, [0, 38, 48, 64, 74], [1, 1, .8, .8, 1])   # engine start, throttle down around max Q
        k *= 1 if t < T_MECO else .12                  # before staging only the centre engines stay on
        if t > 30: k *= thr
        F = 33 * k * (F_VAC - (F_VAC - F_SL) * p / 101325); th = np.radians(90 - (90 - pf) * (max(t - 9, 0) / (T_SEP - 9)) ** k1 * sm((t - 9) / 25))
        d = .5 * rho * v * A * cd(v / c); g = grav(z, vx)
        ax, az = (F * np.cos(th) - d * vx) / m, (F * np.sin(th) - d * vz) / m - g
        if t < 0: ax = az = 0
        o.append((t, x, z, vx, vz, np.degrees(th), k * 33, m, p, .5 * rho * v * v, az))
        x += vx * DT + .5 * ax * DT * DT; z += vz * DT + .5 * az * DT * DT; vx += ax * DT; vz += az * DT; m -= 33 * k * F_VAC / (ISP * G0) * DT; t += DT
    return np.array(o)
def solve_ascent():
    def f(q): o = ascent(*q); return [(o[-1, 7] - (M_BOOST + M_SHIP + P_SHIP + M_LOAD) - 330e3) / 1e5, (o[-1, 2] - 64e3) / 1e3]
    r = least_squares(f, [.9, 32.], diff_step=1e-3); return ascent(*r.x), r.x

def landing(a13):                                         # backwards from the catch: braking in three steps, 13, 5 and 3 engines
    seg = [(3.0, .35), (11.0, 1.75), (3.0, 7.0), (7.2, a13), (.8, .7 * a13)]   # seconds, net braking m/s2, last to first
    t, z, v, o = T_CATCH, Z_CATCH_B, 0., []
    m = M_BOOST + 8e3
    for n, (T, a) in enumerate(seg):
        for _ in range(int(round(T / DT))):
            p, rho, c = air(z); drag = .5 * rho * v * v * A * cdf(v / c); F = m * (a + G0) - drag
            o.append((t, z, -v, F, [3, 3, 5, 13, 13][n], m, p)); t -= DT; z += v * DT + .5 * a * DT * DT; v += a * DT; m += F / (330 * G0) * DT
    return np.array(o[::-1])
def cdf(M): return np.interp(M, [0, .8, 1.1, 2, 5], [.95, 1.0, 1.55, 1.65, 1.6])   # engine end first, grid fins out
def coast(q, x, z, vx, vz, m, zl, full=False):         # boostback, then falling engines first, to T_LB
    thr, thb = q; t = T_SEP; o = []; th0 = TH_SEP
    while t < T_LB - 1e-6:
        p, rho, c = air(z); v = np.hypot(vx, vz); g = grav(z, vx)
        n = 0 if t < T_BB0 or t > T_BB1 else np.interp(t, [T_BB0, T_BB0 + 1.5, T_BB0 + 3.5, T_BB0 + 5, T_BB1 - 1, T_BB1], [3, 20, 20, 13, 13, 0]) * thr
        th = th0 + (thb - th0) * sm((t - T_SEP - .6) / 11.5) if t < T_BB1 else thb + ((np.degrees(np.arctan2(-vz, -vx)) if vz < -100 else np.degrees(np.arctan2(100, -vx))) - thb) * sm((t - T_BB1) / 75)
        F = n * F_VAC; d = .5 * rho * v * A * cdf(v / c); a = np.radians(th)
        ax, az = (F * np.cos(a) - d * vx) / m, (F * np.sin(a) - d * vz) / m - g
        o.append((t, x, z, vx, vz, th, n, m, p, .5 * rho * v * v, az))
        x += vx * DT; z += vz * DT; vx += ax * DT; vz += az * DT; m -= F / (ISP * G0) * DT; t += DT
    return np.array(o) if full else [(x + vx * 4.4 - 130) / 1e3, (z - zl) / 1e3]
def booster():
    global TH_SEP
    up, q = solve_ascent(); TH_SEP = up[-1, 5]; a13 = 50.
    s = up[-1]; m = M_BOOST + 330e3; r = None
    for _ in range(6):                                 # the braking has to start at the speed the fall ends with
        land = landing(a13); x0 = [s[1], s[2], s[3], s[4], m, land[0, 1]]
        r = least_squares(coast, r.x if r else [.7, 170.], args=x0, diff_step=1e-3, bounds=([.2, 120], [1, 215])); down = coast(r.x, *x0, full=True)
        a13 += (land[0, 2] - down[-1, 4]) / 7.8
    # sideways during the landing burn: polynomial guidance to the arms, tilt from the sideways force
    x, vx, th = down[-1, 1], down[-1, 3], down[-1, 5]; o = []
    for t, z, v, F, n, m, p in land:
        go = T_CATCH - 2. - t
        g1 = T_LB + 8.6 - t                            # first to 70 m beside the tower at 14 m/s while 13 engines burn, then in
        if g1 > .6: ax = 6 * (70 - x + 14 * g1) / g1 ** 2 - 4 * (vx + 14) / g1
        else: ax = -12 * x / go ** 2 - 6 * vx / go if go > .8 else -vx * 3 - 2 * x
        ax = np.clip(ax, -25, 25) if g1 > .6 else np.clip(ax, -4, 4); th += (90 - np.degrees(np.arctan2(ax * m, max(F, 1e5))) - th) * DT / .5
        o.append((t, x, z, vx, v, th, F / F_SL * 1.0, m, p, n, 0)); vx += ax * DT; x += vx * DT
    return up, down, np.array(o), q, r.x
def ship_burn():                                       # belly first, flip, landing burn: flight time counted to the catch at 0
    ms = M_SHIP + 12e3
    def fly(z0, x0, full=False):
        x, z, vx, vz, th, w = x0, z0, -9., 0., 180., 0.; vz = -np.sqrt(2 * ms * G0 / (1.225 * 1.15 * L_SHIP * D * .92)); t = -24.; o = []; f = 0.
        while t < 0:
            c, s = np.cos(np.radians(th)), np.sin(np.radians(th)); go = -1.0 - t; F = 0.; eng = 0
            side = -vx * -s + vz * c                   # speed across the axis: drag of the long side
            v = np.hypot(vx, vz); rho = air(z)[1]; ut = vx * c + vz * s; un = -vx * s + vz * c
            Fn = -.5 * rho * abs(un) * un * 1.15 * L_SHIP * D * .92; Ft = -.5 * rho * abs(ut) * ut * .3 * A
            dx, dz = (Ft * c - Fn * s) / ms, (Ft * s + Fn * c) / ms
            if t < -18.: want = 180.
            elif t < -12.5: eng = 3; want = 180 - 90 * sm((t + 17.3) / 4.2); F = 3 * F_SL * .42 * min(1, (t + 18) / .8)
            if t >= -12.5:
                eng = 3 if t < -8 else 2 if t < -1 else 1
                if go > .8: ax = -12 * x / go ** 2 - 6 * vx / go; az = 6 * (Z_CATCH_S - z - vz * go) / go ** 2 + 2 * vz / go
                else: ax = -vx * 3 - 2 * x; az = -vz * 2 + (Z_CATCH_S - z)
                fx, fz = ms * np.clip(ax - dx, -6, 6), ms * max(az + G0 - dz, 2.); F = np.hypot(fx, fz); want = np.degrees(np.arctan2(fz, fx))
            o.append((t, x, z, vx, vz, th, F / F_SL, ms, eng, F / F_SL / max(eng, 1), 0))
            if t < -12.5: th = want
            else: a = 6 * (want - th) - 4.2 * w; w += a * DT; th += w * DT
            vx += (F * np.cos(np.radians(th)) / ms + dx) * DT; vz += (F * np.sin(np.radians(th)) / ms + dz - G0) * DT; x += vx * DT; z += vz * DT; t += DT
        return np.array(o)
    # start where the guidance after the flip needs a gentle thrust: height and place found by trying
    best = min(((lambda o: (o[o[:, 0] > -12.4][:, 9].max() - o[o[:, 0] > -12.4][:, 9].min() + abs(o[-1, 2] - Z_CATCH_S) * .2 + abs(o[-1, 1]) * .2 + abs(o[-1, 4]) + .05 * abs(o[o[:, 0] > -12.4][:, 5] - 90).max() + 2 * max(0, o[o[:, 0] > -12.4][:, 4].max()), z0, x0))(fly(z0, x0)) for z0 in range(700, 1400, 25) for x0 in range(100, 900, 25)))
    return fly(*best[1:]), best
def entry():                                           # ship from 100 km to the ground, for the times and the heat
    ms = M_SHIP + 30e3; S = L_SHIP * D * .92; best = None
    for g0 in (-.3, -.5, -.7, -.9, -1.1):
        v, g, z, t = 7850., np.radians(g0), 100e3, 0.; o = []
        while z > 1000 and t < 3000:
            p, rho, c = air(z); q = .5 * rho * v * v; al = 65 if v > 1500 else 75; Cn = 1.75 if v > 1500 else 1.2; ca = Cn * np.sin(np.radians(al)) ** 2
            Dg, Lf = q * S * ca * np.sin(np.radians(al)), q * S * ca * np.cos(np.radians(al)) * (1 if v > 1500 else .3)
            o.append((t, z, v, np.sqrt(rho / 1.0) * v ** 3 * 1.83e-4 / 1e4, v / c)); gg = grav(z, 0)
            g += ((Lf / ms) / v - (gg / v - v / (RE + z)) * np.cos(g)) * .5; v += (-Dg / ms - gg * np.sin(g)) * .5; z += v * np.sin(g) * .5; t += .5
        o = np.array(o); e = abs(o[-1, 0] - 1300)
        if best is None or e < best[0]: best = (e, g0, o)
    return best[2], best[1]
if __name__ == '__main__':
    up, down, land, q, r = booster(); np.set_printoptions(suppress=True, precision=2)
    print('ascent throttle %.3f, pitch at staging %.1f deg; boostback throttle %.2f at %.1f deg' % (*q, *r)); c = ['t', 'x', 'z', 'vx', 'vz', 'th', 'n', 'm', 'p', 'q', 'az']; print(c)
    for t in (0, 2, 4, 6, 8, 10, 13, 20, 40, 58, 80, 100, 120, 137.9, 139.9): print(up[np.argmin(abs(up[:, 0] - t))])
    print('max Q at', up[np.argmax(up[:, 9]), [0, 2, 9]])
    for t in (141, 150, 160, 182, 210, 240, 280, 320, 340, 355, 363.9): print(down[np.argmin(abs(down[:, 0] - t))])
    print('apogee', down[np.argmax(down[:, 2]), [0, 1, 2]], 'fastest fall', down[:, 4].min())
    for t in (364, 366, 368, 370, 372, 374, 376, 380, 384, 386, 388, 389): i = np.argmin(abs(land[:, 0] - t)); print(land[i], 'per engine %.2f' % (land[i, 6] / land[i, 9]))
    s, b = ship_burn(); print('ship', b)
    for t in np.arange(-24, .1, 1.5): print(s[np.argmin(abs(s[:, 0] - t))])
    o, g = entry(); print('entry angle', g, 'total', o[-1, 0], 'peak heat at', o[np.argmax(o[:, 3])], 'Mach 1 at', o[np.argmin(abs(o[:, 4] - 1)), 0])

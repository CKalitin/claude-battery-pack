"""Storyboard: which flight time each film frame shows, and where the camera looks. Writes WORK/frames.txt for render.cpp.
Screen: u 0..21 to the right, v 0..34 down, in LEDs. World: x = x0 + u*s, z = z0 - v*s, s in metres per LED."""
import sys, pathlib, json
import numpy as np
import flight as F
from flight import sm, L_BOOST, L_STACK, L_SHIP
FPS = 25; W = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pcb-work/led-demo/starship'); W.mkdir(exist_ok=True)
c = W / 'flight.npz'
if not c.exists() or c.stat().st_mtime < pathlib.Path(F.__file__).stat().st_mtime:
    up, down, land, q, r = F.booster(); ship, _ = F.ship_burn(); ent, g = F.entry(); np.savez(c, up=up, down=down, land=land, ship=ship, ent=ent)
D = np.load(c); up, down, land, ship, ent = [D[k] for k in ('up', 'down', 'land', 'ship', 'ent')]
land = land.copy(); land[:, 6] = land[:, 6]
B = np.vstack([up[:, :9], down[:, :9], land[:, :9]])              # stack until T_SEP, booster after: t x z vx vz th n m p
def at(tab, t): return np.array([np.interp(t, tab[:, 0], tab[:, i]) for i in range(9)])
s0 = up[-1]; S2 = []; x, z, vx, vz, m, th = s0[1], s0[2], s0[3], s0[4], 1778e3, s0[5]    # the ship going on after staging
for i in range(1000):
    t = F.T_SEP + i * .04; S2.append((t, x, z, vx, vz, th, 6., m, F.air(z)[0])); a = F.F_SHIP / m; vx += a * np.cos(np.radians(th)) * .04; vz += (a * np.sin(np.radians(th)) - F.grav(z, vx)) * .04; x += vx * .04; z += vz * .04; m -= 7000 * .04
S2 = np.array(S2); S2[:, 1] += (L_BOOST) * np.cos(np.radians(s0[5])); S2[:, 2] += (L_BOOST) * np.sin(np.radians(s0[5]))      # its engine end sits on top of the booster
mid = lambda x, z, th, l: (x + l * np.cos(np.radians(th)), z + l * np.sin(np.radians(th)))
lerp = lambda t, *p: np.interp(t, [q[0] for q in p], [q[1] for q in p])
ease = lambda t, a, b: float(sm((t - a) / (b - a)))
def shadow(T, d0): d = np.radians(d0 + T * 15 / 3600 * .85); return 6371e3 * (1 / np.cos(d) - 1)
rows = []
COL = 'scene T x0 z0 s h sun sunx limb type x z th n p type2 x2 z2 th2 n2 p2 arms zarm qd deluge flap frost hot plasma fade roll aft fore finroll'.split()
def add(**k): rows.append([float(k.get(c, 0)) for c in COL])
# ---- 1: launch to landing, one flight clock with a changing rate
RATE = [(-20.5, 1), (-17.6, 1.2), (-16, 3.6), (-7, 3.4), (-4.6, 1), (14, 1), (20, 2.4), (28, 9), (60, 9), (120, 14), (133, 5), (136.5, 1), (147.5, 1.1), (152, 3.5), (158, 6), (178, 9), (188, 26), (335, 32), (353, 12), (362, 1), (400, 1)]
T, Ts = -20.5, []
while T < F.T_CATCH + 3.8: Ts.append(T); T += lerp(T, *RATE) / FPS
for T in Ts:
    a = at(B, min(T, F.T_CATCH)); _, x, z, vx, vz, th, n, m, p = a; k = {}
    if T > F.T_CATCH: n = max(0, n * (1 - (T - F.T_CATCH) / .5))
    n = max(0, n) if T >= F.T_IGN else 0
    if T < 22:                                                    # tower view, zooming out with the climb, then following
        nose = z + L_STACK; rn = lerp(T, (0, 2), (22, 4)); s = max(4.5, (nose + 3.2) / (34 - rn)) if T > 0 else 4.5
        s = (s ** 6 + 4.5 ** 6) ** (1 / 6) / 2 ** (1 / 6) if T > 0 and s < 6.5 else s
        s = max(s, 4.5); s = np.exp(np.log(s) + (np.log(6.5) - np.log(s)) * ease(T, 11.5, 22))
        z0 = max(-3.2 + 34 * 4.5, nose + rn * s) if T > 0 else -3.2 + 34 * 4.5; u = 18 - .5 * ease(s, 6, 8.5) if T < 14 else 17.5
        if T > 0: z0 = max(z0, -3.2 + 34 * s) if T < 11 else z0
        x0 = x - u * s; v0c = (z0 - z - L_STACK / 2) / s
    elif T < F.T_SEP + .02:
        s = 6.5 + .3 * ease(T, 60, 130); cx, cz = mid(x, z, th, L_STACK / 2); u = 17.5 - 5.5 * ease(T, 40, 120); v = v0c + (10 - v0c) * ease(T, 40, 66)
        x0, z0 = cx - u * s, cz + v * s
    elif T < F.T_LB - 2:
        e = ease(T, F.T_SEP, F.T_SEP + 7); ln = L_STACK / 2 * (1 - e) + L_BOOST / 2 * e; cx, cz = mid(x, z, th, ln)
        s = np.exp(lerp(T, (140, np.log(6.8)), (141, np.log(7.4)), (144, np.log(12)), (145.5, np.log(12)), (152, np.log(5.6)), (300, np.log(5.2)), (365, np.log(5))))
        u = 12 - 4.5 * ease(T, 140, 143.5) + 2.5 * ease(T, 146, 153) + 6 * ease(T, 250, 350); v = 10 + 2.2 * ease(T, 140, 143.5) - 4.2 * ease(T, 145, 152) + 2.2 * ease(T, 186, 300); x0, z0 = cx - u * s, cz + v * s
    else:                                                         # landing burn
        g = T - F.T_CATCH; s = 5 + 2.6 * ease(g, -19.5, -14.5) * (1 - ease(g, -11.5, -3.5)); u = 16 + 2 * ease(g, -15, -7)
        cx, cz = mid(x, z, th, L_BOOST / 2); v = 10.2; top = cz + v * s; gnd = -3 + 33.6 * s
        w = 12.; z0 = gnd + w * np.log1p(np.exp((top - gnd) / w)) if top - gnd < 400 else top
        x0 = cx - u * s
    h = max(z, 0); sun = ease(h, .93 * shadow(T, 4), 1.07 * shadow(T, 4))
    k = dict(scene=0 if T < 23 else 1 if T < F.T_LB - 4 else 2, T=T, x0=x0, z0=z0, s=s, h=h, sun=sun, sunx=-1, limb=42 - 20 * np.sqrt(h / 1e5), type=1 if T < F.T_SEP else 2, x=x, z=z, th=th, n=n, p=p)
    if F.T_SEP <= T < 156: b = at(S2, T); k.update(type2=3, x2=b[1], z2=b[2], th2=b[5], n2=6 * ease(T, 139.4, 140.4), p2=b[8])
    k['arms'] = 1 - ease(T, F.T_CATCH - 4.5, F.T_CATCH - .6) if T > 200 else 1     # 1 open, 0 closed
    k['zarm'] = F.Z_ARM if T > 200 else 118.; k['qd'] = ease(T, -.4, 2.2) if T < 200 else 1
    k['deluge'] = ease(T, -17, -15.5) * (1 - ease(T, 14, 22)) if T < 200 else ease(T, 366, 369) * (1 - ease(T, 390, 393))
    k['frost'] = 1 - ease(T, 5, 60); k['flap'] = .25; k.update(roll=335, aft=75, fore=75, finroll=90); k['hot'] = ease(T, 330, 352) * (1 - .6 * ease(T, 366, 389))
    i = len(rows); left = (F.T_CATCH + 3.8 - T) * FPS; k['fade'] = min(1, (i + 1) / 25, max(0, left / 14)); add(**k)
n1 = len(rows)
# ---- 2: the ship the next day at dawn: entry, then belly first, flip and catch
for i in range(int(5.2 * FPS)):
    t = 430 + 480 * i / (5.2 * FPS); e = [np.interp(t, ent[:, 0], ent[:, j]) for j in range(5)]; th = 180 - 62 - 3 * np.sin(i / 21); s = 2.35
    cx, cz = mid(0, 0, th, L_SHIP / 2); add(scene=3, T=t, x0=cx - 12.3 * s, z0=cz + 11.8 * s, s=s, h=e[1], sun=1, sunx=1, limb=46 - 20 * np.sqrt(e[1] / 1e5), type=3, th=th, p=F.air(e[1])[0], roll=202, aft=50 + 6 * np.sin(i / 17), fore=50 + 7 * np.sin(i / 13 + 2), plasma=min(1, (e[3] / 49.) ** 1.3) * ease(t, 400, 520), fade=min(1, (i + 1) / 10, (5.2 * FPS - i) / 10))
n2 = len(rows)
for i in range(int((19.6 + 4.4) * FPS)):
    T = -19.6 + i / FPS; a = at(ship, min(T, -.02)); _, x, z, vx, vz, th, n = a[:7]; n = n if T < 0 else max(0, n * (1 - T / .5))
    cx, cz = mid(x, z, th, L_SHIP / 2); f = ease(T, -17.5, -11.5); s = 2.9 + 2.6 * ease(T, -15.4, -11) * (1 - ease(T, -8.5, -2)) + 2.1 * ease(T, -9, -3); u = 10 + 7 * f + ease(T, -8, -3); v = 4.9 + 6.6 * ease(T, -17.2, -14.6) - 1.5 * ease(T, -13, -9)
    top = cz + v * s; gnd = -3 + 33.6 * s; w = 12.; z0 = gnd + w * np.log1p(np.exp((top - gnd) / w)) if top - gnd < 400 else top
    x0 = cx - u * s
    add(scene=4, T=T, x0=x0, z0=z0, s=s, h=z, sun=0, sunx=1, limb=42 - 20 * np.sqrt(z / 1e5), type=3, x=x, z=z, th=th, n=n, p=F.air(z)[0], arms=1 - ease(T, -4.2, -.5), zarm=F.Z_ARM, qd=1, deluge=ease(T, -14, -11) * (1 - ease(T, 1, 3)), roll=202, aft=50 + 5 * np.sin(i / 11) * (1 - ease(T, -18, -17)) + 32 * ease(T, -17.4, -15.8), fore=50 + 6 * np.sin(i / 8) * (1 - ease(T, -18, -17)) - 35 * ease(T, -17.4, -16.2) + 67 * ease(T, -14.6, -12.8), hot=.25 * (1 - ease(T, -18, 0)), fade=min(1, (i + 1) / 10, max(0, (24.0 - (i + 1) / FPS) / 1.0)))
R = np.array(rows); np.savetxt(W / 'frames.txt', R, fmt='%.9g', header=' '.join(COL), comments='')
key = lambda T0: next(i for i in range(n1) if R[i, 1] >= T0) / FPS
ev = {n: key(t) for n, t in [('deluge', -17), ('engine start', -3), ('liftoff', 0), ('tower clear', up[np.argmax(up[:, 2] > 146), 0]), ('max Q', 51.2), ('sunlight', up[np.argmax(up[:, 2] > shadow(80, 4)), 0]), ('MECO', 138), ('staging', 140), ('boostback', 145), ('boostback end', 182), ('apogee', 212), ('landing burn', 364), ('3 engines', 374.8), ('booster caught', 389)]}
ev.update({'entry': n1 / FPS, 'peak heat': n1 / FPS + (683 - 430) / 480 * 5.2, 'ship falling': n2 / FPS, 'ship landing burn': n2 / FPS + 1.6, 'flip': n2 / FPS + 2.6, 'ship caught': n2 / FPS + 19.6, 'end': len(R) / FPS})
json.dump(ev, open(W / 'events.json', 'w'), indent=1); print(len(R), 'frames,', len(R) / FPS, 's'); print({k: round(v, 1) for k, v in ev.items()})

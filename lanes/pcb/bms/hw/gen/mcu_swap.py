#!/usr/bin/env python3
"""mcu_swap.py BOARD: U501 GPIO assignment by annealing (fewest straight-line crossings) on the current placement.
Same rules as main-battery's cad/analysis/mcu_pin_swap.py: ADC nets on ADC1 pins; strapping/USB/UART fixed; power enables only on GPIO21/35-42/47/48."""
import sys, math, random, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); nets = collections.defaultdict(list); P = {}
for f in b.GetFootprints():
    r = f.GetReference()
    for p in f.Pads():
        x, y = p.GetPosition().x / 1e6, p.GetPosition().y / 1e6; n = p.GetNetname()
        nets[n].append((r, x, y))
        if r == "U501" and p.GetNumber().isdigit() and int(p.GetNumber()) < 40 and n: P[int(p.GetNumber())] = (x, y, n)
digital = [8, 9, 10, 11, 19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 18]; adc = [4, 5, 6, 7, 12, 17, 18, 38, 39]
adcn = {"/BOX_NTC_ADC", "/FLEX_NTC4_ADC", "/FLEX_NTC5_ADC", "/BOARD_NTC_ADC", "/AC_SENSE_ADC", "/IMD_ADC", "/SNS_GV14", "/SNS_RLY"}
SAFE = {"/GV14_EN", "/PRE_EN1", "/PRE_PUMP", "/INV_SET", "/INV_RESET", "/LED_EN", "/LED_DATA", "/CHG_RLY_EN"}; OKP = {23, 24, 25, 28, 29, 30, 31, 33, 34, 35}   # 32 = GPIO39 (MTCK pull-up after reset) barred
def isnc(n): return "unconnected" in n
ac = [p for p in adc if p in P]; D = [p for p in digital if p in P and P[p][2] not in adcn]; A = [p for p in ac if p not in D]
use = [p for p in P if "GND" not in P[p][2] and "3V3" not in P[p][2]]
def dest(n):
    q = [(x, y) for r, x, y in nets[n] if r != "U501"]
    a = [(x, y) for r, x, y in nets[n] if r != "U501" and r[0] in "UKQDJ"] or q
    return (sum(x for x, _ in a) / len(a), sum(y for _, y in a) / len(a)) if a else None
T = {P[p][2]: dest(P[p][2]) for p in use}
def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
def cr(a, b_, c, d): return o(a, b_, c) * o(a, b_, d) < 0 and o(c, d, a) * o(c, d, b_) < 0
bx = [v[0] for v in P.values()]; by = [v[1] for v in P.values()]
def cost(asg):
    s = [(P[p][:2], T[n]) for p, n in asg.items() if T[n] and not isnc(n)]
    x = sum(cr(*s[i], *s[j]) for i in range(len(s)) for j in range(i)); u = 0
    for a, e in s:
        for t in (.1, .2, .3, .4):
            q = (a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t)
            u += min(bx) + 1 < q[0] < max(bx) - 1 and min(by) + 1 < q[1] < max(by) - 1
    return x, u, sum(math.dist(*k) for k in s)
def sc(c): return c[0] * 3 + c[1] * 3 + c[2] * .05
def legal(c): return all(n != "/BQ_RST_SHUT" or p in OKP | {8, 9} for p, n in c.items()) and all(p in OKP for p, n in c.items() if n in SAFE and p in D) and all(p in ac for p, n in c.items() if n in adcn)
asg = {p: P[p][2] for p in use}; print("now (crossings, under module, mm)", cost(asg), "legal", legal(asg), "ADC", A)
best = None
for seed in range(4):
    R = random.Random(seed); cur = dict(asg); cs = sc(cost(cur)); t0 = 12
    for _ in range(16000):
        g = D if R.random() < .8 or len(A) < 2 else A; i, j = R.sample(g, 2); n = dict(cur); n[i], n[j] = cur[j], cur[i]
        if not legal(n): continue
        s = sc(cost(n))
        if s < cs or R.random() < math.exp((cs - s) / t0): cur, cs = n, s
        t0 = max(.05, t0 * .9994)
    if best is None or cs < best[0]: best = (cs, cur)
print("best", cost(best[1]))
for p in sorted(asg):
    if best[1][p] != asg[p]: print(f"{p}: {asg[p]} -> {best[1][p]}")

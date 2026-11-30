#!/usr/bin/env python3
"""paths.py BOARD: copper path length (tracks + 1.6 mm per via) from each IC supply pin to its nearest cap on the net, and from listed pairs (B26 review)."""
import sys, heapq
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
def graph(net):
    G = {}; pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]; tr = [t for t in b.GetTracks() if t.GetNetname() == net]
    key = lambda p, l: (round(p.x / 2e4), round(p.y / 2e4), l)
    def add(a, c, w): G.setdefault(a, []).append((c, w)); G.setdefault(c, []).append((a, w))
    nodes = []
    for t in tr:
        if t.GetClass() == "PCB_VIA": add(key(t.GetPosition(), 0), key(t.GetPosition(), 2), 1.6); nodes += [(t.GetPosition(), 0), (t.GetPosition(), 2)]
        else:
            l = t.GetLayer(); add(key(t.GetStart(), l), key(t.GetEnd(), l), mm(int(t.GetLength()))); nodes += [(t.GetStart(), l), (t.GetEnd(), l)]
    for t in tr:                                             # T joints
        if t.GetClass() == "PCB_VIA": continue
        for q, l in nodes:
            if l == t.GetLayer() and t.HitTest(q):
                for e in (t.GetStart(), t.GetEnd()): add(key(q, l), key(e, l), mm(int((q - e).EuclideanNorm())))
    for p in pads:
        n = ("pad", p.GetParentFootprint().GetReference(), p.GetNumber())
        for q, l in nodes:
            if p.IsOnLayer(l) and p.HitTest(q): add(n, key(q, l), 0.0)
    return G
def dist(net, a, goals):
    G = graph(net); d = {a: 0}; h = [(0, a)]
    while h:
        x, n = heapq.heappop(h)
        if n in goals: return round(x, 1), n[1]
        if x > d[n]: continue
        for m, w in G.get(n, []):
            if x + w < d.get(m, 1e9): d[m] = x + w; heapq.heappush(h, (x + w, m))
    return None
RAILS = ("+3V3", "+5V", "VBUS", "LED_5V_SW", "V_LDO", "REG18", "BQ_REG1", "MODE", "REGIN", "BAT)")
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    if not f.GetReference().startswith("U"): continue
    for p in f.Pads():
        n = p.GetNetname()
        if not any(r in n for r in RAILS) or "+BATT" in n: continue
        caps = {("pad", g.GetReference(), q.GetNumber()) for g in b.GetFootprints() if g.GetReference().startswith("C") for q in g.Pads() if q.GetNetname() == n}
        r = dist(n, ("pad", f.GetReference(), p.GetNumber()), caps)
        print(f"{f.GetReference()}.{p.GetNumber()} {n[-12:]}: {r}" + ("  <-- far" if not r or r[0] > 5 else ""))
for net, pin, cap in (("/4. CELL MONITOR/TS1", "21", "C412"), ("/4. CELL MONITOR/TS3", "23", "C413"), ("/4. CELL MONITOR/DFETOFF", "30", "C414")):
    print("U401." + pin, dist(net, ("pad", "U401", pin), {("pad", cap, "1")}))
print("U501.2 -> C502", dist("+3V3", ("pad", "U501", "2"), {("pad", "C502", "1")}))

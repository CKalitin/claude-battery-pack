#!/usr/bin/env python3
"""polish.py [rounds]: rip each Default signal net, reroute it alone (everything else hard, bends and vias dear), keep it only if
length + 2 mm/via + 0.4 mm/bend drops. Nets that then cause a DRC error go back to what they were. BMS_PCB / BMS_WORK (B26)."""
import json, os, subprocess, sys
os.environ.setdefault("NEGO_SMALL", "0"); os.environ.setdefault("NEGO_VIAC", "50"); os.environ.setdefault("NEGO_TURN", "10")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, nego, route as R
nego.is_soft = lambda t: False
MM = pcbnew.FromMM
def spec(t):
    if t.GetClass() == "PCB_VIA": return ("V", t.GetPosition().x, t.GetPosition().y, t.GetWidth(pcbnew.F_Cu), t.GetDrillValue())
    return ("T", t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetWidth(), t.GetLayer())
def make(b, net, s):
    if s[0] == "V":
        v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(s[1], s[2])); v.SetWidth(s[3]); v.SetDrill(s[4])
    else:
        v = pcbnew.PCB_TRACK(b); v.SetStart(pcbnew.VECTOR2I(s[1], s[2])); v.SetEnd(pcbnew.VECTOR2I(s[3], s[4])); v.SetWidth(s[5]); v.SetLayer(s[6])
    v.SetNet(net); b.Add(v)
def cost(sp): return sum(((s[1] - s[3]) ** 2 + (s[2] - s[4]) ** 2) ** .5 / 1e6 + .4 if s[0] == "T" else 2.0 for s in sp)
def drc_nets():
    J = os.path.join(R.WORK, "polish.json"); subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", J, R.PCB], capture_output=True); d = json.load(open(J))
    import re
    bad = set()
    for v in [x for x in d["violations"] if x["severity"] == "error" or x["type"] in ("connection_width", "track_dangling", "via_dangling")] + d["unconnected_items"]:
        for i in v["items"]: bad |= set(re.findall(r"\[(.*?)\]", i["description"]))
    return bad, len(d["unconnected_items"])
r = nego.Router(R.PCB); b = r.b
base, _ = drc_nets()
T = {}
for t in b.GetTracks():
    if t.GetNetClassName() == "Default" and t.GetNetname() != "GND" and "USB" not in t.GetNetname(): T.setdefault(t.GetNetname(), None)
orig = {}; won = {}
for rnd in range(int(sys.argv[1]) if len(sys.argv) > 1 else 1):
    order = sorted(T, key=lambda n: -cost([spec(t) for t in b.GetTracks() if t.GetNetname() == n]))
    gain = 0
    for n in order:
        net = b.FindNet(n); old = [t for t in b.GetTracks() if t.GetNetname() == n and not t.IsLocked()]
        if not old: continue
        so = [spec(t) for t in old]; orig.setdefault(n, so)
        for t in old: b.Delete(t)
        r.pc.clear()
        ok = r.route(net)
        if ok is not None: r.prune(net)
        new = [t for t in b.GetTracks() if t.GetNetname() == n and not t.IsLocked()]; sn = [spec(t) for t in new]
        if ok is None or cost(sn) > cost(so) - .3:
            for t in new: b.Delete(t)
            for s in so: make(b, net, s)
        else: gain += cost(so) - cost(sn); won[n] = 1; print(f"  {n}: {cost(so):.1f} -> {cost(sn):.1f}", flush=True)
    print(f"round {rnd}: gain {gain:.1f}", flush=True)
    R.fill(b); pcbnew.SaveBoard(R.PCB, b)
for _ in range(6):
    bad, op = drc_nets(); back = [n for n in bad - base if n in won]
    if not back: break
    print("restore", back)
    for n in back:
        net = b.FindNet(n); won.pop(n)
        for t in [t for t in b.GetTracks() if t.GetNetname() == n and not t.IsLocked()]: b.Delete(t)
        for s in orig[n]: make(b, net, s)
    R.fill(b); pcbnew.SaveBoard(R.PCB, b)
print("done", len(won), "nets improved; bad", sorted(drc_nets()[0] - base))

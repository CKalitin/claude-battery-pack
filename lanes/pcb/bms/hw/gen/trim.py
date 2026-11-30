#!/usr/bin/env python3
"""trim.py: shorten dangling track ends back to the last thing they touch (B26); bridge necked joints (connection_width) between two tracks. BMS_PCB/BMS_WORK"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, route as R
J = os.path.join(R.WORK, "trim.json"); MM = pcbnew.FromMM
b = pcbnew.LoadBoard(R.PCB)
subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", J, R.PCB], capture_output=True); d = json.load(open(J))
T = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
T.update({p.m_Uuid.AsString(): p for f in b.GetFootprints() for p in f.Pads()})
for v in d["violations"]:
    if v["type"] == "track_dangling":
        t = T.get(v["items"][0]["uuid"])
        if not t or t.GetClass() == "PCB_VIA": continue
        a, e = t.GetStart(), t.GetEnd(); L = math.hypot(e.x - a.x, e.y - a.y) or 1; hits = []
        cand = [o for o in b.GetTracks() if o.GetNetCode() == t.GetNetCode() and o is not t and o.m_Uuid != t.m_Uuid and o.IsOnLayer(t.GetLayer())]
        pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetCode() == t.GetNetCode() and p.IsOnLayer(t.GetLayer())]
        n = max(20, int(L / MM(.05)))
        for i in range(n + 1):
            q = pcbnew.VECTOR2I(int(a.x + (e.x - a.x) * i / n), int(a.y + (e.y - a.y) * i / n))
            if any(p.HitTest(q) for p in pads): hits.append(i / n)
        for o in cand:
            for q in ([o.GetPosition()] if o.GetClass() == "PCB_VIA" else [o.GetStart(), o.GetEnd()]):
                if t.HitTest(q): hits.append(max(0, min(1, ((q.x - a.x) * (e.x - a.x) + (q.y - a.y) * (e.y - a.y)) / L / L)))
            if o.GetClass() != "PCB_VIA":
                for k, q in ((0, a), (1, e)):
                    if o.HitTest(q): hits.append(k)
        lo, hi = (min(hits), max(hits)) if hits else (0, 0)
        if (hi - lo) * L < MM(.02): b.Delete(t); print("deleted", v["items"][0]["description"])
        else:
            P = lambda k: pcbnew.VECTOR2I(int(a.x + (e.x - a.x) * k), int(a.y + (e.y - a.y) * k))
            t.SetStart(P(lo)); t.SetEnd(P(hi)); print("trimmed", v["items"][0]["description"], round(lo, 2), round(hi, 2))
    elif v["type"] == "connection_width" and len(v["items"]) == 2:
        t, o = (T.get(i["uuid"]) for i in v["items"])
        if not t or not o: continue
        E = lambda x: [x.GetPosition()] if x.GetClass() in ("PCB_VIA", "PAD") else [x.GetStart(), x.GetEnd()]
        p, q = min(((p, q) for p in E(t) for q in E(o)), key=lambda z: (z[0].x - z[1].x) ** 2 + (z[0].y - z[1].y) ** 2)
        if (p - q).EuclideanNorm() > MM(1) or t.GetClass() == o.GetClass() == "PCB_VIA": continue
        n = pcbnew.PCB_TRACK(b); n.SetStart(p); n.SetEnd(q); w = [x.GetWidth() for x in (t, o) if x.GetClass() not in ("PCB_VIA", "PAD")]; n.SetWidth(max(MM(.2), min(w or [MM(.2)]))); n.SetLayer(t.GetLayer() if t.GetClass() not in ("PCB_VIA", "PAD") else o.GetLayer()); n.SetNet(t.GetNet()); b.Add(n)
        for x in (t, o):
            if x.GetClass() not in ("PCB_VIA", "PAD") and x.GetWidth() < MM(.2): x.SetWidth(MM(.2))
        print("bridged", v["items"][0]["description"][:50])
R.fill(b); pcbnew.SaveBoard(R.PCB, b)

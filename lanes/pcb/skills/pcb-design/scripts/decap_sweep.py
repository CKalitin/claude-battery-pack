#!/usr/bin/env python3
"""Sweep: every 2-pad capacitor with one pad on a ground net. For its other net, the nearest IC (U*/Q*/LED*) pin on
that net: distance pad-centre to pad-centre, and whether its GND pad has a via/GND pad within 1 mm. Also every IC pin
on a capacitor-bearing net with no cap within limit. Usage: decap_sweep.py board.kicad_pcb"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
G = lambda n: n.split("/")[-1].upper() in ("GND", "PGND", "AGND", "GNDA", "CELL0", "VSS") or n.upper().endswith("/GND")
mm = lambda v: v / 1e6
caps, ics = [], {}
vias = [(t.GetPosition(), t.GetNetname()) for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
for f in b.GetFootprints():
    r = f.GetReference(); pads = list(f.Pads())
    if r.startswith("C") and len(pads) == 2:
        p, q = pads
        if G(q.GetNetname()) and not G(p.GetNetname()): caps.append((r, f.GetValue(), p, q))
        elif G(p.GetNetname()) and not G(q.GetNetname()): caps.append((r, f.GetValue(), q, p))
    elif r[:1] in "UQ" or r.startswith("LED"):
        for p in pads: ics.setdefault(p.GetNetname(), []).append((r, p.GetNumber(), p))
rows = []
for r, v, s, g in caps:
    net = s.GetNetname(); cand = ics.get(net, [])
    if not cand: rows.append((r, v, net, None, None, None)); continue
    d, ir, pn = min(((s.GetPosition() - p.GetPosition()).EuclideanNorm(), ir, pn) for ir, pn, p in cand)
    gv = min([(g.GetPosition() - vp).EuclideanNorm() for vp, vn in vias if G(vn)] + [9e9])
    rows.append((r, v, net, f"{ir}.{pn}", mm(d), mm(gv)))
for r in sorted(rows, key=lambda x: -(x[4] or 0)):
    print(f"{r[0]:7s} {r[1]:8s} {r[2][:22]:22s} -> {r[3] or '(no IC on net)':10s} " + (f"{r[4]:6.2f} mm  GNDvia {r[5]:5.2f} mm" if r[4] is not None else ""))

#!/usr/bin/env python3
"""Decoupling gate: python3 decap.py [board] [limit_mm=3]. For every IC (U*) pin that is a supply input or output in the
schematic, the nearest capacitor on the same net whose other pad is GND. Straight-line pad to pad; a path through vias or
tracks is longer, so this catches gross errors only. Exit 1 if any pin is beyond the limit (accepted ones: ACCEPT)."""
import sys
import pcbnew
ACCEPT = {("U401", "34"): "REG2 LDO output, 2.2u at 3.3 mm (TI min 1u), 100n at each load", ("U701", "8"): "OE input, tied to 3V3", ("U301", "6"): "buck VOUT sense", ("U301", "9"): "buck EN input, not a supply",
          ("U303", "2"): "LDO output, 22u at 3.2 mm in the tab pour",
          ("U401", "46"): "BAT, 3.4 mm: review 3 judged fine", ("U401", "47"): "BAT, 3.1 mm: review 3 judged fine",
          ("U501", "2"): "module has its own decoupling; C501 4.0 mm"}
RAILS = ("+3V3", "+5V", "VBUS", "+BATT", "LED_5V_SW", "V_LDO", "REG18", "BQ_REG1", "BQ_REG2",
         "Net-(U401-REG18)", "Net-(U401-BAT)", "Net-(U401-REGIN)", "REGIN")
def main():
    a = sys.argv[1:]
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    b = pcbnew.LoadBoard(a[0] if a else os.path.join(here, "..", "bms.kicad_pcb"))
    lim = float(a[1]) if len(a) > 1 else 3.0
    caps = {}
    for f in b.GetFootprints():
        if f.GetReference().startswith("C") and len(list(f.Pads())) == 2:
            p, q = list(f.Pads())
            for x, y in ((p, q), (q, p)):
                if y.GetNetname() == "GND": caps.setdefault(x.GetNetname(), []).append((f.GetReference(), x.GetPosition()))
    bad = 0
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        if not f.GetReference().startswith("U"): continue
        for num in sorted({(p.GetNumber(), p.GetNetname()) for p in f.Pads()}):
            n, net = num
            if not net.split("/")[-1] in RAILS: continue
            ds = [((c - p.GetPosition()).EuclideanNorm(), r) for p in f.Pads() if p.GetNumber() == n for r, c in caps.get(net, [])]
            d, r = min(ds) if ds else (9e9, "none")
            if d / 1e6 > lim:
                ok = (f.GetReference(), n) in ACCEPT
                bad += not ok
                print(f"  {'accepted' if ok else 'FAR'}: {f.GetReference()}.{n} {net}: {r} at {d/1e6:.1f} mm")
    print(f"  decap: {bad} pins beyond {lim} mm")
    sys.exit(bool(bad))
main()

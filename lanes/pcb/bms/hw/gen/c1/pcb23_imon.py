#!/usr/bin/env python3
"""Rev C1 (PCB-23, LED telemetry): adds R1205 100k (ILM -> LED_IMON, at the eFuse) and C1206 10n
(LED_IMON -> GND, at ESP32 GPIO5), and nets U501 pad 5 = LED_IMON. Places only; nego.py routes the
two nets. Runs on the committed rev C1 board.  Usage: python3 c1/pcb23_imon.py"""
import os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, G)
import pcbnew, pcb_build as B
MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
b = pcbnew.LoadBoard(B.PCB)
comps, pinnet = B.export_netlist()
for n in sorted(set(pinnet.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b, n))
def newfp(ref, x, y, a):
    c = comps[ref]
    f = B.load_fp(c['footprint']); f.SetReference(ref); f.SetValue(c['value'])
    for k, v in c['fields'].items():
        if k not in ('Footprint', 'Reference', 'Value'): f.SetField(k, v)
    f.SetPath(pcbnew.KIID_PATH(c['sheet_tstamps'].rstrip('/') + '/' + c['tstamp']))
    f.Value().SetLayer(pcbnew.F_Fab); B.hide_fields(f)
    b.Add(f); f.SetOrientationDegrees(a); f.SetPosition(V(x, y))
    return f
PLACE = {'R1205': (200.3, 142.5, 0),       # above R1201 and its label: free F.Cu, 4 mm from the ILM pad
         'C1206': (220.83, 113.0, 90)}     # nearest free F.Cu spot (clear of silk) above U501 pad 5 (220.83, 118.95)
for r, (x, y, a) in PLACE.items():
    if not b.FindFootprintByReference(r): newfp(r, x, y, a)
for f in b.GetFootprints():
    r = f.GetReference()
    for q in f.Pads():
        n = pinnet.get((r, q.GetNumber()))
        if n and q.GetNetname() != n:
            print('net', r, q.GetNumber(), q.GetNetname(), '->', n); q.SetNet(b.FindNet(n))
for r in PLACE:
    t = b.FindFootprintByReference(r).Reference()
    t.SetTextSize(V(0.8, 0.8)); t.SetTextThickness(MM(0.15))
pcbnew.SaveBoard(B.PCB, b)
print('saved')

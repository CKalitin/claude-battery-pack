#!/usr/bin/env python3
"""Schematic vs PCB: same parts, same pin groups. exit 1 on any difference. /usr/bin/python3 led_sync.py"""
import os, subprocess, sys, tempfile, xml.etree.ElementTree as ET, pcbnew
H = os.path.dirname(os.path.abspath(__file__)); t = os.path.join(tempfile.mkdtemp(), "n.xml")
subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", t, os.path.join(H, "led.kicad_sch")], check=True, capture_output=True)
sch = {frozenset((n.get("ref"), n.get("pin")) for n in x.findall("node")) for x in ET.parse(t).getroot().iter("net")}; sch = {s for s in sch if len(s) > 1}
val = {c.get("ref"): c.find("value").text for c in ET.parse(t).getroot().iter("comp")}
b = pcbnew.LoadBoard(os.path.join(H, "led.kicad_pcb")); g, pv = {}, {}
for f in b.GetFootprints():
    if f.GetAttributes() & pcbnew.FP_BOARD_ONLY: continue
    pv[f.GetReference()] = f.GetValue()
    for p in f.Pads():
        if p.GetNumber() and p.GetNetname(): g.setdefault(p.GetNetname(), set()).add((f.GetReference(), p.GetNumber()))
pcb = {frozenset(s) for s in g.values() if len(s) > 1}
bad = [len(sch - pcb), len(pcb - sch), [r for r in set(val) ^ set(pv)][:5], [r for r in val if r in pv and val[r] != pv[r]][:5]]
print("nets sch/pcb", len(sch), len(pcb), "only-sch", bad[0], "only-pcb", bad[1], "parts differ", bad[2], "values differ", bad[3]); sys.exit(any(bad))

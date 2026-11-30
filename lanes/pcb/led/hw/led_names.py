#!/usr/bin/env python3
"""Carry schematic net names and part fields to the board, so KiCad's parity check is clean. /usr/bin/python3 led_names.py"""
import os, subprocess, tempfile, xml.etree.ElementTree as ET, pcbnew
H = os.path.dirname(os.path.abspath(__file__)); t = os.path.join(tempfile.mkdtemp(), "n.xml"); f = os.path.join(H, "led.kicad_pcb")
subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", t, os.path.join(H, "led.kicad_sch")], check=True, capture_output=True); r = ET.parse(t).getroot()
b = pcbnew.LoadBoard(f); pads = {(q.GetReference(), p.GetNumber()): p for q in b.GetFootprints() for p in q.Pads()}; n = 0
for x in r.iter("net"):
    nodes = [(k.get("ref"), k.get("pin")) for k in x.findall("node")]; nm = x.get("name"); cur = {pads[k].GetNetname() for k in nodes if k in pads}
    if len(cur) != 1: print("skip", nm, cur); continue
    c = cur.pop()
    if c and c != nm:
        i = b.FindNet(c); i.SetNetname(nm); n += 1
for c in r.iter("comp"):
    q = b.FindFootprintByReference(c.get("ref"))
    for x in c.iter("field"):
        if x.get("name") in ("MPN", "Manufacturer") and x.text: q.SetField(x.get("name"), x.text); q.GetFieldByName(x.get("name")).SetVisible(False)
    pth = c.find("sheetpath").get("tstamps").rstrip("/") + "/" + c.find("tstamps").text; q.SetPath(pcbnew.KIID_PATH(pth))
pcbnew.SaveBoard(f, b); print("renamed", n)

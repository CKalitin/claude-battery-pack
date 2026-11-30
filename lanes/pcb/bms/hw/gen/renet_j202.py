#!/usr/bin/env python3
"""J202 pin map change (Chris 2026-11-30): python3 renet_j202.py BOARD
Gives J202's pads the new nets and deletes the tracks of the five shunt signals. Nothing else is touched.
Then fr_complete.py routes those nets only."""
import sys
import pcbnew
MAP = {"2": None, "3": "/SH_MISO_5V", "4": "/SH_SCK_5V", "6": "/SH_NSS_5V", "7": "/SH_MOSI_5V", "8": "/SH_OC_5V"}
path = sys.argv[1]
b = pcbnew.LoadBoard(path)
nc = b.FindNet("unconnected-(J202-Pin_8-Pad8)")
new = pcbnew.NETINFO_ITEM(b, "unconnected-(J202-Pin_2-Pad2)")
b.Add(new)
for p in b.FindFootprintByReference("J202").Pads():
    if p.GetNumber() in MAP:
        n = MAP[p.GetNumber()]
        p.SetNet(b.FindNet(n) if n else new)
        p.SetPinFunction(f"Pin_{p.GetNumber()}")
nets = {n for n in MAP.values() if n}
kill = [t for t in b.GetTracks() if t.GetNetname() in nets]
for t in kill:
    b.Delete(t)
pcbnew.SaveBoard(path, b)
print(f"{path}: {len(kill)} tracks/vias removed")

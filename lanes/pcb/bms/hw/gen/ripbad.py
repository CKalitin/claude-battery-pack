#!/usr/bin/env python3
"""ripbad.py: delete unlocked tracks/vias that DRC flags (clearance, short, hole, mask bridge) or that sit in pads, and what then dangles. BMS_PCB/BMS_WORK"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route as R
J = os.path.join(R.WORK, "rb.json"); HERE = os.path.dirname(os.path.abspath(__file__))
DEL = """import sys,json;sys.path.insert(0,%r)
import pcbnew,route as R,viapad
b=pcbnew.LoadBoard(R.PCB);ids=set(json.load(open(sys.argv[1])))
if sys.argv[2]=='1': ids|={x[0].m_Uuid.AsString() for x in viapad.in_pad_vias(b)}
L=[t for t in b.GetTracks() if t.m_Uuid.AsString() in ids]
print('@@',len(L)); [b.Delete(t) for t in L]; R.fill(b); pcbnew.SaveBoard(R.PCB,b)""" % HERE
for it in range(12):
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", J, R.PCB], capture_output=True); d = json.load(open(J))
    ids = [i["uuid"] for v in d["violations"] if v["type"] in ("clearance", "shorting_items", "hole_clearance", "solder_mask_bridge", "tracks_crossing", "hole_to_hole", "track_dangling", "via_dangling") for i in v["items"] if i["description"].startswith(("Track", "Via"))]
    json.dump(ids, open(J + ".ids", "w")); first = it == 0
    print("flagged", len(set(ids)), "open", len(d["unconnected_items"]))
    if not ids and not first: break
    subprocess.run([sys.executable, "-c", DEL, J + ".ids", "1" if it < 2 else "0"], capture_output=True)

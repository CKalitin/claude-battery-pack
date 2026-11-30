#!/usr/bin/env python3
"""Grow 0.5/0.2 mm vias back to 0.6/0.3 wherever DRC and the via-in-pad gate stay clean: python3 upsize.py
(nego.py routes with small vias; keep them only where the space needs it). Also strips dangling items."""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route as R
OUT = os.path.join(R.WORK, "upsize.json")
def stage(code, *a): return subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0,%r)\nimport pcbnew, viapad, json, route as R\n" % os.path.dirname(os.path.abspath(__file__)) + code, *a], capture_output=True, text=True).stdout
def drc():
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", OUT, R.PCB], capture_output=True)
    return json.load(open(OUT))
LIST = "b=pcbnew.LoadBoard(R.PCB); print('@@'+json.dumps([t.m_Uuid.AsString() for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetDrillValue()<pcbnew.FromMM(.25)]))"
SET = """
ids=set(json.load(open(sys.argv[1]))); D,H=float(sys.argv[2]),float(sys.argv[3]); b=pcbnew.LoadBoard(R.PCB)
for t in b.GetTracks():
    if t.m_Uuid.AsString() in ids: t.SetWidth(pcbnew.FromMM(D)); t.SetDrill(pcbnew.FromMM(H))
R.fill(b); pcbnew.SaveBoard(R.PCB,b)
print('@@'+json.dumps([x[0].m_Uuid.AsString() for x in viapad.in_pad_vias(b)]))"""
DEL = "ids=set(json.load(open(sys.argv[1]))); b=pcbnew.LoadBoard(R.PCB); [b.Delete(t) for t in list(b.GetTracks()) if t.m_Uuid.AsString() in ids]; R.fill(b); pcbnew.SaveBoard(R.PCB,b)"
def js(s): return json.loads([l for l in s.splitlines() if l.startswith("@@")][0][2:])
def put(x): json.dump(sorted(x), open(OUT + ".ids", "w")); return OUT + ".ids"
for _ in range(15):
    d = drc()
    dang = {i["uuid"] for v in d["violations"] if v["type"] in ("track_dangling", "via_dangling") for i in v["items"]}
    if not dang: break
    u0 = len(d["unconnected_items"]); shutil.copy(R.PCB, OUT + ".bak")
    print("strip", len(dang)); stage(DEL, put(dang))
    if len(drc()["unconnected_items"]) > u0:
        shutil.copy(OUT + ".bak", R.PCB); print("strip opened a net: undone"); break
small = set(js(stage(LIST))); print("small", len(small))
bad = set(js(stage(SET, put(small), "0.6", "0.3")))
for _ in range(10):
    d = drc()
    off = {i["uuid"] for v in d["violations"] if v["severity"] == "error" or v["type"] == "hole_to_hole" for i in v["items"]} & small
    off |= bad & small
    if not off: break
    bad = set(js(stage(SET, put(off), "0.5", "0.2"))); small -= off
print("upsized", len(small))

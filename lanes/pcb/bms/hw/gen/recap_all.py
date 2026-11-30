#!/usr/bin/env python3
"""Drives recap.py + nego.py + finish.py per cap with accept/revert (BMS_PCB / BMS_WORK set)."""
import json, os, shutil, subprocess, sys
import padclear as C
JOBS = [("C701", "U701", "1"), ("C702", "U701", "14"), ("C1002", "U1002", "5"), ("C415", "U402", "5"), ("C802", "U801", "5"),
        ("C1205", "U1202", "5"), ("C310", "U303", "3"), ("C311", "U303", "2")]
if len(sys.argv) > 1: JOBS = [tuple(a.split(",")) for a in sys.argv[1:]]          # CAP,REF,PIN ...
BEST = os.path.join(C.WORK, "recap-best.kicad_pcb")
def fin():
    env = dict(os.environ); env.pop("FINISH_ROUND", None)
    try: subprocess.run([sys.executable, os.path.join(C.HERE, "finish.py")], capture_output=True, env=env, timeout=300)
    except subprocess.TimeoutExpired: pass
shutil.copy(C.PCB, BEST); w0 = C.drc()[2]; p0 = len(C.inpad()); print("start", C.drc(), "in pads", p0, flush=True)
for cap, u, n in JOBS:
    for k in range(8):
        shutil.copy(BEST, C.PCB)
        r = subprocess.run([sys.executable, os.path.join(C.HERE, "recap.py"), cap, u, n, str(k)], capture_output=True, text=True, timeout=600)
        info = " ".join(l.strip() for l in r.stdout.splitlines() if "spot" in l)
        if r.returncode: print(f"  {cap}: exit {r.returncode} {info} {r.stderr.strip()[-200:]}", flush=True); break
        if C.drc()[1]:
            C.reroute()
            if C.drc()[1]: fin()
        e, o, w = C.drc(); p = len(C.inpad())
        good = e == 0 and o == 0 and w <= w0 and p <= p0
        print(f"  {info}: drc {e}/{o}/{w} in pads {p} -> {'KEEP' if good else 'revert'}", flush=True)
        if good: shutil.copy(C.PCB, BEST); p0 = p; break
shutil.copy(BEST, C.PCB); print("end", C.drc(), "in pads", p0, flush=True)

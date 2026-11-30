#!/usr/bin/env python3
"""Clear in-pad vias one at a time, transactionally: python3 padclear.py   (honours BMS_PCB / BMS_WORK)

For each in-pad via, spot.py tries up to 6 spots (least rip-up first); nego.py re-routes what was ripped.
Accept only if DRC errors = 0, unconnected = 0, connection_width warnings do not grow, in-pad count drops.
Each step is its own process (pcbnew Remove + LoadBoard segfaults).
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PCB, WORK = os.environ["BMS_PCB"], os.environ["BMS_WORK"]
BEST = os.path.join(WORK, "padclear-best.kicad_pcb")

STATE = r'''
import sys; sys.path.insert(0, %(here)r)
import pcbnew, viapad, route as R, json
b = pcbnew.LoadBoard(R.PCB)
print("@@" + json.dumps([[p.GetParentFootprint().GetReference(), p.GetNumber(), v.GetNetname()] for v, p in (x[:2] for x in viapad.in_pad_vias(b))]))
''' % {"here": HERE}


def py(code, *args, timeout=400):
    try:
        return subprocess.run([sys.executable, "-c", code, *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 99, "", "timeout")


def inpad():
    r = py(STATE)
    return json.loads([l for l in r.stdout.splitlines() if l.startswith("@@")][0][2:])


def drc():
    out = os.path.join(WORK, "padclear-drc.json")
    if os.path.exists(out):
        os.remove(out)
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", out, PCB], capture_output=True)
    d = json.load(open(out))
    return (sum(v["severity"] == "error" for v in d["violations"]), len(d["unconnected_items"]),
            sum(v["type"] == "connection_width" for v in d["violations"]))


def reroute():
    """nego.py (negotiated rip-up): dear crossings first, then cheaper ones."""
    snap = PCB + ".snap"
    shutil.copy(PCB, snap)
    for sc, mr in (("150", "25"), ("50", "45")):
        shutil.copy(snap, PCB)
        env = dict(os.environ, NEGO_SOFTC=sc, NEGO_MAXRIP=mr)
        try:
            if subprocess.run([sys.executable, os.path.join(HERE, "nego.py")], capture_output=True, env=env, timeout=240).returncode == 0:
                return True
        except subprocess.TimeoutExpired:
            pass
    return False


def main():
    shutil.copy(PCB, BEST)
    best, (e0, u0, w0) = inpad(), drc()
    print(f"start: {len(best)} in pads, drc {e0}/{u0}/{w0}", flush=True)
    if e0 or u0:
        sys.exit("start from a clean board")
    for rnd in (1, 2):
        before = len(best)
        for ref, num, net in list(best):
            if [ref, num, net] not in best:
                continue
            for k in range(6):
                shutil.copy(BEST, PCB)
                r = subprocess.run([sys.executable, os.path.join(HERE, "spot.py"), ref, num, str(k)], capture_output=True, text=True, timeout=300)
                info = " ".join(l.strip() for l in r.stdout.splitlines() if "spot" in l)
                if r.returncode:
                    print(f"  {ref}.{num} k={k}: exit {r.returncode} {info} {r.stderr.strip()[-160:]}", flush=True)
                    break
                ok = True
                e, u, w = drc()
                if u:
                    ok = reroute()
                    if ok:
                        e, u, w = drc()
                now = inpad()
                good = ok and e == 0 and u == 0 and w <= w0 and len(now) < len(best)
                print(f"  {ref}.{num} {net} {info}: in pads {len(now)}, drc {e}/{u}/{w} -> {'KEEP' if good else 'revert'}", flush=True)
                if good:
                    shutil.copy(PCB, BEST); best = now
                    break
        if len(best) == before:
            break
    shutil.copy(BEST, PCB)
    print(f"end: {len(best)} in pads: {best}", flush=True)


if __name__ == "__main__":
    main()

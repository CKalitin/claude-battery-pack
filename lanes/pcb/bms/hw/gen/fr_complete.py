#!/usr/bin/env python3
"""Incremental Freerouting: python3 fr_complete.py [NET ...]   (rule: re-route only what changed)

Routes only the connections that are open on the board (or the named nets) and keeps every other
track exactly as it is:
1. export: copy the board, lock every track and via (fixed in the DSN), drop the outer GND pours,
   inject (via_at_smd off), Freerouting with fanout off;
2. collect (fresh process): import the session into the COPY and take only the target nets' wires.
   The session holds only what Freerouting routed, so importing it into the real board would wipe
   the existing tracks (that lost 329 connections once, 2026-11-29);
3. apply (fresh process): add those wires to the real board, refill, DRC + via-in-pad gate.
Run dogbone.py after it if the gate reports vias in pads.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import route as R  # noqa: E402

TMP = os.path.join(R.WORK, "frc.kicad_pcb")
DSN = os.path.join(R.WORK, "frc.dsn")
SES = os.path.join(R.WORK, "frc.ses")
WIRES = os.path.join(R.WORK, "frc-wires.json")
NETS = os.path.join(R.WORK, "frc-nets.json")


def targets(argv):
    if argv:
        return argv
    out = os.path.join(R.WORK, "frc-drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", out, R.PCB], capture_output=True)
    d = json.load(open(out))
    nets = set()
    for u in d.get("unconnected_items", []):
        for it in u["items"]:
            s = it["description"]
            if "[" in s:
                nets.add(s[s.index("[") + 1:s.index("]")])
    return sorted(nets)


def export(nets):
    shutil.copy(R.PCB, TMP)
    b = pcbnew.LoadBoard(TMP)
    for t in b.GetTracks():
        t.SetLocked(True)
    for z in list(b.Zones()):
        if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu):
            b.Remove(z)
    ok = pcbnew.ExportSpecctraDSN(b, DSN)
    txt = open(DSN).read().replace("(structure", "(structure\n    (control\n      (via_at_smd off)\n    )", 1)
    open(DSN, "w").write(txt)
    print(f"  DSN export: {ok}; {len(nets)} target nets")


def collect(nets):
    b = pcbnew.LoadBoard(TMP)
    pcbnew.ImportSpecctraSES(b, SES)
    out = []
    for t in b.GetTracks():
        if t.GetNetname() not in nets:
            continue
        if t.GetClass() == "PCB_VIA":
            out.append(["via", t.GetNetname(), t.GetPosition().x, t.GetPosition().y,
                        t.GetWidth(pcbnew.F_Cu), t.GetDrillValue()])
        else:
            out.append(["trk", t.GetNetname(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y,
                        t.GetWidth(), t.GetLayer()])
    json.dump(out, open(WIRES, "w"))
    print(f"  session: {len(out)} tracks/vias on the target nets")


def apply():
    b = pcbnew.LoadBoard(R.PCB)
    have = set()
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            have.add((t.GetNetname(), t.GetPosition().x, t.GetPosition().y))
        else:
            have.add((t.GetNetname(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))
            have.add((t.GetNetname(), t.GetEnd().x, t.GetEnd().y, t.GetStart().x, t.GetStart().y))
    n = 0
    for it in json.load(open(WIRES)):
        net = b.FindNet(it[1])
        if it[0] == "via":
            if (it[1], it[2], it[3]) in have:
                continue
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(it[2], it[3]))
            v.SetWidth(it[4])
            v.SetDrill(it[5])
            v.SetNet(net)
            b.Add(v)
        else:
            if (it[1], it[2], it[3], it[4], it[5]) in have:
                continue
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(it[2], it[3]))
            t.SetEnd(pcbnew.VECTOR2I(it[4], it[5]))
            t.SetWidth(it[6])
            t.SetLayer(it[7])
            t.SetNet(net)
            b.Add(t)
        n += 1
    R.fill(b)
    pcbnew.SaveBoard(R.PCB, b)
    print(f"  added {n} new tracks/vias")


def main():
    stage = os.environ.get("FRC_STAGE", "export")
    if stage == "export":
        nets = targets(sys.argv[1:])
        json.dump(nets, open(NETS, "w"))
        if not nets:
            print("  nothing open")
            return
        export(nets)
        if os.path.exists(SES):
            os.remove(SES)
        with open(os.path.join(R.WORK, "frc.log"), "w") as f:
            subprocess.run(["heavy-run", R.FR, "-Xmx2g", "-de", DSN, "-do", SES, "--router.autorouter.max_passes=20",
                            "--router.fanout.enabled=false", "--router.optimizer.max_passes=1",
                            "--router.max_threads=4"], stdout=f, stderr=subprocess.STDOUT)
        if not os.path.exists(SES):
            sys.exit("  freerouting produced no session; see frc.log")
        stage = "collect"
    nets = set(json.load(open(NETS)))
    if stage == "collect":
        sys.stdout.flush()
        os.environ["FRC_STAGE"] = "collect-run"
        os.execv(sys.executable, [sys.executable, __file__])   # fresh process: pcbnew dislikes Remove + LoadBoard
    if stage == "collect-run":
        collect(nets)
        sys.stdout.flush()
        os.environ["FRC_STAGE"] = "apply"
        os.execv(sys.executable, [sys.executable, __file__])
    apply()
    R.drc()


if __name__ == "__main__":
    main()

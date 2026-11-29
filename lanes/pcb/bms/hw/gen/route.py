#!/usr/bin/env python3
"""Route bms.kicad_pcb: planes, Freerouting, outer GND pours, zone fill, DRC.

  In1.Cu = GND plane (solid), In2.Cu = +BATT plane (the 5.2 A coil path J3 -> J4 and every B+
  tap), F.Cu / B.Cu = signals + GND pour (added after routing).
Freerouting (2.6.0 CLI, ~/tools/freerouting) routes everything else from a Specctra DSN; its
session is imported back. Then kicad-cli DRC writes drc.json.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.abspath(os.path.join(HERE, ".."))
PCB = os.path.join(HW, "bms.kicad_pcb")
FR = os.path.expanduser("~/tools/freerouting/freerouting-cli")
MM = pcbnew.FromMM
WORK = os.path.join(HW, "route-work")


def board_rect(board):
    bb = board.GetBoardEdgesBoundingBox()
    return bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()


def add_zone(board, netname, layer, prio=0, clearance=0.3, min_w=0.25, thermal=True):
    x0, y0, x1, y1 = board_rect(board)
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(board.FindNet(netname))
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(MM(clearance))
    z.SetMinThickness(MM(min_w))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ol.Append(x, y)
    board.Add(z)
    return z


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def strip(board, keep_zones=False):
    for t in list(board.GetTracks()):
        board.Remove(t)
    if not keep_zones:
        for z in list(board.Zones()):
            if not z.GetIsRuleArea():
                board.Remove(z)


# Locked escape stubs routed before Freerouting (it cannot neck down or ignore a clearance
# that the land pattern itself breaks): (ref, pad, end dx, end dy from the pad centre, width) mm.
#  Q801-4: the gate pad sits 0.21 mm from source pad 3 (GV14_MID, COIL 0.5 mm class) inside
#          Infineon's PG-TSDSON-8 FL pattern, so no track can leave it under the COIL clearance;
#          1.6 mm straight out of the package, then Freerouting takes over 0.8 mm clear.
#  U701-14: +5V (PWR_2A, 0.8 mm) into a 0.65 mm-pitch TSSOP pin; 0.4 mm neck 1.5 mm long.
PREROUTE = [("U701", "14", 1.55, 0.0, 0.4)]   # Q801-4: finish.py (net-pair rule) instead


def preroute(board):
    for ref, num, dx, dy, w in PREROUTE:
        fp = board.FindFootprintByReference(ref)
        pad = next(p for p in fp.Pads() if p.GetNumber() == num)
        t = pcbnew.PCB_TRACK(board)
        a = pad.GetPosition()
        t.SetStart(a)
        t.SetEnd(pcbnew.VECTOR2I(a.x + MM(dx), a.y + MM(dy)))
        t.SetWidth(MM(w))
        t.SetLayer(pcbnew.F_Cu)
        t.SetNet(pad.GetNet())
        t.SetLocked(True)
        board.Add(t)


def main():
    passes = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    os.makedirs(WORK, exist_ok=True)
    board = pcbnew.LoadBoard(PCB)
    strip(board)
    preroute(board)
    add_zone(board, "GND", pcbnew.In1_Cu)
    add_zone(board, "+BATT", pcbnew.In2_Cu)
    fill(board)
    dsn = os.path.join(WORK, "bms.dsn")
    ses = os.path.join(WORK, "bms.ses")
    if os.path.exists(ses):
        os.remove(ses)
    ok = pcbnew.ExportSpecctraDSN(board, dsn)
    print("  DSN export:", ok)
    log = os.path.join(WORK, "freerouting.log")
    with open(log, "w") as f:
        subprocess.run([FR, "-de", dsn, "-do", ses, "-mp", str(passes),
                        "--router.optimizer.max_passes=4", "--router.max_threads=6"],
                       stdout=f, stderr=subprocess.STDOUT, timeout=7200)
    if not os.path.exists(ses):
        print("  freerouting produced no session; see", log)
        sys.exit(1)
    ok = pcbnew.ImportSpecctraSES(board, ses)
    print("  SES import:", ok)
    add_zone(board, "GND", pcbnew.F_Cu, prio=0, thermal=False)
    add_zone(board, "GND", pcbnew.B_Cu, prio=0, thermal=False)
    fill(board)
    pcbnew.SaveBoard(PCB, board)
    drc()


def drc():
    out = os.path.join(WORK, "drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--schematic-parity",
                    "--severity-all", "-o", out, PCB], capture_output=True)
    d = json.load(open(out))
    from collections import Counter
    v = Counter((x["severity"], x["type"]) for x in d.get("violations", []))
    u = len(d.get("unconnected_items", []))
    p = Counter(x["type"] for x in d.get("schematic_parity", []))
    print(f"  DRC: {sum(n for (s, _), n in v.items() if s == 'error')} errors, "
          f"{sum(n for (s, _), n in v.items() if s == 'warning')} warnings, {u} unconnected, "
          f"parity {sum(p.values())}")
    for (sev, typ), n in sorted(v.items()):
        print(f"    {n:4d} {sev:8s} {typ}")
    for typ, n in p.items():
        print(f"    {n:4d} parity   {typ}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "drc":
        drc()
    else:
        main()

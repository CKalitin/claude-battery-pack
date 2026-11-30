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
PCB = os.environ.get("BMS_PCB", os.path.join(HW, "bms.kicad_pcb"))   # override: experiments on a copy
FR = os.path.expanduser("~/tools/freerouting/freerouting-cli")
MM = pcbnew.FromMM
WORK = os.environ.get("BMS_WORK", os.path.join(HW, "route-work"))


def board_rect(board):
    bb = board.GetBoardEdgesBoundingBox()
    return bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()


def add_zone(board, netname, layer, prio=0, clearance=0.3, min_w=0.25, thermal=True, inset=0.0):
    x0, y0, x1, y1 = board_rect(board)
    x0, y0, x1, y1 = x0 + MM(inset), y0 + MM(inset), x1 - MM(inset), y1 - MM(inset)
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


# Locked copper placed before Freerouting (it keeps it and routes around it).
# PRETRACKS: (ref A, pad A, (dx, dy) from pad A's centre, ref B, pad B, (dx, dy), width mm, layer)
# PREVIAS:   (ref, pad, dx, dy): a via of the pad's net, class via size, at pad centre + (dx, dy)
PRETRACKS = [
    # LMR60430 PGND (layout review M2, TI SNAS875E 8.4.1.1): solid copper from the PGND bar to the
    # HF input cap C301 and on to the bulk input caps C302/C303
    ("C301", "2", (0, 0), "U301", "2", (-0.8, 0), 0.45, "F"),
    ("C302", "2", (0, 0), "C301", "2", (0, 0), 0.6, "F"),
    ("C303", "2", (0, 0), "C302", "2", (0, 0), 0.6, "F"),
    # LMR60430 VIN: HF input cap C301 straight to VIN on F.Cu (re-review M1, TI SNAS875E 8.4.1 / Fig. 8-38)
    ("C301", "1", (0, 0), "U301", "1", (0, 0), 0.5, "F"),
]
PREVIAS = [
    # PGND: right end of the bar (beside GND pin 7), at C301-GND and under C302/C303 GND
    ("U301", "2", 1.85, -0.2), ("C301", "2", 0.0, 0.92), ("C302", "2", 0.0, 1.22), ("C303", "2", 0.0, 1.22),
    # output caps' GND straight into In1
    ("C305", "2", 0.0, -1.33), ("C306", "2", 0.0, -1.33),
    # spark gap GND side: two vias straight into In1 (layout review M3)
    ("SG1301", "2", -0.45, -0.95), ("SG1301", "2", 0.45, -0.95),
    # Q802 source (rot 180, source row on top): 5.2 A coil current to GND through 4 vias (layout review m1)
    ("Q802", "1", 0.0, -1.1), ("Q802", "3", 0.0, -1.1), ("Q802", "2", 0.0, -1.9), ("Q802", "1", 0.6, -1.9),
]


# PREPATHS: locked polylines, each point (ref, pad, dx, dy) from that pad's centre; (width mm, layer, points).
# CHG_RLY_X (RLY_X, 1.25 mm): Freerouting fills the space this route needs before it reaches it, so
# it goes in first: J206.3 (far row) round the right end of J206, into Q1001's drain from above,
# and a branch to R1005's X pad (path found by finish.py/ripup.py on routing pass 3).
PREPATHS = [
    (0.4, "F", [("J206", "3", 0.6, 1.5), ("J206", "3", 2.95, 3.85), ("J206", "3", 2.95, 7.4), ("Q1001", "3", 1.1, -1.0), ("Q1001", "3", 0.2, -0.1)]),
    (0.4, "F", [("Q1001", "3", 0.2, -0.1), ("R1005", "1", -1.2, -0.3), ("R1005", "1", 0.0, -0.3)]),
]


def _pad(board, ref, num):
    return next(p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == num)


def add_pretrack(board, entry):
    ra, pa, (adx, ady), rb, pb, (bdx, bdy), w, lay = entry
    A, B = _pad(board, ra, pa), _pad(board, rb, pb)
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pcbnew.VECTOR2I(A.GetPosition().x + MM(adx), A.GetPosition().y + MM(ady)))
    t.SetEnd(pcbnew.VECTOR2I(B.GetPosition().x + MM(bdx), B.GetPosition().y + MM(bdy)))
    t.SetWidth(MM(w))
    t.SetLayer(pcbnew.F_Cu if lay == "F" else pcbnew.B_Cu)
    t.SetNet(A.GetNet())
    t.SetLocked(True)
    board.Add(t)


def preroute(board):
    for entry in PRETRACKS:
        add_pretrack(board, entry)
    for w, lay, pts in PREPATHS:
        xy = [(_pad(board, r, n).GetPosition().x + MM(dx), _pad(board, r, n).GetPosition().y + MM(dy))
              for r, n, dx, dy in pts]
        net = _pad(board, pts[0][0], pts[0][1]).GetNet()
        for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(int(x0), int(y0)))
            t.SetEnd(pcbnew.VECTOR2I(int(x1), int(y1)))
            t.SetWidth(MM(w))
            t.SetLayer(pcbnew.F_Cu if lay == "F" else pcbnew.B_Cu)
            t.SetNet(net)
            t.SetLocked(True)
            board.Add(t)
    try:
        import floor as FL                          # bus lanes (B26): locked, parallel, B.Cu
        for k, (nm, xa, xb) in enumerate(FL.BUS):
            t = pcbnew.PCB_TRACK(board); y = 100 + FL.BUS_Y + k * FL.BUS_P
            t.SetStart(pcbnew.VECTOR2I(MM(100 + xa), MM(y))); t.SetEnd(pcbnew.VECTOR2I(MM(100 + xb), MM(y)))
            t.SetWidth(MM(0.2)); t.SetLayer(pcbnew.B_Cu); t.SetNet(board.FindNet(nm)); t.SetLocked(True); board.Add(t)
        LY = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}; V = lambda x, y: pcbnew.VECTOR2I(MM(100 + x), MM(100 + y))
        for nm, w, l, pts in FL.PRE:
            for p0, p1 in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board); t.SetStart(V(*p0)); t.SetEnd(V(*p1)); t.SetWidth(MM(w)); t.SetLayer(LY[l]); t.SetNet(board.FindNet(nm)); t.SetLocked(True); board.Add(t)
        for c, ic, pin, w in FL.CAPS:
            q = _pad(board, ic, pin); p = [x for x in board.FindFootprintByReference(c).Pads() if x.GetNetCode() == q.GetNetCode()][0]
            t = pcbnew.PCB_TRACK(board); t.SetStart(p.GetPosition()); t.SetEnd(q.GetPosition()); t.SetWidth(MM(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(q.GetNet()); t.SetLocked(True); board.Add(t)
        for nm, x, y in FL.PREV:
            v = pcbnew.PCB_VIA(board); v.SetPosition(V(x, y)); v.SetWidth(MM(.8)); v.SetDrill(MM(.4)); v.SetNet(board.FindNet(nm)); v.SetLocked(True); board.Add(v)
        for nm, l, pts in FL.ZONES:
            z = pcbnew.ZONE(board); z.SetLayer(LY[l]); z.SetNet(board.FindNet(nm)); z.SetAssignedPriority(5); z.SetLocalClearance(MM(.25)); z.SetMinThickness(MM(.25))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); o = z.Outline(); o.NewOutline()
            for q in pts: o.Append(MM(100 + q[0]), MM(100 + q[1]))
            board.Add(z)
    except ImportError:
        pass
    sys.path.insert(0, HERE)
    import placement as P
    for ref, num, dx, dy in PREVIAS:
        p = _pad(board, ref, num)
        _w, _c, vd, vh = P.NETCLASSES.get(p.GetNetClassName(), (0.2, 0.2, 0.6, 0.3))
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(p.GetPosition().x + MM(dx), p.GetPosition().y + MM(dy)))
        v.SetWidth(MM(vd))
        v.SetDrill(MM(vh))
        v.SetNet(p.GetNet())
        v.SetLocked(True)
        board.Add(v)
    # every GND / +BATT SMD pad gets its own via beside the pad (fanout.py; layout re-review B1)
    import fanout
    fanout.fanout(board)


def main():
    passes = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    os.makedirs(WORK, exist_ok=True)
    board = pcbnew.LoadBoard(PCB)
    strip(board)
    preroute(board)
    add_zone(board, "GND", pcbnew.In1_Cu, min_w=0.4)
    import floor as FL
    for nm, pts in (("+BATT", FL.BATT_AREA), ("GND", FL.GND_AREA)):     # In2 split (B27)
        z = add_zone(board, nm, pcbnew.In2_Cu, min_w=0.4); o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
        for x, y in pts:
            x, y = min(max(x, .6), FL.W - 1), min(max(y, .6), FL.H - 1); o.Append(MM(100 + x), MM(100 + y))
    if os.environ.get("BMS_PREP"):                 # hand copper only: check it before any autoroute
        fill(board); pcbnew.SaveBoard(PCB, board); drc(); return
    fill(board)
    dsn = os.path.join(WORK, "bms.dsn")
    ses = os.path.join(WORK, "bms.ses")
    if os.path.exists(ses):
        os.remove(ses)
    ok = pcbnew.ExportSpecctraDSN(board, dsn)
    print("  DSN export:", ok)
    # KiCad writes no (control) scope, and Freerouting then allows vias at SMD pins: ~200 vias landed
    # in pads (layout re-review B1). Freerouting reads (structure (control (via_at_smd off))).
    txt = open(dsn).read()
    assert "(structure" in txt and "via_at_smd" not in txt
    txt = txt.replace("(structure", "(structure\n    (control\n      (via_at_smd off)\n    )", 1)
    open(dsn, "w").write(txt)
    log = os.path.join(WORK, "freerouting.log")
    with open(log, "w") as f:
        # fanout off: plane pads are fanned out by fanout.py; Freerouting's own fanout put vias in pads
        subprocess.run(["heavy-run", FR, "-Xmx2g", "-de", dsn, "-do", ses, "--router.autorouter.max_passes=" + str(passes),
                        "--router.fanout.enabled=false",
                        "--router.optimizer.max_passes=2", "--router.max_threads=4"],
                       stdout=f, stderr=subprocess.STDOUT)   # no timeout: heavy-run may queue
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
    r = subprocess.run([sys.executable, os.path.join(HERE, "viapad.py"), PCB], capture_output=True, text=True)
    print([l for l in r.stdout.splitlines() if "via-in-pad:" in l][-1].split(";")[0])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "drc":
        drc()
    else:
        main()

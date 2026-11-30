#!/usr/bin/env python3
"""Build bms.kicad_pcb from the schematic: python3 pcb_build.py [--keep-routing]

1. kicad-cli exports the schematic netlist (the schematic is the only source of truth).
2. Every component's footprint is loaded from its library, given its reference, value,
   MPN fields and the schematic link (KIID path, so KiCad's "Update PCB from schematic"
   recognises every part later), and every pad gets its net.
3. Placement comes from placement.py (ref -> x, y, rotation in mm on the board, origin at the
   board's lower-left... see placement.py), the outline and mounting holes from BOARD in
   placement.py.
4. Stack-up, design rules and net classes are set here (PCBWay / NextPCB 4-layer standard).
Routing is done afterwards by route.py; with --keep-routing the existing tracks/zones of
bms.kicad_pcb are carried over for parts whose position did not change.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.abspath(os.path.join(HERE, ".."))
SCH = os.path.join(HW, "bms.kicad_sch")
PCB = os.path.join(HW, "bms.kicad_pcb")
FP_ROOT = "/usr/share/kicad/footprints"
PROJECT_LIBS = {"bms": os.path.join(HW, "bms.pretty")}

MM = pcbnew.FromMM


DRU = """(version 1)
# GCT USB4105 land pattern (maker drawing): its own shell pads sit 0.19 mm from its NPTH pegs.
(rule "USB-C own pegs"
  (condition "A.Parent == 'J601' && B.Parent == 'J601'")
  (constraint hole_clearance (min 0.15mm)))
# TI RAK0009A land pattern (SNAS875E): PGND to FB/MODE pads are 0.125 mm apart by design.
(rule "LMR60430 own pads"
  (condition "A.Parent == 'U301' && B.Parent == 'U301'")
  (constraint clearance (min 0.12mm)))
# High-voltage net classes keep their class clearance to other copper, but not between the
# pads of one part: those gaps are the maker's land pattern (SOT-23, TSDSON-8 FL, Mini-Fit).
(rule "HV pads inside own footprint"
  (condition "(A.NetClass == 'COIL' || A.NetClass == 'RLY_X' || A.NetClass == 'RLY_HV' || A.NetClass == 'CHASSIS') && A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent")
  (constraint clearance (min 0.2mm)))
# Q801's gate net and its source (GV14_MID) differ by at most ~6 V: D801 (BAS116, anode on
# GV14_MID) clamps the gate to >= GV14_MID - 0.9 V and the 5 V buffer limits it above, so the
# COIL class's HV clearance does not apply between these two nets (Q801 pads 3-4 are 0.21 mm apart).
# Q1001 (DMN61D8L, 60 V min BVdss) sits between the charger-relay X node and CHG_MID, so X - MID is
# limited to Q1001's own avalanche clamp (<= ~75 V; charger-relay-driver.md 5c); IPC-2221B B2 31-150 V
# is 0.6 mm. X keeps 1.25 mm to everything else (up to ~150 V to GND).
(rule "Charger relay X to MID, clamped by Q1001"
  (condition "A.NetName == '/CHG_RLY_X' && B.NetName == '/10. CHARGER RELAY/CHG_MID'")
  (constraint clearance (min 0.6mm)))
(rule "Q801 gate to source, clamped by D801"
  (condition "A.NetName == '/8. CONTACTOR/GV14_MID' && B.NetName == 'Net-(D801-K)'")
  (constraint clearance (min 0.2mm)))
# U301's VOUT sense pad sits 0.14 mm from its own PGND pad (TI RAK0009A); the +5V sense track
# leaving it inside the courtyard keeps the land pattern's own 0.12 mm.
(rule "LMR60430 pin escape"
  (condition "A.Parent == 'U301' && B.Type == 'Track' && B.NetName == '+5V' && B.intersectsCourtyard('U301')")
  (constraint clearance (min 0.12mm)))
# Chassis lead (IMD path): >= 1 mm from B+ and LOAD+ on every layer, planes included (ad-dividers.md 2).
(rule "CHASSIS to pack copper"
  (condition "A.NetClass == 'CHASSIS' && (B.NetName == '+BATT' || B.NetName == '/LOAD_P')")
  (constraint clearance (min 1.0mm)))
# X2 or MID to GND energises the coil (review 4 L1): pours stay 1.25 mm away from the coil nets.
(rule "COIL to pours"
  (condition "A.NetClass == 'COIL' && B.Type == 'Zone' && B.NetName != A.NetName")
  (constraint clearance (min 1.25mm)))
# X2 to LOAD+ puts the coil in series with the load, with no FET in the path (review 6 F1).
(rule "X2 apart from LOAD+"
  (condition "A.NetName == '/GV14_X2' && B.NetName == '/LOAD_P'")
  (constraint clearance (min 1.0mm)))
# REG2 supplies the BQ-side gate buffers; a bridge to +5V restores the common rail (review 4 L4).
(rule "BQ_REG2 apart"
  (condition "A.NetName == '/BQ_REG2' && (B.NetName == '+5V' || B.NetName == '+3V3' || B.NetName == '/GV14_EN') && A.Type != 'Pad' && B.Type != 'Pad'")
  (constraint clearance (min 0.5mm)))
(rule "GV14_EN apart from IO0"
  (condition "A.NetName == '/GV14_EN' && B.NetName == '/5. MCU/IO0' && A.Type != 'Pad' && B.Type != 'Pad'")
  (constraint clearance (min 1.0mm)))
# H201 is the plated chassis hole (B28): its ring lug needs a copper-free r 4.5 (pad r 3.2 + 1.3).
(rule "H201 ring lug"
  (condition "A.Parent == 'H201' && A.Type == 'Pad' && B.NetName != '/CHASSIS'")
  (constraint clearance (min 1.3mm)))
"""


def hide_fields(fp):
    """Schematic fields (MPN, Manufacturer, Dielectric ...) copied onto a footprint default to
    visible on F.Silkscreen; they belong on F.Fab, hidden."""
    for f in fp.GetFields():
        if f.IsReference() or f.IsValue():
            continue
        f.SetLayer(pcbnew.F_Fab)
        f.SetVisible(False)


def keepouts(board, P):
    """Copper keep-outs under the M3 hardware (layout review m4): 7 mm on the outer layers (head
    5.5 mm + washer), 5 mm on the inner planes."""
    import math
    for ref in P.HOLES:
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            continue
        c = fp.GetPosition()
        if any(p.GetNetname() == "/CHASSIS" for p in fp.Pads()):
            # plated chassis hole with a ring lug (B28): copper-free to r 4.5 on every layer except the pad
            # and one 44-degree slot (toward SG1301) for the CHASSIS track
            z = pcbnew.ZONE(board); z.SetIsRuleArea(True)
            ls = pcbnew.LSET()
            for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
                ls.AddLayer(l)
            z.SetLayerSet(ls)
            z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
            z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
            ol = z.Outline(); ol.NewOutline(); ol.Append(c.x, c.y)
            a0 = math.radians(-49)
            for k in range(41):
                a = a0 + math.radians(22) + math.radians(316) * k / 40
                ol.Append(int(c.x + MM(4.5) * math.cos(a)), int(c.y + MM(4.5) * math.sin(a)))
            board.Add(z)
            continue
        for layers, d in (((pcbnew.F_Cu, pcbnew.B_Cu), 7.0), ((pcbnew.In1_Cu, pcbnew.In2_Cu), 7.0)):
            z = pcbnew.ZONE(board)
            z.SetIsRuleArea(True)
            ls = pcbnew.LSET()
            for l in layers:
                ls.AddLayer(l)
            z.SetLayerSet(ls)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowZoneFills(True)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            ol = z.Outline()
            ol.NewOutline()
            for k in range(32):
                a = 2 * math.pi * k / 32
                ol.Append(int(c.x + MM(d / 2) * math.cos(a)), int(c.y + MM(d / 2) * math.sin(a)))
            board.Add(z)


def export_netlist():
    fd, out = tempfile.mkstemp(suffix=".xml")
    os.close(fd)
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", out, SCH],
                   check=True, capture_output=True)
    root = ET.parse(out).getroot()
    os.remove(out)
    comps = {}
    for c in root.iter("comp"):
        ref = c.get("ref")
        fields = {f.get("name"): (f.text or "") for f in c.iter("field")}
        sp = c.find("sheetpath")
        comps[ref] = dict(
            value=(c.findtext("value") or ""), footprint=(c.findtext("footprint") or ""),
            fields=fields, sheet_tstamps=(sp.get("tstamps") if sp is not None else "/"),
            tstamp=(c.findtext("tstamps") or c.findtext("tstamp") or ""),
            dnp=any(p.get("name") == "dnp" for p in c.findall("property")),
            exclude_bom=any(p.get("name") == "exclude_from_bom" for p in c.findall("property")),
        )
    nets = {}
    for n in root.iter("net"):
        name = n.get("name")
        for node in n.findall("node"):
            nets[(node.get("ref"), node.get("pin"))] = name
    return comps, nets


def lib_path(nick):
    if nick in PROJECT_LIBS:
        return PROJECT_LIBS[nick]
    return os.path.join(FP_ROOT, nick + ".pretty")


def load_fp(fpid):
    nick, name = fpid.split(":", 1)
    fp = pcbnew.FootprintLoad(lib_path(nick), name)
    if fp is None:
        raise RuntimeError(f"footprint not found: {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(nick, name))
    return fp


def setup_board(board, P):
    ds = board.GetDesignSettings()
    board.SetCopperLayerCount(4)
    ds.SetBoardThickness(MM(1.6))
    # PCBWay/NextPCB 4-layer standard capability is 0.1/0.1 mm, 0.2 mm drill; we stay well inside it.
    ds.m_TrackMinWidth = MM(0.15)
    ds.m_MinClearance = MM(0.1)          # fab floor (PCBWay 4-layer 0.09 mm); net classes set the real rules
    # inner layers are planes: Freerouting must not route on them (it cut the +BATT plane once)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    ds.m_ViasMinSize = MM(0.5)          # 0.5/0.2 dog-bone vias in crowded spots (PCBWay annular ring 0.15)
    ds.m_MinThroughDrill = MM(0.2)      # footprint thermal vias (ESP32, WSON) are 0.2 mm; PCBWay min 0.2
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_HoleClearance = MM(0.25)
    ds.m_HoleToHoleMin = MM(0.5)
    ds.m_MinConn = MM(0.2)               # zone necks (layout review m7)
    ds.m_SolderMaskExpansion = MM(0.05)
    ds.m_SolderMaskMinWidth = MM(0.1)
    for i, n in ((pcbnew.F_Cu, "F.Cu"), (pcbnew.In1_Cu, "In1.Cu GND"), (pcbnew.In2_Cu, "In2.Cu PWR"), (pcbnew.B_Cu, "B.Cu")):
        pass
    # net classes
    ns = ds.m_NetSettings
    ns.ClearNetclassPatternAssignments()     # placement.py is the only source: no stale classes
    ns.ClearNetclasses()
    def nc(name, width, clear, via=0.6, drill=0.3):
        c = pcbnew.NETCLASS(name)
        c.SetTrackWidth(MM(width))
        c.SetClearance(MM(clear))
        c.SetViaDiameter(MM(via))
        c.SetViaDrill(MM(drill))
        ns.SetNetclass(name, c)
        return c
    d = ns.GetDefaultNetclass()
    d.SetTrackWidth(MM(0.2))
    d.SetClearance(MM(0.2))              # 0.6 mm vias then sit >= 0.5 mm hole to hole
    d.SetViaDiameter(MM(0.6))
    d.SetViaDrill(MM(0.3))
    for name, (w, cl, via, drill) in P.NETCLASSES.items():
        nc(name, w, cl, via, drill)
    for pattern, cls in P.NETCLASS_PATTERNS:
        ns.SetNetclassPatternAssignment(pattern, cls)


def outline(board, P):
    W, H = P.BOARD["w"], P.BOARD["h"]
    r = P.BOARD.get("corner_r", 1.0)
    # rounded rectangle on Edge.Cuts, origin (0,0) at lower-left -> KiCad Y down, so we place
    # the board at (X0, Y0) top-left = (100, 100) mm in KiCad coordinates
    X0, Y0 = P.ORIGIN
    pts = [(X0 + r, Y0), (X0 + W - r, Y0), (X0 + W, Y0 + r), (X0 + W, Y0 + H - r),
           (X0 + W - r, Y0 + H), (X0 + r, Y0 + H), (X0, Y0 + H - r), (X0, Y0 + r)]
    segs = [(pts[0], pts[1]), (pts[2], pts[3]), (pts[4], pts[5]), (pts[6], pts[7])]
    for a, b in segs:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1])))
        s.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        board.Add(s)
    # corner arcs
    for cx, cy, sa in ((X0 + r, Y0 + r, 180), (X0 + W - r, Y0 + r, 270), (X0 + W - r, Y0 + H - r, 0), (X0 + r, Y0 + H - r, 90)):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetCenter(pcbnew.VECTOR2I(MM(cx), MM(cy)))
        import math
        a0 = math.radians(sa)
        s.SetStart(pcbnew.VECTOR2I(MM(cx + r * math.cos(a0)), MM(cy + r * math.sin(a0))))
        s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        board.Add(s)


def to_kicad(P, x, y):
    """placement.py coordinates (mm, origin lower-left, +y up) -> KiCad (origin top-left, +y down)."""
    X0, Y0 = P.ORIGIN
    return X0 + x, Y0 + P.BOARD["h"] - y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=PCB)
    args = ap.parse_args()
    sys.path.insert(0, HERE)
    import placement as P

    comps, pinnet = export_netlist()
    if os.path.exists(args.out):
        os.remove(args.out)
    board = pcbnew.NewBoard(args.out)      # attached to bms.kicad_pro: rules and net classes persist there
    setup_board(board, P)
    outline(board, P)

    netinfo = {}
    for name in sorted(set(pinnet.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni

    fps = {}
    for ref, c in sorted(comps.items()):
        if not c["footprint"]:
            continue
        fp = load_fp(c["footprint"])
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        for k, v in c["fields"].items():
            if k in ("Footprint", "Reference", "Value"):
                continue
            fp.SetField(k, v)
        if c.get("dnp"):
            fp.SetDNP(True)
        if c.get("exclude_bom"):
            fp.SetExcludedFromBOM(True)
        path = c["sheet_tstamps"].rstrip("/") + "/" + c["tstamp"]
        fp.SetPath(pcbnew.KIID_PATH(path))
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = pinnet.get((ref, num)) if num else None
            if net:
                pad.SetNet(netinfo[net])
        # silk: small reference only; value lives on F.Fab; every other field hidden on F.Fab
        fp.Value().SetLayer(pcbnew.F_Fab)
        hide_fields(fp)
        r_ = fp.Reference()
        r_.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
        r_.SetTextThickness(MM(0.12))
        board.Add(fp)
        fps[ref] = fp
    # fiducials: board-only (not in the schematic, BOM or CPL), 1 mm copper / 2 mm mask opening
    for k in (1, 2, 3):
        if f"FID{k}" in P.ANCHORS:
            fid = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Fiducial.pretty", "Fiducial_1mm_Mask2mm")
            fid.SetReference(f"FID{k}")
            fid.SetAttributes(fid.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM
                              | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
            fid.Reference().SetLayer(pcbnew.F_Fab)
            fid.Value().SetVisible(False)
            board.Add(fid)
            fps[f"FID{k}"] = fid
    import placer
    placer.place_all(board, fps, P, pinnet)
    keepouts(board, P)
    pcbnew.SaveBoard(args.out, board)
    with open(os.path.join(HW, "bms.kicad_dru"), "w") as f:
        f.write(DRU)
    print(f"  wrote {args.out}: {len(comps)} parts, {len(netinfo)} nets")


if __name__ == "__main__":
    main()

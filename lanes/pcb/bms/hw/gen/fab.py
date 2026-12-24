#!/usr/bin/env python3
"""Fab package for PCBWay / NextPCB turnkey PCBA: python3 fab.py

Writes lanes/pcb/bms/hw/fab/:
  gerbers/  (F.Cu In1.Cu In2.Cu B.Cu, paste, mask, silk, Edge.Cuts) + excellon drill (PTH/NPTH)
  bms-bom.csv      Designator, Qty, Manufacturer, MPN, Description, Package, Type (SMD/THT), DNP rows left out
  bms-cpl.csv      Designator, Mid X, Mid Y, Rotation, Layer (mm, board lower-left origin)
  bms-schematic.pdf, bms-assembly.pdf (F.Fab designators + polarity), bms-board.step
"""
from __future__ import annotations

import csv
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from collections import defaultdict

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.abspath(os.path.join(HERE, ".."))
PCB = os.environ.get("FAB_PCB", os.path.join(HW, "bms.kicad_pcb"))
SCH = os.path.join(HW, "bms.kicad_sch")
OUT = os.environ.get("FAB_OUT", os.path.join(HW, "fab"))

LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def run(*args):
    r = subprocess.run(list(args), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{args[:4]} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout


def natural(ref):
    m = re.match(r"([A-Za-z#]+)(\d+)", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


NEXTPCB_MPN = {"USB4105-GF-A": "USB4105GFA"}      # NextPCB's matcher finds GCT's part under this spelling (PCB-19)


def nextpcb_xlsx(out):
    """bms-bom-nextpcb.xlsx / bms-cpl-nextpcb.xlsx from the csv files just written."""
    from openpyxl import Workbook

    def book(path, rows):
        wb = Workbook()
        s = wb.active
        for r in rows:
            s.append(r)
        wb.save(path)
    bom = list(csv.DictReader(open(os.path.join(out, "bms-bom.csv"))))
    cpl = list(csv.DictReader(open(os.path.join(out, "bms-cpl.csv"))))
    book(os.path.join(out, "bms-bom-nextpcb.xlsx"),
         [["Designator", "Quantity", "Manufacturer Part Number", "Manufacturer", "Package/Footprint", "Procurement Type"]]
         + [[r["Designator"], int(r["Qty"]), NEXTPCB_MPN.get(r["Manufacturer Part Number"], r["Manufacturer Part Number"]),
             r["Manufacturer"], r["Package"], None] for r in bom])
    book(os.path.join(out, "bms-cpl-nextpcb.xlsx"), [["Designator", "Mid X", "Mid Y", "Rotation", "Layer"]]
         + [[r["Designator"], float(r["Mid X"]), float(r["Mid Y"]), float(r["Rotation"]), r["Layer"]] for r in cpl])


def main():
    # Never writes the board file: works on a copy with the drill origin and title block set (2026-11-30: this used to
    # save the repo board in place).
    global PCB
    src = PCB
    tmp = os.path.join(tempfile.mkdtemp(), "bms.kicad_pcb")
    for ext in ("kicad_pcb", "kicad_pro", "kicad_dru"):
        p = os.path.splitext(src)[0] + "." + ext
        if os.path.exists(p):
            shutil.copy(p, os.path.splitext(tmp)[0] + "." + ext)
    PCB = tmp
    # One origin for Gerbers, drill and CPL: the board's lower-left corner (aux/drill origin).
    b0 = pcbnew.LoadBoard(PCB)
    e = b0.GetBoardEdgesBoundingBox()
    b0.GetDesignSettings().SetAuxOrigin(pcbnew.VECTOR2I(e.GetLeft(), e.GetBottom()))
    tb = b0.GetTitleBlock()
    tb.SetTitle("Claude battery pack BMS")
    tb.SetRevision("C")                      # Gerber job file (ENIG goes on the order form)
    pcbnew.SaveBoard(PCB, b0)
    shutil.rmtree(OUT, ignore_errors=True)
    g = os.path.join(OUT, "gerbers")
    os.makedirs(g)
    run("kicad-cli", "pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask",
        "--use-drill-file-origin", "-o", g + "/", PCB)
    run("kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
        "--drill-origin", "plot", "-o", g + "/", PCB)   # no drill-map PDFs: NextPCB's parser failed on the 4.5 MB zip with them (adversarial DFM note, 2026-12-03)
    with zipfile.ZipFile(os.path.join(OUT, "bms-gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(g)):
            z.write(os.path.join(g, f), f)

    board = pcbnew.LoadBoard(PCB)
    bb = board.GetBoardEdgesBoundingBox()
    x0, y1 = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetBottom())

    # BOM grouped by MPN; CPL per part
    groups = defaultdict(list)
    values = {}
    cpl = []
    loose = []          # fuses pushed into the clips by hand after assembly
    # Rev C1 (PCB-23, Chris 2026-12-04): parts NextPCB can't stock within 7 days are left off the assembly
    # and hand-fitted by Chris; they stay on the board and schematic, only the assembler files drop them.
    HAND_FIT = {"J202", "J203", "J204", "J205", "J206", "J207", "J208", "F201", "F202",
                "Q1001", "Q1002", "Q1101", "Q1102"}
    hand = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if fp.IsDNP() or fp.IsExcludedFromBOM() or ref.startswith(("TP", "H", "SG", "FID")):
            continue
        if ref in HAND_FIT:
            if fp.HasField("Clip"):
                hand.append((ref, "Keystone", "3517", "5x20 fuse clip x2"))
            else:
                hand.append((ref, fp.GetFieldText("Manufacturer") if fp.HasField("Manufacturer") else "",
                             fp.GetFieldText("MPN") if fp.HasField("MPN") else "", fp.GetValue()))
            if fp.HasField("Clip"):
                loose.append((ref, fp.GetFieldText("Manufacturer"), fp.GetFieldText("MPN"), fp.GetValue()))
            continue
        clip = fp.HasField("Clip")       # F201/F202: the fab solders two Keystone 3517 clips; the glass fuse is supplied loose
        mpn = fp.GetFieldText("MPN") if fp.HasField("MPN") else ""
        mfr = fp.GetFieldText("Manufacturer") if fp.HasField("Manufacturer") else ""
        desc = fp.GetFieldText("Description") if fp.HasField("Description") else ""
        thru = any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in fp.Pads()) and not any(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for p in fp.Pads())  # J601 (shell) and U501 (EPAD vias) reflow as SMD
        pkg = fp.GetFPID().GetLibItemName().wx_str() if hasattr(fp.GetFPID().GetLibItemName(), "wx_str") else str(fp.GetFPID().GetLibItemName())
        key = (mpn, mfr, pkg, "THT" if thru else "SMD")      # one BOM line per MPN + package
        if clip:
            key = ("3517", "Keystone", pkg, "THT")
            values.setdefault(key, "5x20 fuse clip, 2 clips per fuse: qty 4 = 2 per designator F201, F202; solder; glass fuse loose, not assembled")
            loose.append((ref, mfr, mpn, fp.GetValue()))
        groups[key].append(ref)
        values.setdefault(key, fp.GetValue())
        pos = fp.GetPosition()
        cpl.append((ref, round(pcbnew.ToMM(pos.x) - x0, 3), round(y1 - pcbnew.ToMM(pos.y), 3),
                    round(fp.GetOrientationDegrees() % 360, 1), "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom"))
        if not mpn:
            print(f"  WARNING {ref} has no MPN")
    with open(os.path.join(OUT, "bms-bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Designator", "Qty", "Manufacturer", "Manufacturer Part Number", "Value", "Package", "Type"])
        for i, (k, refs) in enumerate(sorted(groups.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0])), 1):
            mpn, mfr, pkg, typ = k
            w.writerow([i, ",".join(sorted(refs, key=natural)), 2 * len(refs) if mpn == "3517" else len(refs), mfr, mpn, values[k], pkg, typ])
    with open(os.path.join(OUT, "bms-loose.csv"), "w", newline="") as f:       # not assembled: for the order note and Chris
        w = csv.writer(f)
        w.writerow(["Designator", "Manufacturer", "Manufacturer Part Number", "Value", "Note"])
        for r in sorted(loose, key=lambda x: natural(x[0])):
            w.writerow(list(r) + ["5x20 glass fuse, supplied loose, pushed into the 3517 clips by hand after assembly"])
        for r in sorted(hand, key=lambda x: natural(x[0])):
            n = "2 x Keystone 3517 clips per fuse" if r[0].startswith("F") else "1 pc"
            w.writerow(list(r) + [f"NOT assembled by the fab (rev C1, PCB-23): Chris hand-fits ({n}); preheat J202.5, J203.2, F201.1 (solid copper)"])
        # hand-fitted, not a board part (commit 1d889f63; kept here so a regeneration doesn't drop it, rev C1)
        w.writerow(["R_BLEED", "Yageo", "RC2512FK-07100KL", "100k 1% 2512", "LOAD_P bleed (rev-d-backlog D2), hand-fitted flat across TP901 (LOAD_P) and TP304 (GND), ends on the 1.5 mm pads, staked with a small bead of 5-minute epoxy along one long side only after bench-checks 16c passes (it may become 47 k), keep the solder ends free as LOAD+ and GND test points; DigiKey 5921798 $0.35 (2026-12-03, 96k stock)"])
    with open(os.path.join(OUT, "bms-cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Rotation", "Layer"])
        for row in sorted(cpl, key=lambda r: natural(r[0])):
            w.writerow(row)
    print(f"  BOM: {len(groups)} lines, {len(cpl)} placements")
    nextpcb_xlsx(OUT)

    run("kicad-cli", "sch", "export", "pdf", "-o", os.path.join(OUT, "bms-schematic.pdf"), SCH)
    # assembly drawing: every designator (F.Fab), pad outlines, polarity marks, DNP crossed out
    run("kicad-cli", "pcb", "export", "pdf", "--mode-single", "--layers", "F.Fab,Edge.Cuts",
        "--sp", "--cdnp", "--ev", "--scale", "0", "--ibt", "-o", os.path.join(OUT, "bms-assembly.pdf"), PCB)
    try:
        if os.environ.get("FAB_NOSTEP"):           # board geometry unchanged: keep the committed STEP (heavy export)
            raise RuntimeError("skipped (FAB_NOSTEP)")
        run("kicad-cli", "pcb", "export", "step", "--subst-models", "--force", "-o",
            os.path.join(OUT, "bms-board.step"), PCB)
    except RuntimeError as e:
        print("  STEP export failed:", str(e)[:200])
    print("  wrote", OUT)
    if OUT == os.path.join(HW, "fab") or os.environ.get("FAB_CHECK"):          # release check on the released set
        r = subprocess.run(["python3", os.path.join(HERE, "release_check.py"), "bms"], env=dict(os.environ, RC_FAB=OUT, RC_PCB=src))
        if r.returncode:
            raise SystemExit("release_check.py failed: do not upload this set")


if __name__ == "__main__":
    main()

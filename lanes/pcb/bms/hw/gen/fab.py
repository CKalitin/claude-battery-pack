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
        "--drill-origin", "plot", "--generate-map", "--map-format", "pdf", "-o", g + "/", PCB)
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
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if fp.IsDNP() or fp.IsExcludedFromBOM() or ref.startswith(("TP", "H", "SG", "FID")):
            continue
        mpn = fp.GetFieldText("MPN") if fp.HasField("MPN") else ""
        mfr = fp.GetFieldText("Manufacturer") if fp.HasField("Manufacturer") else ""
        desc = fp.GetFieldText("Description") if fp.HasField("Description") else ""
        thru = any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in fp.Pads()) and not any(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for p in fp.Pads())  # J601 (shell) and U501 (EPAD vias) reflow as SMD
        pkg = fp.GetFPID().GetLibItemName().wx_str() if hasattr(fp.GetFPID().GetLibItemName(), "wx_str") else str(fp.GetFPID().GetLibItemName())
        key = (mpn, mfr, pkg, "THT" if thru else "SMD")      # one BOM line per MPN + package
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
            w.writerow([i, ",".join(sorted(refs, key=natural)), len(refs), mfr, mpn, values[k], pkg, typ])
        fus = sorted((fp.GetReference() for fp in board.GetFootprints() if fp.HasField("Clip")), key=natural)      # two clips per fuse share the fuse's footprint; only the clips are soldered
        if fus:
            w.writerow([len(groups) + 1, ",".join(f"{r} (2 clips)" for r in fus), 2 * len(fus), "Keystone", "3517", "5x20 fuse clip, solder these", "PC clip", "THT"])
    with open(os.path.join(OUT, "bms-cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Rotation", "Layer"])
        for row in sorted(cpl, key=lambda r: natural(r[0])):
            w.writerow(row)
    print(f"  BOM: {len(groups)} lines, {sum(len(v) for v in groups.values())} placements")

    run("kicad-cli", "sch", "export", "pdf", "-o", os.path.join(OUT, "bms-schematic.pdf"), SCH)
    # assembly drawing: every designator (F.Fab), pad outlines, polarity marks, DNP crossed out
    run("kicad-cli", "pcb", "export", "pdf", "--mode-single", "--layers", "F.Fab,Edge.Cuts",
        "--sp", "--cdnp", "--ev", "--scale", "0", "--ibt", "-o", os.path.join(OUT, "bms-assembly.pdf"), PCB)
    try:
        run("kicad-cli", "pcb", "export", "step", "--subst-models", "--force", "-o",
            os.path.join(OUT, "bms-board.step"), PCB)
    except RuntimeError as e:
        print("  STEP export failed:", str(e)[:200])
    print("  wrote", OUT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""LED board REV C (4 layers) fab outputs into fab/ (works on a copy; never writes the board). BOM and CPL are MPN based."""
import csv, os, re, shutil, subprocess, tempfile, xml.etree.ElementTree as ET
H = os.path.dirname(os.path.abspath(__file__)); O = os.environ.get("FAB_OUT", os.path.join(H, "fab")); T = tempfile.mkdtemp(); B = os.path.join(T, "led.kicad_pcb"); shutil.copy(os.environ.get("FAB_PCB", os.path.join(H, "led.kicad_pcb")), B); shutil.copy(os.path.join(H, "led.kicad_pro"), T)
import pcbnew   # one origin for Gerbers, drill and CPL: the board's lower-left corner (aux origin), as on the BMS (2026-12-03, NextPCB parser: no negative page coordinates)
b0 = pcbnew.LoadBoard(B); e = b0.GetBoardEdgesBoundingBox(); b0.GetDesignSettings().SetAuxOrigin(pcbnew.VECTOR2I(e.GetLeft(), e.GetBottom())); pcbnew.SaveBoard(B, b0)
shutil.rmtree(O, ignore_errors=True); os.makedirs(O); g = os.path.join(O, "gerbers"); os.makedirs(g); run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True)
run("kicad-cli", "pcb", "export", "gerbers", "--layers", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts", "--use-drill-file-origin", "-o", g + "/", B)
run("kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--drill-origin", "plot", "-o", g + "/", B)
run("kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--use-drill-file-origin", "-o", os.path.join(O, "pos.csv"), B)
t = os.path.join(T, "n.xml"); run("kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", t, os.path.join(H, "led.kicad_sch")); groups = {}
for c in ET.parse(t).getroot().iter("comp"):
    f = {x.get("name"): x.text for x in c.iter("field")}; groups.setdefault((f.get("MPN", "?"), c.find("value").text, c.find("footprint").text.split(":")[1], f.get("Manufacturer", "")), []).append(c.get("ref"))
HAND_FIT = {"J1", "F1"}      # lead 2026-12-04: 7-18 day parts at NextPCB; Chris hand-solders them, so NextPCB assembles the top side only
hand = [(r, k) for k, rs in groups.items() for r in rs if r in HAND_FIT]
groups = {k: [r for r in rs if r not in HAND_FIT] for k, rs in groups.items()}; groups = {k: rs for k, rs in groups.items() if rs}
with open(os.path.join(O, "led-hand-fit.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Designator", "Manufacturer", "MPN", "Value", "Package", "Side", "Note"])
    for r, (m, v, p, mf) in sorted(hand): w.writerow([r, mf, m, v, p, "Bottom", "not assembled by the fab; hand-soldered by Chris"])
with open(os.path.join(O, "led-bom.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Designator", "Qty", "Manufacturer", "MPN", "Value", "Package", "Type"])
    for (m, v, p, mf), r in groups.items(): w.writerow([",".join(sorted(r, key=lambda x: (re.sub(r"\d", "", x), int(re.sub(r"\D", "", x))))), len(r), mf, m, v, p, "THT" if "5569" in p or "pigtail" in p else "SMD"])
rows = [r for r in csv.DictReader(open(os.path.join(O, "pos.csv"))) if r["Ref"] not in HAND_FIT]; os.remove(os.path.join(O, "pos.csv"))
with open(os.path.join(O, "led-cpl.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Designator", "Mid X", "Mid Y", "Rotation", "Layer"])
    for r in rows: w.writerow([r["Ref"], r["PosX"], r["PosY"], r["Rot"], r["Side"]])
run("kicad-cli", "pcb", "export", "pdf", "--layers", "F.Fab,F.Silkscreen,F.Mask,Edge.Cuts", "--mode-single", "-o", os.path.join(O, "led-assembly-front.pdf"), B)
run("kicad-cli", "pcb", "export", "pdf", "--layers", "B.Fab,B.Silkscreen,B.Mask,Edge.Cuts", "--mirror", "--mode-single", "-o", os.path.join(O, "led-assembly-back.pdf"), B)
print("bom lines", len(groups), "parts", sum(len(r) for r in groups.values()), "cpl", len(rows), sorted(os.listdir(g)))

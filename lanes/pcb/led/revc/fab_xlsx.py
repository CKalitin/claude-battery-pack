#!/usr/bin/env python3
"""After fab.py: NextPCB xlsx + zip in fab/, JLCPCB set (no J1, no F1) in fab-sk6805/. Run with a venv that has openpyxl (~/.venvs/pcbnum)."""
import csv, os, shutil, zipfile
from openpyxl import Workbook
H = os.path.dirname(os.path.abspath(__file__)); F = os.environ.get("FAB_OUT", os.path.join(H, "fab")); J = os.environ.get("FAB_JLC", os.path.join(H, "fab-sk6805"))
def book(path, rows):
    w = Workbook(); s = w.active
    for r in rows: s.append(r)
    w.save(path)
bom = list(csv.DictReader(open(os.path.join(F, "led-bom.csv")))); cpl = list(csv.DictReader(open(os.path.join(F, "led-cpl.csv"))))
book(os.path.join(F, "led-bom-nextpcb.xlsx"), [["Designator", "Quantity", "Manufacturer Part Number", "Manufacturer", "Package/Footprint", "Procurement Type"]] + [[r["Designator"], int(r["Qty"]), r["MPN"], r["Manufacturer"], r["Package"], "Turnkey"] for r in bom])
book(os.path.join(F, "led-cpl-nextpcb.xlsx"), [["Designator", "Mid X", "Mid Y", "Rotation", "Layer"]] + [[r["Designator"], float(r["Mid X"]), float(r["Mid Y"]), float(r["Rotation"]), r["Layer"]] for r in cpl])
for d in (F, J):
    with zipfile.ZipFile(os.path.join(d, "led-gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(os.path.join(F, "gerbers"))): z.write(os.path.join(F, "gerbers", f), f)
LCSC = {"SK6805-EC20": "C2890036"}; rows = [["Comment", "Designator", "Footprint", "JLCPCB Part #"]]
for r in bom:
    if r["Designator"] in ("J1", "F1"): continue
    d = r["Designator"].split(",")
    for i in range(0, len(d), 150): rows.append([r["MPN"], ",".join(d[i:i + 150]), r["Package"], LCSC.get(r["MPN"], "")])   # cells under 2048 characters
out = [["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]] + [[r["Designator"], r["Mid X"], r["Mid Y"], r["Layer"].capitalize(), r["Rotation"]] for r in cpl if r["Designator"] not in ("J1", "F1")]
for n, t in (("led-bom-jlc", rows), ("led-cpl-jlc", out)):
    book(os.path.join(J, n + ".xlsx"), t); csv.writer(open(os.path.join(J, n + ".csv"), "w", newline="")).writerows(t)
shutil.copy(os.path.join(F, "led-bom.csv"), os.path.join(J, "led-bom.csv"))
print("bom", len(rows) - 1, "cpl", len(out) - 1, "longest cell", max(len(r[1]) for r in rows))
import subprocess, sys                     # release check (BMS gen/release_check.py), fails loudly
sys.exit(subprocess.run([sys.executable, os.path.join(H, "..", "..", "bms", "hw", "gen", "release_check.py"), "led"], env=dict(os.environ, RC_HW=H, RC_FAB=F, RC_PCB=os.environ.get("FAB_PCB", os.path.join(H, "led.kicad_pcb")))).returncode)

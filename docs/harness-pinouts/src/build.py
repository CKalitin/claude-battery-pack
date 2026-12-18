"""Build the harness pinout report: pin tables come straight from pcb's cable sheets (lanes/pcb/cables/make_sheets.py, the single
source), the board end is checked against the BMS netlist (docs/control-board/src/bms.json), renders are copied from
versions/v17-option-d/renders/harness at 1560 px. Writes ../harness-pinouts.md and .pdf.
Run: ~/.venvs/cad/bin/python docs/harness-pinouts/src/build.py"""
import os, re, json, subprocess, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); DOC = os.path.dirname(HERE); FIG = os.path.join(DOC, "fig")
REPO = os.path.abspath(os.path.join(DOC, "..", ".."))
MS = os.path.expanduser("~/agents/pcb/lanes/pcb/cables/make_sheets.py")
REN = os.path.join(REPO, "versions", "v17-option-d", "renders", "harness")

src = open(MS).read(); g = {"__name__": "ms", "__file__": MS}
cwd = os.getcwd(); os.chdir(os.path.dirname(MS))
exec(compile(src[:src.index('if __name__ == "__main__":')], MS, "exec"), g)
os.chdir(cwd)
CAB = {c["id"]: c for c in g["CABLES"]}; WIRES = g["WIRES"]; REV = g["REV"]

def wire_txt(w):
    if not w["wire"]:
        return "-"
    k = WIRES[w["wire"]]; col = re.sub(r"\s*\(.*\)", "", w["col"])
    return f'{k["awg"]} AWG{" solid" if k.get("solid") else ""} {col}'

def table(cid):
    rows = ["| Pin | Signal | Wire | Lands on | Length (mm) | Current (A) |", "|---|---|---|---|---|---|"]
    for w in CAB[cid]["wires"]:
        if w["net"] == "EMPTY":
            rows.append(f'| {w["ap"]} | not used | - | - | - | - |'); continue
        L = f'{w["L"]} {w["tol"]}' if w["L"] else "-"
        rows.append(f'| {w["ap"]} | {w["net"]} | {wire_txt(w)} | {w["bp"]} | {L} | {w["amps"]:g} |')
    return "\n".join(rows)

# board end against the netlist: header ref on the schematic, expected net per cable pin
NL = json.load(open(os.path.join(REPO, "docs", "control-board", "src", "bms.json")))
pinnet = {}
for n, nodes in NL["nets"].items():
    for r, p, _ in nodes:
        pinnet[(r, p)] = n
EXPECT = {"C01": ("J202", {"1": "+5V", "2": "unconnected", "3": "SH_MISO", "4": "SH_SCK", "5": "GND", "6": "SH_NSS", "7": "SH_MOSI", "8": "SH_OC"}),
          "C02": ("J203", {"2": "J203-Pin_2", "4": "J203-Pin_4", "6": "GND"}),
          "C04": ("J204", {"1": "+BATT", "2": "GV14_X2"}),
          "C05": ("J206", {"1": "+BATT", "3": "CHG_RLY_X", "5": "AC_SENSE"}),
          "C06": ("J207", {"1": "INV_CN301_A", "2": "INV_CN301_B"}),
          "C07": ("J208", {"1": "BTN_IN", "2": "GND"}),
          "C08": ("J205", {"1": "LED_5V_SW", "2": "LED_DATA", "3": "GND", "4": "GND"}),
          "C03": ("H201", {"ring": "CHASSIS"})}
FUSE = {"J203-Pin_2": "F201", "J203-Pin_4": "F202"}
checked = 0
for cid, (ref, exp) in EXPECT.items():
    for w in CAB[cid]["wires"]:
        if w["net"] == "EMPTY":
            continue
        pin = "1" if ref == "H201" else w["ap"]
        net = pinnet.get((ref, pin), "?"); want = exp[w["ap"]]
        assert want in net, f"{cid} pin {w['ap']}: sheet {w['net']!r}, board {ref}.{pin} on {net!r}, expected {want!r}"
        if want in FUSE:
            assert (FUSE[want], "1") in [(r, p) for r, p, _ in NL["nets"][net]], f"{cid} pin {pin} not on {FUSE[want]}"
        checked += 1
print(f"netlist check: {checked} board-end wires match (cable sheets rev {REV})")

# figures: renders at 1560 px for the PDF
os.makedirs(FIG, exist_ok=True)
for f in sorted(os.listdir(REN)):
    if f.endswith(".png"):
        im = Image.open(os.path.join(REN, f)).convert("RGB")
        im.resize((1560, round(1560 * im.size[1] / im.size[0])), Image.LANCZOS).quantize(256, method=Image.Quantize.FASTOCTREE).save(os.path.join(FIG, f), optimize=True)

md = open(os.path.join(HERE, "harness-pinouts.src.md")).read()
md = re.sub(r"\{\{TABLE:(C\d\d)\}\}", lambda m: table(m.group(1)), md)
md = md.replace("{{REV}}", REV).replace("{{CHECKED}}", str(checked))
assert "{{" not in md
open(os.path.join(DOC, "harness-pinouts.md"), "w").write(md)
subprocess.run(["/home/claude/bin/md2pdf", os.path.join(DOC, "harness-pinouts.pdf"), os.path.join(DOC, "harness-pinouts.md")], check=True, cwd=DOC)
print("wrote", os.path.join(DOC, "harness-pinouts.pdf"))

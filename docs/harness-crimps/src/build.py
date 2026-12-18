"""Crimp rundown for every harness: strips (photos of both ends), the crimps-per-tool chart, then the PDF.
Crimp counts are recounted from pcb's cable sheets (make_sheets.py) and must match the table below, or the build stops.
Run: ~/.venvs/cad/bin/python docs/harness-crimps/src/build.py"""
import os, sys, subprocess
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs
from sheets import load
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); DOC = os.path.dirname(HERE); FIG = os.path.join(DOC, "fig")
g = load(); CAB = {c["id"]: c for c in g["CABLES"]}

# ---- recount from the sheets: crimp operations (a multi-wire splice is one crimp) ----
MULTI = {"R4_TE35605", "SPL_G", "WAGO221"}           # one part takes several wires
CRIMP = {"MFJ", "XH", "VH", "R8_PN", "R3_PN", "R4_PN", "R4_TE35605", "SPL_G", "QC18", "PB10", "QC10", "F8_10", "R8_10", "FER10", "PP45"}
def crimps(cid):
    n = Counter()
    for w in CAB[cid]["wires"]:
        if w["net"] == "EMPTY":
            continue
        for t in (w["ta"], w["tb"]):
            if t in CRIMP and t not in MULTI:
                n[t] += 1
    for t in MULTI & CRIMP:                            # count multi-wire parts once per cable that holds them
        if any(t in (w["ta"], w["tb"]) for w in CAB[cid]["wires"]):
            n[t] += 1
    return n
QUOTED = ["C02", "C03", "C04", "C06", "C07", "C08", "C09", "C15", "C16", "C17"]
LATER = ["C05", "C10", "C11", "C12", "C13", "C14"]
q = sum((crimps(c) for c in QUOTED), Counter()); l = sum((crimps(c) for c in LATER), Counter())
q["SPL_G"] = 1                                         # the G joint is shared by C16 and C17: one part
EXPECT_Q = {"MFJ": 17, "XH": 4, "VH": 3, "R8_PN": 3, "R3_PN": 8, "R4_PN": 1, "R4_TE35605": 1, "SPL_G": 1}
EXPECT_L = {"MFJ": 3, "QC18": 3, "FER10": 2, "PB10": 1, "QC10": 1, "F8_10": 3, "R8_10": 1, "PP45": 2}
assert dict(q) == EXPECT_Q, dict(q)
assert dict(l) == EXPECT_L, dict(l)
# 12 Dec decision (pcb maker_rules.py; sheets still say F8_10 until rev X): C11, C13 straight PN10-56R-D; C12, C14 Klauke 41R8
l["RING10S"] = 2; l["K41R8"] = 2; del l["F8_10"]; del l["R8_10"]
NQ, NL = sum(q.values()), sum(l.values())
print(f"crimps: {NQ} in the quoted cables, {NL} in the six not quoted")

# ---- chart: crimps per terminal type, coloured by the tool that makes them ----
TOOLS = {"open": ("#B8860B", "Open-barrel crimper (iCrimp IWS-1424A)"), "micro": ("#8B4513", "Micro open-barrel (iCrimp IWS-3220M)"),
         "ins": ("#1B7F7A", "Ratchet jaw set (iCrimp 5-jaw)"), "fer": ("#C2185B", "Ferrule crimper (Klein 34055)"),
         "pp": ("#8E44AD", "Powerpole crimper (iCrimp)"), "tube": ("#555555", "Tube-lug crimper, 6 mm2 (not priced)")}
ROWS = [("Mini-Fit Jr pins", ["MFJ"], "open"), ("JST VH pins", ["VH"], "open"), ("JST XH pins", ["XH"], "micro"),
        ("Insulated rings, 18-22 AWG", ["R8_PN", "R3_PN"], "ins"), ("Bare ring, splice ring", ["R4_PN", "R4_TE35605"], "ins"),
        ("G joint (3 wires)", ["SPL_G"], "ins"), ("FASTONs, 18-22 AWG", ["QC18"], "ins"),
        ("10 AWG rings and FASTONs", ["RING10S", "QC10", "PB10"], "ins"), ("Klauke 41R8 tube lugs", ["K41R8"], "tube"), ("10 AWG ferrules", ["FER10"], "fer"), ("Anderson PP45 contacts", ["PP45"], "pp")]
fig = plt.figure(figsize=(5.2, 6.0), dpi=200); ax = fig.add_axes([0.42, 0.36, 0.52, 0.62])
ys = list(range(len(ROWS)))[::-1]
for y, (lab, keys, tool) in zip(ys, ROWS):
    a = sum(q[k] for k in keys); b = sum(l[k] for k in keys); col = TOOLS[tool][0]
    ax.barh(y, a, color=col, height=0.66, zorder=3)
    ax.barh(y, b, left=a, color="white", edgecolor=col, hatch="////", height=0.66, lw=1.0, zorder=3)
    ax.text(a + b + 0.4, y, f"{a}" + (f" + {b}" if b else ""), va="center", fontsize=10)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in ROWS], fontsize=10)
ax.set_xlim(0, 24); ax.set_xticks([0, 5, 10, 15, 20]); ax.tick_params(labelsize=10)
ax.set_xlabel("Crimps per set", fontsize=10); ax.grid(axis="x", color="#DDDDDD", zorder=0); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
kx = fig.add_axes([0.02, 0.01, 0.96, 0.27]); kx.axis("off"); kx.set_xlim(0, 1); kx.set_ylim(0, 1)
items = list(TOOLS.values()) + [(None, "Hatched: cables not in the quote")]
for i, (c, t) in enumerate(items):
    x = 0.0; y = 0.94 - i * 0.145
    if c:
        kx.add_patch(plt.Rectangle((x, y - 0.06), 0.04, 0.12, color=c))
    else:
        kx.add_patch(plt.Rectangle((x, y - 0.06), 0.04, 0.12, fc="white", ec="#444444", hatch="////"))
    kx.text(x + 0.055, y, t, va="center", fontsize=10)
fig.savefig(os.path.join(FIG, "crimps_by_tool.png"), dpi=200); plt.close(fig)

# ---- strips: both ends of every cable ----
S = figs.strip
S("s_C01.png", [("MFJ", "BMS J2: Mini-Fit Jr 2x4, 8 pins", "crimp")], [(None, "Shunt end stripped and tinned", "solder", "tin")], "8 x 22 AWG, 170 mm")
S("s_C02.png", [("MFJ", "BMS J3: Mini-Fit Jr 2x3, 3 pins", "crimp")], [("PN18_RING", "3 insulated M8 rings (Panduit PN18-56R-C)", "crimp")], "3 x 18 AWG, 120 to 340 mm")
S("s_C03.png", [("PN18_RING", "M3 ring (PN18-6R-C) on BMS hole H201", "crimp")], [("PN18_RING", "M3 ring on the rear-plate bond nut", "crimp")], "1 x 22 AWG, 140 mm")
S("s_C04.png", [("MFJ", "BMS J4: Mini-Fit Jr 2x1, 2 pins", "crimp")], [("SOLDERSLEEVE", "2 tinned tips; solder sleeves onto the GV14 leads", "solder")], "2 x 22 AWG, 130 mm")
S("s_C05.png", [("MFJ", "BMS J6: Mini-Fit Jr 2x3, 3 pins", "crimp")], [("QC250_INS", "3 insulated 6.3 mm FASTONs on the relay", "crimp")], "3 wires, 160 to 175 mm")
S("s_C06.png", [("MFJ", "BMS J7: Mini-Fit Jr 2x1, 2 pins", "crimp")], [("XH", "Inverter CN301: JST XHP-2, 2 pins", "crimp")], "2 x 22 AWG, 170 mm")
S("s_C07.png", [("MFJ", "BMS J8: Mini-Fit Jr 2x1, 2 pins", "crimp")], [(None, "Soldered and booted on the button's lugs", "solder")], "2 x 22 AWG, 300 mm")
S("s_C08.png", [("MFJ", "BMS J5: Mini-Fit Jr 2x2, 4 pins", "crimp")], [("MFJ", "LED board J1: Mini-Fit Jr 2x2, 4 pins", "crimp")], "4 x 22 AWG, 160 mm")
S("s_C09.png", [(None, "Fan's own leads, cut to length", "none", "cut")], [("XH", "Inverter CN100: JST XHP-3, 2 pins", "crimp")], "2 x 26 AWG fan leads, 110 mm")
S("s_C10.png", [("FERRULE10", "Charger V+: 10 AWG ferrule", "crimp")], [("PIGGY", "Relay pin 30: piggyback FASTON", "crimp")], "1 x 10 AWG, 210 mm")
S("s_C11.png", [("QC250_10", "Relay pin 87: 10 AWG FASTON", "crimp")], [("RING10", "2151 stud: M8 ring, Panduit PN10-56R-D", "crimp")], "1 x 10 AWG, 335 mm")
S("s_C12.png", [("FERRULE10", "Charger V-: 10 AWG ferrule", "crimp")], [("KLAUKE41R8", "Node B: Klauke 41R8, 90 degree tube lug (maker CAD)", "crimp")], "1 x 10 AWG, 176 mm")
S("s_C13.png", [("PP45", "Inverter +: Anderson PP45 contact, red housing", "crimp")], [("RING10", "2151 stud: M8 ring, Panduit PN10-56R-D", "crimp")], "1 x 10 AWG, 335 mm")
S("s_C14.png", [("PP45", "Inverter -: Anderson PP45 contact, black housing", "crimp")], [("KLAUKE41R8", "Node B: Klauke 41R8, 90 degree tube lug (maker CAD)", "crimp")], "1 x 10 AWG, 171 mm")
S("s_C15.png", [(None, "Soldered and booted on the inlet's L and N lugs", "solder")], [(None, "Screw clamps in the right-angle C13", "none", "screw")], "2 x 18 AWG, 320 mm")
S("s_C16.png", [("VH", "Inverter CN500: JST VHR-6N, 3 pins", "crimp")],
  [("WAGO", "2 WAGO 221-412 (L, N)", "none"), ("GJOINT", "G joint (3 wires)", "crimp"), (None, "3 solid tails into the outlet", "none", "press")],
  "3 x 18 AWG, 270 mm")
S("s_C17a.png", [("PIDG35605", "Splice: 4 wires in one M4 ring (TE 35605)", "crimp")],
  [("PN18_RING", "Lid stud: M3 ring", "crimp"), ("GJOINT", "Outlet: the C16 G joint", "crimp")], "2 leads, 220 and 310 mm")
S("s_C17b.png", [("PIDG35605", "Same splice ring", "crimp")],
  [(None, "Inlet PE lug, soldered", "solder"), (None, "Charger C13 earth screw", "none", "screw")], "2 leads, 250 and 110 mm")
S("s_C17c.png", [("PN18_RING", "3 M3 rings on the body walls' bond nuts", "crimp")],
  [("PN18_RING", "2 M3 rings on the rear plate", "crimp"), ("P18_UNINS", "1 bare M4 ring on the front stud", "crimp")], "3 bonds, 110 to 120 mm")
figs.key_fig()

md = open(os.path.join(HERE, "harness-crimps.src.md")).read().replace("{{NQ}}", str(NQ)).replace("{{NL}}", str(NL))
assert "{{" not in md
open(os.path.join(DOC, "harness-crimps.md"), "w").write(md)
subprocess.run(["/home/claude/bin/md2pdf", os.path.join(DOC, "harness-crimps.pdf"), os.path.join(DOC, "harness-crimps.md")], check=True, cwd=DOC)
print("wrote", os.path.join(DOC, "harness-crimps.pdf"))

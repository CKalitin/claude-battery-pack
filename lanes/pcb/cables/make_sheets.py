"""Cable sheets + BOM. Edit CABLES, then: ~/.venvs/cad/bin/python make_sheets.py"""
import csv, textwrap, os, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-01"
MF = {2: "39-01-2020", 4: "39-01-2040", 6: "39-01-2060", 8: "39-01-2080"}
T = "Molex 39-00-0038 (tin)"
H = lambda n, ref: f"Molex {MF[n]}, {n}-way Mini-Fit Jr (to {ref})"
QC = "6.3 x 0.8 mm receptacle, insulated, MPN OPEN"
XH = "JST SXH-001T-P0.6"
M8_18 = "M8 ring, 18 AWG, MPN OPEN"
M8_10 = "M8 ring, 10 AWG, MPN OPEN"
FER = "bootlace ferrule, 10 AWG, MPN OPEN"
R38 = "M8 ring, 10 AWG, 90 deg barrel up, MPN OPEN"
BS18 = "5/16\" (M8) hole ring for Blue Sea stud, 18 AWG, MPN OPEN"
BS38 = "5/16\" (M8) hole ring for Blue Sea stud, 10 AWG, 90 deg barrel up, MPN OPEN"
TW = "18 AWG 105C thin-wall, OD <= 1.85 mm"
S20 = "20 AWG 105C, OD <= 1.85 mm"
S22 = "22 AWG 105C, OD <= 1.85 mm"
P10 = "10 AWG 105C fine-strand"
M18 = "18 AWG UL1015 105C"
P = "PROV"
# wire: (end-A pin, net, end-B pin, wire, colour, length mm, terminal A, terminal B)
def C(id, name, status, a, b, wires, notes, label, sleeve): return dict(id=id, name=name, status=status, a=a, b=b, wires=wires, notes=notes, label=label, sleeve=sleeve)
TIE = "no sleeve; bundle tied, first tie <= 25 mm from each connector, then every 50 mm (harnesses.md 3b)"
CABLES = [
C("C01", "Shunt, J2 (H1) - Chris already has this harness (3 Dec)", "NOT ORDERED", H(8, "J2"), "Stripped and tinned ends (strip 4 mm PROPOSED); who solders to the shunt module is OPEN",
  [(str(i), n, n, S22, c, "170 " + P, T, "strip + tin") for i, n, c in [(1,"VDD (+5V)","red"),(2,"PIN8 (BMS open)","violet"),(3,"MISO","blue"),(4,"SCK","yellow"),(5,"VSS (GND)","black"),(6,"NSS","white"),(7,"MOSI","green"),(8,"OC / PIN7","grey")]],
  ["Circuit numbers are those moulded on the Molex housing. Pin map: Chris 2026-11-30; BMS board pads checked 2026-12-01.", "Tag each free end with its net name. Module pad locations are not specified here; who solders this end is OPEN."], "SHUNT J2", TIE),
C("C02", "Power taps, J3 (H2)", "PROVISIONAL", H(6, "J3"), "Three separate ring tails",
  [("2","B+","strap-top nut",TW,"red","135 -0/+5 incl. ring "+P,T,BS18),("4","LOAD+","2151 inverter stud",TW,"red / white stripe","110 MAX incl. ring "+P,T,BS18),("6","GND (node A)","node-A nut",TW,"black","340 "+P,T,M8_18),("1, 3, 5","EMPTY","-","-","-","-","none","none")],
  ["B+ and LOAD+ are UNFUSED pack taps up to the BMS board: B+ 135 -0/+5 and LOAD+ 110 mm max (W3: ordered length + board copper <= 178; B+ worst case 140 + 35.0 = 175.0, counted along a path at least 1.4 mm wide (main-battery review pass 11, 3 Dec: 142 cleared by only 1 mm), LOAD+ 110 + 31 = 141; board not yet released). Length tolerance PROPOSED +0/-5 mm on both. 29 mm over the 113 routed for ring, both crimps and slack: check against the real M8 ring before cutting.", "No inline fuse or holder on any wire (Chris 2026-12-01); fuses F201/F202 are on the BMS board."], "POWER J3  -  red; each tail: B+ / LOAD+ / GND", TIE+"; heat shrink over each ring barrel"),
C("C03", "IMD chassis reference (H2b)", "PROVISIONAL", "M3 ring (to BMS plated hole H201)", "M4 ring (rear-plate -y top screw)",
  [("ring","CHASSIS","ring","22 AWG 105C","green/yellow","150 "+P,"M3 ring, 22 AWG, MPN OPEN","M4 ring, 22 AWG, MPN OPEN")],
  ["One end is at H201, NOT at any J3 pin. J3-4 is LOAD+: building it there would put LOAD+ on the shell."], "CHASSIS H201", "heat shrink over both barrels"),
C("C04", "GV14 coil, J4 (H3)", "BLOCKED", H(2, "J4"), "Consigned part: Sensata GV141BAX, own flying leads 38 cm (15 in), NOT cut",
  [("1","X1 (+)","red lead of GV14","supplied by part, gauge unread","red","380 as supplied",T,"part"),("2","X2 (-)","black lead of GV14","supplied by part, gauge unread","black","380 as supplied",T,"part")],
  ["Vendor crimps 39-00-0038 on the part's own leads and fits the housing. Needs the part consigned, or its lead gauge and insulation OD to prove the crimp fits.", "No external diode: Sensata forbids one.", "Layout A: model 221 mm, 275 mm of the 380 mm used; about 105 mm stays as slack (main-battery 2026-12-01)."], "GV14 COIL J4 (distinct colour)", "none on the part's leads"),
C("C05", "Charger relay + AC sense, J6 (H3, H5)", "PROVISIONAL", H(6, "J6"), "TE V23134-B1052-C642 tabs, 6.3 x 0.8 mm (TE Rev 0217 p.3)",
  [("1","COIL + (B+)","86",S20,"yellow","160 "+P,T,QC),("3","COIL - (drive)","85",S20,"yellow / black stripe","160 "+P,T,QC),("5","AC_SENSE","30 (piggyback)",TW,"yellow / red stripe","150 MAX incl. terminal "+P,T,"6.3 x 0.8 mm PIGGYBACK receptacle, MPN OPEN"),("2, 4, 6","EMPTY","-","-","-","-","none","none")],
  ["Pin 30 also carries P1a's receptacle: the piggyback must leave its tab free for P1a. Fit beside 85/86 is NOT measured.", "AC_SENSE length tolerance PROPOSED +0/-5 mm. Mark each tail 86 / 85 / 30. No fuse on the wire; 100 k is on the board."], "RELAY J6 (yellow); tails 86 / 85 / 30", TIE+"; insulating boots on all receptacles"),
C("C06", "Inverter remote, J7 (H3)", "PROVISIONAL", H(2, "J7"), "JST XHP-2 (to NTS-400P CN301)",
  [("1","INV_CN301_A","1",S22,"white","170 "+P,T,XH),("2","INV_CN301_B","2",S22,"brown","170 "+P,T,XH)],
  ["Dry contact: polarity does not matter. Mates: NTS-400P-SPEC 2026-03-26.", "22 AWG, not the 20 AWG in harnesses.md H3: SXH-001T-P0.6 takes 22-28 AWG (DigiKey parameter)."], "INV REMOTE J7", TIE),
C("C07", "Lid button, J8 (H4)", "BLOCKED", H(2, "J8"), "OPEN: button part not chosen",
  [("1","BTN","OPEN",S22,"blue","310 incl. 150 loop "+P,T,"OPEN"),("2","GND","OPEN",S22,"black","310 incl. 150 loop "+P,T,"OPEN")],
  ["Cannot be quoted as finished until the button and its terminals are chosen. A stripped end is a possible fallback, but then somebody wires it at home (against W1)."], "BUTTON J8", TIE+"; 150 mm service loop at the lid end"),
C("C08", "LED board, J5 (H4)", "PROVISIONAL", H(4, "BMS J5"), H(4, "LED board J1"),
  [("1","5V switched","1",S22,"red (orange tag)","140 "+P,T,T),("2","DATA","2",S22,"orange","140 "+P,T,T),("3","GND","3",S22,"black (orange tag)","140 "+P,T,T),("4","GND","4",S22,"black (orange tag)","140 "+P,T,T)],
  ["1:1, same circuit number at both ends (pads read from bms.kicad_pcb and led.kicad_pcb, 2026-12-01).", "140 ordered (main-battery, layout A, 2026-12-01): 37 mm over the 103 model; J3 is next to J5 on the board (no gap to spare), so colour and label carry the mis-mate risk."], "LED ONLY, 2 x 2, J5 (orange)", TIE),
C("C09", "Inverter fan (H6)", "BLOCKED", "Consigned part: SameSky CFM-8015CF-130-301, 80 x 80 x 15, 12 V 0.26 A, 2-wire (no PWM, no tach); own leads, gauge and length NOT READ", "JST XHP-3 (to NTS-400P CN100)",
  [("red","+12V","1","part's lead, gauge unread","red","as supplied, >= 110 needed "+P,"part",XH),("black","-V","2","part's lead, gauge unread","black","as supplied, >= 110 needed "+P,"part",XH)],
  ["Fan D54 (main-battery 2026-12-03): 80 mm fan centred on the rear plate (y 0, z 270); modelled lead 59 mm from the fan's +y top corner to CN100, so 110 ordered (model + 50, rounded up).", "CN100-3 is the inverter's PWM OUTPUT and this fan has no PWM input: cavity 3 stays empty.", "SXH-001T-P0.6 takes 22-28 AWG: confirm the fan's lead gauge from the SameSky drawing before quoting. If the leads are longer than needed, tie up the surplus; don't cut the part's leads (main-battery rule)."], "FAN CN100", "none"),
C("C10", "P1a charger + to relay", "BLOCKED", "Ferrule (NPB-360-12TB V+ screw terminal)", "Relay pin 30, 6.3 x 0.8 mm",
  [("V+","CHG +","30",P10,"red","200 "+P,FER,"6.3 x 0.8 mm receptacle for 10 AWG, MPN OPEN")],
  ["Charger screw-terminal wire range, V+/V- order and location are unconfirmed. Receptacle must mate with C05's piggyback and rate 20 A continuous.", "Review pass 10: the P1a/P1b FASTON pull is refused as drawn; main-battery may move the relay or use 90 deg receptacles."], "P1a CHG+ RELAY 30", "insulating boot; heat shrink"),
C("C11", "P1b relay to 2151 charger stud", "BLOCKED", "Relay pin 87, 6.3 x 0.8 mm", "Ring (2151 charger stud)",
  [("87","CHG + fused","stud",P10,"red","320 "+P,"6.3 x 0.8 mm receptacle for 10 AWG, MPN OPEN",BS38)],
  ["Studs M8 (5/16 in) per main-battery 2026-12-01, from a search summary of the maker page, not confirmed on the part.", "Same review pass 10 hold as C10 (bend 1.9 x OD at the FASTON)."], "P1b RELAY 87", "insulating boot; heat shrink"),
C("C12", "P2 charger -", "PROVISIONAL", "Ferrule (NPB-360-12TB V- screw terminal)", "Ring (shunt node B, M8)",
  [("V-","CHG -","node B",P10,"black","220 "+P,FER,M8_10+", 90 deg")],
  ["Charger screw-terminal wire range unconfirmed, so the ferrule is too."], "P2 CHG-", "heat shrink over the barrel"),
C("C13", "P3 inverter +", "PROVISIONAL", "Anderson 1327 red, PP45", "Ring (2151 inverter stud)",
  [("TB1 red","INV +","stud",P10,"red","320 "+P,"Anderson 261G2-LPBK",BS38)],
  ["Mates per NTS-400P-SPEC; TB1 not checked on the unit. 41 A, 50 A MRBF. 261G2-LPBK takes 10-14 AWG.", "Stud M8 (main-battery 2026-12-01, not confirmed on the part). Pass 10 bend: 1.4 x OD, listed, not fixed."], "P3 INV+", "heat shrink over the ring barrel"),
C("C14", "P4 inverter -", "PROVISIONAL", "Anderson 1327G6 black, PP45", "Ring (shunt node B, M8)",
  [("TB1 black","INV -","node B",P10,"black","210 "+P,"Anderson 261G2-LPBK",M8_10)],
  ["TB1 not checked on the unit."], "P4 INV-", "heat shrink over the ring barrel"),
C("C15", "A1 mains in, 120 V", "BLOCKED", "OPEN: lid IEC C14 inlet not chosen (6.3 mm tabs assumed)", "L-com ACPWRC-C13LR, right-angle C13, screw terminals",
  [("L","LINE","L",M18,"black","350 incl. 150 loop "+P,QC,"C13 screw"),("N","NEUTRAL","N",M18,"white","350 incl. 150 loop "+P,QC,"C13 screw"),("PE","EARTH","PE",M18,"green","350 incl. 150 loop "+P,QC,"C13 screw")],
  ["MAINS. Inlet and its tabs not chosen. C13 part number is from harnesses.md, its 18 AWG fit not checked.", "Needs hipot and earth-continuity test."], "A1 AC IN 120V", "jacket or sleeve OPEN"),
C("C16", "A2 mains out, 120 V", "BLOCKED", "JST VHR-6N (to NTS-400P CN500)", "OPEN: lid NEMA 5-15R not chosen",
  [("6","AC/L","brass (hot)",M18,"black","250 incl. 150 loop "+P,"JST SVH-21T-P1.1","OPEN"),("4","AC/N","silver (neutral)",M18,"white","250 incl. 150 loop "+P,"JST SVH-21T-P1.1","OPEN"),("1","FG","ground",M18,"green","250 incl. 150 loop "+P,"JST SVH-21T-P1.1","OPEN"),("2, 3, 5","EMPTY","-","-","-","-","none","none")],
  ["MAINS. Pinout: NTS-400P-SPEC 2026-03-26 p.6. Outlet part and terminals not chosen.", "Review pass 10 refuses the present A2 bend (1.3 x OD at CN500): the length will probably grow."], "A2 AC OUT 120V", "jacket or sleeve OPEN"),
C("C17", "A3 earth bonds", "BLOCKED", "M4 ring, one barrel, two wires (chassis, front +y top screw)", "OPEN: inlet PE tab and outlet ground terminal",
  [("ring","PE inlet","inlet PE",M18,"green","290 incl. 150 loop "+P,"M4 ring, 2 x 18 AWG, MPN OPEN","OPEN"),("ring","PE outlet","outlet ground",M18,"green","300 incl. 150 loop "+P,"(same barrel)","OPEN")],
  ["The inlet PE and outlet ground each also take C15 / C16's earth: how two wires join each terminal is not specified."], "PE", "heat shrink over the barrel"),
]
COL = {"PROVISIONAL": "#b36b00", "BLOCKED": "#b00020", "NOT ORDERED": "#555555"}
WC = dict(red="#d22", black="#111", white="#bbb", yellow="#d8b400", green="#1a8f3c", blue="#2457c5", violet="#8040b0", grey="#888", brown="#7a4a22", orange="#f07800")
wrap = lambda s, n: "\n".join(textwrap.wrap(s, n)) or s
def sheet(c):
    f = plt.figure(figsize=(11.69, 8.27)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(210, 0); ax.axis("off")
    tx = lambda x, y, s, **k: ax.text(x, y, s, va=k.pop("va", "top"), **{"fontsize": 9, **k})
    ax.add_patch(Rectangle((8, 8), 281, 194, fill=False, lw=1))
    tx(13, 12, f"{c['id']}  {c['name']}", fontsize=16, weight="bold")
    tx(284, 13, c["status"], fontsize=13, weight="bold", color=COL[c["status"]], ha="right")
    tx(13, 21, f"Battery pack, 12.8 V, qty 1. Sheet date {DATE}. Not to scale. All lengths in mm, end of connector to end of connector unless stated. PROV = provisional, not released for build.", fontsize=8)
    n = len(c["wires"]); step = 8 if n < 6 else 5.2; y0 = 44
    for x, k, t in ((13, "a", "END A"), (214, "b", "END B")):
        ax.add_patch(Rectangle((x, 28), 70, 14 + step * n, fc="#f3f3f3", ec="k"))
        tx(x + 2, 29.5, wrap(t + ": " + c[k], 42), fontsize=6.8, weight="bold")
    for i, w in enumerate(c["wires"]):
        y = y0 + step * i
        tx(81, y, w[0], ha="right", va="center"); tx(216, y, w[2], va="center")
        if w[1] == "EMPTY": tx(148, y, "no wire (cavities empty)", ha="center", va="center", fontsize=8); continue
        ax.plot([83, 214], [y, y], color=WC.get(w[4].split()[0], "#1a8f3c" if "green" in w[4] else "k"), lw=2.2, ls="--" if "NOT FITTED" in w[2] else "-")
        tx(148, y - .6, f"{w[1]}   {w[5]}", ha="center", va="bottom", fontsize=8)
    y = 48 + step * n + 2
    hdr = ["A pin", "Net", "B pin", "Wire", "Colour", "Length", "Terminal A", "Terminal B"]; wd = [.06, .13, .12, .16, .11, .12, .15, .15]; wc = [9, 23, 20, 28, 18, 21, 26, 26]
    rows = [[wrap(v, k) for v, k in zip(w, wc)] for w in c["wires"]]
    lines = [max(v.count("\n") + 1 for v in r) for r in rows]
    hs = [5] + [3.4 * l + 1.8 for l in lines]; tot = sum(hs)
    for r, h in zip([hdr] + rows, hs):
        x = 13
        for v, w in zip(r, wd):
            ax.add_patch(Rectangle((x, y), w * 271, h, fc="#ddd" if r is hdr else "w", ec="#666", lw=.6))
            tx(x + 1, y + 1, v, fontsize=7, weight="bold" if r is hdr else "normal"); x += w * 271
        y += h
    y += 4
    for head, body in [("Label (heat-shrink, both ends)", c["label"]), ("Sleeve / strain relief (PROPOSED)", c["sleeve"]),
                       ("Length tolerance (PROPOSED)", "+10 / -0 mm unless a note says otherwise"), ("Test", "100 % continuity and pin-to-pin; IPC/WHMA-A-620 class 2 (PROPOSED)")]:
        tx(13, y, head + ":", fontsize=8, weight="bold"); tx(72, y, wrap(body, 130), fontsize=8); y += 5 * (1 + wrap(body, 130).count("\n"))
    for k in c["notes"]:
        s = wrap("- " + k, 165); tx(13, y, s, fontsize=8); y += 4.2 * (1 + s.count("\n"))
    assert y < 200, (c["id"], y)
    return f
with PdfPages("all_cables.pdf") as pp:
    for c in CABLES:
        f = sheet(c); pp.savefig(f); f.savefig(f"sheets/{c['id']}.pdf"); plt.close(f)
B = collections.defaultdict(lambda: [0, []])
def add(kind, item, q, cid):
    e = B[(kind, item)]; e[0] += q
    if cid not in e[1]: e[1].append(cid)
for c in CABLES:
    if c["status"] == "NOT ORDERED": continue
    for k in "ab":
        if c[k].startswith(("Molex", "JST", "Anderson", "L-com", "Consigned")): add("consigned part" if c[k].startswith("Cons") else "housing", c[k].split(" (to")[0].replace("Consigned part: ", ""), 1, c["id"])
    for w in c["wires"]:
        if w[1] == "EMPTY": continue
        for t in w[6:8]:
            if t not in ("part", "none", "strip + tin", "C13 screw", "(same barrel)"): add("terminal", "unselected (lid part open)" if t == "OPEN" else t, 1, c["id"])
        if "part" not in w[3]:
            add("wire (mm)", f"{w[3]}, {w[4]}", int(w[5].split()[0]), c["id"])
SRC = [("Molex 39", "Mini-Fit Jr 5557/5556 per harnesses.md s3; number Active on DigiKey 2026-12-01"), ("JST", "NTS-400P-SPEC 2026-03-26; Active on DigiKey 2026-12-01"), ("Anderson", "NTS-400P-SPEC 2026-03-26; Active on DigiKey 2026-12-01"), ("L-com", "harnesses.md A1; not checked"), ("Sensata", "GV14 datasheet; spec/interface.md"), ("Sunon", "Sunon D04111330G-01 p.6")]
with open("bom.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["type", "item", "quantity", "cables", "status", "source"])
    for (k, i), (q, cs) in sorted(B.items()):
        op = "OPEN" in i or "unselected" in i
        src = next((s for p, s in SRC if p in i), "harnesses.md s3 (spec only, vendor to propose MPN)" if op else "harnesses.md s3" + ("; OD limit 1.85 mm from its Mini-Fit note, 39-00-0038 drawing not read" if "1.85" in i else ""))
        w.writerow([k, i, q, " ".join(cs), "OPEN" if op else ("PROVISIONAL length" if k.startswith("wire") else ("unconfirmed" if "L-com" in i else "selected")), src])

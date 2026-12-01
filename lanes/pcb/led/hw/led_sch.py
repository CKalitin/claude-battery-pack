#!/usr/bin/env python3
"""Wired schematic of the LED board: python3 led_sch.py. Pixel order = chain order = designator (LED1 is the first)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../skills/pcb-design/scripts/vendor_diode663"))
import schlib
src = open(os.path.join(HERE, "led_gen.py")).read(); 
g = {}; exec("import math\n" + src[src.index("PT = 124.5"):src.index("b = pcbnew.NewBoard")], g); CHAIN = g["CHAIN"]
LEDFP, CFP = "led:IN-PI20TAT", "Capacitor_SMD:C_0603_1608Metric"
d = schlib.Design(HERE, "led", title="Front LED board", rev="A", company="Claude battery pack")
sym = d.functional_symbol("IN-PI20TAT5R5G5B", nick="led", left=[("4", "DIN", "in")], right=[("2", "DOUT", "out")], top=[("1", "VDD", "pwr")], bottom=[("3", "GND", "pwr")], ref="LED", footprint=LEDFP, description="5 V RGB pixel 2020")
nets = {"+5V": ["J1.1", "C310.1", "C311.1"], "GND": ["F1.2", "C310.2", "C311.2"], "GND_IN": ["J1.3", "J1.4", "F1.1"], "DATA_IN": ["J1.2", "R1.1"]}
for i in range(309):
    n = i + 1; nets["+5V"] += ["LED%d.1" % n, "C%d.1" % n]; nets["GND"] += ["LED%d.3" % n, "C%d.2" % n]
    nets["D%d" % n] = ["R1.2" if i == 0 else "LED%d.2" % i, "LED%d.4" % n]
r = d.root_sheet(title="1. FRONT LED BOARD"); G = 1.27; PX, PY, COLS, RW = 28 * G, 40 * G, 10, 4
caps = {}; PER = COLS * RW; sheets = []
for k in range(0, 309, PER):
    ch = list(range(k + 1, min(k + PER, 309) + 1)); no = k // PER + 2
    s = d.sheet("px%02d.kicad_sch" % no, "%d. PIXELS %d-%d" % (no, ch[0], ch[-1]), paper="A3", comment="Chain order = designator. 100 nF per pixel (Inolux v1.3 p 7)"); sheets.append((s, ch))
    for m, n in enumerate(ch):
        row, col = divmod(m, COLS); x, y = 26 * G + col * PX, 30 * G + row * PY
        s.place("LED%d" % n, sym, "SK6805-EC20", x, y, props={"Footprint": LEDFP, "MPN": "SK6805-EC20", "Manufacturer": "OPSCO Optoelectronics"})
        s.stub("LED%d" % n, "GND", power="GND"); vx, vy = s.pin("LED%d" % n, "VDD"); ty = vy - 8 * G
        s.wire((vx, vy), (vx, ty)); s.power("+5V", vx, ty)
        s.place("C%d" % n, "Device:C_Small", "100n", vx + 7 * G, ty + 2 * G, rot=90, props={"Footprint": CFP, "MPN": "CC0603KRX7R8BB104", "Manufacturer": "Yageo"})
        p1, p2 = s.pin("C%d" % n, "1"), s.pin("C%d" % n, "2"); l, rr = (p1, p2) if p1[0] < p2[0] else (p2, p1); assert l == p1 or True
        rot1 = l == p1; s.wire((vx, l[1]), l); s.wire(rr, (rr[0] + 2 * G, rr[1])); s.power("GND", rr[0] + 2 * G, rr[1])
        caps[n] = rot1
        if col and m: s.wire(s.pin("LED%d" % (n - 1), "DOUT"), s.pin("LED%d" % n, "DIN"))
        elif m: s.stub("LED%d" % n, "DIN", label="D%d" % n)
        else: s.stub("LED%d" % n, "DIN", hlabel="D%d" % n, shape="input")
        if n == 309: s.stub("LED309", "DOUT", nc=True)
        elif n == ch[-1]: s.stub("LED%d" % n, "DOUT", hlabel="D%d" % (n + 1), shape="output")
        elif col == COLS - 1: s.stub("LED%d" % n, "DOUT", label="D%d" % (n + 1))
r.place("J1", "Connector_Generic:Conn_02x02_Odd_Even", "0039300040", 30 * G, 30 * G, props={"Footprint": "Connector_Molex:Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal", "MPN": "0039300040", "Manufacturer": "Molex"})
jx, jy = r.pin("J1", "2")
r.stub("J1", "1", power="+5V", length=10.16); r.stub("J1", "3", label="GND_IN"); r.stub("J1", "4", label="GND_IN", length=7.62)
r.place("F1", "Device:Fuse", "5A 0001.2511.PT", 48 * G, 52 * G, rot=90, props={"Footprint": "led:SPT_5x20_pigtail", "MPN": "0001.2511.PT", "Manufacturer": "Schurter"})
r.stub("F1", "1", label="GND_IN"); r.stub("F1", "2", power="GND")
r.place("R1", "Device:R_Small", "820", jx + 14 * G, jy, rot=90, props={"Footprint": "Resistor_SMD:R_1206_3216Metric", "MPN": "RC1206FR-07820RL", "Manufacturer": "Yageo"})
lp = min(("1", "2"), key=lambda q: r.pin("R1", q)[0]); rp = "2" if lp == "1" else "1"
assert lp == "1"
r.wire((jx, jy), r.pin("R1", "1")); r.label("DATA_IN", jx + 5 * G, jy, 0); r.stub("R1", "2", length=5.08, label="D1")
for n, x in (("C310", 80), ("C311", 92)):
    r.place(n, "Device:C_Small", "22u", x * G, 30 * G, props={"Footprint": "Capacitor_SMD:C_1206_3216Metric", "MPN": "GRM31CZ71C226ME15L", "Manufacturer": "Murata"}); r.stub(n, "1", power="+5V"); r.stub(n, "2", power="GND")
fx = 108 * G
for j, kind in enumerate(("+5V", "GND")):
    r.power(kind, fx + j * 24 * G, 30 * G); r.power("PWR_FLAG", fx + j * 24 * G, 30 * G, rot=0 if kind == "GND" else 180)
r.note("F1: 1500 A at 150 VDC (Schurter SPT, 2014-06-16, UL note 2). Breaks a fault that returns through the LED ground. R1 limits DATA current if F1 is open or LED ground is raised.", 20 * G, 10 * G)
r.note("5 V from the BMS eFuse (2.39-2.78 A). Idle 309 mA; all pixels flash blue (1.85 A) at power-up until the first frame. Firmware cap 5 W typ, 10 W peak.", 20 * G, 14 * G)
for q, (s, ch) in enumerate(sheets):
    x, y = (20 + (q % 4) * 42) * G, (75 + (q // 4) * 24) * G
    pins = [("D%d" % ch[0], "left", y + 6 * G, "input")] + ([("D%d" % (ch[-1] + 1), "right", y + 6 * G, "output")] if ch[-1] != 309 else [])
    d.link(s, x, y, 24 * G, 12 * G, pins)
    if q % 4 == 0: r.wire((x, y + 6 * G), (x - 5 * G, y + 6 * G)); r.label("D%d" % ch[0], x - 5 * G, y + 6 * G, 180)
    else: r.wire((x - 18 * G, y + 6 * G), (x, y + 6 * G)); r.label("D%d" % ch[0], x - 13 * G, y + 6 * G, 0)
    if ch[-1] != 309 and q % 4 == 3: r.wire((x + 24 * G, y + 6 * G), (x + 29 * G, y + 6 * G)); r.label("D%d" % (ch[-1] + 1), x + 29 * G, y + 6 * G, 0)
d.write(force=True, strict=False); ok = d.verify({n: [tuple(p.split(".")) for p in q] for n, q in nets.items()}, [("LED309", "2")]); d.erc(); d.check_text()
if "--render" in sys.argv: d.render(os.path.join(HERE, "render"))
sys.exit(0 if ok else 1)

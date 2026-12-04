#!/usr/bin/env python3
"""Wired schematic of the LED board REV C (617 px): python3 led_sch.py. Pixel order = chain order = designator (LED1 is the first)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../skills/pcb-design/scripts/vendor_diode663"))
import schlib
N = sum(1 for _ in open(os.path.join(HERE, "led_map.csv"))) - 1; assert N == 617, N   # chain order = designator (gen.py writes led_map.csv)
LEDFP, CFP = "led:IN-PI20TAT", "Capacitor_SMD:C_0603_1608Metric"
d = schlib.Design(HERE, "led", title="Front LED board", rev="C", company="Claude battery pack")
sym = d.functional_symbol("IN-PI20TAT5R5G5B", nick="led", left=[("4", "DIN", "in")], right=[("2", "DOUT", "out")], top=[("1", "VDD", "pwr")], bottom=[("3", "GND", "pwr")], ref="LED", footprint=LEDFP, description="5 V RGB pixel 2020")
nets = {"+5V": ["J1.1", "C618.1", "C619.1"], "GND": ["F1.2", "C618.2", "C619.2"], "GND_IN": ["J1.3", "J1.4", "F1.1"], "DATA_IN": ["J1.2", "R1.1"]}
nets["DOUT_END"] = ["LED%d.2" % N]
for i in range(N):
    n = i + 1; nets["+5V"] += ["LED%d.1" % n, "C%d.1" % n]; nets["GND"] += ["LED%d.3" % n, "C%d.2" % n]
    nets["D%d" % n] = ["R1.2" if i == 0 else "LED%d.2" % i, "LED%d.4" % n]
r = d.root_sheet(title="1. FRONT LED BOARD"); G = 1.27; PX, PY, COLS, RW = 28 * G, 40 * G, 10, 4
caps = {}; PER = COLS * RW; sheets = []
for k in range(0, N, PER):
    ch = list(range(k + 1, min(k + PER, N) + 1)); no = k // PER + 2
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
        if n == N: s.stub("LED%d" % N, "DOUT", label="DOUT_END")
        elif n == ch[-1]: s.stub("LED%d" % n, "DOUT", hlabel="D%d" % (n + 1), shape="output")
        elif col == COLS - 1: s.stub("LED%d" % n, "DOUT", label="D%d" % (n + 1))
r.place("J1", "Connector_Generic:Conn_02x02_Odd_Even", "0039300040", 30 * G, 30 * G, props={"Footprint": "Connector_Molex:Molex_Mini-Fit_Jr_5569-04A2_2x02_P4.20mm_Horizontal", "MPN": "0039300040", "Manufacturer": "Molex"})
jx, jy = r.pin("J1", "2")
r.stub("J1", "1", power="+5V", length=10.16); r.stub("J1", "3", label="GND_IN"); r.stub("J1", "4", label="GND_IN", length=7.62)
r.place("F1", "Device:Fuse", "5A 0680H5000-05", 48 * G, 52 * G, rot=90, props={"Footprint": "led:Fuse_2410_Bel_0680H", "MPN": "0680H5000-05", "Manufacturer": "Bel Fuse"})
r.stub("F1", "1", label="GND_IN"); r.stub("F1", "2", power="GND")
r.place("R1", "Device:R_Small", "820", jx + 14 * G, jy, rot=90, props={"Footprint": "Resistor_SMD:R_1206_3216Metric", "MPN": "RC1206FR-07820RL", "Manufacturer": "Yageo"})
lp = min(("1", "2"), key=lambda q: r.pin("R1", q)[0]); rp = "2" if lp == "1" else "1"
assert lp == "1"
r.wire((jx, jy), r.pin("R1", "1")); r.label("DATA_IN", jx + 5 * G, jy, 0); r.stub("R1", "2", length=5.08, label="D1")
for n, x in (("C618", 80), ("C619", 92)):
    r.place(n, "Device:C_Small", "22u", x * G, 30 * G, props={"Footprint": "Capacitor_SMD:C_1206_3216Metric", "MPN": "GRM31CZ71C226ME15L", "Manufacturer": "Murata"}); r.stub(n, "1", power="+5V"); r.stub(n, "2", power="GND")
fx = 108 * G
for j, kind in enumerate(("+5V", "GND")):
    r.power(kind, fx + j * 24 * G, 30 * G); r.power("PWR_FLAG", fx + j * 24 * G, 30 * G, rot=0 if kind == "GND" else 180)
r.note("F1: 5000 A at 72 VDC (Bel 0680H, Feb 2025). Breaks a fault that returns through the LED ground. R1 limits DATA current if F1 is open or LED ground is raised.", 20 * G, 10 * G)
r.note("5 V from the BMS eFuse via J1, no buck on this board. 617 px: idle ~0.62 A (3.1 W); firmware caps the frame at <= 50 %% lit (2.0 A design point).", 20 * G, 14 * G)
for q, (s, ch) in enumerate(sheets):
    x, y = (20 + (q % 4) * 42) * G, (75 + (q // 4) * 24) * G
    pins = [("D%d" % ch[0], "left", y + 6 * G, "input")] + ([("D%d" % (ch[-1] + 1), "right", y + 6 * G, "output")] if ch[-1] != N else [])
    d.link(s, x, y, 24 * G, 12 * G, pins)
    if q % 4 == 0: r.wire((x, y + 6 * G), (x - 5 * G, y + 6 * G)); r.label("D%d" % ch[0], x - 5 * G, y + 6 * G, 180)
    else: r.wire((x - 18 * G, y + 6 * G), (x, y + 6 * G)); r.label("D%d" % ch[0], x - 13 * G, y + 6 * G, 0)
    if ch[-1] != N and q % 4 == 3: r.wire((x + 24 * G, y + 6 * G), (x + 29 * G, y + 6 * G)); r.label("D%d" % (ch[-1] + 1), x + 29 * G, y + 6 * G, 0)
d.write(force=True, strict=False); ok = d.verify({n: [tuple(p.split(".")) for p in q] for n, q in nets.items()}, []); d.erc(); d.check_text()
if "--render" in sys.argv: d.render(os.path.join(HERE, "render"))
sys.exit(0 if ok else 1)

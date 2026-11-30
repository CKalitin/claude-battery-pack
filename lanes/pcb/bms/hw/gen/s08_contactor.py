"""Sheet 8: CONTACTOR. GV14 coil low side: two BSZ146N10LS5 in series (ESP32 AND BQ76952
DDSG), one 5 V buffer per gate, BAS116 on the upper gate, gate-sense self-test.
Audits: design/parts/gv14-driver.md, self-test.md.

Also holds the helpers shared with sheets 9-11 (two-FET series AND, switched-output sense,
note tables), so repeated circuits are specified and drawn identically."""
from common import at, down, gnd, place, place_pin, rail, schlib, series

NUM = 8
TITLE = "8. CONTACTOR"
PAPER = "A4"
PORTS = {"GV14_X2": "passive", "GV14_EN": "input", "BQ_DDSG": "input", "BQ_REG2": "input", "SNS_GV14": "output"}


# ===========================================================================
# Shared helpers (sheets 8-11)
# ===========================================================================
FLAG = "(!)"      # marks an unconfirmed value (KiCad's stroke font has no warning sign)


def para(s, x, top, text, size=1.0):
    """Left-aligned note whose first line starts at `top` (KiCad centres notes
    vertically on their anchor)."""
    h = schlib.text_extent(text, size)[1]
    s.note(text, round(x, 2), round(top + h / 2, 2), size)
    return top + h


def done(s, layout=None):
    """Arrange the blocks without text relief: relief moves table cells and notes."""
    s.arrange(relieve=False, layout=layout)
    s._relieved = True


def table(s, x, y, rows, widths, size=1.0):
    """Note table: one note per cell so the columns line up; first row bold."""
    for j, row in enumerate(rows):
        cx = x
        for w, cell in zip(widths, row):
            s.note(cell, round(cx, 2), round(y + j * 2.54, 2), size, bold=(j == 0))
            cx += w


def buffer(sh):
    return sh.part("U", "Logic_LevelTranslator:SN74LV1T34DBV", "SN74LV1T34DBVR",
                   "Package_TO_SOT_SMD:SOT-23-5", "SN74LV1T34DBVR", "Texas Instruments")


def bas116(sh):
    # BAS21 symbol = single diode on SOT-23 with the BAS116 pinout (1 A, 2 NC, 3 K)
    return sh.part("D", "Diode:BAS21", "BAS116LT1G", "Package_TO_SOT_SMD:SOT-23",
                   "BAS116LT1G", "onsemi", Description="low-leakage diode, 75 V")


def stack_spec(sh, load, mid, upper, lower, fet):
    """Two series low-side FETs, each gate from its own 3.3 V -> 5 V buffer.
    upper/lower: dict(sig=net, rg=(value, size), gate_pd=bool, clamp=bool, tag=str).
    fet: dict(lib, value, fp, mpn, mfr, G, S=(pins), D=(pins))."""
    out = []
    for ch in (upper, lower):              # vcc: the BQ side uses BQ_REG2 so no +5V fault can drive both gates (review E1)
        c = dict(ch)
        c["r_in"] = sh.R("100k")
        c["u"] = buffer(sh)
        c["c"] = sh.C("100n", "50V", "X7R", "0603")
        c["r_g"] = sh.R(ch["rg"][0], size=ch["rg"][1])
        c["r_pd"] = sh.R("100k") if ch["gate_pd"] else None
        c["q"] = sh.part("Q", fet["lib"], fet["value"], fet["fp"], fet["mpn"], fet["mfr"])
        c["d"] = bas116(sh) if ch["clamp"] else None
        out.append(c)
    for i, c in enumerate(out):
        u, q, tag = c["u"], c["q"], c["tag"]
        drain, source = (load, mid) if i == 0 else (mid, "GND")
        sh.conn(c["sig"], (c["r_in"], 1), (u, 2))
        sh.conn(c.get("vcc", "+5V"), (u, 5), (c["c"], 1))
        sh.conn("GND", (u, 3), (c["c"], 2), (c["r_in"], 2))
        sh.nc_pins(u, 1)
        sh.conn(f"BUF_{tag}", (u, 4), (c["r_g"], 1))
        sh.conn(f"GATE_{tag}", (c["r_g"], 2), (q, fet["G"]))
        if c["r_pd"]:
            sh.conn(f"GATE_{tag}", (c["r_pd"], 1))
            sh.conn("GND", (c["r_pd"], 2))
        if c["d"]:
            sh.conn(f"GATE_{tag}", (c["d"], 3))
            sh.conn(mid, (c["d"], 1))
            sh.nc_pins(c["d"], 2)
        sh.conn(drain, *[(q, p) for p in fet["D"]])
        sh.conn(source, *[(q, p) for p in fet["S"]])
    return dict(ch=out, fet=fet, load=load, mid=mid)


CH_PITCH = 38.1


def stack_draw(sh, s, st, x0, y0):
    """Draw the two channels from input labels at x0; upper gate row at y0, lower one
    CH_PITCH below. Returns the x of the FET drain/source column."""
    fet = st["fet"]
    xq = x0 + 76.2
    col = None
    for i, c in enumerate(st["ch"]):
        y = y0 + CH_PITCH * i
        # input: label -> 100k pull-down -> buffer
        s.hlabel(c["sig"], x0, y, angle=180, shape="input")
        pd = (x0 + 7.62, y)
        s.wire((x0, y), pd, (x0 + 15.24, y))
        down(sh, s, c["r_in"], pd)
        u = c["u"]
        xu = x0 + 22.86
        place(sh, s, u, xu, y)
        s.nc(u, 1)
        vcc = s.pin(u, 5)
        top = (xu, y - 15.24)
        s.wire(vcc, top)
        cap = (xu + 10.16, y - 15.24)
        if c.get("vcc", "+5V") == "+5V":
            rail(s, top, "+5V")
        else:
            s.wire(top, at(top, -7.62, 0))
            s.hlabel(c["vcc"], *at(top, -7.62, 0), angle=180, shape="input")
        s.wire(top, cap)
        down(sh, s, c["c"], cap)
        gnd(s, s.pin(u, 3), 0)
        # gate network
        a = (x0 + 33.02, y)
        s.wire(s.pin(u, 4), a)
        b = series(sh, s, c["r_g"], a)
        place(sh, s, c["q"], xq, y)
        g = s.pin(c["q"], fet["G"])
        pts = [b]
        if c["r_pd"]:
            n = (x0 + 48.26, y)
            down(sh, s, c["r_pd"], n)
            pts.append(n)
        d = c["d"]
        if d:
            xd = x0 + 60.96
            pts.append((xd, y))
        pts.append(g)
        s.wire(*pts)
        col = s.pin(c["q"], fet["D"][0])[0]
        if d:
            place_pin(sh, s, d, 3, (xd, y + 2.54), rot=270)
            s.wire((xd, y), (xd, y + 2.54))
            s.wire(s.pin(d, 1), (xd, y + 12.7), (col, y + 12.7))
    qu, ql = st["ch"][0]["q"], st["ch"][1]["q"]
    # load net up out of the upper drain
    du = s.pin(qu, fet["D"][0])
    ld = (col, y0 - 10.16)
    s.wire(du, ld, (col + 12.7, ld[1]))
    s.hlabel(st["load"], col + 12.7, ld[1], angle=0, shape="passive")
    # mid node
    su = s.pin(qu, fet["S"][0])
    dl = s.pin(ql, fet["D"][0])
    mid_y = y0 + 12.7
    s.wire(su, (col, mid_y), (col, y0 + 22.86), dl)
    s.label(st["mid"], col, y0 + 22.86, angle=180)
    gnd(s, s.pin(ql, fet["S"][0]), 2.54)
    return col


def sense_spec(sh, node, out, bleed=None):
    """Switched-output sense (self-test.md): node -> 47k -> BSS138 gate, 18 V zener
    gate clamp, open drain to a GPIO. bleed = optional node-to-GND resistor value."""
    sn = dict(node=node, out=out)
    sn["r_b"] = sh.R(bleed, size="0603") if bleed else None
    sn["r"] = sh.R("47k", size="0805")
    sn["z"] = sh.part("D", "Device:D_Zener", "MMSZ5248B 18V", "Diode_SMD:D_SOD-123",
                      "MMSZ5248B-7-F", "Diodes Inc.", Description="18 V zener, gate clamp")
    sn["q"] = sh.part("Q", "Transistor_FET:BSS138", "BSS138LT1G",
                      "Package_TO_SOT_SMD:SOT-23", "BSS138LT1G", "onsemi")
    sh.conn(node, (sn["r"], 1))
    sh.conn("SNS_G", (sn["r"], 2), (sn["z"], 1), (sn["q"], 1))
    sh.conn("GND", (sn["z"], 2), (sn["q"], 2))
    sh.conn(out, (sn["q"], 3))
    if sn["r_b"]:
        sh.conn(node, (sn["r_b"], 1))
        sh.conn("GND", (sn["r_b"], 2))
    return sn


def sense_draw(sh, s, sn, x0, y0):
    """Node label at (x0, y0), signal flowing right to the SNS_ label."""
    s.label(sn["node"], x0, y0, angle=180)
    if sn["r_b"]:
        n = (x0 + 7.62, y0)
        down(sh, s, sn["r_b"], n)
        a = (n[0] + 10.16, y0)
        s.wire((x0, y0), n, a)
    else:
        a = (x0 + 5.08, y0)
        s.wire((x0, y0), a)
    b = series(sh, s, sn["r"], a)
    z = (b[0] + 7.62, y0)
    place_pin(sh, s, sn["z"], 1, at(z, 0, 2.54), rot=270)
    s.wire(z, at(z, 0, 2.54))
    gnd(s, s.pin(sn["z"], 2), 0)
    q = sn["q"]
    place_pin(sh, s, q, 1, (z[0] + 12.7, y0))
    s.wire(b, z, s.pin(q, 1))
    d = s.pin(q, 3)
    end = (d[0] + 7.62, d[1] - 2.54)
    s.wire(d, (d[0], end[1]), end)
    s.hlabel(sn["out"], *end, angle=0, shape="output")
    gnd(s, s.pin(q, 2), 2.54)


# ===========================================================================
# Sheet 8
# ===========================================================================
# Si4162DY symbol = generic 8-pin N-FET (1-3 S, 4 G, 5-8 D), the TSDSON-8 pad numbering
BSZ = dict(lib="Transistor_FET:Si4162DY", value="BSZ146N10LS5",
           fp="bms:Infineon_PG-TSDSON-8_FL", mpn="BSZ146N10LS5ATMA1", mfr="Infineon",
           G="4", S=("1", "2", "3"), D=("5", "6", "7", "8"))


def spec(sh):
    sh.st = stack_spec(
        sh, "GV14_X2", "GV14_MID",
        upper=dict(sig="GV14_EN", rg=("1k", "0603"), gate_pd=True, clamp=True, tag="ESP"),
        lower=dict(sig="BQ_DDSG", rg=("100", "0603"), gate_pd=True, clamp=False, tag="BQ", vcc="BQ_REG2"),
        fet=BSZ)
    sh.sn = sense_spec(sh, "GV14_X2", "SNS_GV14")


def draw(sh, s):
    qu, ql = sh.st["ch"][0]["q"], sh.st["ch"][1]["q"]
    du = sh.st["ch"][0]["d"]
    with s.block("GV14 COIL, LOW SIDE: ESP32 AND BQ76952 (HARDWARE AND)"):
        x0, y0 = 40.64, 45.72
        col = stack_draw(sh, s, sh.st, x0, y0)
        para(s, col + 7.62, y0 - 5.08,
             "J4-2 = coil X2 (black).\n"
             "X1 = +BATT at J4-1.\n"
             "CURRENT: 5.2 A pk 75 ms,\n"
             "0.23 A hold (X2, MID,\n"
             "GND return: >= 2 mm,\n"
             "size for 5.5 A).")
        para(s, col + 7.62, y0 + 10.16,
             "NO EXTERNAL COIL CLAMP\n"
             "(no diode, TVS or snubber\n"
             "on X2): Sensata forbids it,\n"
             "the GV14 has an internal\n"
             "TVS. X2 = B+ + 55 V:\n"
             "69.6 V at 14.6 V, ~80 V at\n"
             "the TVS clamp -> 100 V\n"
             "FETs. X2 >= 0.6 mm to logic.")
        yt = y0 + CH_PITCH + 17.78
        table(s, x0 - 15.24, yt,
              [("GV14_EN (ESP32)", "BQ_DDSG", f"{qu} (ESP)", f"{ql} (BQ)", "COIL"),
               ("0", "0", "off", "off", "off"),
               ("1", "0", "on", "off", "off: BQ protection or SHUTDOWN blocks"),
               ("0", "1", "off", "on", "off: firmware has not asked"),
               ("1", "1", "on", "on", "ON")],
              (27.94, 17.78, 20.32, 20.32, 40.64))
        para(s, x0 - 15.24, yt + 13.97,
             "Either FET or buffer stuck on: the other signal still opens the coil. BQ buffer runs on BQ_REG2\n"
             "(5 V, own LDO in the BQ): a +5V overvoltage (buck short, 14.6 V) cannot drive both gates.\n"
             "BQ FET is the lower one: its drain sees <= ~3 V if its gate shorts to drain. REG2 is off\n"
             "before OTP, in SHUTDOWN and on a dead BQ = coil off; 100k pull-downs hold both gates.\n"
             "DDSG: OTP 'DDSG Pin Config'\n"
             f"= 0xAA (active-low, from REG1). LV1T34 VIH <= 2.03 V; ESP32 >= 2.64 V; DDSG >= 2.9 V {FLAG}.\n"
             f"{du}: at turn-off the mid node rises with X2 while the {qu} gate is ground-referenced\n"
             "(est. V_GS -17..-19 V, limit 20 V). The clamp holds V_GS >= -0.9 V; the 1k keeps the\n"
             "buffer current <= 20 mA. Shorted clamp: coil can't close (safe).\n"
             "Pick-up 3.9 A nom, 5.2 A cold (-10 C, 14.6 V): 0.84 W per FET for 75 ms (31 mOhm hot).\n"
             f"Coil at a 10 V pack: 9.3 V >= 8 V pick-up {FLAG} (0.17 Ohm path est.): don't close < 10.5 V.\n"
             f"Gate 9.5 nC: ~6 us ({qu}, 1k), 0.2 us ({ql}, 100R): still a step (no PWM, GV14 note 7).\n"
             f"{FLAG} Bench: scope X2, MID and the upper V_GS at 14.6 V and 20 V.")

    with s.block("SELF-TEST SENSE: X2 -> SNS_GV14"):
        sense_draw(sh, s, sh.sn, 203.2, 45.72)
        para(s, 198.12, 63.5,
             "SNS_GV14 (GPIO4, internal pull-up): LOW = X2 high (> 1.5 V),\n"
             "HIGH = X2 low (< 0.75 V). Gate sense only: no current from B+\n"
             f"in sleep (zener leakage <= 0.1 uA {FLAG} at 14.6 V, hot).\n"
             "18 V zener: V_GS <= 19.5 V (20 V max). 47k: 1.3 mA at 80 V.")
        para(s, 198.12, 76.2,
             "BOOT TEST, contactor open: 50 us RMT pulses (never a\n"
             "software delay), read at 30 us.\n"
             "G0 both off: X2 high (else coil open or both FETs shorted)\n"
             f"G1 ESP32 only: stays high (else {ql} shorted)\n"
             f"G2 DDSG only: stays high (else {qu} shorted)\n"
             "G3 pulse both: low (high: shorted coil or a FET open)\n"
             "G4 1 ms later: high (low: open coil)\n"
             "G2, G3: drive DDSG as a GPO (0x29), then restore 0xAA\n"
             "and read it back.")
    done(s)

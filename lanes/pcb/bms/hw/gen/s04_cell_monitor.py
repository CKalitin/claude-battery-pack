"""Sheet 4: CELL MONITOR. BQ7695204PFBR (SPI + CRC, REG1 3.3 V by default) with its cell-tap
filters, BAT feed, REG0 NPN pre-regulator, thermistor filters, SPI/ALERT interface with the
MISO level shifter, the button input and the OTP pads. Audits: design/parts/bq76952.md,
esp32-pinmap.md, esd.md; TI SLUSE13B Fig. 16-2, Table 16-3."""
from common import at, down, gnd, place, place_pin, rail, series

NUM = 4
TITLE = "4. CELL MONITOR"
PAPER = "A3"
PORTS = {
    "CELL0_TAP": "passive", "CELL1_TAP": "passive", "CELL2_TAP": "passive",
    "CELL3_TAP": "passive", "CELL4_TAP": "passive",
    "FLEX_NTC1": "passive", "FLEX_NTC2": "passive", "FLEX_NTC3": "passive",
    "LOAD_P": "input", "BTN_IN": "input",
    "BQ_REG1": "output", "BQ_DDSG": "output", "BQ_DCHG": "output",
    "BQ_SCLK": "input", "BQ_MOSI": "input", "BQ_CS": "input", "BQ_RST_SHUT": "input",
    "BQ_MISO": "output", "BQ_ALERT": "output", "BUTTON": "output",
}
PORT_SIDES = {p: "left" for p in ("CELL0_TAP", "CELL1_TAP", "CELL2_TAP", "CELL3_TAP",
                                  "CELL4_TAP", "FLEX_NTC1", "FLEX_NTC2", "FLEX_NTC3",
                                  "LOAD_P", "BTN_IN")}

DS_BQ = "https://www.ti.com/lit/ds/symlink/bq76952.pdf"
DS_YAGEO_R = "https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L"
DS_YAGEO_X7R = "https://yageogroup.com/content/datasheet/asset/file/UPY-GPHC_X7R_6_3V-TO-250V"
DS_YAGEO_C0G = "https://yageogroup.com/content/datasheet/asset/file/UPY-GP_NP0_16V-TO-250V"
DS_ERJP = "https://industrial.panasonic.com/cdbs/www-data/pdf/RDO0000/AOA0000C331.pdf"
DS_SAMSUNG = "https://product.samsungsem.com/mlcc/{}.do"
DS_GRM1N = ("https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/"
            "GRM155R71H102KA01-01A-EN_PDF_CERAMICCAPACITORSMD")

CELLS = (16, 3, 2, 1, 0)                       # filtered VC pins, top row first
TAP = {16: "CELL4_TAP", 3: "CELL3_TAP", 2: "CELL2_TAP", 1: "CELL1_TAP", 0: "CELL0_TAP"}
TS = (("FLEX_NTC1", "TS1"), ("FLEX_NTC2", "TS3"), ("FLEX_NTC3", "DFETOFF"))


def para(s, text, x, y, size=1.0):
    """Sheet note, one text item per line from (x, y) down. KiCad centres a multi-line text on
    its anchor, which throws off block outlines; single lines sit where they are put."""
    for i, line in enumerate(text.split("\n")):
        s.note(line, x, round(y + 2.54 * i, 4), size)


def spec(sh):
    def r_yageo(value, size="0402", **kw):
        return sh.R(value, size=size, datasheet=DS_YAGEO_R, **kw)

    def r_erj(value, mpn, size="0603"):
        return sh.R(value, size=size, mpn=mpn, mfr="Panasonic", datasheet=DS_ERJP)

    def c_samsung(value, volt, size, mpn):
        return sh.C(value, volt, "X7R", size, mpn=mpn, mfr="Samsung",
                    datasheet=DS_SAMSUNG.format(mpn[:-1]))

    def bas116():
        return sh.part("D", "Diode:BAS21", "BAS116LT1G", "Package_TO_SOT_SMD:SOT-23",
                       "BAS116LT1G", "onsemi", Description="low-leakage diode, 75 V, <= 5 nA")

    # ---- U: monitor ---------------------------------------------------------
    u = sh.u = sh.part("U", "Battery_Management:BQ7695204PFB", "BQ7695204PFBR",
                       "Package_QFP:TQFP-48_7x7mm_P0.5mm", "BQ7695204PFBR",
                       "Texas Instruments", datasheet=DS_BQ)

    # ---- cell-tap filters ---------------------------------------------------
    sh.r_vc = {n: r_erj("20", "ERJ-PA3F20R0V") for n in CELLS}
    sh.c_vc = {n: c_samsung("220n", "50V", "0603", "CL10B224KB8NNNC") for n in CELLS}
    sh.r_tie = r_erj("100", "ERJ-PA3F1000V")
    for n in CELLS:
        sh.conn(TAP[n], (sh.r_vc[n], 1))
    sh.conn("CELL0_TAP", (sh.r_tie, 1))
    sh.conn("GND", (sh.r_tie, 2))
    sh.conn("VC16", (sh.r_vc[16], 2), (sh.c_vc[16], 1), (u, 48))
    sh.conn("VC3", (sh.r_vc[3], 2), (sh.c_vc[16], 2), (sh.c_vc[3], 1),
            *[(u, p) for p in range(1, 14)])          # VC15 ... VC3 tied together
    sh.conn("VC2", (sh.r_vc[2], 2), (sh.c_vc[3], 2), (sh.c_vc[2], 1), (u, 14))
    sh.conn("VC1", (sh.r_vc[1], 2), (sh.c_vc[2], 2), (sh.c_vc[1], 1), (u, 15))
    sh.conn("VC0", (sh.r_vc[0], 2), (sh.c_vc[0], 1), (u, 16))
    sh.conn("GND", (sh.c_vc[1], 2), (sh.c_vc[0], 2))

    # ---- BAT feed and CP1 ---------------------------------------------------
    sh.d_bat = bas116()
    sh.r_bat = r_erj("100", "ERJ-PA3F1000V")
    sh.c_bat = sh.C("1u", "50V", "X7R", "0805", mpn="CC0805KKX7R9BB105", mfr="Yageo",
                    datasheet=DS_YAGEO_X7R)
    sh.c_bat_hf = sh.C("100p", "50V", "C0G", "0402", mpn="CC0402JRNPO9BN101", mfr="Yageo",
                       datasheet=DS_YAGEO_C0G)
    sh.tp_bat = sh.TP("TP_BAT")
    sh.conn("+BATT", (sh.d_bat, 1))
    sh.conn("BAT_D", (sh.d_bat, 3), (sh.r_bat, 1))
    sh.conn("BQ_BAT", (sh.r_bat, 2), (sh.c_bat, 1), (sh.c_bat_hf, 1), (u, 47), (u, 46),
            (sh.tp_bat, 1))
    sh.conn("GND", (sh.c_bat, 2), (sh.c_bat_hf, 2))
    sh.nc_pins(sh.d_bat, 2)

    # ---- tap-4 OTP pad --------------------------------------------------------
    sh.tp_vc16 = sh.TP("TP_VC16")
    sh.conn("CELL4_TAP", (sh.tp_vc16, 1))

    # ---- fixed pins, PACK, regulator pins ------------------------------------
    sh.r_pack = r_yageo("10k", size="0603")
    sh.conn("LOAD_P", (sh.r_pack, 1))
    sh.conn("PACK", (sh.r_pack, 2), (u, 42))
    sh.conn("GND", (u, 17), (u, 18), (u, 20), (u, 38), (u, 41))   # VSS, SRP, SRN, FUSE, LD
    sh.c_reg18 = sh.C("4.7u", "16V", "X7R", "0805",
                      datasheet=DS_SAMSUNG.format("CL21B475KOFNNN"))
    sh.conn("REG18", (u, 24), (sh.c_reg18, 1))
    sh.conn("GND", (sh.c_reg18, 2))
    sh.c_reg1 = c_samsung("2.2u", "10V", "0603", "CL10B225KP8NNNC")
    sh.tp_reg1 = sh.TP("TP_REG1")
    sh.conn("BQ_REG1", (u, 35), (sh.c_reg1, 1), (sh.tp_reg1, 1))
    sh.conn("GND", (sh.c_reg1, 2))
    sh.r_rst = r_yageo("100k")
    sh.conn("BQ_RST_SHUT", (u, 33), (sh.r_rst, 1))
    sh.conn("GND", (sh.r_rst, 2))
    sh.conn("BQ_SCLK", (u, 26))
    sh.conn("BQ_MOSI", (u, 28))
    sh.conn("BQ_DDSG", (u, 32))
    sh.conn("BQ_DCHG", (u, 31))
    # unused: NC x2, CHG, DSG, PCHG, PDSG, REG2
    sh.nc_pins(u, 19, 44, 45, 43, 40, 39, 34)

    # ---- REG0 NPN pre-regulator -----------------------------------------------
    sh.d_col = bas116()
    sh.r_col = r_erj("100", "ERJ-P06F1000V", size="0805")
    sh.c_col = sh.C("1u", "50V", "X7R", "0805", mpn="CC0805KKX7R9BB105", mfr="Yageo",
                    datasheet=DS_YAGEO_X7R)
    q = sh.q = sh.part("Q", "Transistor_BJT:Q_NPN_BCE", "FCX491ATA",
                       "bms:Diodes_SOT89-3", "FCX491ATA", "Diodes Incorporated",
                       Description="NPN 40 V 1 A, SOT-89: 1 = B, 2 = C (tab), 3 = E")
    sh.r_breg = r_yageo("10M")
    sh.c_regin = c_samsung("22n", "50V", "0402", "CL05B223KB5NNNC")
    sh.conn("+BATT", (sh.d_col, 1))
    sh.conn("COL_D", (sh.d_col, 3), (sh.r_col, 1))
    sh.conn("REG_C", (sh.r_col, 2), (sh.c_col, 1), (q, 2))
    sh.conn("BREG", (u, 37), (q, 1), (sh.r_breg, 1))
    sh.tp_regin = sh.TP("TP_REGIN")
    sh.conn("REGIN", (u, 36), (q, 3), (sh.c_regin, 1), (sh.tp_regin, 1))
    sh.conn("GND", (sh.c_col, 2), (sh.r_breg, 2), (sh.c_regin, 2))
    sh.nc_pins(sh.d_col, 2)

    # ---- thermistor inputs: 3 identical channels --------------------------------
    sh.ts = []
    for (port, net), pin in zip(TS, (21, 23, 30)):
        r = r_erj("1k", "ERJ-PA3F1001V")
        c = sh.C("1n", "50V", "X7R", "0402", mpn="GRM155R71H102KA01D", mfr="Murata",
                 datasheet=DS_GRM1N)
        sh.ts.append((port, net, r, c))
        sh.conn(port, (r, 1))
        sh.conn(net, (r, 2), (c, 1), (u, pin))
        sh.conn("GND", (c, 2))

    # ---- SPI / ALERT interface --------------------------------------------------
    b = sh.u_miso = sh.part("U", "Logic_LevelTranslator:SN74LV1T34DBV", "SN74LV1T34DBVR",
                            "Package_TO_SOT_SMD:SOT-23-5", "SN74LV1T34DBVR",
                            "Texas Instruments", Description="single buffer level shifter")
    sh.c_miso = sh.C("100n", "50V", "X7R", "0402", datasheet=DS_YAGEO_X7R)
    sh.r_miso = r_yageo("100k")
    sh.r_cs = r_yageo("100k")
    sh.r_alert = r_yageo("100k")
    sh.conn("BQ_MISO_RAW", (u, 27), (sh.r_miso, 1), (b, 2))
    sh.conn("BQ_MISO", (b, 4))
    sh.conn("+3V3", (b, 5), (sh.c_miso, 1), (sh.r_cs, 1), (sh.r_alert, 1))
    sh.conn("GND", (b, 3), (sh.c_miso, 2), (sh.r_miso, 2))
    sh.conn("BQ_CS", (u, 29), (sh.r_cs, 2))
    sh.conn("BQ_ALERT", (u, 25), (sh.r_alert, 2))
    sh.nc_pins(b, 1)

    # ---- button -----------------------------------------------------------------
    sh.d_esd = sh.part("D", "Device:D_TVS", "TPD1E10B09DPYR",
                       "Package_SON:Texas_DPY0002A_0.6x1mm_P0.65mm", "TPD1E10B09DPYR",
                       "Texas Instruments", Description="ESD, +/-9 V, <= 100 nA at 5 V")
    sh.r_btn = r_yageo("1k")
    sh.d_btn = bas116()
    sh.r_btn_pu = r_yageo("100k")
    sh.conn("BTN_IN", (sh.d_esd, 1), (sh.r_btn, 1))
    sh.conn("TS2_WAKE", (sh.r_btn, 2), (sh.d_btn, 3), (u, 22))
    sh.conn("BUTTON", (sh.d_btn, 1), (sh.r_btn_pu, 2))
    sh.conn("+3V3", (sh.r_btn_pu, 1))
    sh.conn("GND", (sh.d_esd, 2))
    sh.nc_pins(sh.d_btn, 2)


# ---------------------------------------------------------------------------
def draw(sh, s):
    monitor(sh, s)
    prereg(sh, s)
    thermistors(sh, s)
    interface(sh, s)
    button(sh, s)
    s.arrange(layout=[[["BQ76952 CELL MONITOR", "BQ SPI / ALERT"],
                       ["REG0 PRE-REGULATOR", "BQ THERMISTOR INPUTS", "BUTTON"]]],
              relieve=False)
    s._relieved = True          # hand-placed: keep write() from moving notes after arrange()
    import os
    if os.environ.get("EXTENTS"):
        print({b["title"]: [round(v) for v in s.block_extent(b)] for b in s.blocks},
              s.usable_area("A3"), s.paper)


def monitor(sh, s):
    X, Y = 152.4, 127.0

    def P(dx, dy):
        return (round(X + dx, 4), round(Y + dy, 4))

    u = sh.u
    with s.block("BQ76952 CELL MONITOR, 4S (cells on VC1, VC2, VC3, VC16)"):
        place(sh, s, u, X, Y)
        # ---- cell-tap filters: one row per tap, caps between adjacent rows --------
        row = {16: -55.88, 3: -43.18, 2: -30.48, 1: -17.78, 0: 0.0}
        x_port, x_tie, x_r = -106.68, -99.06, -91.44
        xa, xb = -58.42, -73.66
        jog = {16: -35.56, 3: -38.1, 2: -40.64, 1: -43.18}
        for n in CELLS:
            y = row[n]
            s.hlabel(TAP[n], *P(x_port, y), angle=180, shape="passive")
            if n in (16, 0):
                s.wire(P(x_port, y), P(x_tie, y), P(x_r, y))
            else:
                s.wire(P(x_port, y), P(x_r, y))
            series(sh, s, sh.r_vc[n], P(x_r, y))
        start = x_r + 7.62
        # row wires right of the series resistors
        s.wire(P(start, row[16]), P(xa, row[16]), P(jog[16], row[16]),
               P(jog[16], -40.64), s.pin(u, 48))
        s.wire(P(start, row[3]), P(xb, row[3]), P(xa, row[3]), P(jog[3], row[3]),
               P(jog[3], -38.1), P(-22.86, -38.1))
        s.wire(P(start, row[2]), P(xb, row[2]), P(xa, row[2]), P(jog[2], row[2]),
               P(jog[2], -5.08), s.pin(u, 14))
        s.wire(P(start, row[1]), P(xb, row[1]), P(xa, row[1]), P(jog[1], row[1]),
               P(jog[1], -2.54), s.pin(u, 15))
        s.wire(P(start, row[0]), P(xa, row[0]), s.pin(u, 16))
        # VC15 ... VC3 tied together (Table 16-3)
        ys = [round(-38.1 + 2.54 * i, 4) for i in range(13)]
        for i, y in enumerate(ys):
            s.wire(P(-22.86, y), P(-20.32, y))
            if i:
                s.wire(P(-22.86, ys[i - 1]), P(-22.86, y))
        # differential caps
        for n, lo, x in ((16, 3, xa), (3, 2, xb), (2, 1, xa)):
            s.wire(P(x, row[n]), P(x, row[n] + 2.54))
            place_pin(sh, s, sh.c_vc[n], 1, P(x, row[n] + 2.54))
            s.wire(s.pin(sh.c_vc[n], 2), P(x, row[lo]))
        for n, x in ((1, xb), (0, xa)):
            s.wire(P(x, row[n]), P(x, row[n] + 2.54))
            down(sh, s, sh.c_vc[n], P(x, row[n] + 2.54))
        s.wire(P(x_tie, 0), P(x_tie, 2.54))
        down(sh, s, sh.r_tie, P(x_tie, 2.54))
        place_pin(sh, s, sh.tp_vc16, 1, P(x_tie, row[16]))

        # ---- BAT feed (top), CP1 tied to BAT --------------------------------------
        yb = -73.66
        rail(s, P(-68.58, yb), "+BATT", 2.54)
        s.wire(P(-68.58, yb), P(-63.5, yb))
        place_pin(sh, s, sh.d_bat, 1, P(-63.5, yb), rot=180)
        s.wire(s.pin(sh.d_bat, 3), P(-53.34, yb))
        series(sh, s, sh.r_bat, P(-53.34, yb))
        s.wire(P(-45.72, yb), P(-38.1, yb), P(-22.86, yb), P(0, yb), P(25.4, yb),
               P(35.56, yb))
        for c, x in ((sh.c_bat, -38.1), (sh.c_bat_hf, -22.86)):
            s.wire(P(x, yb), P(x, yb + 2.54))
            down(sh, s, c, P(x, yb + 2.54))
        s.wire(P(0, yb), s.pin(u, 47))
        s.wire(P(25.4, yb), P(25.4, -40.64), s.pin(u, 46))
        place_pin(sh, s, sh.tp_bat, 1, P(35.56, yb))

        # ---- left side: SRP/SRN, NTC pins, RST_SHUT, NC -----------------------------
        s.wire(s.pin(u, 18), P(-22.86, 7.62), P(-22.86, 5.08))
        s.wire(s.pin(u, 20), P(-22.86, 5.08), P(-27.94, 5.08))
        gnd(s, P(-27.94, 5.08), 0)
        for pin, net in ((21, "TS1"), (22, "TS2_WAKE"), (23, "TS3")):
            p = s.pin(u, pin)
            s.wire(p, at(p, -7.62, 0))
            s.label(net, *at(p, -7.62, 0), angle=180)
        rst = s.pin(u, 33)
        n = P(-35.56, 22.86)
        s.wire(rst, n, P(-45.72, 22.86))
        s.wire(n, at(n, 0, 2.54))
        down(sh, s, sh.r_rst, at(n, 0, 2.54))
        s.hlabel("BQ_RST_SHUT", *P(-45.72, 22.86), angle=180, shape="input")
        s.nc(u, 19, 44)
        gnd(s, s.pin(u, 17), 2.54)

        # ---- right side ---------------------------------------------------------------
        s.nc(u, 45, 43, 39, 40, 34)
        fuse = s.pin(u, 38)
        s.wire(fuse, P(30.48, -35.56))
        gnd(s, P(30.48, -35.56), 0)
        ld = s.pin(u, 41)
        s.wire(ld, P(25.4, -17.78))
        gnd(s, P(25.4, -17.78), 0)
        pk = s.pin(u, 42)
        s.wire(pk, P(30.48, -22.86))
        series(sh, s, sh.r_pack, P(30.48, -22.86), flip=True)
        s.wire(P(38.1, -22.86), P(43.18, -22.86))
        s.hlabel("LOAD_P", *P(43.18, -22.86), angle=0, shape="input")
        for pin, net in ((37, "BREG"), (36, "REGIN"), (29, "BQ_CS"), (27, "BQ_MISO_RAW"),
                         (25, "BQ_ALERT"), (30, "DFETOFF")):
            p = s.pin(u, pin)
            s.wire(p, at(p, 7.62, 0))
            s.label(net, *at(p, 7.62, 0), angle=0)
        for pin, net, shape in ((28, "BQ_MOSI", "input"), (26, "BQ_SCLK", "input"),
                                (32, "BQ_DDSG", "output"), (31, "BQ_DCHG", "output")):
            p = s.pin(u, pin)
            s.wire(p, at(p, 7.62, 0))
            s.hlabel(net, *at(p, 7.62, 0), angle=0, shape=shape)
        # REG18 decoupling, then REG1 (its cap further out so it clears REG18's)
        s.wire(s.pin(u, 24), P(48.26, 7.62), P(48.26, 10.16))
        down(sh, s, sh.c_reg18, P(48.26, 10.16))
        s.wire(s.pin(u, 35), P(68.58, 2.54), P(83.82, 2.54), P(91.44, 2.54))
        s.wire(P(68.58, 2.54), P(68.58, 5.08))
        down(sh, s, sh.c_reg1, P(68.58, 5.08))
        place_pin(sh, s, sh.tp_reg1, 1, P(83.82, 2.54))
        s.hlabel("BQ_REG1", *P(91.44, 2.54), angle=0, shape="output")

        para(s, "CELL FILTERS 20R + 220n 50 V (SLUSE13B 9, Fig. 16-1)\n"
               "Cell 4 is measured VC16 - VC15, so VC4...VC15 tie to VC3\n"
               "(Table 16-3). Never a cap VC1 - VC0 (SLUAAQ5 7.5).\n"
               "Balancing: I = 3.4 V / (2 x 20R + 28R) = 50 mA typ,\n"
               "max 3.65 / (40 + 15) = 66 mA -> 87 mW per 20R\n"
               "(ERJ-PA3 anti-surge 0.33 W: 26 %). BQ heat 0.17 W typ,\n"
               "0.4 W bound = 26 K. Firmware: <= 2 cells at once,\n"
               "never cells 3 and 16 together (shared node VC3 (!)).\n"
               "100R tap 0 -> GND: holds VC0 near VSS at random attach;\n"
               "0R would read cell 1 low by the J3 ground drop\n"
               "(22 mV at 1.5 A). Plug J3 before J1.", *P(-106.68, 27.94), 1.0)
        para(s, "BAT: D + 100R + 1u || 100p (SLUSE13B 16.2, Fig. 16-2):\n"
               "rides through a pack short; tau = 100 us.\n"
               "V_BAT = pack - 0.7 V >= 9 V at 10 V (min 4.7 V).\n"
               "CP1 to BAT: charge pump disabled in OTP\n"
               "(left on it wastes 200 uA).\n"
               "BAT diode and NPN collector diode stay separate.", *P(45.72, -71.12), 1.0)
        para(s, "OTP IS MANDATORY (bq76952.md 7): board only, J1/J3\n"
               "unplugged, 11.3 V / 100 mA: + to J3-1 AND TP_VC16\n"
               "- to GND (TP_BAT 10.5 V; window 10-12 V). Write\n"
               "Vcell Mode 0x8007 first, then the 7.3 list, verify.\n"
               "ESP32 from USB-C. REG1 = 3.3 V from the factory (-04).\n"
               "(!) If REG0 is off by default, TP_REG1 reads 0 V: feed\n"
               "4.5 V into TP_REGIN (4.1-5.5 V; SLUSE13B 7.5, NPN off,\n"
               "V_EB 4.5 < 7 V). NEVER drive TP_REG1 (abs max REGIN+0.3).\n"
               "GND pad: TP_GND (sheet 3).", *P(45.72, -50.8), 1.0)
        para(s, "DDSG / DCHG: active-low, REG1 drive (OTP 0xAA), hi-Z in\n"
               "SHUTDOWN; pull-downs on sheets 8 and 10. SRP = SRN = VSS\n"
               "(current is the Tesla shunt). LD = VSS: no charger wake.\n"
               "PACK 10k reads LOAD+ (<= 24.4 V TVS clamp) for precharge\n"
               "done, +/-0.5 V: 'done' allows 1 V.", *P(45.72, 27.94), 1.0)


def prereg(sh, s):
    X, Y = 330.2, 76.2

    def P(dx, dy):
        return (round(X + dx, 4), round(Y + dy, 4))

    q = sh.q
    with s.block("REG0 PRE-REGULATOR (NPN, SLUSE13B 16.2)"):
        place(sh, s, q, X, Y)
        b, c, e = s.pin(q, 1), s.pin(q, 2), s.pin(q, 3)
        yc = -17.78
        s.wire(c, (c[0], Y + yc))
        s.wire((c[0], Y + yc), P(-15.24, yc), P(-22.86, yc))
        s.wire(P(-15.24, yc), P(-15.24, yc + 2.54))
        down(sh, s, sh.c_col, P(-15.24, yc + 2.54))
        series(sh, s, sh.r_col, P(-30.48, yc))
        s.wire(P(-30.48, yc), P(-33.02, yc))
        place_pin(sh, s, sh.d_col, 1, P(-40.64, yc), rot=180)
        s.wire(P(-40.64, yc), P(-45.72, yc))
        rail(s, P(-45.72, yc), "+BATT", 2.54)
        # base: BREG with 10M to ground
        s.wire(b, P(-15.24, 0), P(-27.94, 0))
        s.label("BREG", *P(-27.94, 0), angle=180)
        s.wire(P(-15.24, 0), P(-15.24, 2.54))
        down(sh, s, sh.r_breg, P(-15.24, 2.54))
        # emitter: REGIN with 22n
        s.wire(e, (e[0], Y + 7.62), P(12.7, 7.62), P(20.32, 7.62), P(25.4, 7.62))
        place_pin(sh, s, sh.tp_regin, 1, P(20.32, 7.62))
        s.wire(P(12.7, 7.62), P(12.7, 10.16))
        down(sh, s, sh.c_regin, P(12.7, 10.16))
        s.label("REGIN", *P(25.4, 7.62), angle=0)
        para(s, "V_C >= 8.4 V at a 10 V pack, 5 mA (REGIN needs 5.5 V). TI uses 300R\n"
               "for 16S; 100R here for headroom. Q: (14.6 - 5.5) V x 5 mA = 46 mW.\n"
               "REG1 short (80 mA): 0.64 W in the 0.5 W 100R, brief (!).\n"
               "22 nF on REGIN (15-27 nF; 1 uF is out of spec). No capacitor on BREG\n"
               "(<= 150 pF). 10M keeps the NPN off in SHUTDOWN. Place 22 nF at pin 36.",
               *P(-45.72, 25.4), 1.0)


def thermistors(sh, s):
    X, Y = 330.2, 152.4
    with s.block("BQ THERMISTOR INPUTS (flex NTC 1-3)"):
        for i, (port, net, r, c) in enumerate(sh.ts):
            x = X + 45.72 * i
            s.hlabel(port, x, Y, angle=180, shape="passive")
            s.wire((x, Y), (x + 2.54, Y))
            series(sh, s, r, (x + 2.54, Y))
            node = (x + 15.24, Y)
            s.wire((x + 10.16, Y), node, (x + 20.32, Y))
            s.wire(node, at(node, 0, 2.54))
            down(sh, s, c, at(node, 0, 2.54))
            s.label(net, x + 20.32, Y, angle=0)
        para(s, "10 k 3435 K NTC to GND on the flex; BQ internal 18 k to REG18 (1.8 V).\n"
               "1 k + 1 nF: tau <= 19 us; cap < 4 nF (SLUSE13B p. 65). Pin: 1.46 V at -20 C,\n"
               "0.68 V at 25 C, 0.32 V at 60 C. The 1 k reads COLD: BQ shows 22.6 at 25,\n"
               "45.8 at 53, 50.9 at 60 C; OTP limits are in BQ degrees (bq76952.md 7.3).\n"
               "Flex fault to a cell tap: 12 mA into the pin clamp, 0.15 W in 1 k\n"
               "(0.33 W) (!) pin survival not specified. Caps at the BQ pins.",
               X - 10.16, Y + 20.32, 1.0)


def interface(sh, s):
    X, Y = 330.2, 215.9

    def P(dx, dy):
        return (round(X + dx, 4), round(Y + dy, 4))

    b = sh.u_miso
    with s.block("BQ SPI / ALERT TO ESP32 (3V3)"):
        place(sh, s, b, X, Y)
        a = s.pin(b, 2)
        n = P(-15.24, 0)
        s.wire(a, n, P(-27.94, 0))
        s.label("BQ_MISO_RAW", *P(-27.94, 0), angle=180)
        s.wire(n, at(n, 0, 2.54))
        down(sh, s, sh.r_miso, at(n, 0, 2.54))
        vcc = s.pin(b, 5)
        top = P(0, -17.78)
        s.wire(vcc, top, P(15.24, -17.78))
        s.wire(P(15.24, -17.78), P(15.24, -15.24))
        down(sh, s, sh.c_miso, P(15.24, -15.24))
        rail(s, top, "+3V3", 2.54)
        gnd(s, s.pin(b, 3), 2.54)
        y = s.pin(b, 4)
        s.wire(y, P(27.94, 0))
        s.hlabel("BQ_MISO", *P(27.94, 0), angle=0, shape="output")
        s.nc(b, 1)
        # pull-ups for chip select and alert: identical pair
        for i, (net, r, shape) in enumerate((("BQ_CS", sh.r_cs, "input"),
                                             ("BQ_ALERT", sh.r_alert, "output"))):
            x0 = 58.42 + 35.56 * i
            node = P(x0, 0)
            s.label(net, *P(x0 - 7.62, 0), angle=180)
            s.wire(P(x0 - 7.62, 0), node, P(x0 + 7.62, 0))
            s.wire(node, at(node, 0, -2.54))
            place_pin(sh, s, r, 2, at(node, 0, -2.54))
            rail(s, s.pin(r, 1), "+3V3", 2.54)
            s.hlabel(net, *P(x0 + 7.62, 0), angle=0, shape=shape)
        para(s, "MISO may drive at REG18 (1.6-2.0 V) until OTP sets MISO_REG1: LV1T34\n"
               "V_IH <= 1.42 V at 3.35 V. 100 k holds A when the BQ is off (0.1 V).\n"
               "CS idles high; ALERT is active-low open drain (100 k (!) value ours).\n"
               "SPI CPOL 0 / CPHA 0, 24-bit with CRC; the first CS edge may need a retry.",
               *P(-40.64, 22.86), 1.0)


def button(sh, s):
    X, Y = 330.2, 269.24

    def P(dx, dy):
        return (round(X + dx, 4), round(Y + dy, 4))

    with s.block("BUTTON: WAKE (TS2) + ESP32 READ"):
        s.hlabel("BTN_IN", *P(0, 0), angle=180, shape="input")
        n1 = P(7.62, 0)
        s.wire(P(0, 0), n1, P(25.4, 0))
        s.wire(n1, at(n1, 0, 2.54))
        place_pin(sh, s, sh.d_esd, 1, at(n1, 0, 2.54), rot=270)
        gnd(s, s.pin(sh.d_esd, 2), 0)
        series(sh, s, sh.r_btn, P(25.4, 0))
        n2 = P(40.64, 0)
        s.wire(P(33.02, 0), n2, P(48.26, 0))
        s.wire(n2, at(n2, 0, -7.62))
        s.label("TS2_WAKE", *at(n2, 0, -7.62), angle=90)
        place_pin(sh, s, sh.d_btn, 3, P(48.26, 0))
        n3 = P(63.5, 0)
        s.wire(s.pin(sh.d_btn, 1), n3, P(76.2, 0))
        s.wire(n3, at(n3, 0, -2.54))
        place_pin(sh, s, sh.r_btn_pu, 2, at(n3, 0, -2.54))
        rail(s, s.pin(sh.r_btn_pu, 1), "+3V3", 2.54)
        s.hlabel("BUTTON", *P(76.2, 0), angle=0, shape="output")
        para(s, "Momentary to GND: pulls TS2 low = wake; held low at shutdown entry =\n"
               "stuck in soft SHUTDOWN, so no capacitor on TS2. TVS leaks <= 100 nA into\n"
               "TS2's 4.6 M pull-up: 4.5 V > 1.1 V wake. BAS116 (<= 5 nA) stops the dead\n"
               "3V3 rail clamping TS2. Pressed: BUTTON = V_F 0.6 V < 0.825 V (!) bench at\n"
               "-10 C. ESP32 internal pull-up OFF. TVS at J8, then the 1 k.",
               *P(-5.08, 22.86), 1.0)

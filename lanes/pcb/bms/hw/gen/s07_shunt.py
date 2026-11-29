"""Sheet 7: SHUNT INTERFACE. TXU0304PW level translator between the ESP32 (3V3) and the Tesla
shunt module on J2 (5 V SPI), 100R cable resistors and the open-collector OC divider.
Audit: design/parts/shunt-spi-translator.md."""
from common import G, at, down, gnd, place, place_pin, rail, series

NUM = 7
TITLE = "7. SHUNT INTERFACE"
PAPER = "A4"
PORTS = {
    "SH_NSS": "input", "SH_SCK": "input", "SH_MOSI": "input", "SH_MISO": "output",
    "SH_OC": "output",
    "SH_NSS_5V": "output", "SH_SCK_5V": "output", "SH_MOSI_5V": "output",
    "SH_MISO_5V": "input", "SH_OC_5V": "input",
}
PORT_SIDES = {"SH_NSS": "left", "SH_SCK": "left", "SH_MOSI": "left", "SH_MISO": "left",
              "SH_OC": "left"}

DS_YAGEO_R = "https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L"
DS_YAGEO_X7R = "https://yageogroup.com/content/datasheet/asset/file/UPY-GPHC_X7R_6_3V-TO-250V"

# (3V3-side net, 5 V-side net, A pin, B pin), top row first
CH = (("SH_NSS", "SH_NSS_5V", 2, 13), ("SH_SCK", "SH_SCK_5V", 3, 12),
      ("SH_MOSI", "SH_MOSI_5V", 4, 11), ("SH_MISO", "SH_MISO_5V", 5, 10))


def para(s, text, x, y, size=1.0):
    """Sheet note, one text item per line from (x, y) down. KiCad centres a multi-line text on
    its anchor, which throws off block outlines; single lines sit where they are put."""
    for i, line in enumerate(text.split("\n")):
        s.note(line, x, round(y + 2.54 * i, 4), size)


def spec(sh):
    def r(value, **kw):
        return sh.R(value, datasheet=DS_YAGEO_R, **kw)

    u = sh.u = sh.part("U", "Logic_LevelTranslator:TXU0304PW", "TXU0304PWR",
                       "Package_SO:TSSOP-14_4.4x5mm_P0.65mm", "TXU0304PWR",
                       "Texas Instruments", Description="4-channel level translator, 3 out + 1 in")
    sh.c_a = sh.C("100n", "50V", "X7R", "0402", datasheet=DS_YAGEO_X7R)
    sh.c_b = sh.C("100n", "50V", "X7R", "0402", datasheet=DS_YAGEO_X7R)
    sh.r_nss_pu = r("100k")
    sh.r_oe = r("10k")
    sh.r_ser = {b: r("100") for _a_net, b, _a, _b in CH}
    sh.conn("+3V3", (u, 1), (sh.c_a, 1), (sh.r_nss_pu, 1), (sh.r_oe, 1))
    sh.conn("+5V", (u, 14), (sh.c_b, 1))
    sh.conn("GND", (u, 7), (sh.c_a, 2), (sh.c_b, 2))
    sh.conn("OE", (u, 8), (sh.r_oe, 2))
    sh.conn("SH_NSS", (u, 2), (sh.r_nss_pu, 2))
    sh.conn("SH_SCK", (u, 3))
    sh.conn("SH_MOSI", (u, 4))
    sh.conn("SH_MISO", (u, 5))
    for i, (_a_net, b_net, _a_pin, b_pin) in enumerate(CH):
        res = sh.r_ser[b_net]
        sh.conn(f"B{i + 1}", (u, b_pin), (res, 1))
        sh.conn(b_net, (res, 2))
    sh.nc_pins(u, 6, 9)

    sh.r_oc_top = r("10k")
    sh.r_oc_bot = r("18k")
    sh.conn("SH_OC_5V", (sh.r_oc_top, 1))
    sh.conn("SH_OC", (sh.r_oc_top, 2), (sh.r_oc_bot, 1))
    sh.conn("GND", (sh.r_oc_bot, 2))


def draw(sh, s):
    X, Y = 127.0, 76.2

    def P(dx, dy):
        return (round(X + dx, 4), round(Y + dy, 4))

    u = sh.u
    with s.block("SHUNT SPI: 3V3 <-> 5 V (TXU0304)"):
        place(sh, s, u, X, Y)
        # supplies: each pin with its own capacitor
        for pin, cap, sign, name in ((1, sh.c_a, -1, "+3V3"), (14, sh.c_b, 1, "+5V")):
            p = s.pin(u, pin)
            yt = Y - 40.64
            x_cap = X + sign * 27.94
            s.wire(p, (p[0], yt), (x_cap, yt))
            s.wire((x_cap, yt), (x_cap, yt + 2.54))
            down(sh, s, cap, (x_cap, yt + 2.54))
            rail(s, (x_cap, yt), name, 2.54)
        gnd(s, s.pin(u, 7), 2.54)
        s.nc(u, 6, 9)
        # OE: 10 k to 3V3
        oe = s.pin(u, 8)
        n_oe = at(oe, -7.62, 0)
        s.wire(oe, n_oe, at(n_oe, 0, -2.54))
        place_pin(sh, s, sh.r_oe, 2, at(n_oe, 0, -2.54))
        rail(s, s.pin(sh.r_oe, 1), "+3V3", 0)
        # four rows, 10.16 apart, fanned out from the pins
        rows = (-15.24, -5.08, 5.08, 15.24)
        jog = (2.54, 5.08, 5.08, 2.54)
        for (a_net, b_net, a_pin, b_pin), dy, j in zip(CH, rows, jog):
            y = Y + dy
            # 3V3 side
            a = s.pin(u, a_pin)
            xj = round(a[0] - j - 10.16, 4)
            port = (X - 48.26, y)
            s.wire(a, (xj, a[1]), (xj, y), port) if a_pin != 2 else \
                s.wire(a, (xj, a[1]), (xj, y), (X - 35.56, y), port)
            s.hlabel(a_net, *port, angle=180, shape=PORTS[a_net])
            # 5 V side, 100R in line
            b = s.pin(u, b_pin)
            xj = round(b[0] + j, 4)
            res = sh.r_ser[b_net]
            r0 = (X + 25.4, y)
            s.wire(b, (xj, b[1]), (xj, y), r0)
            end = series(sh, s, res, r0)
            s.wire(end, (X + 40.64, y))
            s.hlabel(b_net, X + 40.64, y, angle=0, shape=PORTS[b_net])
        # NSS idle-high pull-up on A1
        n = P(-35.56, -15.24)
        s.wire(n, at(n, 0, -2.54))
        place_pin(sh, s, sh.r_nss_pu, 2, at(n, 0, -2.54))
        rail(s, s.pin(sh.r_nss_pu, 1), "+3V3", 0)
        para(s, "Mode 0, 500 kHz. 3 out (NSS, SCK, MOSI), 1 back (MISO).\n"
               "STM8 V_IH 3.5 V: B outputs >= 4.8 V ok. ESP32 V_OH >= 2.64 V\n"
               "vs A V_T+ <= 2.1 V ok. OE low or floating = all Hi-Z; either\n"
               "rail < 100 mV = outputs Hi-Z (safe with 5 V or 3V3 off).\n"
               "100 k on A1: NSS idles high while the ESP32 pins float.\n"
               "(!) STM8 V_OH (about its V_DD) vs B4 V_T+ max 3.33 V at 5.5 V.\n"
               "100R: outputs at the driver, MISO at board entry. tau = 100R x\n"
               "200 pF (!) cable = 20 ns; limits ESD and short current.\n"
               "(!) No ESD array: J2 is inside the closed box.\n"
               "100 nF within 2 mm of pins 1 and 14 (SCES935A 12.1).",
               *P(-48.26, 33.02), 1.0)

    with s.block("SHUNT OC FLAG DIVIDER (5 V -> 3V3)"):
        x0, y0 = 241.3, 76.2
        s.hlabel("SH_OC_5V", x0, y0, angle=180, shape="input")
        s.wire((x0, y0), (x0 + 5.08, y0))
        end = series(sh, s, sh.r_oc_top, (x0 + 5.08, y0))
        node = (x0 + 17.78, y0)
        s.wire(end, node, (x0 + 33.02, y0))
        s.wire(node, at(node, 0, 2.54))
        down(sh, s, sh.r_oc_bot, at(node, 0, 2.54))
        s.hlabel("SH_OC", x0 + 33.02, y0, angle=0, shape="output")
        para(s, "Module: open collectors, R5 2.7 k to its 5 V.\n"
               "High: 5.0 V x 18 / (2.7 + 10 + 18) = 2.93 V\n"
               "(4.7 V: 2.76 V) >= V_IH 2.475 V.\n"
               "Line shorted to 5.3 V: 5.3 x 18 / 28 = 3.41 V\n"
               "< 3.6 V. Low: ~0.2 V <= 0.825 V. 0.16 mA.\n"
               "(!) Polarity unknown: bench-check before use.",
               x0 - 2.54, y0 + 22.86, 1.0)
    s.arrange(relieve=False)
    s._relieved = True          # hand-placed: no relief pass

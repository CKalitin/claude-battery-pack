"""Sheet 6: USB-C programming port (J10 in intent.md): receptacle, CC resistors, ST
USBLC6-2SC6 ESD array, 22R series resistors with DNP capacitor pads. VBUS leaves as the
VBUS rail; its damper and the 3V3 source mux are on sheet 3. Audit: design/parts/usb-c.md."""
from common import G, at, down, ds, gnd, place, place_pin, rail, series

NUM = 6
TITLE = "6. USB-C"
PAPER = "A4"
PORTS = {"USB_D_P": "bidirectional", "USB_D_N": "bidirectional"}
PORT_SIDES = {"USB_D_P": "right", "USB_D_N": "right"}


def spec(sh):
    j = sh.j_usb = sh.part("J", "Connector:USB_C_Receptacle_USB2.0_16P", "USB4105-GF-A",
                           "bms:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal_BlackMask",
                           "USB4105-GF-A", "GCT", datasheet=ds("USB4105-GF-A_dwg"),
                           Description="J10: USB-C receptacle, USB 2.0, top mount, +y edge")
    u = sh.u_esd = sh.part("U", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6",
                           "Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6", "STMicroelectronics",
                           Description="USB ESD array, 3.5 pF max; buy ST only")
    sh.r_cc1 = sh.R("5.1k")
    sh.r_cc2 = sh.R("5.1k")
    sh.r_dn = sh.R("22")
    sh.r_dp = sh.R("22")
    sh.c_dn = sh.C("10p", "50V", "C0G", "0603", mpn="CC0603JRNPO9BN100", mfr="Yageo", dnp=True)
    sh.c_dp = sh.C("10p", "50V", "C0G", "0603", mpn="CC0603JRNPO9BN100", mfr="Yageo", dnp=True)
    sh.c_esd = sh.C("10n", "50V", "X7R", "0603")       # local charge sink at U601 VBUS; 10n, not 100n: short-cable hot plug (B23)
    sh.flag_vbus = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

    sh.conn("VBUS", (j, "A4"), (j, "A9"), (j, "B4"), (j, "B9"), (u, 5), (sh.c_esd, 1))
    sh.conn("CC1", (j, "A5"), (sh.r_cc1, 1))
    sh.conn("CC2", (j, "B5"), (sh.r_cc2, 1))
    # connector side -> through the ESD array -> series R -> module
    sh.conn("USB_CONN_D_N", (j, "A7"), (j, "B7"), (u, 3))
    sh.conn("USB_CONN_D_P", (j, "A6"), (j, "B6"), (u, 1))
    sh.conn("USB_ESD_D_N", (u, 4), (sh.r_dn, 1), (sh.c_dn, 1))
    sh.conn("USB_ESD_D_P", (u, 6), (sh.r_dp, 1), (sh.c_dp, 1))
    sh.conn("USB_D_N", (sh.r_dn, 2))
    sh.conn("USB_D_P", (sh.r_dp, 2))
    sh.conn("GND", (j, "A1"), (j, "A12"), (j, "B1"), (j, "B12"), (j, "SH"), (u, 2),
            (sh.r_cc1, 2), (sh.r_cc2, 2), (sh.c_dn, 2), (sh.c_dp, 2), (sh.c_esd, 2))
    sh.nc_pins(j, "A8", "B8")


def draw(sh, s):
    with s.block("USB-C PROGRAMMING PORT (J10): ESD, CC, SERIES R"):
        j, u = sh.j_usb, sh.u_esd
        place(sh, s, j, 50.8, 76.2)
        # ---- VBUS rail out of the receptacle ---------------------------------
        v = s.pin(j, "A4")
        vn = at(v, 7.62, 0)
        s.wire(v, vn)
        rail(s, vn, "VBUS", 5.08)
        s.wire(vn, at(vn, 7.62, 0))
        s.power("PWR_FLAG", *at(vn, 7.62, 0))
        # ---- shell and ground ------------------------------------------------
        g, shp = s.pin(j, "A1"), s.pin(j, "SH")
        g2, s2 = at(g, 0, G), at(shp, 0, G)
        s.wire(g, g2, s2, shp)
        gnd(s, g2, G)
        s.nc(j, "A8", "B8")
        # ---- D- / D+: join the two orientations, drop below the CC resistors --
        a7, b7, a6, b6 = (s.pin(j, k) for k in ("A7", "B7", "A6", "B6"))
        jx = a7[0] + 2.54
        s.wire(a7, (jx, a7[1]), (jx, b7[1]), b7)
        s.wire(a6, (jx, a6[1]), (jx, b6[1]), b6)
        yn = b6[1] + 20.32
        yp = yn + 2.54
        xn, xp = jx + 12.7, jx + 7.62
        ex = xn + 30.48
        place_pin(sh, s, u, 1, (ex, yn))
        # I/O1 carries D+, I/O2 D-: no crossing on the board (B25)
        s.wire((jx, b7[1]), (xp, b7[1]), (xp, yp), s.pin(u, 3))
        s.wire((jx, b6[1]), (xn, b6[1]), (xn, yn), (ex, yn))
        # net names so layout can route each segment as a differential pair
        s.label("USB_CONN_D_P", xn + 5.08, yn, justify="left bottom")
        s.label("USB_CONN_D_N", xn + 5.08, yp, justify="left bottom")
        # ---- CC resistors ------------------------------------------------------
        for pin, r, dx in (("B5", sh.r_cc2, 12.7), ("A5", sh.r_cc1, 27.94)):
            c = s.pin(j, pin)
            top = (xn + dx, c[1])
            s.wire(c, top)
            down(sh, s, r, top)
        # ---- ESD array supply and ground -------------------------------------
        v5 = s.pin(u, 5)
        n5 = at(v5, 0, -15.24)
        s.wire(v5, n5)
        rail(s, n5, "VBUS", G)
        c5 = at(n5, 12.7, 0)
        s.wire(n5, c5)
        down(sh, s, sh.c_esd, c5)
        gnd(s, s.pin(u, 2), G)
        # ---- series R and DNP capacitors, rows spread apart --------------------
        o6, o4 = s.pin(u, 6), s.pin(u, 4)
        un, up = o6[1] - 5.08, o4[1] + 12.7
        for p, y, xk, r, c, name in ((o6, un, o6[0] + 7.62, sh.r_dp, sh.c_dp, "USB_D_P"),
                                     (o4, up, o4[0] + 5.08, sh.r_dn, sh.c_dn, "USB_D_N")):
            node = (o6[0] + 27.94, y)
            s.wire(p, (xk, p[1]), (xk, y), node)
            s.label(name.replace("USB_", "USB_ESD_"), o6[0] + 10.16, y, justify="left bottom")
            down(sh, s, c, node)
            ra = at(node, 7.62, 0)
            s.wire(node, ra)
            far = series(sh, s, r, ra)
            end = at(far, 7.62, 0)
            s.wire(far, end)
            s.hlabel(name, *end, angle=0, shape="bidirectional")
        s.note("CC1, CC2: separate 5.1k Rd to GND -> a USB-C source gives default 5 V.\n"
               "VBUS leaves as the VBUS rail: hot-plug damper (100n || 1.8R + 4.7u)\n"
               "and the TPS2116 mux are on sheet 3. VBUS feeds only the 3V3 LDO.\n"
               "D+/D-: receptacle -> U601 -> 22R -> module, full speed, short, no stubs.\n"
               "U601 is flow-through: pins 1-6 and 3-4 are joined inside the part (DS4260).\n"
               "22R and the DNP pads close to the module (Espressif HW Design Guidelines,\n"
               "USB: reserve 22/33R and capacitors to GND, capacitors unpopulated).\n"
               "(!) 10 pF is a placeholder value: fit only if EMI testing asks for it.\n"
               "(!) Shell tied straight to GND. Board GND = pack-.",
               25.4, 134.62, 1.0)
        s.note("(!) With the pack connected, USB ground bonds pack- to the laptop's earth:\n"
               "the IMD reads an insulation fault if the chassis is earthed (expected).\n"
               "Flash with AC unplugged or the laptop on battery (review m10).\n"
               "(!) Check the KiCad footprint against GCT drawing rev 18/12/23.\n"
               "(!) Scope VBUS on a hot plug (TPS2116 abs max 6 V; short AND long cable).\n"
               "Plug room beyond the +y edge is 25 mm: program with the lid off.",
               139.7, 134.62, 1.0)
    s.arrange()

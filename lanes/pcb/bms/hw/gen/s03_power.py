"""Sheet 3: POWER. B+ input TVS, 5 V buck (EN from BQ REG1), 3V3 source mux (buck or USB),
3.3 V LDO, rail test pads. Audits: design/parts/input-protection.md, buck-5v.md,
reg-3v3.md, usb-c.md §4."""
from common import G, at, down, gnd, place, place_pin, rail, series

NUM = 3
TITLE = "3. POWER"
PAPER = "A4"
PORTS = {"BQ_REG1": "input"}

SYMBOLS = {
    # TPS62933 drawn by function (DRL pinout is in package order). Pin numbers = DRL0008A (SLUSEA4D Table 7-1).
    "TPS62933": dict(
        left=[("3", "VIN", "pwr"), None, ("2", "EN", "in"), ("7", "SS", "pas"),
              ("1", "RT", "pas")],
        right=[("6", "BST", "pas"), ("5", "SW", "out"), None, ("8", "FB", "in")],
        bottom=[("4", "GND", "pwr")],
        ref="U", footprint="bms:SOT-583-8_HandSolder",
        datasheet="https://www.ti.com/lit/ds/symlink/tps62933.pdf",
        description="3 A 30 V synchronous buck, SOT-583 leaded, 2 uA shutdown typ"),
}


def spec(sh):
    # ---- B+ input ---------------------------------------------------------
    sh.d_tvs = sh.part("D", "Device:D_Zener", "SMAJ15A", "Diode_SMD:D_SMA",
                       "SMAJ15A-E3/61", "Vishay", Description="400 W TVS, 15 V standoff")
    sh.conn("+BATT", (sh.d_tvs, 1))
    sh.conn("GND", (sh.d_tvs, 2))
    sh.flag_b = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

    # ---- 5 V buck ---------------------------------------------------------
    u = sh.u_buck = sh.part("U", "bms:TPS62933", "TPS62933DRLR",
                            "bms:SOT-583-8_HandSolder", "TPS62933DRLR",
                            "Texas Instruments")
    sh.c_inhf = sh.C("100n", "50V", "X7R", "0603")
    sh.c_in1 = sh.C("4.7u", "50V", "X7R", "1206")
    sh.c_in2 = sh.C("4.7u", "50V", "X7R", "1206")
    sh.r_en = sh.R("100k")
    # FB top (was R_RT 33k for the LMR60430), design/calc/buck_5v_tps62933.py. UNI-ROYAL: LCSC C23198 stocked (180k,
    # 2026-12-04), where NextPCB buys; Yageo RC0603FR-0752K3L only confirmed at DigiKey (review m1). 1 %, 100 ppm/K, 75 V.
    sh.r_fbt = sh.R("52.3k", mpn="0603WAF5232T5E", mfr="UNI-ROYAL",
                    datasheet="https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23198")
    sh.c_boot = sh.C("100n", "50V", "X7R", "0603")
    sh.l1 = sh.part("L", "Device:L", "3.3uH 5A", "Inductor_SMD:L_Bourns_SRP5030T",
                    "SRP5030TA-3R3M", "Bourns", Description="3.3 uH, Isat 8 A, DCR 38 mOhm")
    sh.c_out1 = sh.C("22u", "16V", "X7R", "1206")
    sh.c_out2 = sh.C("22u", "16V", "X7R", "1206")
    sh.conn("+BATT", (u, 3), (sh.c_inhf, 1), (sh.c_in1, 1), (sh.c_in2, 1))
    sh.conn("GND", (u, 4), (sh.c_inhf, 2), (sh.c_in1, 2), (sh.c_in2, 2), (u, 1),
            (sh.r_en, 2), (sh.c_out1, 2), (sh.c_out2, 2))
    sh.conn("BUCK_EN", (u, 2), (sh.r_en, 1))
    sh.conn("SW_BUCK", (u, 5), (sh.c_boot, 2), (sh.l1, 1))
    sh.conn("BOOT", (u, 6), (sh.c_boot, 1))
    sh.conn("+5V", (sh.l1, 2), (sh.r_fbt, 1), (sh.c_out1, 1), (sh.c_out2, 1))
    sh.conn("FB", (u, 8), (sh.r_fbt, 2))
    sh.flag_5 = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

    # ---- 3V3 source mux -----------------------------------------------------
    # diode OR into the LDO: buck or USB, whichever is higher (simplification 2026-11-30; was TPS2116)
    sh.d_buck = sh.part("D", "Diode:SS14", "SS14-E3/61T", "Diode_SMD:D_SMA", "SS14-E3/61T", "Vishay",
                        Description="1 A 40 V Schottky: source OR into the LDO")
    sh.d_usb = sh.part("D", "Diode:SS14", "SS14-E3/61T", "Diode_SMD:D_SMA", "SS14-E3/61T", "Vishay",
                       Description="1 A 40 V Schottky: source OR into the LDO")
    sh.ref("U")                                        # U302 retired
    sh.r_fbb = sh.R("10k")                             # R303 (slot retired in rev B, reused in C1): FB bottom
    sh.conn("FB", (sh.r_fbb, 1))
    sh.conn("GND", (sh.r_fbb, 2))
    for _k in range(2):
        sh.ref("R")                                    # R304-R305 retired
    sh.c_ss = sh.C("47n", "50V", "X7R", "0603")        # C307 (slot retired in rev B, reused in C1): soft start 5.8-8.4 ms
    sh.conn("SS", (sh.u_buck, 7), (sh.c_ss, 1))
    sh.conn("GND", (sh.c_ss, 2))
    sh.r_vb_damp = sh.R("1", size="0805", mpn="CRCW08051R00FKEA", mfr="Vishay Dale")
    sh.c_vb_bulk = sh.C("22u", "16V", "X7R", "1206")
    sh.ref("C")                                        # C309 retired
    sh.conn("+5V", (sh.d_buck, 2))
    sh.conn("VBUS", (sh.d_usb, 2), (sh.r_vb_damp, 1))
    sh.conn("VBUS_RC", (sh.r_vb_damp, 2), (sh.c_vb_bulk, 1))
    sh.conn("GND", (sh.c_vb_bulk, 2))
    sh.conn("V_LDO", (sh.d_buck, 1), (sh.d_usb, 1))

    # ---- 3.3 V LDO ----------------------------------------------------------
    l = sh.u_ldo = sh.part("U", "Regulator_Linear:AMS1117-3.3", "TLV1117LV33",
                           "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "TLV1117LV33DCYR",
                           "Texas Instruments", datasheet="https://www.ti.com/lit/ds/symlink/tlv1117lv.pdf")
    sh.c_ldo_in = sh.C("1u", "50V", "X7R", "0805", mpn="CC0805KKX7R9BB105", mfr="Yageo")     # small on purpose: peak-hold of VBUS ring (review E2)
    sh.c_ldo_out = sh.C("22u", "16V", "X7R", "1206")
    sh.conn("V_LDO", (l, 3), (sh.c_ldo_in, 1))
    sh.conn("+3V3", (l, 2), (sh.c_ldo_out, 1))
    sh.conn("GND", (l, 1), (sh.c_ldo_in, 2), (sh.c_ldo_out, 2))
    sh.ref("C")                                        # C312 retired
    sh.flag_3 = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

    sh.r_ens = sh.R("10k")                              # EN series: a shorted buck cannot push VIN into BQ REG1 (review 4 L3)
    sh.conn("BQ_REG1", (sh.r_ens, 1))
    sh.conn("BUCK_EN", (sh.r_ens, 2))

    # ---- test pads ----------------------------------------------------------
    sh.tps = {}
    for net, name in (("+BATT", "TP_B+"), ("+5V", "TP_5V"), ("+3V3", "TP_3V3"), ("GND", "TP_GND")):
        t = sh.TP(name)
        sh.tps[net] = t
        sh.conn(net, (t, 1))


def draw(sh, s):
    # ===== B+ INPUT =====
    with s.block("B+ INPUT (J3 pin 1, after the off-board 5 A ATM)"):
        top = (25.4, 25.4)
        rail(s, top, "+BATT", G)
        n = at(top, 0, 0)
        s.wire(n, at(n, 0, 5.08))
        place_pin(sh, s, sh.d_tvs, 1, at(n, 0, 5.08), rot=270)
        g = s.pin(sh.d_tvs, 2)
        s.wire(g, at(g, 0, G))
        s.wire(at(g, 0, G), at(g, 7.62, G))
        s.power("PWR_FLAG", *at(g, 7.62, G))
        s.power("GND", *at(g, 0, G))
        # PWR_FLAG beside the rail
        s.wire(n, at(n, 7.62, 0))
        s.power("PWR_FLAG", *at(n, 7.62, 0))
        s.note("SMAJ15A: 15 V standoff, V_BR >= 16.2 V at -10 C,\n"
               "clamps 24.4 V @ 16.4 A (below every abs max on B+).\n"
               "Place at J3 pin 1, short return to the GND plane.\n"
               "No bulk electrolytic on B+: leakage would break\n"
               "the <= 10 uA sleep budget (input-protection.md).", 38.1, 30.48, 1.0)

    # ===== 5 V BUCK =====
    with s.block("5 V BUCK, 3 A (TPS62933, EN = BQ REG1)"):
        u = sh.u_buck
        place(sh, s, u, 101.6, 50.8)
        vin = s.pin(u, 3)
        xl = vin[0]
        # input rail runs above the IC; caps hang from it (HF cap nearest the pin)
        ry = vin[1] - 12.7
        s.wire(vin, at(vin, -2.54, 0), (xl - 2.54, ry))
        nodes = [(xl - 20.32 - 15.24 * i, ry) for i in range(3)]
        for c, node in zip((sh.c_inhf, sh.c_in1, sh.c_in2), nodes):
            down(sh, s, c, node)
        far = (nodes[-1][0] - 7.62, ry)
        s.wire((xl - 2.54, ry), *nodes, far)
        rail(s, far, "+BATT", G)
        # RT to GND: 1.2 MHz (Table 9-1)
        rt = s.pin(u, 1)
        s.wire(rt, at(rt, -5.08, 0))
        gnd(s, at(rt, -5.08, 0), 5.08)
        # SS: 47 nF to GND (must not float)
        ss = s.pin(u, 7)
        sx = at(ss, -17.78, 0)
        s.wire(ss, sx)
        down(sh, s, sh.c_ss, sx)
        # EN: 100k to GND, driven by BQ REG1 through 10k
        en = s.pin(u, 2)
        ex = at(en, -25.4, 0)
        s.wire(en, ex)
        down(sh, s, sh.r_en, ex)
        a = at(ex, -12.7, 0)
        series(sh, s, sh.r_ens, a)
        s.wire(s.pin(sh.r_ens, 2), ex)
        s.wire(a, at(a, -5.08, 0))
        s.hlabel("BQ_REG1", *at(a, -5.08, 0), angle=180, shape="input")
        gnd(s, s.pin(u, 4), G)
        # output side
        boot, sw, fb = s.pin(u, 6), s.pin(u, 5), s.pin(u, 8)
        xr = sw[0]
        xb = xr + 7.62
        place_pin(sh, s, sh.c_boot, 2, (xb, sw[1]))
        s.wire(boot, (xr + 2.54, boot[1]), (xr + 2.54, s.pin(sh.c_boot, 1)[1]), s.pin(sh.c_boot, 1))
        s.wire(sw, (xb, sw[1]))
        lend = series(sh, s, sh.l1, (xb, sw[1]))
        out_nodes = [at(lend, 27.94 + 15.24 * i, 0) for i in range(2)]
        for c, node in zip((sh.c_out1, sh.c_out2), out_nodes):
            down(sh, s, c, node)
        o5 = at(out_nodes[-1], 7.62, 0)
        fx = lend[0] + 5.08
        s.wire(lend, (fx, lend[1]), *out_nodes, o5)
        rail(s, o5, "+5V", G)
        s.wire(o5, at(o5, 5.08, 0))
        s.power("PWR_FLAG", *at(o5, 5.08, 0))
        # FB divider: top from VOUT, bottom to GND; FB node wired back to the pin
        fnode = down(sh, s, sh.r_fbt, (fx, lend[1]), to_gnd=False)
        down(sh, s, sh.r_fbb, fnode)
        s.wire(fb, (fb[0] + 2.54, fb[1]), (fb[0] + 2.54, fnode[1]), fnode)
        s.note("TPS62933: RT = GND -> 1.2 MHz. VOUT = 0.8 x (1 + 52.3k/10k) = 4.98 V\n"
               "(worst 4.80-5.18 V). L 3.3 uH: dI 0.83 A p-p at 14.6 V; Isat 8 A >= HS limit 5.8 A.\n"
               "SS 47n -> 5.8-8.4 ms. EN: REG1 ~10 MOhm to VSS in SHUTDOWN; R_EN 100k holds it\n"
               "off (2.1 uA x 100k = 0.21 V < 1.1 V). Shutdown 2 uA typ (no max given).\n"
               "Layout: SLUSEA4D 12.1, CIN_HF across VIN-GND, small SW copper. Calc: design/calc/buck_5v_tps62933.py",
               xl - 35.56, sw[1] + 30.48, 1.0)

    # ===== 3V3 SOURCE OR =====
    with s.block("3V3 SOURCE: BUCK OR USB (SCHOTTKY OR)"):
        x0, y1, y2 = 200.66, 40.64, 60.96
        join = (x0 + 25.4, y1)
        for d, y, net in ((sh.d_buck, y1, "+5V"), (sh.d_usb, y2, "VBUS")):
            place(sh, s, d, x0 + 12.7, y, rot=180)
            a, k = s.pin(d, 2), s.pin(d, 1)
            st = at(a, -7.62, 0)
            s.wire(a, st)
            rail(s, st, net, G)
            if net == "VBUS":
                dmp = at(st, -15.24, 0)
                s.wire(st, dmp)
                rb = down(sh, s, sh.r_vb_damp, dmp, to_gnd=False)
                down(sh, s, sh.c_vb_bulk, rb)
            s.wire(k, (join[0], y))
        s.wire((join[0], y1), (join[0], y2))
        o = at(join, 7.62, 0)
        s.wire(join, o)
        s.power("PWR_FLAG", *at(join, 7.62, -5.08))
        s.wire(o, at(o, 0, -5.08))
        s.wire(o, at(o, 7.62, 0))
        s.label("V_LDO", *at(o, 7.62, 0))
        s.note("The higher source feeds the 3V3 LDO. SS14 V_F <= 0.5 V at 1 A: LDO input >= 4.25 V\n"
               "from 4.75 V, needs 3.3 V + 0.455 V at 1 A. USB cannot feed the buck or LEDs beyond\n"
               "the diode's reverse leakage (!) measure on +5V with USB only.\n"
               "VBUS damper 1R + 22u; only 1u at the LDO input: ngspice hot plug 4.99-5.17 V (abs max 6).\n"
               "Plug-in charge is above the USB 10 uF rule (about 17 uF at 5 V, bench port only). Bring-up: lift D302 to check +5V before the 3V3 domain.",
               x0 - 25.4, y2 + 27.94, 1.0)

    # ===== 3.3 V LDO =====
    with s.block("3.3 V LDO (TLV1117LV33)"):
        l = sh.u_ldo
        place(sh, s, l, 299.72, 50.8)
        vi = s.pin(l, 3)
        n1 = at(vi, -7.62, 0)
        s.wire(vi, n1)
        down(sh, s, sh.c_ldo_in, n1)
        s.wire(n1, at(n1, -5.08, 0))
        s.label("V_LDO", *at(n1, -5.08, 0), angle=180)
        gnd(s, s.pin(l, 1), G)
        vo = s.pin(l, 2)
        n2 = at(vo, 7.62, 0)
        s.wire(vo, n2)
        down(sh, s, sh.c_ldo_out, n2)
        o = at(n2, 5.08, 0)
        s.wire(n2, o)
        rail(s, o, "+3V3", G)
        s.note("SOT-223 tab = OUT (3V3 pour = heatsink).\n"
               "0.85 W at 500 mA -> T_J 113 C at 60 C air.\n"
               "VIN abs max 6 V: never back-feed TP_5V > 5.5 V.", 284.48, 71.12, 1.0)

    # ===== TEST PADS =====
    with s.block("BRING-UP TEST PADS"):
        x0, y0 = 340.36, 40.64
        for i, (net, t) in enumerate(sh.tps.items()):
            p = (x0 + 12.7 * i, y0)
            if net == "GND":
                place_pin(sh, s, t, 1, p)
                gnd(s, p, G)
            else:
                place_pin(sh, s, t, 1, p, rot=180)
                rail(s, p, net, G)
    s.arrange()

"""Sheet 3: POWER. B+ input TVS, 5 V buck (EN from BQ REG1), 3V3 source mux (buck or USB),
3.3 V LDO, rail test pads. Audits: design/parts/input-protection.md, buck-5v.md,
reg-3v3.md, usb-c.md §4."""
from common import G, at, down, gnd, place, place_pin, rail, series

NUM = 3
TITLE = "3. POWER"
PAPER = "A4"
PORTS = {"BQ_REG1": "input"}

SYMBOLS = {
    # LMR604305 drawn by function (the RAK pinout is in package order). Pin numbers = RAK0009A.
    "LMR60430": dict(
        left=[("1", "VIN", "pwr"), None, ("9", "EN", "in"), ("7", "MODE/SYNC", "in"),
              ("8", "RT", "pas")],
        right=[("4", "BOOT", "pas"), ("3", "SW", "out"), None, ("6", "FB", "in"),
               ("5", "PG", "oc")],
        bottom=[("2", "PGND", "pwr")],
        ref="U", footprint="bms:TI_RAK0009A_WQFN-HR-9_2.5x2mm",
        datasheet="https://www.ti.com/lit/ds/symlink/lmr60430-q1.pdf",
        description="3 A 36 V synchronous buck, 5 V fixed, 0.7 uA shutdown"),
}


def spec(sh):
    # ---- B+ input ---------------------------------------------------------
    sh.d_tvs = sh.part("D", "Device:D_Zener", "SMAJ15A", "Diode_SMD:D_SMA",
                       "SMAJ15A-E3/61", "Vishay", Description="400 W TVS, 15 V standoff")
    sh.conn("+BATT", (sh.d_tvs, 1))
    sh.conn("GND", (sh.d_tvs, 2))
    sh.flag_b = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

    # ---- 5 V buck ---------------------------------------------------------
    u = sh.u_buck = sh.part("U", "bms:LMR60430", "LMR604305SBRAKRQ1",
                            "bms:TI_RAK0009A_WQFN-HR-9_2.5x2mm", "LMR604305SBRAKRQ1",
                            "Texas Instruments")
    sh.c_inhf = sh.C("100n", "50V", "X7R", "0402")
    sh.c_in1 = sh.C("4.7u", "50V", "X7R", "1206")
    sh.c_in2 = sh.C("4.7u", "50V", "X7R", "1206")
    sh.r_en = sh.R("100k")
    sh.r_rt = sh.R("33.2k")
    sh.c_boot = sh.C("100n", "50V", "X7R", "0402")
    sh.l1 = sh.part("L", "Device:L", "3.3uH 5A", "Inductor_SMD:L_Bourns_SRP5030T",
                    "SRP5030TA-3R3M", "Bourns", Description="3.3 uH, Isat 8 A, DCR 38 mOhm")
    sh.c_out1 = sh.C("22u", "16V", "X7R", "1206")
    sh.c_out2 = sh.C("22u", "16V", "X7R", "1206")
    sh.conn("+BATT", (u, 1), (sh.c_inhf, 1), (sh.c_in1, 1), (sh.c_in2, 1))
    sh.conn("GND", (u, 2), (sh.c_inhf, 2), (sh.c_in1, 2), (sh.c_in2, 2), (u, 7),
            (sh.r_en, 2), (sh.r_rt, 2), (sh.c_out1, 2), (sh.c_out2, 2))
    sh.conn("BQ_REG1", (u, 9), (sh.r_en, 1))
    sh.conn("RT", (u, 8), (sh.r_rt, 1))
    sh.conn("SW_BUCK", (u, 3), (sh.c_boot, 2), (sh.l1, 1))
    sh.conn("BOOT", (u, 4), (sh.c_boot, 1))
    sh.conn("+5V", (sh.l1, 2), (u, 6), (sh.c_out1, 1), (sh.c_out2, 1))
    sh.nc_pins(u, 5)
    sh.flag_5 = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

    # ---- 3V3 source mux -----------------------------------------------------
    m = sh.u_mux = sh.part("U", "Power_Management:TPS2116DRL", "TPS2116DRLR",
                           "Package_TO_SOT_SMD:SOT-583-8", "TPS2116DRLR", "Texas Instruments")
    sh.r_link = sh.R("0", size="0603", Description="bring-up link: lift to check 5 V before the 3V3 domain sees it")
    sh.r_pr1t = sh.R("301k", mpn="ERJ-2RKF3013X", mfr="Panasonic")  # Yageo 301k 0402 not stocked (DigiKey 2026-11-29)
    sh.r_pr1b = sh.R("100k")
    sh.c_vb_hf = sh.C("100n", "50V", "X7R", "0402")
    sh.r_vb_damp = sh.R("1.8", size="0805", mpn="CRCW08051R80FKEA", mfr="Vishay Dale")
    sh.c_vb_bulk = sh.C("4.7u", "16V", "X7R", "0805")
    sh.c_vin1 = sh.C("100n", "50V", "X7R", "0402")
    sh.conn("+5V", (sh.r_link, 1))
    sh.conn("5V_MUX", (sh.r_link, 2), (m, 3), (m, 5), (sh.r_pr1t, 1), (sh.c_vin1, 1))
    sh.conn("GND", (sh.c_vin1, 2))
    sh.conn("PR1", (m, 4), (sh.r_pr1t, 2), (sh.r_pr1b, 1))
    sh.conn("VBUS", (m, 6), (sh.c_vb_hf, 1), (sh.r_vb_damp, 1))
    sh.conn("VBUS_RC", (sh.r_vb_damp, 2), (sh.c_vb_bulk, 1))
    sh.conn("GND", (m, 1), (sh.r_pr1b, 2), (sh.c_vb_hf, 2), (sh.c_vb_bulk, 2))
    sh.conn("V_LDO", (m, 2), (m, 7))
    sh.nc_pins(m, 8)

    # ---- 3.3 V LDO ----------------------------------------------------------
    l = sh.u_ldo = sh.part("U", "Regulator_Linear:AMS1117-3.3", "TLV1117LV33",
                           "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "TLV1117LV33DCYR",
                           "Texas Instruments", datasheet="https://www.ti.com/lit/ds/symlink/tlv1117lv.pdf")
    sh.c_ldo_in = sh.C("22u", "16V", "X7R", "1206")
    sh.c_ldo_out = sh.C("22u", "16V", "X7R", "1206")
    sh.conn("V_LDO", (l, 3), (sh.c_ldo_in, 1))
    sh.conn("+3V3", (l, 2), (sh.c_ldo_out, 1))
    sh.conn("GND", (l, 1), (sh.c_ldo_in, 2), (sh.c_ldo_out, 2))
    sh.c_mux_out = sh.C("100n", "50V", "X7R", "0402")      # TPS2116 10.1: output cap at the pins; C310 (22u) sits at the LDO
    sh.conn("V_LDO", (sh.c_mux_out, 1))
    sh.conn("GND", (sh.c_mux_out, 2))
    sh.flag_3 = sh.part("#FLG", "power:PWR_FLAG", "PWR_FLAG", "", "", "", datasheet="~")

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
    with s.block("5 V BUCK, 3 A (LMR60430, EN = BQ REG1)"):
        u = sh.u_buck
        place(sh, s, u, 101.6, 50.8)
        vin = s.pin(u, 1)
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
        # RT: resistor straight below a short stub
        rt = s.pin(u, 8)
        s.wire(rt, at(rt, -10.16, 0))
        down(sh, s, sh.r_rt, at(rt, -10.16, 0))
        # MODE/SYNC: to GND (auto PFM; must not float)
        mode = s.pin(u, 7)
        mx = at(mode, -15.24, 0)
        s.wire(mode, mx, at(mx, 0, 12.7))
        gnd(s, at(mx, 0, 12.7), 0)
        # EN: 100k to GND, driven by BQ REG1
        en = s.pin(u, 9)
        ex = at(en, -25.4, 0)
        s.wire(en, ex)
        down(sh, s, sh.r_en, ex)
        s.wire(ex, at(ex, -7.62, 0))
        s.hlabel("BQ_REG1", *at(ex, -7.62, 0), angle=180, shape="input")
        gnd(s, s.pin(u, 2), G)
        # output side
        boot, sw, fb = s.pin(u, 4), s.pin(u, 3), s.pin(u, 6)
        xr = sw[0]
        xb = xr + 7.62
        place_pin(sh, s, sh.c_boot, 2, (xb, sw[1]))
        s.wire(boot, (xr + 2.54, boot[1]), (xr + 2.54, s.pin(sh.c_boot, 1)[1]), s.pin(sh.c_boot, 1))
        s.wire(sw, (xb, sw[1]))
        lend = series(sh, s, sh.l1, (xb, sw[1]))
        out_nodes = [at(lend, 7.62 + 12.7 * i, 0) for i in range(2)]
        for c, node in zip((sh.c_out1, sh.c_out2), out_nodes):
            down(sh, s, c, node)
        o5 = at(out_nodes[-1], 7.62, 0)
        s.wire(lend, (lend[0] + 2.54, lend[1]), *out_nodes, o5)
        rail(s, o5, "+5V", G)
        s.wire(o5, at(o5, 5.08, 0))
        s.power("PWR_FLAG", *at(o5, 5.08, 0))
        # FB senses at the output (fixed 5 V mode), clear of the SW node
        fx = lend[0] + 2.54
        s.wire(fb, (fb[0] + 2.54, fb[1]), (fb[0] + 2.54, fb[1] + 5.08), (fx, fb[1] + 5.08), (fx, sw[1]))
        s.nc(u, 5)
        s.note("Fixed 5 V (FB to VOUT at COUT). RT 33.2k -> 993 kHz. MODE = GND: auto PFM.\n"
               "dI = 1.0 A p-p at 14.6 V; L Isat 8 A >= HS limit 7.5 A.\n"
               "EN: REG1 is ~10 MOhm to VSS in SHUTDOWN; R_EN 100k holds the buck off\n"
               "(0.665 uA x 100k = 67 mV < 0.9 V). Shutdown 0.7 uA typ / 1 uA max.\n"
               "Layout: SNAS875E 8.4, CIN_HF across pins 1-2, small SW copper.",
               xl - 35.56, sw[1] + 25.4, 1.0)

    # ===== 3V3 SOURCE MUX =====
    with s.block("3V3 SOURCE: BUCK OR USB (TPS2116)"):
        m = sh.u_mux
        place(sh, s, m, 228.6, 50.8)
        vin1, pr1, mode, v2 = s.pin(m, 3), s.pin(m, 4), s.pin(m, 5), s.pin(m, 6)
        xl, y = vin1[0], pr1[1] + 2.54
        top = y - 12.7
        xd = xl - 12.7
        # MODE tied to VIN1: one vertical at xl-2.54 joins both (crosses the PR1 wire, no junction)
        s.wire(mode, (xl - 2.54, mode[1]), (xl - 2.54, top))
        s.wire(vin1, (xl - 2.54, vin1[1]))
        cv = (xd - 7.62, top)
        s.wire((xl - 2.54, top), (xd, top), cv)
        down(sh, s, sh.c_vin1, cv)
        s.wire((xd, top), (xd, top - 5.08))
        s.power("PWR_FLAG", xd, top - 5.08)
        # PR1 divider hangs from the 5V_MUX node
        place_pin(sh, s, sh.r_pr1t, 1, (xd, top))
        mid = s.pin(sh.r_pr1t, 2)
        s.wire(mid, (xl, mid[1])) if mid[1] == pr1[1] else s.wire(mid, (mid[0], pr1[1]), pr1)
        down(sh, s, sh.r_pr1b, mid if mid[1] == pr1[1] else (mid[0], pr1[1]))
        # 0R bring-up link from +5V
        a = (xd - 22.86, top)
        series(sh, s, sh.r_link, a)
        s.wire(s.pin(sh.r_link, 2), cv)
        s.wire(a, at(a, -2.54, 0))
        rail(s, at(a, -2.54, 0), "+5V", G)
        # VIN2 = VBUS through the hot-plug damper, routed below the divider
        low = v2[1] + 10.16
        s.wire(v2, (xl - 5.08, v2[1]), (xl - 5.08, low))
        hf = (xl - 15.24, low)
        dmp = (xl - 22.86, low)
        vb = (xl - 30.48, low)
        s.wire((xl - 5.08, low), hf, dmp, vb)
        down(sh, s, sh.c_vb_hf, hf)
        rb = down(sh, s, sh.r_vb_damp, dmp, to_gnd=False)
        down(sh, s, sh.c_vb_bulk, rb)
        rail(s, vb, "VBUS", G)
        gnd(s, s.pin(m, 1), G)
        s.nc(m, 8)
        vout = s.pin(m, 2)
        nv = at(vout, 5.08, 0)
        s.wire(vout, nv, at(nv, 10.16, 0))
        down(sh, s, sh.c_mux_out, nv)
        s.label("V_LDO", *at(nv, 10.16, 0))
        s.note("Switch-over: V_VIN1 = 1.0 V x (301k + 100k) / 100k = 4.0 V (3.7-4.3 V).\n"
               "Buck present -> VIN1, else USB (VIN2). Reverse blocking on both inputs:\n"
               "USB never back-drives the buck or reaches other 5 V loads (usb-c.md 4a).\n"
               "VBUS damper 100n + (1.8R + 4.7u): hot-plug peak <= 5.7 V (sim: 5.25 V, 0.2 ohm, 0.1-4 uH), abs 6 V: scope it.\n"
               "ST unused (no spare GPIO): firmware reads 'USB only' as a silent BQ.\n"
               "R_LINK: lift to check +5V before the 3V3 domain sees it (bring-up).",
               xl - 40.64, low + 20.32, 1.0)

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

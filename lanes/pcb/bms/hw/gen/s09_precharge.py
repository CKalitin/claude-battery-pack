"""Sheet 9: PRECHARGE. B+ -> two SI2319DDS P-FETs in series (same orientation) -> AC05
10 R -> LOAD+. Each gate pulled down by its own MMBT3904; channel 2 is AC-coupled through
a diode pump (hardware time limit, B10). LOAD+ TVS, mid-node bleed and self-test sense.
Audits: design/parts/precharge-fets.md, self-test.md, input-protection.md; decisions B3,
B10; pump netlist design/sim/precharge-pump/pump.cir; AC05: docs/power-train.md §9."""
from common import at, down, ds, gnd, place, place_pin, rail, series
from s08_contactor import FLAG, done, para, sense_draw, sense_spec, table

NUM = 9
TITLE = "9. PRECHARGE"
PAPER = "A3"
PORTS = {"PRE_EN1": "input", "PRE_PUMP": "input", "LOAD_P": "passive", "SNS_PRE": "output"}


def _fet(sh):
    return sh.part("Q", "Transistor_FET:Si2319CDS", "SI2319DDS",
                   "Package_TO_SOT_SMD:SOT-23", "SI2319DDS-T1-GE3", "Vishay",
                   Alternate="Panjit PJA3441 (same footprint, no SOA chart)")


def _channel(sh, r_base):
    c = {}
    c["r_gs"] = sh.R("100k")
    c["c_gs"] = sh.C("1n", "50V", "C0G", "0603")
    c["r_g"] = sh.R("27k", mpn="CRCW060327K0FKEA", mfr="Vishay Dale")
    c["t"] = sh.part("Q", "Transistor_BJT:MMBT3904", "MMBT3904LT1G",
                     "Package_TO_SOT_SMD:SOT-23", "MMBT3904LT1G", "onsemi")
    c["r_b"] = sh.R(r_base)
    c["r_be"] = sh.R("100k")
    return c


def spec(sh):
    sh.q1, sh.q2 = _fet(sh), _fet(sh)
    sh.c1 = _channel(sh, "10k")
    sh.c2 = _channel(sh, "33k")
    # diode pump in front of channel 2
    sh.r_s = sh.R("1k")
    sh.c_c = sh.C("10n", "50V", "X7R", "0603")
    sh.d_p = sh.part("D", "Diode:BAT54S", "BAT54S", "Package_TO_SOT_SMD:SOT-23",
                     "BAT54SLT1G", "onsemi")
    sh.c_r = sh.C("100n", "50V", "X7R", "0603")
    sh.r_bl = sh.R("100k")
    # load side
    sh.r_pre = sh.part("R", "Device:R", "10R 5W",
                       "Resistor_THT:R_Axial_DIN0918_L18.0mm_D9.0mm_P22.86mm_Horizontal",
                       "AC05000001009JAC00", "Vishay", datasheet=ds("AC05"),
                       Description="AC05 cemented wirewound, 5 W, 5 %, axial, flat")
    sh.d_tvs = sh.part("D", "Device:D_Zener", "SMAJ15A", "Diode_SMD:D_SMA",
                       "SMAJ15A-E3/61", "Vishay", datasheet=ds("SMAJ15A-E3"),
                       Description="400 W TVS, 15 V standoff")
    sh.tp = sh.TP("TP_LOAD+")
    sh.sn = sense_spec(sh, "PRE_MID", "SNS_PRE", bleed="22k")

    q1, q2, c1, c2 = sh.q1, sh.q2, sh.c1, sh.c2
    sh.conn("+BATT", (q1, 2), (c1["r_gs"], 1), (c1["c_gs"], 1))
    sh.conn("PRE_MID", (q1, 3), (q2, 2), (c2["r_gs"], 1), (c2["c_gs"], 1))
    sh.conn("PRE_OUT", (q2, 3), (sh.r_pre, 1))
    sh.conn("LOAD_P", (sh.r_pre, 2), (sh.d_tvs, 1), (sh.tp, 1))
    sh.conn("GND", (sh.d_tvs, 2))
    for n, q, c, sig in ((1, q1, c1, "PRE_EN1"), (2, q2, c2, "PUMP_RES")):
        sh.conn(f"PRE_G{n}", (q, 1), (c["r_gs"], 2), (c["c_gs"], 2), (c["r_g"], 1))
        sh.conn(f"PRE_C{n}", (c["r_g"], 2), (c["t"], 3))
        sh.conn(sig, (c["r_b"], 1))
        sh.conn(f"PRE_B{n}", (c["r_b"], 2), (c["t"], 1), (c["r_be"], 1))
        sh.conn("GND", (c["t"], 2), (c["r_be"], 2))
    sh.conn("PRE_PUMP", (sh.r_s, 1))
    sh.conn("PUMP_A", (sh.r_s, 2), (sh.c_c, 1))
    sh.conn("PUMP_J", (sh.c_c, 2), (sh.d_p, 3))
    sh.conn("GND", (sh.d_p, 1), (sh.c_r, 2), (sh.r_bl, 2))
    sh.conn("PUMP_RES", (sh.d_p, 2), (sh.c_r, 1), (sh.r_bl, 1))


def draw(sh, s):
    q1, q2, c1, c2 = sh.q1, sh.q2, sh.c1, sh.c2
    with s.block("PRECHARGE SWITCH: 2 x P-FET IN SERIES, B+ -> 10 R -> LOAD+"):
        yp = 50.8                    # power path
        yg = yp + 12.7               # gate nodes
        yb = yp + 33.02              # NPN base row
        x1, x2 = 66.04, 198.12       # gate columns of Q1, Q2
        for q, c, x in ((q1, c1, x1), (q2, c2, x2)):
            place(sh, s, q, x, yp + 2.54, rot=270, mirror="x")
            g = s.pin(q, 1)
            for part, dx in ((c["r_gs"], 12.7), (c["c_gs"], 22.86)):
                place_pin(sh, s, part, 1, (x - dx, yp + 2.54))
                s.wire((x - dx, yp), (x - dx, yp + 2.54))
                s.wire(s.pin(part, 2), (x - dx, yg))
            s.wire((x - 22.86, yg), (x - 12.7, yg), (x, yg))
            s.wire(g, (x, yg))
            place_pin(sh, s, c["r_g"], 1, (x, yg + 2.54))
            s.wire((x, yg), (x, yg + 2.54))
            t = c["t"]
            place_pin(sh, s, t, 3, (x, yb - 5.08))
            s.wire(s.pin(c["r_g"], 2), s.pin(t, 3))
            gnd(s, s.pin(t, 2), 2.54)
            bn = (x - 15.24, yb)
            a = (bn[0] - 12.7, yb)
            series(sh, s, c["r_b"], a)
            s.wire(s.pin(c["r_b"], 2), bn, s.pin(t, 1))
            down(sh, s, c["r_be"], bn)

        # channel 1 input
        a1 = s.pin(c1["r_b"], 1)
        s.wire(a1, at(a1, -5.08, 0))
        s.hlabel("PRE_EN1", *at(a1, -5.08, 0), angle=180, shape="input")

        # channel 2: diode pump
        xd = x2 - 68.58
        d = sh.d_p
        # horizontal series pair: A to GND at the left, K to the reservoir, COM from C_c
        place_pin(sh, s, d, 3, (xd, yb + 5.08))
        n_c = (x2 - 55.88, yb)
        n_r = (x2 - 38.1, yb)
        a2 = s.pin(c2["r_b"], 1)
        s.wire(s.pin(d, 2), n_c, n_r, a2)
        down(sh, s, sh.c_r, n_c)
        down(sh, s, sh.r_bl, n_r)
        pa = s.pin(d, 1)
        s.wire(pa, at(pa, -2.54, 0))
        gnd(s, at(pa, -2.54, 0), 0)
        com = s.pin(d, 3)
        yc = com[1] + 7.62
        cc = (com[0] - 15.24, yc)
        series(sh, s, sh.c_c, cc)
        s.wire(s.pin(sh.c_c, 2), (com[0], yc), com)
        rs = (cc[0] - 12.7, yc)
        series(sh, s, sh.r_s, rs)
        s.wire(s.pin(sh.r_s, 2), cc)
        s.wire(rs, at(rs, -5.08, 0))
        s.hlabel("PRE_PUMP", *at(rs, -5.08, 0), angle=180, shape="input")

        # power path, left to right
        left = (x1 - 30.48, yp)
        rail(s, left, "+BATT", 2.54)
        s.wire(left, (x1 - 22.86, yp), (x1 - 12.7, yp), s.pin(q1, 2))
        m1 = s.pin(q1, 3)
        s.wire(m1, (x2 - 22.86, yp), (x2 - 12.7, yp), s.pin(q2, 2))
        s.label("PRE_MID", x1 + 20.32, yp, angle=0, justify="left bottom")
        a = (x2 + 15.24, yp)
        s.wire(s.pin(q2, 3), a)
        b = series(sh, s, sh.r_pre, a)
        nt = (b[0] + 10.16, yp)
        ntp = (nt[0] + 10.16, yp)
        end = (ntp[0] + 5.08, yp)
        s.wire(b, nt, ntp, end)
        s.hlabel("LOAD_P", *end, angle=0, shape="passive")
        place_pin(sh, s, sh.d_tvs, 1, (nt[0], yp + 2.54), rot=270)
        s.wire(nt, (nt[0], yp + 2.54))
        gnd(s, s.pin(sh.d_tvs, 2), 2.54)
        place_pin(sh, s, sh.tp, 1, (ntp[0], yp - 2.54))
        s.wire(ntp, (ntp[0], yp - 2.54))

        para(s, x1 + 10.16, yp - 7.62,
             "1.46 A pk (normal), 1.43 A for 0.5 s into a short: B+, MID, LOAD+ traces >= 1 mm.")
        para(s, b[0] - 10.16, yp + 22.86,
             "SMAJ15A on LOAD+: 24.4 V\n"
             "at 16.4 A. Load spikes from\n"
             f"inverter / charger {FLAG} scope.\n"
             "Charger fails high, relay on,\n"
             "GV14 open: TVS conducts, the\n"
             "2 A ATM opens (TVS may fail\n"
             "short). No capacitor on LOAD+.")

        yn = yb + 30.48
        table(s, x1 - 45.72, yn,
              [("PRE_EN1", "PRE_PUMP", q1, q2, "LOAD+"),
               ("0", "static", "off", "off", "off"),
               ("1", "static H or L", "on", "off", "blocked"),
               ("0", "10 kHz", "off", "on", "blocked"),
               ("1", "10 kHz", "on", "on", "precharging")],
              (15.24, 20.32, 10.16, 10.16, 17.78))
        para(s, x1 - 45.72, yn + 13.97,
             "Either FET alone blocks B+ -> LOAD+ (B3).\n"
             "Body diodes pass LOAD+ -> B+, 0.26 A max\n"
             "(welded charger relay, GV14 open): accepted.\n"
             "V_SG = (B+ - 0.1 V) x 100/127: 7.8 V at 10 V,\n"
             "11.4 V at 14.6 V, 19.25 V at the 24.4 V TVS\n"
             "clamp, 1 % corners (limit 20 V).\n"
             "1 nF: a B+ hot-plug gives V_SG 0.42 V < 1 V.\n"
             f"{q2} gate R and C return to MID (its source).\n"
             f"{c1['r_be']} is the PRE_EN1 pull-down (GPIO46 strap).")
        para(s, x2 - 91.44, yn,
             f"CHANNEL 2 IS AC-COUPLED (B10): {q2} conducts only while PRE_PUMP\n"
             "toggles. 10 kHz, 50 %, from an RMT finite burst (<= 50 ms) or a\n"
             "software toggle. NEVER free-running LEDC / MCPWM: it keeps\n"
             "toggling through a hang. On <= 1.5 ms after the first edge,\n"
             "released <= 6.5 ms after it stops, pin left high or low (<= 1 s ok).\n"
             "Pin stuck high from the start (one edge): V_SG <= 10 uV.\n"
             f"ngspice (pump.cir): reservoir 1.94-2.23 V; {c2['t']} I_B ~33 uA.\n"
             f"{c1['t']} I_B 0.26 mA. Both NPN: I_CEX 50 nA (sleep).\n"
             "Not covered: firmware that keeps re-queuing bursts.\n"
             f"{FLAG} Bench: {q2} release waveform.")
        para(s, x2 - 2.54, yn,
             "AC05 10 R: 0.5 J normal (tau 47 ms with\n"
             f"4.7 mF {FLAG}); 10.7 J into a short for the\n"
             "0.5 s timeout (50 W for 5 s rating).\n"
             "FET 0.29 W each (~1.8 W allowed).\n"
             "One retry per button press, then latch.\n"
             "'Done': BQ PACK pin reads LOAD+.")

    with s.block("SELF-TEST SENSE + BLEED: MID -> SNS_PRE"):
        sense_draw(sh, s, sh.sn, 50.8, 172.72)
        para(s, 129.54, 163.83,
             "SNS_PRE (GPIO3 strap pin: 100k pull-up on sheet 5):\n"
             "LOW = MID high, HIGH = MID low.\n"
             f"22k bleed: {q1} leakage 15 uA x 22k = 0.33 V < 0.85 V;\n"
             f"0.66 mA (10 mW) when {q1} is on.")
        table(s, 200.66, 165.1,
              [("TEST", "COMMAND", "MID", "LOAD+", "FAULT IF NOT"),
               ("P0", "both off", "low", "low", f"{q1} short (MID high)"),
               ("P1", f"{q1} only", "high", "low", f"{q1} open / {q2} short"),
               ("P2", f"{q2} only, 10 ms", "low", "low", f"{q1} short"),
               ("P4", f"{q1}, PUMP static", "high", "low", "AC coupling broken"),
               ("P3", f"{q1} + toggling", "high", "rises", "open path / short")],
              (8.89, 24.13, 9.65, 11.43, 30.48))
        para(s, 129.54, 175.26,
             "Contactor open, LOAD+ low (check PACK),\n"
             "else report 'not tested'. P4 = PUMP held\n"
             "high 50 ms, then low: >= 10 ms after P2,\n"
             "BEFORE P3. P3: ~B+ in 0.15 s, 0.5 s limit.")
    done(s)

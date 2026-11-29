"""Sheet 12: LED OUTPUT (to J5). TPS259530 eFuse switching the 5 V LED rail, SS14 catch
diode, SN74LV1T34 data buffer on the switched rail, 100R series and TPD1E10B09 ESD.
Audits: design/parts/led-link.md, esd.md."""
from common import G, at, down, ds, gnd, place, place_pin, rail, series

NUM = 12
TITLE = "12. LED OUTPUT"
PAPER = "A4"
PORTS = {"LED_EN": "input", "LED_DATA": "input", "LED_FLT": "output",
         "LED_5V_SW": "output", "LED_DATA_5V": "output"}
PORT_SIDES = {"LED_FLT": "left"}

SYMBOLS = {
    # TPS259530 drawn by function. Pin numbers = DSG0008A (SLVSE57C section 6); 9 = exposed pad.
    "TPS259530": dict(
        left=[("3,4", "IN", "pwr"), None, ("2", "EN/UVLO", "in"), ("1", "dVdt", "pas")],
        right=[("5", "OUT", "pwr_out"), None, ("6", "~{FLT}", "oc"), ("7", "ILM", "pas")],
        bottom=[("8,9", "GND", "pwr")],
        ref="U",
        footprint="Package_SON:Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm_ThermalVias",
        datasheet="https://www.ti.com/lit/ds/symlink/tps2595.pdf",
        description="4 A eFuse, 5.7 V output clamp, adjustable current limit, latch-off"),
}


def spec(sh):
    # ---- eFuse -----------------------------------------------------------------
    u = sh.u_fuse = sh.part("U", "bms:TPS259530", "TPS259530DSGR",
                            SYMBOLS["TPS259530"]["footprint"], "TPS259530DSGR",
                            "Texas Instruments")
    sh.c_in_hf = sh.C("100n", "50V", "X7R", "0402")
    sh.c_in = sh.C("22u", "16V", "X7R", "1206")
    sh.c_dvdt = sh.C("47n", "50V", "X7R", "0402")
    sh.r_ilm = sh.R("787")
    sh.r_flt = sh.R("10k")
    sh.d_out = sh.part("D", "Diode:SS14", "SS14-E3/61T", "Diode_SMD:D_SMA", "SS14-E3/61T",
                       "Vishay", datasheet=ds("SS14-E3"),
                       Description="1 A 40 V Schottky: catches the cable's negative spike")
    sh.c_out = sh.C("22u", "16V", "X7R", "1206")
    sh.conn("+5V", (u, 3), (u, 4), (sh.c_in_hf, 1), (sh.c_in, 1))
    sh.conn("LED_EN", (u, 2))
    sh.conn("DVDT", (u, 1), (sh.c_dvdt, 1))
    sh.conn("ILM", (u, 7), (sh.r_ilm, 1))
    sh.conn("LED_FLT", (u, 6), (sh.r_flt, 2))
    sh.conn("+3V3", (sh.r_flt, 1))
    sh.conn("LED_5V_SW", (u, 5), (sh.d_out, 1), (sh.c_out, 1))
    sh.conn("GND", (u, 8), (u, 9), (sh.c_in_hf, 2), (sh.c_in, 2), (sh.c_dvdt, 2),
            (sh.r_ilm, 2), (sh.d_out, 2), (sh.c_out, 2))

    # ---- data buffer -------------------------------------------------------------
    b = sh.u_buf = sh.part("U", "Logic_LevelTranslator:SN74LV1T34DBV", "SN74LV1T34DBVR",
                           "Package_TO_SOT_SMD:SOT-23-5", "SN74LV1T34DBVR", "Texas Instruments")
    sh.r_pd = sh.R("100k")
    sh.c_vcc = sh.C("100n", "50V", "X7R", "0402")
    sh.r_ser = sh.R("100")
    sh.d_esd = sh.part("D", "Device:D_TVS", "TPD1E10B09DPYR",
                       "Package_SON:Texas_DPY0002A_0.6x1mm_P0.65mm", "TPD1E10B09DPYR",
                       "Texas Instruments", Description="bidirectional ESD, 9 V, 10 pF")
    sh.conn("LED_DATA", (b, 2), (sh.r_pd, 1))
    sh.conn("LED_5V_SW", (b, 5), (sh.c_vcc, 1))
    sh.conn("BUF_Y", (b, 4), (sh.r_ser, 1))
    sh.conn("LED_DATA_5V", (sh.r_ser, 2), (sh.d_esd, 1))
    sh.conn("GND", (b, 3), (sh.r_pd, 2), (sh.c_vcc, 2), (sh.d_esd, 2))
    sh.nc_pins(b, 1)


def draw(sh, s):
    # ===== eFUSE =====
    with s.block("SWITCHED 5 V LED RAIL: eFuse, 2.58 A limit, off by default"):
        u = sh.u_fuse
        place(sh, s, u, 101.6, 63.5)
        vin, en, dvdt = s.pin(u, 3), s.pin(u, 2), s.pin(u, 1)
        out, flt, ilm = s.pin(u, 5), s.pin(u, 6), s.pin(u, 7)
        # input: caps hang from a rail run above the part, 100n nearest the pin
        ry = vin[1] - 12.7
        n1 = (vin[0] - 12.7, ry)
        n2 = (vin[0] - 27.94, ry)
        far = (vin[0] - 38.1, ry)
        s.wire(vin, (vin[0] - 5.08, vin[1]), (vin[0] - 5.08, ry), n1, n2, far)
        down(sh, s, sh.c_in_hf, n1)
        down(sh, s, sh.c_in, n2)
        rail(s, far, "+5V", G)
        # EN straight out to the sheet edge
        e = at(en, -22.86, 0)
        s.wire(en, e)
        s.hlabel("LED_EN", *e, angle=180, shape="input")
        # dVdt capacitor below
        dn = at(dvdt, -7.62, 0)
        s.wire(dvdt, dn)
        down(sh, s, sh.c_dvdt, dn)
        gnd(s, s.pin(u, "8"), G)
        # output: raised rail so the clamp diode and capacitor hang clear of FLT / ILM
        oy = out[1] - 15.24
        d_at = (out[0] + 30.48, oy)
        c_at = (out[0] + 43.18, oy)
        oe = (out[0] + 50.8, oy)
        s.wire(out, (out[0] + 5.08, out[1]), (out[0] + 5.08, oy), d_at, c_at, oe)
        place_pin(sh, s, sh.d_out, 1, d_at, rot=270)
        gnd(s, s.pin(sh.d_out, 2), 0)
        down(sh, s, sh.c_out, c_at)
        s.hlabel("LED_5V_SW", *oe, angle=0, shape="output")
        # FLT with its pull-up
        f = at(flt, 10.16, 0)
        s.wire(flt, f)
        place_pin(sh, s, sh.r_flt, 2, f)
        rail(s, s.pin(sh.r_flt, 1), "+3V3", G)
        fe = at(f, 27.94, 0)
        s.wire(f, fe)
        s.hlabel("LED_FLT", *fe, angle=0, shape="output")
        # ILM resistor
        i = at(ilm, 7.62, 0)
        s.wire(ilm, i)
        down(sh, s, sh.r_ilm, i)
        s.note("I_LIM = 2000 / 787 + 0.04 = 2.58 A (+/-7.5 %: 2.39-2.78 A).\n"
               "Min 2.39 A > 2 A LED peak (firmware cap 10 W). Max 2.78 + 0.45 A board =\n"
               "3.23 A < buck valley limit 3.4 A min: a shorted cable keeps 5 V up.\n"
               "dVdt 47n: 42000 / 47000 = 0.89 V/ms -> 5.6 ms to 5 V; inrush 0.45 A per\n"
               "500 uF on the LED board (SLVSE57C eq. 2-3). (!) LED-board C unknown.\n"
               "EN/UVLO threshold 1.13-1.27 V; 100k pull-down on sheet 5 (GPIO45 strap).\n"
               "Latch-off on a fault: FLT low; clear by toggling LED_EN. 10k pull-up (!).\n"
               "5.7 V output clamp. Loss 4 A^2 x 47 mR = 0.19 W at 2 A (+12 K).\n"
               "ILM monitor (0.43 V at 2 A) not read: no spare ADC1 channel.\n"
               "D1201 anode to GND absorbs the cable's negative spike on a short (10.1).\n"
               "Layout: C_OUT and the diode at J5; exposed pad on the GND plane.",
               vin[0] - 38.1, vin[1] + 33.02, 1.0)

    # ===== DATA BUFFER =====
    with s.block("LED DATA: 3.3 -> 5 V BUFFER, ESD AT J5"):
        b = sh.u_buf
        place(sh, s, b, 228.6, 63.5)
        a, y, vcc = s.pin(b, 2), s.pin(b, 4), s.pin(b, 5)
        # input with pull-down
        p = at(a, -15.24, 0)
        e = at(p, -7.62, 0)
        s.wire(a, p, e)
        down(sh, s, sh.r_pd, p)
        s.hlabel("LED_DATA", *e, angle=180, shape="input")
        gnd(s, s.pin(b, 3), G)
        s.nc(b, 1)
        # VCC from the switched rail, with its capacitor
        top = at(vcc, 0, -12.7)
        cp = at(top, 12.7, 0)
        s.wire(vcc, top, cp)
        down(sh, s, sh.c_vcc, cp)
        lab = at(top, -10.16, 0)
        s.wire(top, lab)
        s.label("LED_5V_SW", *lab, angle=180)
        # output: series R, then ESD diode at the connector pin
        ra = at(y, 7.62, 0)
        s.wire(y, ra)
        far = series(sh, s, sh.r_ser, ra)
        n = at(far, 10.16, 0)
        end = at(n, 10.16, 0)
        s.wire(far, n, end)
        place_pin(sh, s, sh.d_esd, 1, at(n, 0, G), rot=270)
        s.wire(n, at(n, 0, G))
        gnd(s, s.pin(sh.d_esd, 2), G)
        s.hlabel("LED_DATA_5V", *end, angle=0, shape="output")
        s.note("Powered from LED_5V_SW, so DIN dies with the LEDs (no back-feed).\n"
               "Input tolerates 3.3 V with V_CC = 0 (V_I 7 V abs max).\n"
               "At 5 V: V_IH 2.03 V <= ESP32 V_OH 2.64 V; meets LED V_IH = 3.5 V.\n"
               "100R = source termination for the twisted pair (DATA with GND, Z0 100R (!));\n"
               "tau = 150R x 100 pF = 15 ns. (!) Check edges at the first pixel (68-220R).\n"
               "D1202 at J5 pin 2, short path to the GND plane.\n"
               "Firmware: LED_EN, wait >= 10 ms, send data; LED_DATA low before disabling.",
               e[0] - 5.08, a[1] + 25.4, 1.0)
    s._relieved = True   # positions are set by hand; no automatic text relief
    s.arrange(relieve=False)

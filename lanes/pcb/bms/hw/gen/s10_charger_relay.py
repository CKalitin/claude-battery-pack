"""Sheet 10: CHARGER RELAY. Coil-85 low side: two DMN61D8L-7 in series (ESP32 AND
BQ76952 DCHG), one 5 V buffer per gate, 10k + BAS116 on the upper gate, gate-sense
self-test, and the AC-present divider.
Audits: design/parts/charger-relay-driver.md, self-test.md, ad-dividers.md."""
from common import at, down, series
from s08_contactor import (CH_PITCH, FLAG, done, para, sense_draw, sense_spec, stack_draw,
                           stack_spec, table)

NUM = 10
TITLE = "10. CHARGER RELAY"
PAPER = "A4"
PORTS = {"CHG_RLY_X": "passive", "CHG_RLY_EN": "input", "BQ_DCHG": "input", "BQ_REG2": "input",
         "SNS_RLY": "output", "AC_SENSE": "passive", "AC_SENSE_ADC": "output"}

DMN = dict(lib="Transistor_FET:DMN61D8LQ", value="DMN61D8L-7",
           fp="Package_TO_SOT_SMD:SOT-23", mpn="DMN61D8L-7", mfr="Diodes Inc.",
           G="1", S=("2",), D=("3",))


def spec(sh):
    sh.st = stack_spec(
        sh, "CHG_RLY_X", "CHG_MID",
        upper=dict(sig="CHG_RLY_EN", rg=("10k", "0805"), gate_pd=False, clamp=True, tag="ESP"),
        lower=dict(sig="BQ_DCHG", rg=("100", "0603"), gate_pd=False, clamp=False, tag="BQ", vcc="BQ_REG2"),
        fet=DMN)
    sh.sn = sense_spec(sh, "CHG_RLY_X", "SNS_RLY")
    # AC-present divider
    sh.r_a1 = sh.R("100k", size="0805")
    sh.r_a2 = sh.R("100k", size="0805")
    sh.r_ab = sh.R("15k")
    sh.c_a = sh.C("100n", "50V", "X7R", "0603")
    sh.conn("AC_SENSE", (sh.r_a1, 1))
    sh.conn("AC_DIV", (sh.r_a1, 2), (sh.r_a2, 1))
    sh.conn("AC_SENSE_ADC", (sh.r_a2, 2), (sh.r_ab, 1), (sh.c_a, 1))
    sh.conn("GND", (sh.r_ab, 2), (sh.c_a, 2))


def draw(sh, s):
    qu, ql = sh.st["ch"][0]["q"], sh.st["ch"][1]["q"]
    du = sh.st["ch"][0]["d"]
    with s.block("CHARGER RELAY COIL, LOW SIDE: ESP32 AND BQ76952 DCHG (HARDWARE AND)"):
        x0, y0 = 40.64, 45.72
        col = stack_draw(sh, s, sh.st, x0, y0)
        para(s, col + 7.62, y0 - 5.08,
             "J6-2 = coil 85.\n"
             "Coil 86 = +BATT (J6-1).\n"
             "CURRENT: 0.16 A at\n"
             "14.6 V, 0.20 A cold.\n"
             "X up to ~150 V: >= 1.25 mm\n"
             f"clearance {FLAG}; MID >= 0.6 mm.")
        para(s, col + 7.62, y0 + 10.16,
             "NO FLYBACK DIODE: TE says it\n"
             "slows the release (contact\n"
             "tack-welding). Each DMN61D8L\n"
             "has a drain clamp and, on its\n"
             "gate pin, 10k series + 100k\n"
             "to source inside. Coil\n"
             "<= 10 mJ vs 200 mJ rating.")
        yt = y0 + CH_PITCH + 17.78
        table(s, x0 - 15.24, yt,
              [("CHG_RLY_EN", "BQ_DCHG", f"{qu} (ESP)", f"{ql} (BQ)", "RELAY"),
               ("0", "0", "off", "off", "open"),
               ("1", "0", "on", "off", "open: COV / OTC / UTC or SHUTDOWN blocks"),
               ("0", "1", "off", "on", "open: firmware has not asked"),
               ("1", "1", "on", "on", "closed")],
              (27.94, 17.78, 20.32, 20.32, 40.64))
        para(s, x0 - 15.24, yt + 13.97,
             f"The ESP32 FET is on top, so a firmware stop turns {qu} off first and ONE clamp acts (X 60-75 V).\n"
             f"DCHG trips with the ESP32 still on, or 5 V dies: both clamps in series, X to ~150 V {FLAG}.\n"
             f"{du} + 10k (upper gate): MID rises when {ql} is off. The clamp holds V_GS >= -0.9 V; 10k limits\n"
             f"the buffer to 6.9 mA (0805, ~0.5 W for ~2 ms {FLAG}). On: V_GS >= 3.6 V (>= 3 V R_on spec).\n"
             "DCHG: OTP 'DCHG Pin Config' = 0xAA (active-low). Firmware: any ALERT / XCHG drops\n"
             "CHG_RLY_EN and latches until re-qualified. Close only after the GV14 is closed (D39).\n"
             "Coil 90 R. At a 10 V pack, hot coil: 9.4 V >= 8.2 V operate. FET loss <= 0.14 W.\n"
             f"{FLAG} Bench: X and MID waveforms for both turn-off cases, coil inductance.")

    with s.block("SELF-TEST SENSE: X -> SNS_RLY"):
        sense_draw(sh, s, sh.sn, 203.2, 45.72)
        para(s, 198.12, 63.5,
             "SNS_RLY (GPIO2, internal pull-up): LOW = X high, HIGH = X low.\n"
             "Zener 2.8 mA at 150 V (ms only). On state X <= 1.0 V worst,\n"
             f"can be above the BSS138 V_th min {FLAG}: do not use it as a\n"
             "continuous 'on' readback.")
        para(s, 198.12, 76.2,
             "BOOT TEST: 50 us RMT pulses.\n"
             "C0 both off: X high (else coil open or both FETs shorted)\n"
             f"C1 ESP32 only: stays high (else {ql} shorted)\n"
             f"C2 DCHG only: stays high (else {qu} shorted)\n"
             "C3 DCHG high, pulse EN: low (high: shorted coil or FET open)\n"
             "C4 1 ms later: high (low: open coil)\n"
             "C2, C3: drive DCHG as a GPO, then restore 0xAA and read back.")

    with s.block("AC PRESENT: J6-3 -> ADC"):
        x, y = 50.8, 165.1
        s.hlabel("AC_SENSE", x, y, angle=180, shape="passive")
        a = (x + 5.08, y)
        s.wire((x, y), a)
        b = series(sh, s, sh.r_a1, a)
        c = (b[0] + 5.08, y)
        s.wire(b, c)
        e = series(sh, s, sh.r_a2, c)
        n1 = (e[0] + 7.62, y)
        n2 = (n1[0] + 12.7, y)
        end = (n2[0] + 7.62, y)
        s.wire(e, n1, n2, end)
        down(sh, s, sh.r_ab, n1)
        down(sh, s, sh.c_a, n2)
        s.hlabel("AC_SENSE_ADC", *end, angle=0, shape="output")
        para(s, 38.1, y + 17.78,
             "AC_SENSE_ADC = GPIO9, ADC1_CH8, 0-1100 mV range.\n"
             "Ratio 15 / 215 = 0.0698: 12 V -> 0.84 V,\n"
             "14.2 V (charger CV) -> 0.99 V, 15 V -> 1.05 V. tau 1.4 ms.\n"
             "2 x 100k 0805 in series (150 V each): a 150 V transient\n"
             "pushes <= 0.75 mA into the pin clamp. ESP32 unpowered,\n"
             "J6-3 live: ~35 uA, harmless. Relay closed: this reads the\n"
             "battery, so detect AC loss from the shunt current, open\n"
             f"the relay, read again. {FLAG} Bench: decay with AC off, ESD.")
    done(s, layout=[["CHARGER RELAY", ["SELF-TEST", "AC PRESENT"]]])

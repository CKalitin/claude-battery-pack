"""Sheet 13: ANALOG SENSE. Three NTC front ends (board, flex 4, flex 5) into
ESP32 ADC1, and the insulation monitor (IMD) divider with its copper spark gap.
Audits: design/parts/ntc.md, ad-dividers.md §2."""
from common import at, down, gnd, place_pin, rail, series

NUM = 13
TITLE = "13. ANALOG SENSE"
PAPER = "A4"
PORTS = {
    "FLEX_NTC4": "passive", "FLEX_NTC5": "passive", "CHASSIS": "passive",
    "BOARD_NTC_ADC": "output", "FLEX_NTC4_ADC": "output", "FLEX_NTC5_ADC": "output",
    "IMD_ADC": "output",
}
PORT_SIDES = {p: "left" for p in ("FLEX_NTC4", "FLEX_NTC5", "CHASSIS")}

DS_YAGEO_R = "https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L"
DS_YAGEO_X7R = "https://yageogroup.com/content/datasheet/asset/file/UPY-GPHC_X7R_6_3V-TO-250V"
DS_CRCW = "https://www.vishay.com/docs/20035/dcrcwe3.pdf"

# (block title, sensor port or None for the on-board NTC, ADC net)
CHANNELS = (("BOARD NTC", None, "BOARD_NTC_ADC"),
            ("FLEX NTC 4", "FLEX_NTC4", "FLEX_NTC4_ADC"),
            ("FLEX NTC 5", "FLEX_NTC5", "FLEX_NTC5_ADC"))


def para(s, text, x, y, size=1.0):
    """Sheet note, one text item per line from (x, y) down. KiCad centres a multi-line text on
    its anchor, which throws off block outlines; single lines sit where they are put."""
    for i, line in enumerate(text.split("\n")):
        s.note(line, x, round(y + 2.54 * i, 4), size)


def spec(sh):
    def r(value):
        return sh.R(value, datasheet=DS_YAGEO_R)

    def c100n():
        return sh.C("100n", "50V", "X7R", "0603", datasheet=DS_YAGEO_X7R)

    sh.ch = []
    for _title, port, adc in CHANNELS:
        ch = dict(rb=r("33k"), rs=r("10k") if port else sh.ref("R") and None, c=c100n())
        node = port
        if port is None:
            ch["ntc"] = sh.part("TH", "Device:Thermistor_NTC", "NCU18XH103F6SRB",
                                "bms:R_0603_1608Metric_NoBody", "NCU18XH103F6SRB", "Murata",
                                Description="NTC 10 k 1 %, B25/85 3434 K")
            sh.conn("GND", (ch["ntc"], 2))
        sh.ch.append(ch)
        sh.conn("+3V3", (ch["rb"], 1))
        if port is None:
            sh.conn(adc, (ch["rb"], 2), (ch["ntc"], 1), (ch["c"], 1))
        else:
            sh.conn(node, (ch["rb"], 2), (ch["rs"], 1))
            sh.conn(adc, (ch["rs"], 2), (ch["c"], 1))
        sh.conn("GND", (ch["c"], 2))

    sh.ref("R"), sh.ref("R"), sh.ref("C")       # R1307, R1308, C1304 retired (box NTC, J209)
    # ---- IMD divider ----------------------------------------------------------
    def crcw(value, mpn):
        return sh.R(value, size="0805", mpn=mpn, mfr="Vishay Dale", datasheet=DS_CRCW)

    # R1309/R1310: Yageo RC0805FR-072M2L (PCB-19, 2026-12-03: stocked at the assembler; same 1 %, 150 V, 0805)
    DS_RC = "https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L"
    sh.r_p1 = sh.R("2.2M", size="0805", mpn="RC0805FR-072M2L", mfr="Yageo", datasheet=DS_RC)
    sh.r_p2 = sh.R("2.2M", size="0805", mpn="RC0805FR-072M2L", mfr="Yageo", datasheet=DS_RC)
    sh.r_n = crcw("1.8M", "CRCW08051M80FKEA")
    sh.r_sense = crcw("200k", "CRCW0805200KFKEA")
    sh.c_imd = c100n()
    sh.gap = sh.part("SG", "Device:SparkGap", "0.3mm gap",
                     "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", "", "", datasheet="~",
                     Description="copper spark gap (two bare pads, 0.3 mm); no part, never bridge",
                     **{"Exclude from BOM": "yes"})
    sh.conn("+BATT", (sh.r_p1, 1))
    sh.conn("IMD_MID", (sh.r_p1, 2), (sh.r_p2, 1))
    sh.conn("CHASSIS", (sh.r_p2, 2), (sh.r_n, 1), (sh.gap, 1))
    sh.conn("IMD_ADC", (sh.r_n, 2), (sh.r_sense, 1), (sh.c_imd, 1))
    sh.conn("GND", (sh.r_sense, 2), (sh.c_imd, 2), (sh.gap, 2))


def draw(sh, s):
    # ===== four identical NTC channels, two by two =====
    with s.block("NTC FRONT ENDS (board sensor + 2 flex channels)"):
        for i, ((title, port, adc), ch) in enumerate(zip(CHANNELS, sh.ch)):
            x, y = 50.8 + 71.12 * (i % 2), 63.5 + 38.1 * (i // 2)
            node = (x, y)
            s.note(title, x - 22.86, y - 17.78, 1.27, bold=True)
            s.wire(node, at(node, 0, -2.54))
            place_pin(sh, s, ch["rb"], 2, at(node, 0, -2.54))
            rail(s, s.pin(ch["rb"], 1), "+3V3", 0)
            s.wire(node, at(node, 5.08, 0))
            end = at(node, 5.08, 0)
            if port:
                end = series(sh, s, ch["rs"], end)
            tap = at(node, 17.78, 0)
            s.wire(end, tap, at(node, 25.4, 0))
            s.wire(tap, at(tap, 0, 2.54))
            down(sh, s, ch["c"], at(tap, 0, 2.54))
            s.hlabel(adc, *at(node, 25.4, 0), angle=0, shape="output")
            if port is None:
                s.wire(node, at(node, 0, 2.54))
                down(sh, s, ch["ntc"], at(node, 0, 2.54))
            else:
                s.wire(at(node, -10.16, 0), node)
                s.hlabel(port, *at(node, -10.16, 0), angle=180, shape="passive")
        para(s, "10 k 3435 K NTC to GND, 33 k from 3V3, then 10 k (flex only) + 100 nF to ADC1\n"
               "(series R after the bias node: no temperature error). Node voltage:\n"
               "-20 C 2.32 V, 0 C 1.54 V, 25 C 0.77 V, 45 C 0.42 V, 60 C 0.27 V;\n"
               "open = 3.3 V, short = 0 V (both detectable). >= 0 C fits the 0-1600 mV\n"
               "ADC range: +/-0.3 K at 2 C, +/-1.3 K at 60 C (+ 0.6 K rail ratio);\n"
               "top range only above 1.6 V. Self-heating <= 0.08 mW. Cable fault to\n"
               "14.6 V: <= 1.1 mA into the pin clamp, 0.35 mA into 3V3.\n"
               "(!) Flex NTC 4 and 5: no hardware protection (ESP32 only), curve\n"
               "assumed 3435 K. 100 nF at the ESP32 ADC pins.", 27.94, 121.92)

    # ===== IMD =====
    with s.block("INSULATION MONITOR (IMD): PACK TO CHASSIS"):
        x, y = 228.6, 50.8
        rail(s, (x, y), "+BATT", 2.54)
        place_pin(sh, s, sh.r_p1, 1, (x, y))
        a = s.pin(sh.r_p1, 2)
        s.wire(a, at(a, 0, 2.54))
        place_pin(sh, s, sh.r_p2, 1, at(a, 0, 2.54))
        b = s.pin(sh.r_p2, 2)
        ch = at(b, 0, 5.08)
        s.wire(b, ch)
        # chassis node: port to the left, spark gap to ground, divider continues down
        gx = at(ch, -15.24, 0)
        s.wire(ch, gx, at(gx, -10.16, 0))
        s.hlabel("CHASSIS", *at(gx, -10.16, 0), angle=180, shape="passive")
        s.wire(gx, at(gx, 0, 2.54))
        place_pin(sh, s, sh.gap, 1, at(gx, 0, 2.54), rot=270)
        gnd(s, s.pin(sh.gap, 2), 2.54)
        s.wire(ch, at(ch, 0, 2.54))
        place_pin(sh, s, sh.r_n, 1, at(ch, 0, 2.54))
        c = s.pin(sh.r_n, 2)
        adc = at(c, 0, 2.54)
        s.wire(c, adc)
        s.wire(adc, at(adc, 0, 2.54))
        down(sh, s, sh.r_sense, at(adc, 0, 2.54))
        cn = at(adc, 17.78, 0)
        s.wire(adc, cn, at(cn, 10.16, 0))
        s.wire(cn, at(cn, 0, 2.54))
        down(sh, s, sh.c_imd, at(cn, 0, 2.54))
        s.hlabel("IMD_ADC", *at(cn, 10.16, 0), angle=0, shape="output")
        para(s, "Floating pack: this divider is the only pack-chassis path.\n"
               "R+ = 2 x 2.2 M, R- = 1.8 M + 200 k. Sleep: 14.6 V / 6.4 M = 2.3 uA.\n"
               "r = V_ADC x (2.0 M / 0.2 M) / V_pack; healthy r0 = 2.0 / 6.4 = 0.3125,\n"
               "alarm |r - r0| > 0.02. V_ADC 400 mV at 12.8 V (456 at 14.6, 0 dB).\n"
               "Short to B+ reads 1.46 V, short to pack- reads 0 V. tau 19 ms.\n"
               "V_pack = sum of the 4 BQ cell voltages; >= 64 samples over >= 20 ms.\n"
               "(!) Error sum (27 mV) is about the alarm band (25.6 mV): store r0\n"
               "at commissioning. USB laptop on an earthed charger reads as a fault.\n"
               "No TVS on CHASSIS (leakage biases r): 0.3 mm copper spark gap to GND\n"
               "at H201; CHASSIS >= 1 mm from B+ / LOAD+ copper (!) layout.",
               x - 35.56, y + 58.42)
    s.arrange(relieve=False)
    s._relieved = True          # hand-placed: no relief pass

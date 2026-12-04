"""Sheet 5: MCU. ESP32-S3-WROOM-1U-N8, 3V3 decoupling, EN RC, strap resistors, BOOT/EN/GND
pads. Audits: design/parts/esp32-s3.md,
esp32-pinmap.md (final pin plan), usb-c.md section 5."""
from common import G, at, down, ds, gnd, place, place_pin, rail, series

NUM = 5
TITLE = "5. MCU"
PAPER = "A3"

# module pin number -> net, in the order the pins sit on the symbol (top to bottom)
NC = ("15", "33", "35")      # SNS_PRE, UART0 retired (simplification 2026-11-30); pin 5 = LED_IMON (PCB-23)
LEFT = [("3", "EN"), ("27", "IO0"), ("39", "IMD_ADC"), ("38", "SNS_RLY"), 
        ("4", "SNS_GV14"), ("5", "LED_IMON"), ("6", "FLEX_NTC4_ADC"),
        ("7", "FLEX_NTC5_ADC"), ("12", "BOARD_NTC_ADC"), ("17", "AC_SENSE_ADC"), ("18", "BQ_ALERT"),
        ("19", "BQ_MISO"), ("20", "BUTTON"), ("21", "INV_STATE"), ("22", "SH_OC"),
        ("8", "BQ_SCLK"), ("9", "BQ_RST_SHUT")]
RIGHT = [("37", "LED_DATA"), ("36", "PRE_PUMP"), ("10", "BQ_MOSI"), ("11", "BQ_CS"),
         ("13", "USB_D_N"), ("14", "USB_D_P"), ("23", "INV_SET"), ("28", "SH_MISO"),
         ("29", "SH_MOSI"), ("30", "SH_SCK"), ("31", "SH_NSS"), ("32", "LED_FLT"),
         ("34", "GV14_EN"), ("26", "LED_EN"),
         ("16", "PRE_EN1"), ("24", "CHG_RLY_EN"), ("25", "INV_RESET")]
LOCAL = {"EN", "IO0"}
BQ1K = ("BQ_SCLK", "BQ_MOSI", "BQ_CS", "BQ_RST_SHUT", "BQ_ALERT", "BQ_MISO")      # 1 k at the ESP32 end (review 4 L3)

_IN = ("IMD_ADC", "AC_SENSE_ADC", "FLEX_NTC4_ADC", "FLEX_NTC5_ADC",
       "BOARD_NTC_ADC", "SNS_GV14", "SNS_RLY", "BUTTON", "BQ_MISO", "BQ_ALERT", "SH_MISO",
       "SH_OC", "INV_STATE", "LED_FLT", "LED_IMON")
PORTS = {n: ("input" if n in _IN else "output")
         for _p, n in LEFT + RIGHT if n not in LOCAL}
PORTS["USB_D_P"] = PORTS["USB_D_N"] = "bidirectional"


def spec(sh):
    u = sh.u_mcu = sh.part("U", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1U-N8",
                           "RF_Module:ESP32-S3-WROOM-1U", "ESP32-S3-WROOM-1U-N8", "Espressif",
                           datasheet=ds("esp32-s3-wroom-1_wroom-1u_datasheet_en"),
                           Description="Wi-Fi/BLE module, 8 MB flash, no PSRAM, U.FL antenna")
    for pin, net in LEFT + RIGHT:
        sh.conn(net + "_U" if net in BQ1K else net, (u, pin))
    sh.nc_pins(u, *NC)
    sh.conn("+3V3", (u, 2))
    sh.conn("GND", (u, 1), (u, 40), (u, 41))

    sh.r_bq = {}

    # ---- decoupling at pin 2 ------------------------------------------------
    sh.c_hf = sh.C("100n", "50V", "X7R", "0603")
    sh.c_bulk = sh.C("10u", "16V", "X7R", "0805")
    sh.conn("+3V3", (sh.c_hf, 1), (sh.c_bulk, 1))
    sh.conn("GND", (sh.c_hf, 2), (sh.c_bulk, 2))

    # ---- strap resistors that sit at the module pins ------------------------
    sh.ref("R")                  # R501 retired (SNS_PRE)
    sh.r_io45 = sh.R("100k")     # GPIO45 / LED_EN pull-down
    sh.conn("LED_EN", (sh.r_io45, 1))
    sh.conn("GND", (sh.r_io45, 2))

    # ---- reset and boot -------------------------------------------------------
    sh.r_en = sh.R("10k")
    sh.c_en = sh.C("1u", "50V", "X7R", "0805", mpn="CC0805KKX7R9BB105", mfr="Yageo")
    sh.ref("R")                  # R504 retired: GPIO0 weak pull-up
    sh.tp_en, sh.tp_io0, sh.tp_gnd = sh.TP("TP_EN"), sh.TP("TP_IO0"), sh.TP("TP_GND")
    sh.conn("+3V3", (sh.r_en, 1))
    sh.conn("EN", (sh.r_en, 2), (sh.c_en, 1), (sh.tp_en, 1))
    sh.conn("IO0", (sh.tp_io0, 1))
    for _k in range(3):
        sh.ref("R")                  # R505-R507 retired
    for n in BQ1K:
        r = sh.r_bq[n] = sh.R("1k")
        sh.conn(n + "_U", (r, 1))
        sh.conn(n, (r, 2))
    sh.conn("GND", (sh.c_en, 2), (sh.tp_gnd, 1))


def draw(sh, s):
    # ===== MODULE =====
    with s.block("ESP32-S3-WROOM-1U-N8 (hub: one net label per GPIO)"):
        u = sh.u_mcu
        cx, cy = 101.6, 101.6
        place(sh, s, u, cx, cy)
        for side, pins in ((-1, LEFT), (1, RIGHT)):
            for pin, net in pins:
                p = s.pin(u, pin)
                ang = 180 if side < 0 else 0
                if net == "LED_EN":
                    # strap resistor in line, out beyond the neighbouring labels
                    j = at(p, side * 27.94, 0)
                    end = at(j, side * 5.08, 0)
                    s.wire(p, j, end)
                    down(sh, s, sh.r_io45, j)
                else:
                    end = at(p, side * 5.08, 0)
                    s.wire(p, end)
                if net in BQ1K:
                    s.label(net + "_U", *end, angle=ang)
                elif net in LOCAL:
                    s.label(net, *end, angle=ang)
                else:
                    s.hlabel(net, *end, angle=ang, shape=PORTS[net])
        s.nc(u, *NC)
        gnd(s, s.pin(u, 1), G)
        # decoupling row on the 3V3 pin: 100n nearest the pin, then 10u
        v = s.pin(u, 2)
        top = at(v, 0, -15.24)
        n1, n2 = at(top, 17.78, 0), at(top, 30.48, 0)
        end = at(n2, 10.16, 0)
        s.wire(v, top, n1, n2, end)
        down(sh, s, sh.c_hf, n1)
        down(sh, s, sh.c_bulk, n2)
        rail(s, end, "+3V3", G)
        s.note("Decoupling at pin 2, 100n nearest (Espressif HW Design Guidelines,\n"
               "Power Supply: >= 10 uF for the Wi-Fi TX steps, 350 mA peak (!)).\n"
               "The LDO's 22 uF (sheet 3) is the rail's entrance capacitor.\n"
               "Module DS v1.8 Fig. 9-1 draws 22u + 100n. (!) scope 3V3 in TX.",
               cx - 66.04, cy - 50.8, 1.0)
        s.note("Straps (module DS v1.8 Table 4-1; held 3 ms after EN rises):\n"
               "GPIO0: weak PU. 1 = boot from flash; TP_IO0 low = ROM download.\n"
               "GPIO3 (pin 15): open (JTAG strap unused with default eFuses).\n"
               "GPIO45: weak PD + 100k. 0 = VDD_SPI 3.3 V; also holds the LED eFuse off.\n"
               "GPIO46: weak PD, 0 = ROM download allowed. The 100k PD on PRE_EN1\n"
               "(T1 base to GND, precharge off) is drawn on sheet 9, not here.\n"
               "Actuators sit on GPIO21, 35-48: no power-up glitch (chip DS v2.2 Table 2-2).\n"
               "CHG_RLY_EN is not on GPIO39: MTCK has a 45k pull-up after reset.\n"
               "ADC inputs on ADC1 only (ADC2 is unusable with Wi-Fi on).\n"
               "GPIO35-37 are free because the N8 has no PSRAM.\n"
               "Other pulls and buffers live on the sheet of the circuit they serve.",
               cx - 66.04, cy + 38.1, 1.0)

    # ===== RESET / BOOT =====
    with s.block("RESET + BOOT PADS"):
        x0, y0 = 213.36, 45.72
        # EN: 10k up, 1u down, pad
        rail(s, (x0, y0), "+3V3", G)
        place_pin(sh, s, sh.r_en, 1, (x0, y0))
        n1 = s.pin(sh.r_en, 2)
        s.wire(at(n1, -7.62, 0), n1)
        s.label("EN", *at(n1, -7.62, 0), angle=180)
        n2 = at(n1, 7.62, 0)
        tp = at(n2, 10.16, 0)
        s.wire(n1, n2, tp)
        down(sh, s, sh.c_en, n2)
        place_pin(sh, s, sh.tp_en, 1, tp, rot=270)
        # IO0: pad (internal weak pull-up)
        x1 = x0 + 45.72
        m = (x1, y0 + 10.16)
        s.wire(at(m, -7.62, 0), m, at(m, 7.62, 0))
        s.label("IO0", *at(m, -7.62, 0), angle=180)
        place_pin(sh, s, sh.tp_io0, 1, at(m, 7.62, 0), rot=270)
        # GND pad
        g = (x1 + 27.94, m[1])
        place_pin(sh, s, sh.tp_gnd, 1, g)
        gnd(s, g, G)
        s.note("EN RC 10k / 1u (module DS v1.8 section 9): tau 10 ms, EN reaches\n"
               "0.75 x VDD after 14 ms >= tSTBL 50 us. Keep the EN trace short.\n"
               "Normal flashing: USB-Serial-JTAG resets into the loader (J10).\n"
               "Fallback: hold TP_IO0 to GND and pulse TP_EN to GND -> ROM download.\n"
               "Place TP_IO0, TP_EN, TP_GND side by side. IO0: chip pull-up only (45k typ);\n"
               "no capacitor on IO0.",
               x0 - 10.16, y0 + 26.67, 1.0)

    # ===== 1 k TO THE BQ =====
    with s.block("1 k IN THE BQ LINES"):
        x0, y0 = 233.68, 116.84
        for k, n in enumerate(BQ1K):
            y = y0 + 10.16 * k
            e = series(sh, s, sh.r_bq[n], (x0, y))
            s.wire((x0 - 7.62, y), (x0, y))
            s.label(n + "_U", x0 - 7.62, y, angle=180)
            s.wire(e, (e[0] + 7.62, y))
            s.hlabel(n, e[0] + 7.62, y, angle=0, shape=PORTS[n])
        s.note("At the ESP32 end (review 4 L3): if +5V reaches 14 V and the LDO fails short,\n"
               "about 8 mA per line into the BQ (abs max VSS + 6 V (!) survival not proven).\n"
               "SPI 1k x ~30 pF = 30 ns (500 kHz). ALERT: 45k pull-up, V_OL +0.07 V.",
               x0 - 10.16, y0 + 66.04, 1.0)
    # no text relief: it would stagger the GPIO labels out of their two aligned columns
    s._relieved = True
    s.arrange(layout=[["ESP32", ["RESET", "1 k IN"]]], gutter=7.62, relieve=False)

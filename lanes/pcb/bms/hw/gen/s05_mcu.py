"""Sheet 5: MCU. ESP32-S3-WROOM-1U-N8, 3V3 decoupling, EN RC, strap resistors, BOOT/EN/GND
pads, UART0 fallback pads and the status LED. Audits: design/parts/esp32-s3.md,
esp32-pinmap.md (final pin plan), usb-c.md section 5."""
from common import G, at, down, ds, gnd, place, place_pin, rail, series

NUM = 5
TITLE = "5. MCU"
PAPER = "A4"

# module pin number -> net, in the order the pins sit on the symbol (top to bottom)
LEFT = [("3", "EN"), ("27", "IO0"), ("39", "IMD_ADC"), ("38", "SNS_RLY"), ("15", "SNS_PRE"),
        ("4", "SNS_GV14"), ("5", "BOX_NTC_ADC"), ("6", "FLEX_NTC4_ADC"),
        ("7", "FLEX_NTC5_ADC"), ("12", "BOARD_NTC_ADC"), ("17", "AC_SENSE_ADC"), ("18", "BQ_ALERT"),
        ("19", "BQ_MISO"), ("20", "BUTTON"), ("21", "INV_STATE"), ("22", "SH_OC"),
        ("8", "BQ_SCLK"), ("9", "BQ_RST_SHUT")]
RIGHT = [("37", "TXD0"), ("36", "RXD0"), ("10", "BQ_MOSI"), ("11", "BQ_CS"),
         ("13", "USB_D_N"), ("14", "USB_D_P"), ("23", "INV_SET"), ("28", "SH_MISO"),
         ("29", "SH_MOSI"), ("30", "SH_SCK"), ("31", "SH_NSS"), ("32", "LED_FLT"),
         ("33", "LED_DATA"), ("34", "GV14_EN"), ("35", "PRE_PUMP"), ("26", "LED_EN"),
         ("16", "PRE_EN1"), ("24", "CHG_RLY_EN"), ("25", "INV_RESET")]
LOCAL = {"EN", "IO0", "TXD0", "RXD0"}

_IN = ("IMD_ADC", "AC_SENSE_ADC", "SNS_PRE", "BOX_NTC_ADC", "FLEX_NTC4_ADC", "FLEX_NTC5_ADC",
       "BOARD_NTC_ADC", "SNS_GV14", "SNS_RLY", "BUTTON", "BQ_MISO", "BQ_ALERT", "SH_MISO",
       "SH_OC", "INV_STATE", "LED_FLT")
PORTS = {n: ("input" if n in _IN else "output")
         for _p, n in LEFT + RIGHT if n not in LOCAL}
PORTS["USB_D_P"] = PORTS["USB_D_N"] = "bidirectional"


def spec(sh):
    u = sh.u_mcu = sh.part("U", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1U-N8",
                           "RF_Module:ESP32-S3-WROOM-1U", "ESP32-S3-WROOM-1U-N8", "Espressif",
                           datasheet=ds("esp32-s3-wroom-1_wroom-1u_datasheet_en"),
                           Description="Wi-Fi/BLE module, 8 MB flash, no PSRAM, U.FL antenna")
    for pin, net in LEFT + RIGHT:
        sh.conn(net, (u, pin))
    sh.conn("+3V3", (u, 2))
    sh.conn("GND", (u, 1), (u, 40), (u, 41))

    # ---- decoupling at pin 2 ------------------------------------------------
    sh.c_hf = sh.C("100n", "50V", "X7R", "0603")
    sh.c_bulk = sh.C("10u", "16V", "X7R", "0805")
    sh.conn("+3V3", (sh.c_hf, 1), (sh.c_bulk, 1))
    sh.conn("GND", (sh.c_hf, 2), (sh.c_bulk, 2))

    # ---- strap resistors that sit at the module pins ------------------------
    sh.r_io3 = sh.R("100k")      # GPIO3 / SNS_PRE pull-up
    sh.r_io45 = sh.R("100k")     # GPIO45 / LED_EN pull-down
    sh.conn("+3V3", (sh.r_io3, 1))
    sh.conn("SNS_PRE", (sh.r_io3, 2))
    sh.conn("LED_EN", (sh.r_io45, 1))
    sh.conn("GND", (sh.r_io45, 2))

    # ---- reset and boot -------------------------------------------------------
    sh.r_en = sh.R("10k")
    sh.c_en = sh.C("1u", "25V", "X7R", "0603")
    sh.r_io0 = sh.R("10k")
    sh.tp_en, sh.tp_io0, sh.tp_gnd = sh.TP("TP_EN"), sh.TP("TP_IO0"), sh.TP("TP_GND")
    sh.conn("+3V3", (sh.r_en, 1), (sh.r_io0, 1))
    sh.conn("EN", (sh.r_en, 2), (sh.c_en, 1), (sh.tp_en, 1))
    sh.conn("IO0", (sh.r_io0, 2), (sh.tp_io0, 1))
    sh.conn("GND", (sh.c_en, 2), (sh.tp_gnd, 1))

    # ---- UART0 pads and status LED -------------------------------------------
    sh.r_led = sh.R("1k")
    sh.d_led = sh.part("D", "Device:LED", "150060YS75000", "LED_SMD:LED_0603_1608Metric",
                       "150060YS75000", "Wurth Elektronik",
                       datasheet="https://www.we-online.com/components/products/datasheet/"
                                 "150060YS75000.pdf",
                       Description="status LED, yellow 590 nm, Vf 2.0 V typ")
    sh.r_rx = sh.R("470")
    sh.r_tx = sh.R("499")
    sh.tp_tx, sh.tp_rx = sh.TP("TP_TXD0"), sh.TP("TP_RXD0")
    sh.conn("+3V3", (sh.r_led, 1))
    sh.conn("LED_A", (sh.r_led, 2), (sh.d_led, 2))
    sh.conn("RXD0", (sh.d_led, 1), (sh.r_rx, 1))
    sh.conn("RXD0_PAD", (sh.r_rx, 2), (sh.tp_rx, 1))
    sh.conn("TXD0", (sh.r_tx, 1))
    sh.conn("TXD0_PAD", (sh.r_tx, 2), (sh.tp_tx, 1))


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
                if net in ("SNS_PRE", "LED_EN"):
                    # strap resistor in line, out beyond the neighbouring labels
                    j = at(p, side * 27.94, 0)
                    end = at(j, side * 5.08, 0)
                    s.wire(p, j, end)
                    if net == "SNS_PRE":
                        place_pin(sh, s, sh.r_io3, 2, j)
                        rail(s, s.pin(sh.r_io3, 1), "+3V3", G)
                    else:
                        down(sh, s, sh.r_io45, j)
                else:
                    end = at(p, side * 5.08, 0)
                    s.wire(p, end)
                if net in LOCAL:
                    s.label(net, *end, angle=ang)
                else:
                    s.hlabel(net, *end, angle=ang, shape=PORTS[net])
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
               "GPIO0: weak PU + 10k. 1 = boot from flash; TP_IO0 low = ROM download.\n"
               "GPIO3: floating, so 100k PU defines SNS_PRE at reset (JTAG strap unused).\n"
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
        # IO0: 10k up, pad
        x1 = x0 + 45.72
        rail(s, (x1, y0), "+3V3", G)
        place_pin(sh, s, sh.r_io0, 1, (x1, y0))
        m = s.pin(sh.r_io0, 2)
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
               "Place TP_IO0, TP_EN, TP_GND side by side. IO0 10k: Espressif advises a\n"
               "pull-up on this exposed strap; no capacitor on IO0.",
               x0 - 10.16, y0 + 26.67, 1.0)

    # ===== UART0 + STATUS LED =====
    with s.block("UART0 FALLBACK PADS + STATUS LED"):
        x0, y0 = 233.68, 116.84
        rail(s, (x0, y0), "+3V3", G)
        place_pin(sh, s, sh.r_led, 1, (x0, y0))
        a = at(s.pin(sh.r_led, 2), 0, G)
        s.wire(s.pin(sh.r_led, 2), a)
        place_pin(sh, s, sh.d_led, 2, a, rot=90)
        k = s.pin(sh.d_led, 1)
        n = at(k, 0, G)
        s.wire(k, n)
        s.wire(at(n, -10.16, 0), n)
        s.label("RXD0", *at(n, -10.16, 0), angle=180)
        r0 = at(n, 7.62, 0)
        s.wire(n, r0)
        far = series(sh, s, sh.r_rx, r0)
        s.wire(far, at(far, 7.62, 0))
        place_pin(sh, s, sh.tp_rx, 1, at(far, 7.62, 0), rot=270)
        # TXD0
        t = (n[0] - 10.16, n[1] + 12.7)
        r1 = (r0[0], t[1])
        s.wire(t, r1)
        s.label("TXD0", *t, angle=180)
        far = series(sh, s, sh.r_tx, r1)
        s.wire(far, at(far, 7.62, 0))
        place_pin(sh, s, sh.tp_tx, 1, at(far, 7.62, 0), rot=270)
        s.note("D501 = status LED on GPIO44 (U0RXD), active LOW, 1.3 mA.\n"
               "Dark in reset (GPIO44 weak pull-up). Firmware: slow blink = alive,\n"
               "fast blink = fault. (!) Console is TX only while the app runs.\n"
               "ROM UART download still works (GPIO44 stays an input): adapter low\n"
               "gives (3.3 - 1.9 V) x 470/1470 + 0.1 V = 0.55 V < V_IL 0.82 V.\n"
               "470R limits contention to 7 mA if firmware drives against an adapter.\n"
               "499R on U0TXD: Espressif guideline (harmonics). Use TP_GND.",
               x0 + 35.56, y0 + 5.08, 1.0)
    # no text relief: it would stagger the GPIO labels out of their two aligned columns
    s._relieved = True
    s.arrange(layout=[["ESP32", ["RESET", "UART0"]]], gutter=7.62, relieve=False)

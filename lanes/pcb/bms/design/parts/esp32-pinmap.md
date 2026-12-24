# ESP32-S3-WROOM-1U-N8 pin plan (phase 1, answers review M5)

Source: Espressif ESP32-S3-WROOM-1/1U datasheet **v1.8** (`datasheets/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf`): §3 pins (36 GPIOs), Table 4-1 strapping (GPIO0 weak pull-up, GPIO3 floating, GPIO45 and GPIO46 weak pull-down), Table 4-3 boot mode (download needs GPIO0 = 0 and GPIO46 = 0), Table 4-4 VDD_SPI (GPIO45 must be 0 at reset for 3.3 V flash).
Only ADC1 (GPIO1–10) is usable while Wi-Fi runs.

Available: GPIO1–18, 21, 35–48 = 33 (GPIO19/20 = USB D−/D+; GPIO0 = BOOT pad only; GPIO35–37 free because N8 has no PSRAM). **Used: 30. Spare: 3** (GPIO3, 40, 42; GPIO5 became LED_IMON in rev C1, PCB-23, 2026-12-04; rev B had 4 spare after the simplification pass).

**Rev B (2026-11-30, B27): re-assigned by `hw/gen/mcu_swap.py` for the rev B (213.4 x 65) placement (straight-line crossings 115 -> 36). Rules kept: ADC nets on ADC1, power enables on GPIO21/35-48 except GPIO39, BQ_RST_SHUT on a pin with no high power-up glitch. Notes below are for the rev B pins.**

| GPIO | Net | Dir | Notes (why this pin) |
|---|---|---|---|
| 1 | IMD_ADC | ADC1_CH0 | 200 k / 100 nF source; 0 dB atten, calibrated (review m13) |
| 9 | AC_SENSE_ADC | ADC1_CH8 | divider from J6-3 |
| 5 | LED_IMON | ADC1_CH4 | rev C1 (PCB-23): eFuse U1201 ILM through R1205 100 k, C1206 10 n at the pin (τ ≈ 1 ms). 0.43 V at 2 A, ≤ 0.67 V at the max limit → **ATTEN0 (0 dB, 0–850 mV, ±5 mV calibrated; chip DS v2.2 Table 5-6)**. Input only: never drive it (driven low it raises the limit ≤ 0.8 %; driven high it injects 33 µA and lowers the limit ≈ 4.6 %, safe side). Was BOX_NTC_ADC (J209), retired 2026-11-30 |
| 6 | FLEX_NTC4_ADC | ADC1_CH5 | moved off the BQ (review B1: DCHG becomes the charge gate) |
| 7 | FLEX_NTC5_ADC | ADC1_CH6 | |
| 8 | BOARD_NTC_ADC | ADC1_CH7 | 33 k bias (ntc.md; review m8) |
| 3 | (open) | - | was SNS_PRE, retired 2026-11-30 (simplification.md); strap, ignored with default eFuses |
| 4 | SNS_GV14 | in | self-test; **enable the internal pull-up** (open-drain BSS138 sense, no external pull-up; schematic review m2) |
| 2 | SNS_RLY | in | self-test; **enable the internal pull-up** (as SNS_GV14) |
| 12 | BUTTON | in | via BAS116 from TS2; 100 k external pull-up (review n3); **internal pull-up off** |
| 15 | BQ_SCLK | out | SPI (BQ7695204), own bus |
| 17 | BQ_MOSI | out | |
| 11 | BQ_MISO | in | through an SN74LV1T34 at 3.3 V: the BQ may drive MISO at REG18 = 1.8 V until configured (review m3) |
| 18 | BQ_CS | out | idle high (pull-up) |
| 10 | BQ_ALERT | in | interrupt; active-low open drain (OTP 0x82), **no external pull-up on the board**: firmware enables the ESP32 internal pull-up (corrected 2026-12-02, fw audit) |
| 16 | BQ_RST_SHUT | out | 100 k pull-down; hold high ≥ 1 s = SHUTDOWN ("pack off") |
| 37 | SH_SCK | out | → TXU0304 A1 |
| 36 | SH_MOSI | out | → A2 |
| 38 | SH_NSS | out | → A3 |
| 35 | SH_MISO | in | ← A4Y |
| 14 | SH_OC | in | 10 k / 18 k divider |
| 41 | GV14_EN | out | → LV1T34 → upper GV14 FET; 100 k pull-down |
| 46 | PRE_EN1 | out | **strap**: weak pull-down at reset = off ✓; download mode needs it low ✓. **Q903 is held off by R904 100 k base-to-GND** (corrected 2026-12-03, fw safety review m1): PRE_EN1 drives the base through R903; with the pin undriven (core or chip reset, brown-out, ESP unpowered; **not** a CPU-only reset such as `esp_restart` or a panic, gv14-driver.md §7a) R904 keeps Q903 off. There is no pull-down on the GPIO pin itself. |
| 42 | (open) | - | beside GV14_EN, left open (review 4 L2); was PRE_PUMP |
| 13 | INV_STATE | in | latch pole B readback |
| 21 | INV_SET | out | latch coil pulse (hardware timer) |
| 48 | INV_RESET | out | latch coil pulse |
| 47 | CHG_RLY_EN | out | → LV1T34 → upper relay FET; lower FET gated by BQ DCHG (B8). Barred from GPIO39 (reset pull-up would turn the ESP32 FET on at every reset; review-fixes 2026-11-27) |
| 45 | LED_EN | out | **strap**: weak pull-down at reset = LEDs off ✓ and VDD_SPI = 3.3 V ✓; drives the eFuse EN (high-Z input) |
| 40 | (open) | - | beside GV14_EN, left open (review 4 L2); was LED_DATA |
| 39 | LED_FLT | in | eFuse FLT (open drain), pull-up. **GPIO39 = MTCK has a 45 k pull-up after reset** (chip DS v2.2 Table 2-1 note 7): fine for an input, not for an actuator |
| 43 | LED_DATA | out (RMT) | U0TXD: weak pull-up at and after reset (DS v2.2 Table 2-1), and the **ROM prints at 115200 at every reset**. LED rail is off then (LED_EN on GPIO45: weak pull-down + R502 100 k; that is GPIO45, not 43/44), the buffer runs from that rail and tolerates 3.3 V with V_CC = 0. On a warm reset with the display on, the rail is still discharging, so LEDs can flash for a few ms: harmless, limited to the stored charge. **Firmware: console on USB-Serial-JTAG only, UART0 log off in bootloader and app**, or log text shows on the LEDs |
| 44 | PRE_PUMP | out (**RMT finite burst or software toggle, never free-running LEDC**) | U0RXD: weak pull-up at and after reset, so a static high, never driven by the ROM. AC-coupled (B10): static high or low = off; one edge per reset puts about (3.3 - 0.6) x 10/110 = 0.25 V on the reservoir against about 0.8 V needed, gone in 6 ms, so a reset loop would need several hundred resets per second. Channel 2 also needs PRE_EN1 (pulled low) |
| 0 | BOOT pad | — | weak pull-up; short to GND for ROM download (USB auto-download normally) |
| EN | EN pad + RC | — | |

**Dropped to fit:** the LOAD+ ADC divider (review n4). "Precharge done" uses the BQ PACK reading with a 1 V threshold (PACK and stack are each ±0.5 V, DS p. 10).

**Power-up glitches** ✓ (GPIO43/44: not in Table 2-2, but both have a reset pull-up and 43 prints; accepted for LED_DATA and the AC-coupled PRE_PUMP only) (chip DS v2.2 Table 2-2): low-level glitches (60 µs) on GPIO1–14, 15, 16 (listed as XTAL_32K_P/N) and 17; low and high on 18; also 19, 20; none on GPIO21 or 35–48, where every actuator sits. BQ_RST_SHUT sits on GPIO16, which can only glitch low: harmless, it is active high with a pull-down. Every actuator needs two independent signals (GV14: GV14_EN + DDSG; precharge: PRE_EN1 + PRE_PUMP; relay: CHG_RLY_EN + DCHG), so one glitch can't fire it. The latching relay's INV_SET/RESET (GPIO21/48) are glitch-free and have no reset pull-up ✓.

# Pixel: OPSCO SK6805-EC20, 617 on the ordered board (LED REV C, `led/revc/`)

Replaced the Inolux IN-PI20TAT5R5G5B (309 pixels, REV B, never ordered) on 2026-12-01: same pads, much cheaper. Rewritten 2026-12-24 after firmware found this page still described the Inolux part.

Two datasheets were read. Which revision matches the parts NextPCB fits is not known ⚠️, so use the stricter value of the two.

| | Sheet A2, 2021-01 | Sheet SK6805-EC20-001 A1, 2025-08 | Use |
|---|---|---|---|
| Light at power-up | dark | dark | dark ⚠️ confirm on the bench |
| Idle current per pixel | 1 mA typ | 0.5 mA typ | 1 mA |
| Current per colour | 5 mA | 5 mA typ | 5 mA |
| Supply | 3.7 to 5.5 V | 3.5 to 5.5 V | 4.5 V at the last pixel |
| Input high / low | 0.7 / 0.3 VDD | 0.6 / 0.3 VDD | 0.7 / 0.3 VDD |
| "0" high / low | 0.2 to 0.4 / ≥ 0.8 µs | 0.2 to 0.4 / ≥ 0.7 µs | 0.3 / 0.9 µs |
| **"1" high / low** | 0.58 to 1.0 / ≥ 0.2 µs | **≥ 0.70** / ≥ 0.2 µs | **0.8 / 0.4 µs** (0.7 is exactly on the 2nd sheet's limit) |
| Bit period | ≥ 1.2 µs | 0.9 to 20 µs | 1.2 µs |
| **Reset (low)** | > 80 µs | **≥ 200 µs** | **≥ 250 µs** |
| Moisture level | not stated | MSL 4 | MSL 4 |
| Series resistor at the input | about 500 Ω | about 500 Ω | fitted: 100 Ω (BMS) + 820 Ω (R1) |

Order G R B, high bit first; 100 nF per pixel; body 2.0 × 2.0 × 0.65 mm.

**Pin numbers differ between the sheets, positions do not.** Seen from above with DIN lower left: GND upper left, DOUT upper right, VDD lower right. The 2021 sheet, the footprint and `revc/fab-notes.md` number VDD 1, DOUT 2, GND 3, DIN 4; the newer sheet numbers GND 1, DIN 2, VDD 3, DOUT 4. Check a placement by position, never by "pin 1".

## What it means for 617 pixels
- Idle, rail on, no light: 0.62 A, 3.1 W (0.31 A, 1.5 W by the newer sheet).
- Full white without a cap (calculated): 617 × 16 mA = 9.9 A, 49 W. The BMS eFuse stops at 2.39 to 2.78 A, so the firmware cap is a current budget (`../intent.md`, REV C power).
- 10 W cap (2.0 A): 1.38 A of light = 15 % of full white. 5 W: 0.38 A = 4 %.
- No blue flash, so nothing near 2 A flows before the first frame. Firmware still sends black first.
- One frame: 617 × 24 × 1.2 µs = 17.8 ms plus reset.
- Capacitance on 5 V: 617 × 100 nF + 2 × 22 µF = 106 µF before derating; inrush ≈ 0.09 A at 0.89 V/ms ✓.
- One chain: a dead pixel blanks the rest after it. Accepted, J5 has no second data pin.
- Reflow and iron limits on the order are the old Inolux ones (240 °C peak), kept as the careful choice; OPSCO's solder-heat test is 260 °C, 10 s.

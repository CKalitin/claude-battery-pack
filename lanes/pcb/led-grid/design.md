# White LED grid alternative (PCB-7): study, stopped before layout

**UNFINISHED.**

**Status, 2026-12-01: stopped.** Chris answered "Decision: Yes" to SK6805-EC20 on PCB-7 and the pcb session posted that it was stopping the grid drawing. **No schematic, placement, routing, DRC or render exists.** This file keeps what was checked, for a later version. No decision is implied here.

## Result
Plain white LEDs, each controlled separately, can work on the **present** cable and BMS with **no controller on the LED board**: one WS2811F (SOT-23-8) drives 3 white 0603 LEDs, and 309 = 103 x 3. A multiplexed matrix isn't needed.

## Requirements
309 pixels at the present nodes; one 5 V data wire (100 ohm at the BMS); about 4.66 V at the far pixel; eFuse 2.39-2.78 A; 10 W cap = 2.0 A; parts under the 3.0 mm gap; no BMS change (spec/interface.md section 5, ../bms/design/parts/led-link.md).

## Options
| | **A. 103 x WS2811F** | B. Matrix: IS31FL3741A + CH32V003F4U6 | SK6805-EC20 (chosen by Chris) |
|---|---|---|---|
| LCSC / JLC stock 2026-12-01 | C5446692, 110,044 | C2940604, **282**; C5299908, 4,905 | C2890036, 2,794 |
| How it drives | constant current per LED, 8-bit PWM, no scanning | 9 x 39 = 351 scanned points | pixel with built-in driver |
| Firmware on the LED board | none | **new** one-wire receiver to I2C, plus a programming tool | none |
| Data wire | WS281x type: T0H 220-380 ns, T1H 580 ns-1 us, reset >= 280 us | own protocol | WS281x type |
| Layout | 103 local groups + a data chain | 48 matrix nets across the board | as routed today |
| Full white | 309 x 16.5 = 5.1 A: firmware cap needed, as today | at 20 mA peak, 39 x 20 = 0.78 A: limited by the chip | as today |
| Chips + LEDs, 2 boards [USD] | **11.04** | 11.00 | 42.64 |
| Chips + LEDs, 5 boards [USD] | **23.54** | 25.80 | 106.61 |
| Average intensity per pixel, all on, at its limit [mcd] | 127 / 201 / 319 (2.0 A) | 40 / 62 / 99 (20 mA peak), 75 / 118 / 188 (38 mA peak, 1.48 A) | 51 / 128 / 204 (2.0 A) |

Prices: JLC parts API 2026-12-01, at the break for the total quantity, loss allowance ignored. WS2811F 0.0389 (100+), 0.0343 (300+); LED 0.0049 (1+), 0.0038 (1000+); IS31FL3741A 3.6794; CH32V003 0.3056; SK6805 0.069 (500+). **Not included:** resistors, capacitors, feeder fees, PCB, assembly, shipping ⚠️. So the saving on chips and LEDs is about 32 USD for 2 boards, 83 USD for 5; the total saving isn't quoted.

Other drivers seen, not evaluated in detail: AW20216S (280 in stock, 216 LEDs, two needed), IS31FL3736 (256 in stock), TM1640 (13,419 in stock, 128 LEDs, three needed; scans), TM1812 / TM1809 (12 and 9 outputs, one wire; sheets not read), WS2811 SOP-8 (115,094 in stock, larger), SM16703P SOP-8 (33,355).

## Calculations
- A: chip supply 103 x 0.3 mA = 31 mA. Light (2.0 - 0.031) / 309 = 6.37 mA average = 38.6 % PWM of 16.5 mA. Intensity = sheet value at 20 mA x 6.37 / 20, **assuming it is linear with current ⚠️** (the sheet's curve wasn't read).
- B: LED average = peak / 10.125 (IS31FL3741A rev C p 5). 38 mA peak exceeds the LED's 20 mA continuous rating; it has an 80 mA pulse rating at <= 0.1 ms and <= 1/10 duty, and the scan is 32 us. Headroom at 800 mA: switch 750 mV max, sink 600 mV max at 38 mA, LED 3.4 V max: 4.75 V against about 4.66 V, so **no worst-case margin**.
- SK6805: idle taken as 1 mA per pixel (2.0 - 0.309) / (309 x 15 mA) = 36.5 %, times the sum of the three colours, 140-560 mcd, mid 350 (ranges in ../led/design/intent.md).
- A voltage: LED 3.4 V max at 20 mA from 4.66 V leaves 1.26 V for the driver. Its minimum output voltage isn't stated in the sheet ⚠️.

## Parts read
| Part | Source | Facts used |
|---|---|---|
| WS2811F, Worldsemi V2.2 (2024-08-27, Chinese) | LCSC C5446692 | pins 1 OUTR 2 OUTG 3 OUTB 4 GND 5 DO 6 DIN 7 NC 8 VDD; VDD 3.7-5.9 V; 14.0-18.0 mA, 16.5 typ; VIH 0.60 VDD; VIL 0.30 VDD; -40...85 C; at 5 V 150 ohm in series with VDD and 1 uF per chip; body 3.25 x 1.65 x 1.0 mm, 2.85 over the leads, pitch 0.8 |
| XL-1608UWC-04 | LCSC C965808, 6.97 M in stock | 1.6 x 0.8 x 0.4 mm; 400 / 630 / 1000 mcd and 2.6 / 2.8 / 3.4 V at 20 mA; 120 deg; MSL 3; **10,000-33,000 K** |
| XL-1608UWC-06A | LCSC C7371902, 232,923 in stock | 450-1000 mcd at 20 mA, 9,000-15,000 K |
| KT-0603W (JLC basic part) | LCSC C2290, 2.1 M in stock | 145-360 mcd at 5 mA, **above 40,000 K** (strongly blue): rejected |
| NCD0603W1 | LCSC C84265, 327,532 in stock | 150 / 220 / 350 mcd at 5 mA; colour x 0.27, y 0.26 |
| IS31FL3741A rev C | LCSC C2940604 | 2.7-5.5 V, I2C up to 1 MHz |
| CH32V003 | listing only, **sheet downloaded but not read** | |
| Bel 0680H5000-05 / -01 | JLC listing: 0 in stock for both | F1 would have stayed the pigtail Schurter |

## Layout idea for A (not drawn, not proven)
- LEDs at the present nodes. WS2811F turned 45 degrees at the midpoint between two diagonal LEDs: hole centres there are 11.0 mm apart, so Ø6 holes leave 5.0 mm of board against 2.85 mm over the leads. 150 ohm and 1 uF side by side at another midpoint.
- 103 chips, each feeding 3 consecutive LEDs of the present chain; any output to any LED, with a table in the BMS firmware.
- 5 V pour on F.Cu, GND on B.Cu, same J1, R1, F1.

## Traps and what isn't known
- All four white LEDs whose sheets were read are cold to blue-white. None here is a neutral white.
- The WS2811F output state at power-up isn't in its sheet, so a flash before the first frame can't be ruled out. Reflow profile, MSL and minimum output voltage aren't there either.
- A dead WS2811F darkens its own 3 LEDs and everything after it in the chain.
- WS2811F data time is the same class as SK6805, but the timing windows and 280 us reset differ: check against the BMS firmware.
- Whether the bulk and 103 x 1 uF capacitance (about 147 uF nominal with 2 x 22 uF) suits the eFuse ramp: at 0.89 V/ms it draws about 0.13 A, not measured.

# Inverter remote (NTS-400P CN301): KEMET EE2-5TNUH-L latching relay, 2 × DMN61D8L-7

**Pick:** a double-coil latching DPDT signal relay. Pole A is the dry contact on CN301, pole B reports the state to the ESP32. **No current in either state** (Chris, 2026-11-27). PhotoMOS form A (AQY212S) is the runner-up.

## 1. CN301 facts (MEAN WELL)
| Item | Value | Source |
|---|---|---|
| Connector | JST S2B-XH-A (mate XHP-2 + SXH-001T) | NTS-400P-SPEC 2026-03-26 |
| Logic | pins 1–2 **open = inverter on**, **short = remote off** | same |
| Drive | "dry contact (by RELAY)"; no pin reference to DC−, no voltage or current ⚠️ | SPEC; NTS/NTU manual Ver 12 |
So a bare MOSFET isn't assumed to be safe; an isolated contact is.

## 2. Requirements
| # | Requirement | From |
|---|---|---|
| R1 | Isolated dry contact | MEAN WELL |
| R2 | Zero holding current to keep the inverter off | Chris 2026-11-27 |
| R3 | State readable by firmware | self-test |
| R4 | Low-level contacts (signal of unknown, probably mA) | |
| R5 | Height ≤ 12 mm | intent §6 |

## 3. Candidates (DigiKey API 2026-11-27)
| Part | Coil | Latch | Size [mm] | KiCad footprint | Min contact load | Stock | Verdict |
|---|---|---|---|---|---|---|---|
| **KEMET EE2-5TNUH-L** | 5 V, 178 Ω × 2 (28 mA) | **double coil** | 15 × 7.5 × 10.0 | `Relay_SMD:Relay_DPDT_Kemet_EE2_NUH_DoubleCoil` ✓ | 10 µA / 10 mV | in stock | **✓** |
| KEMET EC2-5TNU | same | double | 15 × 7.5 × 9.4 THT | `Relay_THT:..._EC2_NU_DoubleCoil` | same | in stock | THT alternate |
| Panasonic TQ2SA-L2-5V | 5 V, 178 Ω × 2 | double | ≈ 14 × 9 × 5.6 | none ⚠️ | 10 µA class | in stock | lower; needs a footprint |
| Omron G6KU-2F-Y DC5 | 5 V, 237 Ω × 1 | **single** coil | 10 × 6.5 × 5.2 | `Relay_SMD:..._G6K-2F-Y` | 10 µA class | in stock | ✗ needs coil polarity reversal (H-bridge) |
| Omron G6KK (double coil) | — | — | — | — | — | not in the G6K datasheet; not stocked | ✗ |
| Panasonic AQY212S PhotoMOS (form A) | LED ≈ 6 mA | none | SOP4 | custom | — | in stock | runner-up: ✗ R2 (current to hold "off"); state lost on reset |

## 4. Identity
| Item | Value |
|---|---|
| Datasheet | KEMET R7002_EC2_EE2 (2026-07-15), `EE2-5TNUH-L.pdf` |
| Contacts | AgPd/Au-clad silver; 2 A max; 1000 VAC coil–contact and pole–pole (double coil) |
| Timing | operate ≈ 2 ms; **drive pulse > 10 ms**, amplitude within ± 5 % of 5 V |
| Latch life | 1 × 10⁷ mechanical (latching) |
| Shock | 75 G misoperation |
| Lifecycle | Active (DigiKey API) ⚠️ maker page not checked |

## 5. Circuit
| Relay pin | Net |
|---|---|
| 1 (+) / 12 (−) **set** coil | 5 V / drain of Q_SET (DMN61D8L), gate ← GPIO `INV_SET`; no external pull-down: the DMN61D8L internal 100 k G-S holds it off during ESP32 boot (corrected 2026-12-04, netlist) |
| 6 (+) / 7 (−) **reset** coil | 5 V / drain of Q_RST (DMN61D8L), gate ← GPIO `INV_RST`; no external pull-down: the DMN61D8L internal 100 k G-S holds it off during ESP32 boot (corrected 2026-12-04, netlist) |
| 4 (COM A), 5 (NO A) | J7 pins 1, 2 (CN301) |
| 3 (NC A) | open |
| 9 (COM B) | GND |
| 8 (NO B) | GPIO `INV_STATE`, 10 k to 3V3 (low = set) |
| 10 (NC B) | open |
Pin names **confirmed** (R7002_EC2_EE2, 2026-07-15: p. 3 pin diagram, p. 9 footnote 4): set coil 1(+)/12(−), reset coil 6(+)/7(−), COM 4 and 9, NO 5 and 8 (NC 3 and 10) in the reset state. The p. 3 drawing is a **bottom view**: check the KiCad symbol (EC2-5TNU) and footprint numbering against it at schematic.

**Coil clamp:** **no external flyback diodes.** The windings are coupled, so at turn-off of one coil the **idle winding sees the induced voltage in reverse and its FET's body diode conducts** (review n1): about the same ampere-turns (≈ 28 mA) flows from GND through the idle winding back into 5 V, producing flux in the same direction. That holds the switched drain at only ≈ 11 V, below the DMN61D8L's built-in clamp. Harmless: ≤ 28 mA vs 0.5 A body-diode rating, and release speed doesn't matter on a latched contact.

## 6. States
| State | Contact A | Inverter |
|---|---|---|
| Reset (shipping state; may flip from transport shock) | open | on (when it has DC) |
| Set | closed | **off, 0 mA** |
- Firmware **initialises the relay at every boot** (KEMET and Panasonic both require it), then verifies pole B.
- The state holds through ESP32 restarts and SHUTDOWN. A BQ-forced shutdown leaves the last state; the GV14 is open then anyway.
- With no firmware the relay stays where it was (change to intent §4 "safe states": define it as "unchanged").

## 7. Checks
- Coil at 4.90 V rail: 4.90 − 0.028 × 3.1 Ω = 4.81 V (−3.8 %, inside ± 5 %) ✓; set voltage ≤ 3.75 V, ≈ 4.35 V at 60 °C ✓.
- Driver: 28 mA ≪ 0.47 A ✓; gate 3.3 V (R_DS(on) specified at 3 V) ✓.
- Pulse 20–50 ms. Never drive both coils together (firmware rule).
- A stuck-on GPIO: 140 mW continuous, +18 K coil rise: harmless.
- Idle-winding body-diode current at turn-off ≈ 28 mA, decaying (§5) ✓.
- Pole B wetting: 0.33 mA ≥ 10 µA ✓. Sleep: 3V3 and 5 V off → 0 µA ✓.
- Only needs the 5 V buck (not available on USB power alone).

## 8. Open
- ⚠️ Bench: CN301 open voltage and short current.
- ⚠️ Symbol and footprint numbering vs the bottom view at schematic (§5).

## Coil drive through an ESP32 reset (checked 2026-12-17, for firmware R4 watchdog)
- GPIO21 (INV_SET) and GPIO48 (INV_RESET) have no pull at reset or after reset: GPIO21 has no setting, GPIO48 is IE only (ESP32-S3 DS v2.2 Table 2-2, pins 27 and 36). The ROM does not drive either.
- Each gate is held off by the DMN61D8L's own 100 k gate-to-source resistor behind 10 k (DS37630 p. 1, equivalent circuit, seen on the image). Pin leakage is nA, so V_GS ≈ 0 V against V_GS(th) 1.3 V min. No coil pulse through reset or the ROM bootloader, when the reset releases the pins (core or chip reset). ⚠️ A CPU-only reset (`esp_restart`, panic) in the middle of a pulse leaves that coil driven until the firmware sets the pin low (gv14-driver.md §7a).
- Our module is WROOM-1U-N8 (3.3 V flash), so GPIO48 is a 3.3 V pin; the 1.8 V note applies only to the R16V/R8V parts.
- Precharge pump pin GPIO44 (PRE_PUMP, U0RXD): weak pull-up at reset and after. A held high is one edge: 10 nF into the 100 nF reservoir gives ≤ 0.27 V (≤ 10 µV at the P-FET in ngspice, pump.cir), bled by 100 k (τ ≈ 11 ms), below the MMBT3904's ~0.6 V. Q901 also stays off on its own 100 k pull-down (PRE_EN1, GPIO46), and either FET alone blocks.
- ⚠️ Bench (with firmware's forced-hang test): the relay must not flip through a watchdog reset, PUMP_RES < 0.5 V on the meter (no scope, 29 Dec).

## Second source for Q1101 and Q1102: onsemi SZNUD3124LT1G (24 Dec 2026)
DMN61D8L-7 was nearly sold out. **SZNUD3124LT1G is approved here, with no board or firmware change, and is the part to fit.** Never at Q1001 or Q1002. Independent review: fresh reviewer, 24 Dec, from datasheets and the netlist, PASS here, FAIL there. Nothing measured on hardware.

| Check | SZNUD3124LT1G (NUD3124/D rev 15) | Need |
|---|---|---|
| Pins, SOT-23 | 1 gate, 2 source, 3 drain ✓ | same as DMN61D8L |
| Inside the gate | 10 kΩ in series, 100 kΩ to source ✓ | holds the coil off at reset; no external resistor |
| Drain current | 150 mA continuous ✓ | 32 mA at 20 °C, 42 mA at −40 °C |
| Drain clamp | 28 to 38 V ✓ | about 11 V at turn-off |
| On-resistance | 1.4 Ω max at 3.0 V gate ✓ | coil loses ≤ 0.07 V |
| Threshold | 1.3 to 2.0 V ✓ | 3.3 V gate drive |
| Reverse current | no diode rating; −14 V through ≥ 80 Ω for 10 min implies about 165 mA ⚠️ inferred | 32 to 42 mA |

- **Q1001 and Q1002 fail:** the charger-relay coil draws 159 mA nominal and up to 203 mA cold.
- **Candidates ruled out:** DMN61D8LQ-7 (none at DigiKey); NUD3105, NUD3112, NUD3124LT1G and NUD3160 (obsolete).
- **Top marks:** JW6 = SZNUD3124, 1D8 = DMN61D8L.
- K1101 drains at turn-off: about 11 V calculated, 38 V allowed; not measured (29 Dec).

## Fitting K1101 by hand (29 Dec 2026)
Chris has a soldering iron and a heat gun, no hot-air station (MB-56). Independent review the same day, from the datasheet and the board file; nothing tried on a board yet.

**Pick: the ordered EE2-5TNUH-L, with an iron.** The 3 Dec DFM note "hot air only, not iron" is withdrawn. The feet end level with the body's side (P3 = 7.5 mm), 0.40 mm of each pad shows, and the body starts 1.0 mm above the board (K), so a fine tip stands on the pad and touches the foot's end without touching the plastic. The toe fillet can be seen from the side; the heel can't.

| Option | Result |
|---|---|
| **EE2-5TNUH-L, iron** | **pick.** No overhang. A cold joint shows in the readings of step 0a, for pins 5 and 8 in step 17 |
| EE2-5TNU-L, iron (legs outward, same relay, CAD 4.47) | lost: the tips reach 0.6 mm past our pads, over GND on the right and at the +5V track on the left. Needs two insulating strips that stay in the pack for good, and a nearly cut strip passes every check and can short later: 5 V into CN301, or a false "inverter off" |
| EE2-5TNUX-L (tips at 4.5 mm) | lost: still over GND; sold from 1000 |
| Snipping or bending the NU legs | lost: KEMET warns against bending pins; a cutter's shock can hurt the contacts ⚠️ |
| Hot-air station | fallback if the practice fails: 240 °C maximum and 70 s maximum above 220 °C, measured on the board at the leads |
| Heat gun | no: temperature and airflow can't be controlled |

**Method** (practice board first)
1. Loose relay: 5 V on 1(+)/12(−), then on 6(+)/7(−), a moment each. The contacts change over; finish in reset (6/7).
2. Wick the ten pads flat, clean, flux.
3. Place it, the end with the stripe (pins 1 and 12) towards J207, the same width of pad showing on both sides. Turned round, one foot on each side has no pad under it.
4. Tack 1 and 7 with a 1 to 1.5 mm chisel tip. Flat and centred? Reheat to correct, never bend a leg.
5. The others, alternating sides, pin 9 last (it sits on the ground plane and is the slowest). Tip on pad and foot end, feed a little solder. 350 °C and 3 s maximum each: KEMET's limit for the through-hole EC2, borrowed, because it gives none for the EE2 ⚠️. Not flowed: let it cool, try again.
6. Redo 1 and 7. Let it cool, clean with alcohol, no ultrasonic. Look at all ten from the side under magnification.
7. Readings of step 0a, then Q1101 and Q1102, then the plugs.

**No silicone near it:** KEMET (p. 18) says silicone vapour can make the contacts fail. Most Kapton tapes have silicone glue.

**Quantity: 3** (pack, practice, spare).

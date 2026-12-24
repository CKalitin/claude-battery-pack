# Connector pin-out check, board side (2026-12-24, asked by harness)

**Result: no numbering or mirror error on any connector of the BMS, LED board or flex. Two things need action:**
1. **Smaller Mini-Fit plugs are not blocked from bigger headers.** By Molex's own drawings the keying lets a 2×1, 2×2 or 2×3 plug into column 1 of any bigger header. The LED bring-up step 12 expects "none seats": expect the opposite.
2. **The +5 V pins have no protection against pack voltage.** 14.6 V on J202.1 or J205.1 destroys the 5 V and probably the 3.3 V electronics.

✓ = read from the ordered files or a datasheet. "calc" = worked out from them. ⚠️ = not measured or not known. Nothing here was tested on hardware: the boards have not arrived.

## 1. Ordered files
| Board | Ordered set | Gerber zip (md5) | Board file (md5) | Match |
|---|---|---|---|---|
| BMS rev C1 | PW-board19 / PW-asm20, uploaded 2026-12-14 from `bms/hw/fab/` | `bms/hw/fab/bms-gerbers.zip` (68f1e6c7), commit 0521f8e7 | `bms/hw/bms.kicad_pcb` (8f4619c8), commit 0521f8e7 | ✓ |
| LED REV C | NX-board17 / NX-asm12, uploaded at commit 48be3122 | `led/revc/fab/led-gerbers.zip` (d71b463e) | `led/revc/led.kicad_pcb` (056d331a), commit c68bef1f | ✓ |
| Flex | NX-board14 | `flex/fab/flex-gerbers.zip` (5684a9e9) | `flex/flex.kicad_pcb` (0f60b831), commit 7cc13dbb | ✓ |

- **How:** I plotted each board file again with the same KiCad (10.0.8) and settings and compared it with the zip. Every copper, mask, paste, silkscreen, outline and drill file is identical apart from dates and comments. Not re-plotted: the flex's three stiffener and bend drawings (User.1 to User.3).
- The pad nets were also read out of the ordered Gerbers themselves (their net labels): 65 BMS pads, 6 LED pads and the 12 flex tail pads, 0 mismatches with the tables below.
- BMS upload: the browser log shows this path uploaded on 14 Dec; the zip has not changed since 4 Dec. I did not download it back from PCBWay.
- `led/hw/` is the old REV B. It was not ordered: don't read pins from it.

## 2. Connectors
Coordinates are KiCad board mm, seen from the front, x right, **y down**. BMS outline: x 99.95 to 313.45, y 99.95 to 165.05. LED outline: x 49.975 to 210.025, y 49.992 to 314.925.

| Ref | Fitted part | Positions | Side | Plug enters from | Footprint |
|---|---|---|---|---|---|
| J201 | Hirose FH12-12S-0.5SH(55) | 12, 0.5 mm | front | low x | `Hirose_FH12-12S-0.5SH…BlackMask` |
| J202 | Molex 0039300080 | 2×4 | front | high y | `Molex_Mini-Fit_Jr_5569-08A2_2x04…` |
| J203 | Molex 0039300060 | 2×3 | front | high y | `…5569-06A2_2x03…` |
| J204 | Molex 0039300020 | 2×1 | front | high y | `…5569-02A2_2x01…` |
| J205 | Molex 0039300040 | 2×2 | front | high y | `…5569-04A2_2x02…` |
| J206 | Molex 0039300060 | 2×3 | front | low y | `…5569-06A2_2x03…` |
| J207 | Molex 0039300020 | 2×1 | front | low y | `…5569-02A2_2x01…` |
| J208 | Molex 0039300020 | 2×1 | front | low x | `…5569-02A2_2x01…` |
| J601 | GCT USB4105-GF-A | USB-C | front | low y | `USB_C_Receptacle_GCT_USB4105…` |
| LED J1 | Molex 0039300040 | 2×2 | **back** | low y | `…5569-04A2_2x02…` |
| Flex J1 | bare tail | 12, 0.5 mm | front copper | plugs into J201 | exposed pads |

J202 to J208 and LED J1 are fitted by hand by Chris. J201 and J601 are fitted by the assembler.

### Pads and nets
NC = not connected. "In" nets are the board side of the harness wire.

| Ref | Pad | Net | x, y (mm) |
|---|---|---|---|
| J201 | 1 | CELL4_TAP | 106.795, 117.750 |
| J201 | 2 | CELL3_TAP | 106.795, 118.250 |
| J201 | 3 | CELL2_TAP | 106.795, 118.750 |
| J201 | 4 | CELL1_TAP | 106.795, 119.250 |
| J201 | 5 | CELL0_TAP | 106.795, 119.750 |
| J201 | 6 | GND | 106.795, 120.250 |
| J201 | 7 | FLEX_NTC1 | 106.795, 120.750 |
| J201 | 8 | FLEX_NTC2 | 106.795, 121.250 |
| J201 | 9 | FLEX_NTC3 | 106.795, 121.750 |
| J201 | 10 | FLEX_NTC4 | 106.795, 122.250 |
| J201 | 11 | FLEX_NTC5 | 106.795, 122.750 |
| J201 | 12 | GND | 106.795, 123.250 |
| J202 | 1 | +5V | 135.750, 150.555 |
| J202 | 2 | NC | 131.550, 150.555 |
| J202 | 3 | SH_MISO_5V | 127.350, 150.555 |
| J202 | 4 | SH_SCK_5V | 123.150, 150.555 |
| J202 | 5 | GND | 135.750, 145.055 |
| J202 | 6 | SH_NSS_5V | 131.550, 145.055 |
| J202 | 7 | SH_MOSI_5V | 127.350, 145.055 |
| J202 | 8 | SH_OC_5V | 123.150, 145.055 |
| J203 | 1 | NC | 299.155, 150.555 |
| J203 | 2 | B+ in, to F201 | 294.955, 150.555 |
| J203 | 3 | NC | 290.755, 150.555 |
| J203 | 4 | LOAD+ in, to F202 | 299.155, 145.055 |
| J203 | 5 | NC | 294.955, 145.055 |
| J203 | 6 | GND | 290.755, 145.055 |
| J204 | 1 | +BATT | 223.050, 150.555 |
| J204 | 2 | GV14_X2 | 223.050, 145.055 |
| J205 | 1 | LED_5V_SW | 310.050, 150.555 |
| J205 | 2 | LED_DATA_5V | 305.850, 150.555 |
| J205 | 3 | GND | 310.050, 145.055 |
| J205 | 4 | GND | 305.850, 145.055 |
| J206 | 1 | +BATT | 137.795, 114.445 |
| J206 | 2 | NC | 141.995, 114.445 |
| J206 | 3 | CHG_RLY_X | 146.195, 114.445 |
| J206 | 4 | NC | 137.795, 119.945 |
| J206 | 5 | AC_SENSE | 141.995, 119.945 |
| J206 | 6 | NC | 146.195, 119.945 |
| J207 | 1 | INV_CN301_A | 160.000, 114.445 |
| J207 | 2 | INV_CN301_B | 160.000, 119.945 |
| J208 | 1 | BTN_IN | 114.445, 137.500 |
| J208 | 2 | GND | 119.945, 137.500 |
| LED J1 | 1 | +5V | 59.137, 61.000 |
| LED J1 | 2 | DATA_IN | 54.937, 61.000 |
| LED J1 | 3 | GND_IN | 59.137, 66.500 |
| LED J1 | 4 | GND_IN | 54.937, 66.500 |
- J201's two metal tabs (103.545, 115.85 and 125.15) are GND.
- Flex tail pads: x 2.288, y 72.75 + 0.5 × (n − 1), pad n: 1 CELL4, 2 CELL3, 3 CELL2, 4 CELL1, 5 CELL0, 6 GND, 7 to 11 NTC1 to NTC5, 12 GND. Same order as J201.
- H201 (105.0, 161.5) is the chassis screw, net CHASSIS. J601 is a standard USB-C pin-out, used on the bench only.

### Pin 1 and latch, for all Mini-Fit Jr headers
- **Looking into the header's open face, latch side up: pin 1 is bottom right.** Numbers run right to left along the bottom row, then right to left along the top row.
- **Looking at the plug's wire side, latch up: the same picture**, pin 1 bottom right. Looking at the plug's mating face, latch up: pin 1 bottom **left**.
- The bottom row (1 to n/2) is the row next to the board. The latch is on the side away from the board, over the high-numbered row. For LED J1 "board" means its back face.
- J201: contacts face the board. With the opening towards you and the board below, contact 1 is on the left.

### How the numbering was checked against the makers' drawings
- **Headers:** Molex 55690002-SD rev A2 gives the hole layout "viewed from component side", with circuit 1 marked. I turned every footprint into that view, mirroring the back-mounted LED J1, and compared pads and pegs: worst error 0.000 mm on all eight. Control: the same test on mirrored copies fails by 8.4 to 14.6 mm for the 2×2, 2×3 and 2×4. A 2×1 is symmetric, so only its row order matters: pin 1 is the row nearest the peg, as drawn.
- **Plugs:** Molex SD-5557-003 rev K1 numbers the wire side. Its numbers and its square and chamfered fingers match the header's cavities, so plug circuit n meets header circuit n ✓.
- **J201:** pad pattern matches the Hirose catalog, p. 10. Hirose does not number the contacts of this type; its triangle mark falls at our pad 1 (p. 4). What matters is which flex pad meets which board pad: the tail goes in with its front copper facing the board (printed on it), which puts flex pad n on J201 pad n for all 12 (constant 45.0 mm offset in y) ✓.

## 3. What each pin survives
"14.6 V", "GND" and "5 V" mean that voltage forced onto the pin from outside, with its own cable or flex unplugged. All results are calc from datasheet limits.

| Pin | Protection | 14.6 V | GND | 5 V |
|---|---|---|---|---|
| J201.1 to .4, CELL4 to CELL1 | 20 Ω each at the BQ76952; the flex's fuse necks are the only fuses | CELL4: normal. Others: pin rises above its upper neighbour, about 0.1 A, BQ damage possible ⚠️ | shorts 1 to 4 cells through a flex neck, which should open ⚠️ | wrong reading; possible BQ stress on CELL1 |
| J201.5, CELL0 | 20 Ω, and 100 Ω to GND | 2.1 W in the 100 Ω, over the BQ's 6 V limit: damage | normal | 0.25 W in the 100 Ω, inside 6 V |
| J201.7 to .9, NTC1 to 3 | 1 kΩ, 1 nF | about 12 mA into a pin limited to about 2.1 V: BQ damage likely | reads as a shorted sensor | over the 2.1 V limit |
| J201.10, .11, NTC4, 5 | 10 kΩ, 100 nF | about 1 mA into the ESP32: out of spec, probably survives ⚠️ | reads as shorted | about 0.1 mA, probably harmless |
| J202.1, +5 V | **none** | **destroys** TXU0304 (6.5 V max), 3 × LV1T34 (7 V), TLV1117 (6 V), then probably the 3.3 V parts; overheats the K1101 coils if driven | 5 V regulator goes into current limit, board resets, contactor opens | normal, but two sources fight |
| J202.3, MISO | 100 Ω | over the 6.5 V input limit: U701 damage | no shunt reading | fine |
| J202.4, .6, .7, SCK, NSS, MOSI | 100 Ω | about 90 mA into a driven output: U701 damage | up to 50 mA, over the 25 mA rating while high | fine with the board on |
| J202.8, OC | 10 kΩ over 18 kΩ | about 1 mA into the ESP32: out of spec, probably survives ⚠️ | reads as low | normal |
| J203.2, B+ in | F201 5 A slow, then SMAJ15A TVS (15 V working, 24.4 V clamp) | normal | board off; shorts the B+ wire **ahead of F201** | board off or resetting |
| J203.4, LOAD+ in | F202 2 A slow, then SMAJ15A | normal | shorts the LOAD+ wire ahead of F202; with precharge on, about 21 W in the 5 W R911 | looks like a low bus |
| J204.1, J206.1, B+ out | F201 only | normal | F201 opens | 9.6 V across the 5 V source: F201 or the source gives way |
| J204.2, contactor coil return | 100 V FET with clamp | harmless with the FETs off; with them on, a dead short through Q801 and Q802 | **the contactor closes without the BMS** | about 9.6 V on the coil: may close it |
| J206.3, charger relay return | 60 V FET with clamp | harmless off; with it on, Q1001 and Q1002 fail (0.47 A parts) | **the charger relay closes without the BMS** | about 9.6 V on the coil: closes it (operates by 7.2 V) |
| J206.5, AC sense | 200 kΩ over 15 kΩ | fine: 1.02 V at the ESP32 (limit reached at about 51 V) | reads "charger off" | reads 0.35 V |
| J207.1, .2 | dry relay contact, 2 A, isolated from the rest | board fine | board fine | board fine |
| J208.1, button | TSD12C TVS (12 V working, breaks down at 13.2 to 19 V), 1 kΩ | TVS may conduct continuously; over the BQ's 6 V limit: damage likely | same as pressing the button | inside the 6 V limit |
| J205.1, LED 5 V out | current limit 2.4 to 2.8 A, SS14 to GND; **nothing against overvoltage** | **destroys** U1202 (7 V max); probably feeds back through the eFuse into +5 V, so the damage of J202.1 follows ⚠️ | eFuse limits, LEDs off | fine |
| J205.2, LED data out | 100 Ω | about 90 mA against a 20 mA limit: U1202 damage | up to 50 mA against 25 mA while high | fine with LED power on |
| LED J1.1, +5 V | none on the LED board; F1 (5 A) is in the ground return | over the pixels' 5.5 V limit: up to 617 pixels lost | LEDs off | normal |
| LED J1.2, data | 820 Ω | about 11 mA into the first pixel ⚠️ | LEDs keep their last state | normal |
| LED J1.3, .4, ground return | F1 5 A | reverse voltage on every pixel; F1 may open too late ⚠️ | normal | LEDs off |
| All BMS GND pins (J201.6, .12, J202.5, J203.6, J205.3, .4, J208.2) | none | short through the board's ground; only the source's own fuse helps | normal | shorts the 5 V source |

J207 open means **inverter on** (closed = off), so an unplugged or misplaced J207 cable leaves the inverter free to run. MEAN WELL gives no voltage limit for the CN301 pins ⚠️.

## 4. Plugs that fit the wrong header
**Same size, full fit and latch:**
| Size | Headers |
|---|---|
| 2×1 | J204, J207, J208 |
| 2×3 | J203, J206 |
| 2×2 | J205, LED J1 (the two ends of one cable, wired 1:1, so either way round works) |
| 2×4 | J202 only |

**Smaller plug, bigger header.** Molex puts square and chamfered fingers in a fixed pattern by column; a square finger does not enter a chamfered cavity. On the drawings, any smaller plug fits **column 1** of any bigger header, and a 2×1 also fits column 4 of J202. Every other offset, and any plug turned upside down, is blocked. The latches don't line up (about 1 mm overlap at most), so such a plug would go in without locking properly. A bigger plug in a smaller header hits the side wall by about 0.2 mm (scaled from the drawing ⚠️). This is from drawings: **confirm with the real parts, unpowered.**

### What happens, plug by plug
| Plug of | In header | Result | Severity |
|---|---|---|---|
| J203 | J206 | every wire lands on an unused pin; board stays off | none |
| J206 | J203 | every wire lands on an unused pin; charger relay can't close | none |
| J204 (contactor coil) | J207 | coil dead, contactor can't close | none |
| J204 | J208 | coil holds the button line low, as if pressed; contactor can't close | low |
| J204 | J205 or J202 column 1 | 5 V on the 12 V coil (3 Ω, about 1.6 A). Pick-up is specified only as 8 V **max**, so closing without the BMS is unlikely but not excluded ⚠️. In J202 it is live whenever the board is | **check** |
| J207 (inverter remote) | J204 | up to 14.6 V on the inverter's remote pins, no known limit ⚠️ | **possible inverter damage** |
| J207 | J206 column 1 | pack + on one remote pin through F201 ⚠️ | **possible inverter damage** |
| J207 | J208, J205 or J202 column 1 | up to 5 V and pack ground on the remote pins ⚠️ | unknown |
| J208 (button) | J204 | pressing it bypasses the coil: with the coil FETs on, pack + is shorted through F201, Q801 and Q802 | **damage** |
| J208 | J207 | nothing; the button does not work | none |
| J208 | J205 or J202 column 1 | pressing it shorts 5 V: limited, but in J202 the board resets | low |
| J205 (LED cable) | J203 column 1 | nothing: that header gets its power only from its own plug | none |
| J205 | J206 column 1 | pack + on the LED +5 V, but the only return is AC_SENSE (215 kΩ, under 0.07 mA), so the pixels should stay far below 5 V. A second path from LED ground to pack − would destroy them ⚠️ | **avoid** |
| J205 | J202 column 1 | LEDs on the 5 V rail without the eFuse; no shunt reading; possible board reset | low |
| J206 (relay, AC sense) | J202 column 1 | charger output (14.2 V, charger on) reaches the NSS output: U701 damage | **damage** |
| J203 | J202 column 1 | LOAD+ on board ground, pack − on MOSI: harmless with a dead load bus, U701 and BQ damage with a live one | **damage** |
| any 2×1 | J203 column 1 | one pin unused, header dead without its plug | none |
| J204 or J208 | J206 column 1 | one pin unused: no circuit | none |
| any 2×1 | J202 column 4 | signals only (SCK, OC): wrong readings; J207 there is unknown ⚠️ | low |

**Correction:** `led/design/review-3.md` says the LED plug in J206 puts 14.6 V across the pixels. Its pin map took J206.3 as the return. In column 1 the return is J206.4 (unused) and J206.5 (AC_SENSE).

**What to do:** mark each plug with its header number and plug the 2×1s one at a time. That is free and covers the damaging cases. If harness wants a mechanical block, the pairs worth it are J207 or J208 in J204, J207 in J206, and J206 in J202.

## 5. Sources
Molex 55690002-SD rev A2, Molex SD-5557-003 rev K1, Hirose FH12 catalog (Nov 2026), datasheets in `datasheets/`, `parts/gv14-driver.md`, `parts/charger-relay-driver.md`, `parts/inverter-remote.md`, `parts/ad-dividers.md`, `../../led/design/parts/led.md`. The TLV1117 6 V limit is quoted from `gates/phase3-schematic-review.md`.

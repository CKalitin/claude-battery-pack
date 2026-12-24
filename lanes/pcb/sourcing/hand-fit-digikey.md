# Parts Chris hand-solders on the BMS and LED boards (DigiKey.ca, 24 Dec 2026)
For 1 BMS board (rev C1) and 1 LED board (rev C). main-battery is adding them to its DigiKey order (MB-28). Prices in CAD from DigiKey's API, before tax. Sources: `../bms/hw/fab/bms-loose.csv`, K1101 (DNP, `../bms/hw/fab-notes.md`), `../led/revc/fab/led-hand-fit.csv`.

| Where | Part | DigiKey no. | Qty | Each |
|---|---|---|---|---|
| BMS J202 | [Molex 0039300080](https://www.digikey.ca/en/products/detail/molex/0039300080/930323) | WM21354-ND | 1 | 2.18 |
| BMS J203, J206 | [Molex 0039300060](https://www.digikey.ca/en/products/detail/molex/0039300060/930322) | WM21353-ND | 2 | 2.17 |
| BMS J204, J207, J208 | [Molex 0039300020](https://www.digikey.ca/en/products/detail/molex/0039300020/930320) | WM21351-ND | 3 | 1.13 |
| BMS J205, LED J1 | [Molex 0039300040](https://www.digikey.ca/en/products/detail/molex/0039300040/930321) | WM21352-ND | 2 | 1.94 |
| BMS F201, F202 clips | [Keystone 3517](https://www.digikey.ca/en/products/detail/keystone-electronics/3517/316010) | 36-3517-ND | 4 | 0.55 |
| BMS F201 fuse, 5 A | [Schurter 0001.2511](https://www.digikey.ca/en/products/detail/schurter-inc/0001-2511/639705) | 486-1785-ND | 1 | 1.66 |
| BMS F202 fuse, 2 A | [Schurter 0001.2507](https://www.digikey.ca/en/products/detail/schurter-inc/0001-2507/639706) | 486-1768-ND | 1 | 1.57 |
| BMS Q1001, Q1002 (+ 2 spares) | [Diodes DMN61D8L-7](https://www.digikey.ca/en/products/detail/diodes-incorporated/DMN61D8L-7/5189722) | DMN61D8L-7DICT-ND | 4 | 1.37 |
| BMS Q1101, Q1102 (+ 2 spares) | [onsemi SZNUD3124LT1G](https://www.digikey.ca/en/products/detail/onsemi/SZNUD3124LT1G/3063416) | SZNUD3124LT1GOSCT-ND | 4 | 0.82 |
| BMS K1101 relay | [KEMET EE2-5TNUH-L](https://www.digikey.ca/en/products/detail/kemet/EE2-5TNUH-L/4291086) | 399-11020-1-ND | 1 | 4.73 |
| BMS R_BLEED | [Yageo RC2512FK-07100KL](https://www.digikey.ca/en/products/detail/yageo/RC2512FK-07100KL/5921798) | 13-RC2512FK-07100KLCT-ND | 1 | 0.59 |
| LED F1 fuse | [Bel 0680H5000-05](https://www.digikey.ca/en/products/detail/bel-fuse-inc/0680H5000-05/16983682) | 5923-0680H5000-05CT-ND | 1 | 1.23 |
| **Total** | | | **25** | **34.53** |

- ⚠️ **DMN61D8L-7 was nearly sold out on 24 Dec:** just enough for four positions. So Q1101 and Q1102 get SZNUD3124LT1G, and the other two DMN61D8L-7 are spares.
- ⚠️ **Never fit SZNUD3124LT1G at Q1001 or Q1002** (charger relay, up to 203 mA against its 150 mA limit). A swapped part would work at first. Both are SOT-23 with the same pinout: bag them by position and check the top mark, **1D8** = DMN61D8L (Q1001, Q1002), **JW6** = SZNUD3124 (Q1101, Q1102).
- SZNUD3124LT1G is rated 2 kV ESD: use a grounded strap. Reasons and numbers: `../bms/design/parts/inverter-remote.md`, last section.
- Apart from those two parts, no spares are counted. PCBWay's parts list was searched for these part numbers and shows only R911 and J601 of the hand-check parts, so PCBWay doesn't supply them.

## Missed until 24 Dec: the flex, and spares (not in the first MB-28 cart)
The flex was ordered bare (NX-board14), so Chris solders its five thermistors (`../flex/hand/README.md`). This list only covered the BMS and LED boards. All in stock, 24 Dec.

| Where | Part | DigiKey no. | Qty | Each | Line |
|---|---|---|---|---|---|
| **Flex TH1-TH5 (needed)**, + 5 for the bench flex, + 5 spares | [Murata NCU18XH103F6SRB](https://www.digikey.ca/en/products/detail/murata-electronics/NCU18XH103F6SRB/7243451) | 490-18139-1-ND | 15 | 0.176 | 2.64 |
| Flex F1-F5, fallback if a copper neck opens; leave the pads empty otherwise | [Vishay MFU0603FF00500P500](https://www.digikey.ca/en/products/detail/vishay/MFU0603FF00500P500/1202600) | 749-MFU0603FF00500P500CT-ND | 5 | 0.53 | 2.65 |
| BMS F201 spare fuses, 5 A | [Schurter 0001.2511](https://www.digikey.ca/en/products/detail/schurter-inc/0001-2511/639705) | 486-1785-ND | 2 more (3 in all) | 1.66 | 3.32 |
| BMS F202 spare fuses, 2 A | [Schurter 0001.2507](https://www.digikey.ca/en/products/detail/schurter-inc/0001-2507/639706) | 486-1768-ND | 2 more (3 in all) | 1.57 | 3.14 |
| BMS K1101 spare relay: hot-air fit, one try each | [KEMET EE2-5TNUH-L](https://www.digikey.ca/en/products/detail/kemet/EE2-5TNUH-L/4291086) | 399-11020-1-ND | 1 more (2 in all) | 4.73 | 4.73 |
| **Total to add** | | | | | **16.48** |

- Without the thermistors the BMS sees open sensors and pulls DCHG low, which stops charging (`../bms/design/bringup.md` step 8).
- **No stencil, solder paste or programmer needed:** the fabs do the fine-pitch parts, and the ESP32 is flashed over a USB-C data cable.
- **Bench parts for bring-up, in no cart** (Chris may have them): resistors 4 x 1 k (cell simulator on a spare flex, `../bms/design/bringup.md`: no flat cable, breakout or 10 k resistors), 12 ohm 20 W and 91 ohm 3 W (test loads), flux (K1101 and the hand-soldered SMD parts), flush cutters. R_BLEED is staked with the 5-minute epoxy already on the local list (no RTV). An oscilloscope is needed for one step only (`../bms/design/bringup.md`, "Oscilloscope").
- **K1101 needs a hot-air station** (borrowed is fine; not a heat gun, not an iron). Needed only when the BMS arrives, about 11 Jan, so it need not be in the 24 Dec orders. Steps: `../bms/design/bringup.md` 0a.

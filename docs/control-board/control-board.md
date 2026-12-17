# The control board, drawn in full and checked pin for pin against its netlist

You asked for a circuit diagram of the whole control board, and for where the WAGO connectors go. This document is that diagram: the BMS board (rev C1) drawn as 15 circuit figures plus one overview, ordered the way power and decisions flow through the board. A script rebuilt the connections from every drawn line and compared them with the KiCad netlist: all 197 connected parts and every pin are drawn exactly once, with no shorts and no broken nets. The WAGO pair sits under the lid, beside the AC outlet and above the inverter's AC plug, 10.9 mm from the BMS board.

What is new here: the board's 12 KiCad sheets are drawn as wired circuits instead of net labels, so you can follow any signal from connector to chip. Three rules show up in that view: the contactor and the charger relay each need both the ESP32 and the BQ76952 to agree, precharge needs a live 10 kHz pump, and the inverter is held off by a latching relay that draws no current.

![](fig/f00_overview.png)

## Pack power becomes 5 V and 3.3 V

Pack power enters through J203 and two glass fuses: F201 (5 A) feeds B+, the board's supply, and F202 (2 A) feeds the LOAD+ sense line. D301, an SMAJ15A, clamps spikes on B+.

![](fig/f01_taps.png)

A TPS62933 buck turns B+ into 5 V. Its feedback divider sets 0.8 V × (1 + 52.3 kΩ / 10 kΩ) = 4.98 V. The BQ76952's REG1 output enables it through R307, so the 5 V rail and everything on it stay off until the BQ wakes. R301 holds EN low otherwise.

![](fig/f02_buck.png)

A TLV1117LV33 makes 3.3 V from whichever is higher, the 5 V rail or USB VBUS, through two SS14 Schottky diodes. That lets you flash the ESP32 over USB with the pack asleep. USB powers nothing else: VBUS only reaches this regulator, through R306 (1 Ω) and C308 (22 µF), which damp the cable's ringing.

![](fig/f03_3v3.png)

## The BQ76952 measures every cell

The four cell taps come in on the J201 flex and reach the BQ76952 through 20 Ω resistors with 220 nF capacitors, a filter at about 36 kHz. The chip has 16 inputs and the pack has four cells, so VC0, VC1, VC2 and VC16 carry cells, and VC3 to VC15 are tied to the cell-3 tap, as TI requires for unused inputs. SRP and SRN are tied to ground: the Tesla shunt measures current, not the BQ.

![](fig/f04_cells.png)

The BQ76952 powers itself from B+ through two BAS116 diodes. One feeds its BAT pin through R407 (100 Ω). The other feeds an FCX491 NPN that the BQ drives from BREG as a pre-regulator for its REGIN pin. Its outputs REG1 and REG2 drive the buck enable and the buffers that gate the contactor and charger relay.

![](fig/f05_bq_supply.png)

Three flex thermistors go straight to TS1, TS3 and DFETOFF, each through 1 kΩ and 1 nF. DFETOFF is used here as a third thermistor input. The wake button on J208 pulls TS2 low through R418 (1 kΩ), which wakes the BQ from shutdown. Through D404 it also pulls the ESP32's BUTTON input low, so the ESP32 sees the press as well. The ESP32 talks to the BQ over SPI.

![](fig/f06_bq_io.png)

## The ESP32-S3 runs everything else

The ESP32-S3 module reads the BQ76952 and the shunt over two SPI buses, drives the contactor, precharge, charger relay, inverter remote and LEDs, and reads the analog lines. The six lines to the BQ have 1 kΩ series resistors (R508 to R513). If the 3.3 V rail ever fails high, those resistors limit the current into the BQ's pins to about 8 mA each.

![](fig/f08_mcu.png)

## The contactor closes only when both chips agree

The GV14 coil's low side passes through two 100 V FETs in series. The ESP32 drives Q801 (GV14_EN) and the BQ76952's DDSG output drives Q802, each through its own 5 V buffer. Either chip can open the contactor on its own, and one shorted FET still leaves the other in control. The coil takes about 5.2 A for 75 ms at 14.6 V and −10 °C, then 0.23 A once its built-in economizer takes over. There is no external flyback clamp, because Sensata forbids one: the coil has its own TVS, so X2 rises to about B+ + 55 V when the coil opens, which is why the FETs are rated 100 V. Q803 tells the ESP32 whether X2 is pulled up, so firmware can check that the drivers really are open.

![](fig/f07_contactor.png)

## Precharge cannot be left on by one stuck pin

Precharge charges the load through R911 (10 Ω, 5 W) before the contactor closes, which limits the inrush to 1.46 A at 14.6 V. Two P-FETs sit in series. PRE_EN1 turns on Q901 through Q903. Q902 needs PRE_PUMP toggling at 10 kHz: C903 couples the pulses into D901, a two-diode rectifier, which charges C904 and turns on Q904. If the pump pin stops, high or low, C904 drains through R910 in about 10 ms and Q902 turns off. So a single ESP32 pin stuck on cannot keep R911 powered.

![](fig/f11_precharge.png)

## The charger relay uses the contactor's interlock

The charger relay is driven the same way as the contactor. CHG_RLY_EN from the ESP32 and DCHG from the BQ76952 each gate one of two series FETs, so either chip can stop charging. Q1003 reports the relay's X node back as SNS_RLY. J206 pin 5 brings the charger's output back from the charger side of the relay. R1006, R1007 and R1008 divide it by 15/215, so 14.2 V reads as 0.99 V on AC_SENSE_ADC. A reading there means the charger has mains power.

![](fig/f12_charger.png)

## A latching relay holds the inverter off

The MEAN WELL inverter turns off when its CN301 remote contacts are shorted. K1101 is a KEMET EE2 latching relay. A pulse on INV_SET (about 28 mA through the 178 Ω coil at 5 V) closes contacts 4 and 5 and holds the inverter off. A pulse on INV_RESET opens them. Either way the relay holds its state with no current, through an ESP32 restart. Contacts 8 and 9 pull INV_STATE low while the relay is set, so firmware can read the state back. K1101 is not fitted by the assembler: you fit it with hot air.

![](fig/f13_inverter.png)

## The shunt, USB and LED ports protect their pins

The Tesla shunt module speaks 5 V SPI. A TXU0304 shifts the ESP32's 3.3 V lines up and its MISO line down, with 100 Ω in each line at the connector. Its overcurrent flag reaches the ESP32 through a 10 kΩ over 18 kΩ divider, so a 5 V flag reads 3.2 V, under the ESP32's 3.6 V limit.

![](fig/f10_shunt.png)

The USB-C port is for flashing and logs. The 5.1 kΩ resistors on CC1 and CC2 ask the host for 5 V. A USBLC6-2 clamps ESD on both data lines, and 22 Ω resistors sit in series toward the ESP32.

![](fig/f09_usb.png)

The LED strip gets its 5 V through a TPS259530 eFuse. R1201 (787 Ω) sets its current limit to about 2.58 A. Its ILM pin also carries a voltage proportional to the load current, which R1205 passes to the ESP32 as LED_IMON. A buffer powered from the switched rail lifts the 3.3 V data to 5 V, so the buffer has no supply, and drives nothing, whenever the strip is off.

![](fig/f14_led.png)

## Thermistors and an insulation monitor feed the ESP32

The ESP32 reads three more thermistors: one on the board and two on the flex, each from a 33 kΩ divider, with 10 kΩ guards on the two that leave the board. The insulation monitor puts the chassis at the midpoint of a B+ to pack− divider. With no leak the chassis sits at 0.3125 × B+, which reads 0.40 V at 12.8 V. A leak from the chassis to either side moves that reading. The chain draws about 2 µA from the pack. SG1301, a 0.3 mm copper gap, sends any chassis surge to pack− before it reaches the chips.

![](fig/f15_analog.png)

## The WAGO pair sits under the lid beside the outlet

The two WAGO connectors join the inverter's AC output (lead A2, L and N) to the outlet's 65 mm tails. They stand side by side with wires entering from below, centred at x 118, y 60, z 312 mm, above the inverter's AC plug and beside the NEMA outlet. The nearest low-voltage part is the BMS board, 10.9 mm away; the rule is at least 6 mm.

![](fig/v17p_wago_where.png)

![](fig/v17p_wago_closeup.png)

The netlist check proves only that these drawings match the schematic. It does not prove the schematic is right; the pcb lane's design reviews cover that.

## Appendix A. Method and source

- Source: the BMS rev C1 KiCad schematic, last changed in commit 0521f8e7 (4 Dec, LED current telemetry). The netlist was exported on 17 Dec with KiCad 10.0.8.
- Check: for every figure the script joins pin points, wire ends, points lying on wires and same-name net tags, then compares the groups with the netlist. It requires every connected pin of every part to be drawn exactly once, no two netlist nets joined, no net split across figures, and every wire's colour to match its net's function. Result: PASS for all 15 circuit figures together; 197 of 200 parts drawn (H202 to H204 have no net).
- Text in every figure is 10.5 pt at the width it is shown here.
- Files: docs/control-board/src (cdraw.py draws and checks, figs.py holds the figures, overview.py the block diagram).

## Appendix B. Every part, by block

| Block | Parts (reference, value) |
|---|---|
| Power taps and fuses | C301 100n 50V, C302 4.7u 50V, C303 4.7u 50V, D301 SMAJ15A, F201 5A T 5x20, F202 2A T 5x20, J203 0039300060, TP301 TP B+, TP304 TP GND |
| 5 V buck | C304 100n 50V, C305 22u 16V, C306 22u 16V, C307 47n 50V, L301 3.3uH 5A, R301 100k, R302 52.3k, R303 10k, R307 10k, TP302 TP 5V, U301 TPS62933DRLR |
| 3.3 V regulator | C308 22u 16V, C310 1u 50V, C311 22u 16V, D302 SS14-E3/61T, D303 SS14-E3/61T, R306 1R, TP303 TP 3V3, U303 TLV1117LV33 |
| Cell inputs | C401 220n 50V, C402 220n 50V, C403 220n 50V, C404 220n 50V, C405 220n 50V, J201 FH12-12S-0.5SH(55), R401 20R, R402 20R, R403 20R, R404 20R, R405 20R, R406 100R, TP402 TP VC16, U401 BQ7695204PFBR |
| BQ76952 supplies | C406 1u 50V, C407 100p 50V, C408 4.7u 16V, C409 2.2u 10V, C410 1u 50V, C411 22n 50V, C415 2.2u 10V, D401 BAS116LT1G, D402 BAS116LT1G, Q401 FCX491ATA, R407 100R, R408 10k, R410 100R, R411 10M, TP401 TP BAT, TP403 TP REG1, TP404 TP REGIN |
| BQ76952 thermistors, wake and SPI | C412 1n 50V, C413 1n 50V, C414 1n 50V, D403 TSD12CDYFR, D404 BAS116LT1G, J208 0039300020, R409 100k, R412 1k, R413 1k, R414 1k, R415 100k, R416 100k, R418 1k, R419 100k |
| Contactor drive | C801 100n 50V, C802 100n 50V, D801 BAS116LT1G, D802 MMSZ5248B 18V, J204 0039300020, Q801 BSZ146N10LS5, Q802 BSZ146N10LS5, Q803 BSS138LT1G, R801 100k, R802 1k, R803 100k, R804 100k, R805 100R, R806 100k, R807 47k, U801 SN74LV1T34DBVR, U802 SN74LV1T34DBVR |
| ESP32-S3 | C501 100n 50V, C502 10u 16V, C503 1u 50V, R502 100k, R503 10k, R508 1k, R509 1k, R510 1k, R511 1k, R512 1k, R513 1k, TP501 TP EN, TP502 TP IO0, TP503 TP GND, U501 ESP32-S3-WROOM-1U-N8 |
| USB-C | C603 10n 50V, J601 USB4105-GF-A, R601 5.1k, R602 5.1k, R603 22R, R604 22R, U601 USBLC6-2SC6 |
| Shunt interface | C701 100n 50V, C702 100n 50V, J202 0039300080, R703 100R, R704 100R, R705 100R, R706 100R, R707 10k, R708 18k, U701 TXU0304PWR |
| Precharge | C901 1n 50V, C902 1n 50V, C903 10n 50V, C904 100n 50V, D901 BAT54S, D902 SMAJ15A, Q901 SI2319DDS, Q902 SI2319DDS, Q903 MMBT3904LT1G, Q904 MMBT3904LT1G, R901 100k, R902 27k, R903 10k, R904 100k, R905 100k, R906 27k, R907 33k, R908 100k, R909 1k, R910 100k, R911 10R 5W, TP901 TP LOAD+ |
| Charger relay | C1001 100n 50V, C1002 100n 50V, C1003 100n 50V, D1001 BAS116LT1G, D1002 MMSZ5248B 18V, J206 0039300060, Q1001 DMN61D8L-7, Q1002 DMN61D8L-7, Q1003 BSS138LT1G, R1001 100k, R1002 10k, R1003 100k, R1004 100R, R1005 47k, R1006 100k, R1007 100k, R1008 15k, U1001 SN74LV1T34DBVR, U1002 SN74LV1T34DBVR |
| Inverter remote | J207 0039300020, K1101 EE2-5TNUH-L, Q1101 DMN61D8L-7, Q1102 DMN61D8L-7 |
| LED output | C1201 100n 50V, C1202 22u 16V, C1203 47n 50V, C1204 22u 16V, C1205 100n 50V, C1206 10n 50V, D1201 SS14-E3/61T, J205 0039300040, R1201 787R, R1203 100k, R1204 100R, R1205 100k, U1201 TPS259530DSGR, U1202 SN74LV1T34DBVR |
| Analog sense | C1301 100n 50V, C1302 100n 50V, C1303 100n 50V, C1305 100n 50V, H201 M3, R1301 33k, R1303 33k, R1304 10k, R1305 33k, R1306 10k, R1309 2.2M, R1310 2.2M, R1311 1.8M, R1312 200k, SG1301 0.3mm gap, TH1301 NCU18XH103F6SRB |

197 parts drawn; H202, H203 and H204 are plain mounting holes with no net.

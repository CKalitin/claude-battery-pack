# Every pin and connector, and what happens if a plug goes in the wrong place (cable sheets rev AH)

24 Dec 2026, by harness. Rechecked the same day by a fresh reviewer from the source files (section 6).

**Result**
- **No pin, numbering or mirror error in the vendor or home-built cables of rev AH.** Every wire goes from the right board pin to the right far-end pin.
- **Join C01 to the shunt by signal, not by number:** the shunt pigtail numbers its last four pins differently (section 2).
- **Worst mistake: C02's black ring on the 5191 stud. Fire.** Next: C02's red and orange rings swapped. One meter reading catches both.
- **Three connectors on the BMS board take the same plug:** GV14 COIL (J204), INVERTER (J207) and BUTTON (J208). Colour and the label are all that tell them apart.
- **No new parts are needed.** Plug order, reading the labels and three meter readings catch the damaging low-voltage cases found here before the pack is live. The mains ones are caught by the tests already in README step 17.

✓ read from the source file or maker's sheet. (calc) worked out. ⚠️ not measured or not known. Nothing was tested on hardware: the boards and cables haven't arrived.

## 1. Do this when plugging in (README steps 9, 13 to 17)

**Order.** Each header is filled before a wrong plug can reach it, and a wrong plug leaves another cable without a home.
| When | Plug, by its label | Goes to | Edge of the board |
|---|---|---|---|
| Step 9 | C09 fan (3-way) | inverter CN100 | |
| Step 9 | C06 INVERTER, 2-way end (white, brown) | inverter CN301, then J207 | +y |
| Step 14, first | C01 SHUNT, 8-way | J202 | −y |
| Step 14 | C02 POWER, 6-way (thick red, orange, black) | J203 | −y |
| Step 14 | C08 LED, 4-way: LED board end first | LED board, then J205 | −y |
| Step 14 | C05 relay, 6-way (red, blue, white) | J206 | +y |
| Step 14, last | C04 GV14 COIL, 2-way (red, black) | J204 | −y |
| After step 15 | flex | J201 | −x |
| Last, with the lid | C07 BUTTON, 2-way (blue, black) | J208 | −x |

**Meter readings,** with the main fuse and Z-strap out, each taken at the plug just before it goes in:
1. **C02 plug:** pin 4 (orange) to the 2151 inverter stud, pin 6 (black) to the node-A nut, pin 2 (red) to its own loose ring: each under 1 Ω. No steady short between any two pins (4 to 6 may climb slowly: the inverter's capacitors). **This is the one that matters:** it catches every wrong ring on C02.
2. **C05 plug:** pin 1 (red) to pin 3 (blue): about 90 Ω, the relay's coil ✓ TE. Pin 5 (white) to either: open. Anything else means a push-on is on the wrong relay tab.
3. **After step 13,** 2151 inverter stud to node B: not a steady short (it may start low and climb while the inverter's capacitors charge). A steady 0 Ω means a red and a black Powerpole are swapped, or a red ring is on node B.

**Then, before step 15:** all six plugs in, no header but J208 and J201 empty, and each label read against the name printed at its header. Counting full headers isn't enough: the inverter and coil plugs swapped with each other also fill every header. Red and black go to GV14 COIL, white and brown to INVERTER.

**When the vendor cables arrive:** hold each Mini-Fit plug with the wires towards you and the latch up. Pin 1 is bottom right, and the numbers run right to left, bottom row first. Check every colour against the table below; don't trust numbers moulded on the plug (Molex says they can vary).

**On the bench (step 0a):** the same rule. C04 or its test load goes into J204 before C07 comes near the board, and the bench supply has its current limit set.

## 2. Pin table, both ends
Wire colours and lengths are in `make_sheets.py` and on the sheets. Board pins are from the ordered board files (BMS rev C1, LED rev C, flex), which `pcb` matched to the ordered Gerbers.

| Cable | Board pin: net | Wire | Crimp at the board | Far end |
|---|---|---|---|---|
| C01, 39-01-2080 in J202 | 1 +5 V, 2 not used, 3 MISO, 4 SCK, 5 GND, 6 NSS, 7 MOSI, 8 OC | 22 AWG red, violet, blue, yellow, black, white, green, grey | already made | shunt module: VDD, PC4, MISO, SCK, VSS, NSS, MOSI, OC |
| C02, 39-01-2060 in J203 | 2 pack + (to F201, 5 A), 4 LOAD+ (to F202, 2 A), 6 GND; 1, 3, 5 empty | 18 AWG red, orange, black | 39-00-0038 | M8 rings PN18-56R-C: 5191 top stud, 2151 inverter stud, node-A nut |
| C03 at H201 | hole: CHASSIS | 22 AWG green/yellow | ring PN18-6R-C | same ring, rear plate −y bond nut |
| C04, 39-01-2020 in J204 | 1 pack + (after F201), 2 coil return X2 | 22 AWG red, black | 39-00-0038 | contactor leads: red X1 (+), black X2 (−) |
| C05, 39-01-2060 in J206 | 1 pack + (after F201), 3 coil return, 5 AC sense; 2, 4, 6 empty | 22 AWG red, blue, white | 39-00-0038 | relay tabs 86, 85 (DNF18-250FIB-M); white in C10's push-on, tab 30 |
| C06, 39-01-2020 in J207 | 1, 2: dry contact of K1101 | 22 AWG white, brown | 39-00-0038 | XHP-2, SXH-001T-P0.6: CN301 pins 1, 2 (shorted = inverter off) |
| C07, 39-01-2020 in J208 | 1 button, 2 GND | 22 AWG blue, black | 39-00-0038 | PV1F240SS lugs, either way round |
| C08, 39-01-2040 in J205 | 1 LED 5 V, 2 data, 3 GND, 4 GND | 22 AWG red, orange, black, black | 39-00-0038 | LED board J1, same numbers, same plug |
| C09 | no board end | fan's own 26 AWG red, black | – | XHP-3: CN100 pin 1 fan +, pin 2 fan −, pin 3 empty |
| C10 | charger V+ screw, bare | 10 AWG red | – | relay 30, DNF10-250FIB-D, with C05's white |
| C11 | relay 87, DNF10-250FIB-D | 10 AWG red | – | PN10-56R-D on the 2151 charger stud (30 A fuse) |
| C12 | charger V− screw, bare | 10 AWG black | – | PN10-56R-D on node B |
| C13 | inverter red contacts, 2 × Anderson 1327 | 2 × 10 AWG red | 261G2-LPBK | 2 × PN10-56R-D on the 2151 inverter stud (50 A fuse) |
| C14 | inverter black contacts, 2 × 1327G6 | 2 × 10 AWG black | 261G2-LPBK | PN10-56R-D on node B; PN10-8R-L on the negative busbar |
| C15 | lid inlet lugs L, N; earth from the lid splice | 18 AWG black, white, green/yellow | soldered | C13 plug screws L, N, earth |
| C16, VHR-6N on CN500 | 6 L, 4 N, 1 earth; 2, 3, 5 empty ✓ MEAN WELL p. 6 | 18 AWG black, white, green/yellow | SVH-21T-P1.1 | outlet lugs L, N, G, soldered |
| C17 | lid splice TE 35605 | 18 AWG green/yellow | – | front stud, outlet G, inlet earth; body and plate leads |
| Flex in J201 | 1 to 5 CELL4 to CELL0, 6 GND, 7 to 11 NTC1 to NTC5, 12 GND | flex | bare fingers | T1 CELL0 (pack −, rear) to T5 CELL4 (pack +, front) |

**C01 to the shunt pigtail** (pigtail pins from Chris's own probing, `docs/tesla-shunt.md`; ⚠️ its plug isn't a catalogue part, so check with a meter):
| Signal | C01 pin, colour | Pigtail pin |
|---|---|---|
| +5 V | 1 red | 1 |
| PC4, not used | 2 violet | 2 |
| MISO | 3 blue | 3 |
| SCK | 4 yellow | 4 |
| **GND** | **5 black** | **6** |
| **NSS** | **6 white** | **7** |
| **MOSI** | **7 green** | **8** |
| **OC** | **8 grey** | **5** |

Joined number to number, the shunt gives no data; probably no lasting damage ⚠️.

**How pin 1 and mirror views were checked**
- **Mini-Fit header** (Molex 5569, 55690002-SD rev A2), looking in, latch up: pin 1 bottom right, next to the board. **Plug** (5557, SD-5557-003 rev K1), mating face, latch up: pin 1 bottom left. They are mirror images of each other, as they must be, and the footprints match, also LED J1 on the back of its board. `pcb` checked the hole patterns separately: 0.000 mm error; mirrored copies fail by 8 mm or more.
- **Flex:** closes pcb's open item on the contact side. On the cells its copper faces up. The tail runs backwards, turns up and folds forwards over the board (one half turn about y), so the copper faces down onto J201's bottom contacts and the y order doesn't change. Pin 1 is at y +27.25 on both the flex (24.5 centre + 2.75) and the board ✓ (calc). The flex also has "this side faces the board" printed on it.
- **JST XH and VH:** the housings only fit one way round, and JST prints circuit 1. On CN301 the pin order doesn't matter. ⚠️ MEAN WELL's pin 1 position on CN500 is read from its p. 6 drawing; README 17 (g) checks it with a meter.

## 3. Wrong plug, wrong header
**What fits:** a 2-way plug fits J204, J207 and J208 fully and latches. The two 6-way headers take each other's plug. By Molex's drawing a smaller plug can also enter the pin 1 end of a bigger header without latching ⚠️ (try it once with the real parts, unpowered). Upside down is blocked. Reach is from `reach_check.py`: straight line from the fixed far end, with 15 mm margin, so "can't reach" is certain and "reaches" means possible.

| Plug | In | Connects | Result | Can it happen? | Prevention |
|---|---|---|---|---|---|
| **C06 inverter** | J204 coil | pack +, up to 14.6 V behind 5 A, on CN301 pin 1; pin 2 pulled to pack − when the contactor is commanded | **inverter's remote input may die** (no limit published ⚠️) | reaches (139 mm, cable 170) | J207 is on the other long edge from J204; label; then C04 has no home at step 14 |
| **C06** | J206, pin 1 end | pack + on CN301 pin 1, pin 2 open | possible inverter damage ⚠️ | reaches | wrong size, doesn't latch; then C05 has no home |
| C06 | J208, or J202 pin 1 end | up to 5 V on the remote input ⚠️ | unknown, probably nothing; the inverter runs uncontrolled | reaches | same |
| **C07 button** | J204 coil | pressing it puts pack + straight on X2: with the coil commanded on, a short through Q801 and Q802, limited by F201 only | **F201 opens, transistors likely dead** | reaches | C04 is already in J204 |
| C06 and C07 swapped | J208 and J207 | inverter remote on the button input: up to 5 V and pack − on its pins, through 1 kΩ. The button only bridges a relay contact that no longer goes anywhere ✓ board file | the button does nothing, and the BMS can't switch the inverter off (it runs whenever the bus is live). It may also look like a held button; either input may be stressed ⚠️ | reaches (65 mm) | white and brown: INVERTER; blue and black: BUTTON |
| C07 | J206, J203, J205, J207, J202 | button across empty pins, 5 V, or the relay contact | nothing, or the board resets | headers already filled | order |
| C04 coil | J207 | coil across an open contact | contactor never closes | J207 already filled | order |
| C04 | J208 | coil looks like a held button | contactor never closes, board may switch off | reaches | C07 then has no home |
| C04 | J205 or J202, pin 1 end | 5 V on the 12 V coil, about 1.6 A for a 3 Ω pick-up coil (calc) | probably stays open: pick-up is 8 V max, so a close isn't excluded ⚠️ | headers already filled | order |
| **C05 relay** | J202, pin 1 end | charger output, 14.2 V, on NSS | **U701 dead, no shunt reading** | reaches, but C01 is in | C01 first |
| C05 | J203 | all three wires on empty pins | relay never closes | **can't reach** (231 mm, cable 140) | – |
| C02 power | J206 | all three wires on empty pins | board stays off | **can't reach** (red 197 mm, cable 162) | – |
| C02 | J202, pin 1 end | LOAD+ on GND, pack − on MOSI | damage if the DC output is live | **can't reach** (red 208 mm) | – |
| C08 LED | J203, pin 1 end | nothing | LEDs dark | reaches | order |
| C08 | J206 or J202, pin 1 end | pack + on the LED 5 V; or LEDs on the unprotected 5 V rail | LEDs at risk | **can't reach** once the LED end is in (258 and 237 mm, cable 160) | LED end first |
| C08 | turned end for end | same pins | nothing | yes | none needed |
| C01 shunt | any other | 8-way | doesn't fit | no | – |
| Flex | upside down | fingers face away from the contacts | no cell readings, contactor stays open (self-test) | yes | printed side to the board |
| Flex | shifted or skewed one pin | neighbouring cells or sensors shorted or swapped: up to 0.1 A on the board side, one cell's fault current on the flex | BMS chip damage possible, or a flex fuse neck opens ⚠️ | only if forced past the slot walls | level before the lever closes; J201 last |

## 4. Wrong ring, tab, contact or lug
| What | Connects | Result | Can it happen? | Prevention |
|---|---|---|---|---|
| **C02 red and orange rings swapped** | pack + reaches the inverter side through the board: F202, R911 (10 Ω, 5 W), two transistor body diodes, F201 | contactor open: up to 1.3 A and **16 W in a 5 W resistor, and the transistor diodes are rated 0.8 A. F202 (2 A) doesn't open. The board can overheat: burn or fire risk.** That lasts only while something loads the inverter side; with no load it falls within about 0.2 s, but that side stays live. The inverter bus is live though the pack looks off (calc) | **yes:** both rings are M8 and both wires reach (72 and 52 mm, cables 162 and 150) | **meter reading 1;** colour; ring tag |
| **C02 black on the 5191 stud** | pack + to pack − through C02's black wire, the board's ground and C01's thin black wire; only the 250 A main fuse limits it | **fire:** the wires burn before that fuse is sure to open; about 200 to 300 A (reviewer's estimate ⚠️) | **yes** (72 mm, cable 380) | meter reading 1; the black ring goes on node A at step 7 |
| C02 black on the 2151 inverter stud | LOAD+ on board ground | precharge should fail; if the contactor closes, a thin wire may burn before the 50 A fuse opens ⚠️ | yes | meter reading 1 |
| C02 red or orange on node A | – | – | **can't reach** (231 mm, cables 162 and 150) | – |
| C02 black on node B, not node A | board ground on the load side of the shunt | shunt still reads right to within the board's own current | yes | none needed |
| C04 to the contactor leads, reversed | −14.6 V on the coil | no damage: 16 V reverse allowed ✓ Sensata; may not close | yes | red to red |
| **C05 blue on relay 30 or 87** | charger or pack + on the coil transistors Q1001, Q1002 | **transistors dead when the relay is commanded** (0.47 A parts); charger current 20 A, or pack current behind the 30 A fuse | yes: all four tabs are 6.3 mm | meter reading 2 |
| C05 red and blue swapped | coil reversed | nothing: this relay has no coil diode ✓ TE | yes | none needed |
| C10 and C11 swapped (30 and 87) | same contact, other way round; the white sense wire moves with C10 | nothing | yes | none needed |
| **C10 and C12 swapped at the charger** | charger backwards on the pack through the relay | the relay should stay open, because the sense wire reads no charger; if it closes, the 30 A fuse and the charger's internal fuse open ✓ MEAN WELL, charger dead | yes | red in V+, black in V−; charger reads +14.2 V on C10 before C11 goes on |
| **C13 and C14 swapped at the inverter** | inverter backwards | internal fuse opens ✓ MEAN WELL "by internal fuse open"; inverter dead, or 50 A fuse opens first | yes: red and black contacts are the same shape | red to red, black to black; both rings of one colour on one bar |
| **One red and one black Powerpole swapped,** or a C13 ring on node B | short through the inverter's joined contacts | 50 A fuse or the inverter's fuses open, inverter dead | yes | meter reading 3; colour |
| **C11 or C13 on the 5191 stud** | bypasses the contactor and the small fuse | **the BMS can't switch it off, and only 250 A protects a 10 AWG wire: fire if that wire is ever damaged** | yes | only the main fuse, the strap and C02's thin red ring go on the 5191 |
| C12 or C14 on node A | bypasses the shunt | that current isn't measured, so no overcurrent trip for it | yes | node A takes only C02's thin black ring |
| C11 on the inverter stud, C13 on the charger stud | charger lead behind 50 A; inverter behind 30 A | 30 A fuse opens at full inverter load, about 41 A | yes, both M8 | inner stud = two rings, outer = one |
| C06 XHP-2 pushed into CN100 | inverter's 12 V fan supply on the K1101 contact | fan output shorted when the contact closes ⚠️ | different width, must be forced | C09 in CN100 first |
| C09 in CN301 | 3-way in a 2-way | doesn't fit | no | – |
| **C15 or C16: L and earth swapped** | 120 V on the pack's metal case | **electric shock** | yes, at solder and screw joints | README 17 (g) and (h), before the wall cord ever goes in |
| C15 or C16: L and N swapped | live and neutral reversed | works, but the live side is on the wrong blade | yes | 17 (g) |
| **C16 forced into CN500 backwards** | 120 V on the inverter's case and the pack | **electric shock** | ribs and lock block it; forcing it ⚠️ | README 17 (j): inverter case to front stud 0.1 Ω or less |
| C03, C17 rings on each other's nuts | all chassis | earth still made | yes | – |

## 5. What this doesn't cover
- Whether small Mini-Fit plugs really enter bigger headers, C06's grip on CN100, and CN301's voltage limit: not published or not tried.
- C01 as built: its wires at the shunt end were not metered in this check. Bring-up step 19 tests it on a 5 V supply.
- The contactor coil's exact resistance through its electronics, so no meter reading is given for C04.
- USB-C (J601): standard part, bench use only.

## 6. Recheck
A fresh reviewer (Opus) got only the source files, not these conclusions or pcb's.
- **Agrees:** every pin of C02 to C17, both boards and the flex; the pin 1 and mirror views; which cables can't reach which headers.
- **Added by the review:** C01's different numbering at the shunt pigtail; the black C02 ring on the 5191 stud as the fire case (the draft wrongly treated it as unlikely); one red and one black Powerpole swapped; rings that bypass the contactor or the shunt; C16 forced in backwards; C06 and C07 swapped.
- **Disagreed, settled from the board file:** the review called swapped red and orange C02 rings harmless because Q901 and Q902 are "back to back". They aren't: both face the same way (source to pack +, drain to LOAD+), so their body diodes conduct from LOAD+ to pack +. pcb confirmed it from the netlist (24 Dec). The row stays as a fire risk.
- **Wording only:** the sheets call C02's B+ and LOAD+ "unfused". They sit behind the 250 A and 50 A fuses, which don't protect 18 AWG wire, so the length limits stay.

## Sources
`make_sheets.py` rev AH; `bms/hw/bms.kicad_pcb`, `led/revc/led.kicad_pcb`, `flex/flex.kicad_pcb`; pcb's `bms/design/connector-pinout-check.md` (24 Dec); `cad/harness17_paths.json`; Molex 55690002-SD rev A2 and SD-5557-003 rev K1; Hirose FH12 catalogue; JST eXH and eVH; MEAN WELL NTS-400P-SPEC 2026-03-26 p. 6 and NPB-360-SPEC; Sensata GV14; TE V23134 sheet.

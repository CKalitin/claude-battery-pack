# Interfaces review: boards, cables, bought devices, metalwork (24 Dec 2026)

## 1. Verdict
**Nothing still to be ordered fails to mate with the three ordered boards, but don't order C02 yet (the LOAD+ length is stale), and add the bench bring-up parts and steps. 0 BLOCKER, 3 MAJOR, 9 MINOR.**

Sources read by me: the three `.kicad_pcb` files (own parser), `make_sheets.py` rev AG, `harness17.py`, `harness17_paths.json` (05:52), built STLs, MEAN WELL NTS-400P-SPEC 2026-03-26 and NPB-360-SPEC 2026-07-06, Sensata GV14, TE V23134 Rev 0217, JST XH and VH catalogues. Rows marked "maker-rules.md" use the lane's transcription of the maker's drawing; I did not reopen that drawing.

## 2. Findings

### MAJOR 1. C02 LOAD+ (pin 4, 120 mm) is set for the old fuse stud. CONFIRMED stale, shortfall PLAUSIBLE
- **Where:** `make_sheets.py` C02 pin 4 (120 -0/+5, "RELEASED"); `cad/bay17.py:34`; `cad/harness17.py` w_h2_load_a.
- **Evidence:** the inverter stud is now at x 45.2 (was 71.4). The stored route (71.1 mm) still starts at the old stud. It also ends at x 85.8, but the board has LOAD+ (J203 pin 4) at x 94.2 (MINOR 1).
  - Straight line from stud centre to housing: 46.6 mm in the old model, 66.1 mm with the real stud and pin.
  - 120 mm leaves 87 mm of wire between the housing exit and the ring barrel. The new path needs at least about 74 mm in free air at 6 mm bend radius (my estimate, no obstacles). It must also stay out of the charger fuse's lift-out space (x 59.9 to 82.9, y -60.9 to -33.1). The old route was 1.5 times its straight line, so about 90 to 100 mm is likely.
- **Fix:** correct the pin position, route the lead, then set the length. 150 -0/+5 is a sensible target: 155 - 14.3 - 15.0 + 31 mm of board copper = 157 mm, under the 178 mm unfused limit. Don't accept a vendor price as an order for C02 at 120.
- The harness agent recorded the stud move at 07:21 today (commit 08b913ea). The pin error is not in that note. The sheet still says RELEASED, and C02 is not in `VOID`.

### MAJOR 2. The build steps never bring the board up on the bench, and no cart holds the parts for it. CONFIRMED
- **Where:** `versions/v17-option-d/README.md` steps 1 to 18 (no mention of flashing, OTP or `bringup.md`); `lanes/pcb/bms/design/bringup.md` steps 0 to 21; DigiKey cart list, `docs/hardware-bom.md:47`.
- **Evidence:** the README puts the board on deck 2 at step 9. The contactor can't close before the one-time (OTP) settings are written. `bringup-fw.md` rules 4 and 5 refuse that write unless a 4 x 1 kohm cell simulator is on J1, so it can't be done with the real cells plugged in.
  - The DigiKey cart is 24 lines. None is a flat cable, a breakout, a simulator resistor or a test load.
- **Fix:** add one README step before step 9: "bringup.md steps 0 to 21 pass, OTP written". Add to the DigiKey order:
  - a 12-way 0.5 mm flat cable (0.3 mm thick at the ends) and a breakout for it. J201 has its contacts on the bottom: check which side the cable's contacts face;
  - 4 x 1 kohm, 5 x 10 kohm;
  - 12 ohm 20 W, and 91 ohm of 3 W or more (2.3 W at 14.6 V).
  - C02, C04 and C05 can serve as the J3, J4 and J6 test leads, so no extra Mini-Fit plugs are needed. They must arrive before the bench test.
- Also needed: a current-limited supply, an oscilloscope, and a USB-C data cable. I found no record of whether Chris has them.

### MAJOR 3. The README plugs the live cell flex in before the board has its ground. Order conflict CONFIRMED, damage PLAUSIBLE
- **Where:** README step 11 (J1 plugged), step 14 (J2 to J8), step 15 (Z-strap, which makes B+ live). Against `bringup.md` step 22 ("J203 plugged before J201") and `parts/bq76952.md:102` ("with J3's ground lifted and J1 plugged, VC pins go below VSS").
- **Evidence:** flex pin 6 and pin 12 (GND) go only to the thermistor returns. CELL0 reaches board ground only through 100 ohm. So between steps 11 and 14 the monitor chip sees cell voltages with no proper ground and no B+.
- **Fix (no new part):** at step 11 lay the tail down but leave it unplugged, with Kapton over its live fingers. Plug J1 last, after step 15. J1 stays reachable from above: nothing in the model stands over it before the lid.

### Already being fixed: the flex's five thermistors were missing from the DigiKey cart
The flex comes bare. TH1 to TH5 (Murata NCU18XH103F6SRB) are not in the 24 lines. main-battery posted this on MB-28 at 00:21 on 24 Dec and is remaking the cart. pcb's guide says buy 10, and to leave F1 to F5 empty. CONFIRMED.

### MINOR
1. **The CAD has two pin pairs swapped.** J203: LOAD+ is drawn at x 85.8 and GND at x 94.2; the board is the other way round. J206: pin 3 (relay 85) is drawn at x -63.0 and pin 5 (AC sense) at x -58.8; also the other way round. The cable sheets use the right pin numbers. `harness17.py` uses 1-4, 2-5, 3-6 columns, so pin 4 sits above pin 1. Only LOAD+ is short enough to care. CONFIRMED.
2. **`docs/harness-pinouts/` is out of date.** It says Mini-Fit rows are 1, 3, 5 and 2, 4, 6. Molex numbers them 1, 2, 3 and 4, 5, 6. It also still shows the C05 piggyback, C16 WAGOs and single-contact C13 and C14. A builder using it would mis-pin J3 and J6. Delete it, or point to the sheets. CONFIRMED.
3. **C05 must arrive before deck 1 can be finished.** Its white sense wire is crimped into C10's push-on, and C10 goes into the charger at README step 2. C05 is a vendor cable with no price yet. README step 9a still says "H5's piggyback at 14". Fix the text and plan for the wait. CONFIRMED.
4. **The inverter fan is bought twice.** The DigiKey cart has CFM-8015CF-130-301 x 1, and the C09 vendor also buys one. Delete one, or send Chris's to the vendor. CONFIRMED.
5. **C17 front-body earth lead (110 mm) has about 0.4 mm of slack on its drawn route, not 9.** Route 84.4 mm + 10.3 + 14.9 mm to the two hole centres = 109.6 mm. The taut route is only 50.8 mm, so it still reaches, with a smaller loop. Cut 120 if the drawn loop matters. CONFIRMED.
6. **J4, J7 and J8 take the same 2-way plug.** On length, C06 (CN301) can reach J8, and C07 (button) can reach J4 and J7. J4 carries B+. Check each label before plugging; no part needed. PLAUSIBLE.
7. **C16 sheet still says its earth wire "may be deleted".** Chris's reading (about 6 Mohm to DC) settled that it stays. Already on the harness to-do list. CONFIRMED.
8. **C10's push-on holds 10 AWG and 22 AWG together,** a pair Panduit doesn't list. The sample pull tests on the buy list (356 N and 36 N) are the right gate; do them before cutting C10. CONFIRMED, already flagged.
9. **CN500 is plugged at step 9 and again at step 17(f).** Either works: the plug is clear of the BMS board except for 0.35 mm at the board's edge. Pick one. CONFIRMED.

## 3. Pin by pin
World x is the pack's x in mm. "Board" is from the netlist.

| Cable | Pin | Board net (pad x) | Far end | Maker's pinout | Result |
|---|---|---|---|---|---|
| C01 J202 | 1, 3, 4, 5 | +5V, MISO, SCK, GND | shunt VDD, MISO, SCK, VSS | `docs/tesla-shunt.md` | PASS |
| C01 J202 | 2, 6, 7, 8 | open, NSS, MOSI, OC | PIN8, NSS, MOSI, PIN7 | same | PASS |
| C02 J203 | 2 | B+ through F201 5 A (90.0) | 5191 strap-top stud | M8 | PASS |
| C02 J203 | 4 | LOAD+ through F202 2 A (94.2) | 2151 inverter stud | M8 | pins PASS, length FAIL |
| C02 J203 | 6 | GND (85.8) | node A | M8 | PASS |
| C03 H201 | hole | CHASSIS, plated 3.2 | rear plate earth nut | M3 | PASS |
| C04 J204 | 1 / 2 | +BATT / GV14_X2 | GV14 red X1+ / black X2- | Sensata GV14 | PASS |
| C05 J206 | 1 / 3 | +BATT / CHG_RLY_X | relay 86 / 85 | TE: 85, 86 coil, no built-in diode on this part | PASS |
| C05 J206 | 5 | AC_SENSE | relay 30 | TE: 30, 87 contact | PASS |
| C06 J207 | 1 / 2 | INV_CN301_A / B | CN301 1 / 2 | dry contact, open = on, short = off | PASS |
| C07 J208 | 1 / 2 | BTN_IN / GND | button lugs | no polarity | PASS |
| C08 J205 | 1, 2, 3, 4 | 5V, DATA, GND, GND | LED J1 1, 2, 3, 4 (same nets) | netlist, bottom-side part checked for mirroring | PASS |
| C09 | red / black | none | CN100 1 / 2, pin 3 empty | 1 +V, 2 -V, 3 PWM; 0.4 A max, fan 0.26 A | PASS |
| C10 | V+ | none | relay 30 | NPB-360 TB: +V left, -V right seen from outside; with the charger upright, +V is at +y, as in the CAD | PASS |
| C11 | 87 | none | 2151 charger stud | TE | PASS |
| C12 | V- | none | node B | as C10 | PASS |
| C13 | 2 red | none | 2151 inverter stud | TB1 red = +V, 2 contacts | PASS (two-wire version) |
| C14 | 2 black | none | node B and - rail screw | TB1 black = -V, 2 contacts | PASS (two-wire version) |
| C15 | L, N, PE | none | charger C13 L, N, PE | IEC | PASS |
| C16 | 6 / 4 / 1 | none | outlet L / N / G | CN500: 1 FG, 4 N, 6 L; 2, 3, 5 NC | PASS |
| C17 | PE leads | none | lid stud, inlet, outlet, walls | none | PASS |
| Flex J1 to J201 | 1 to 5 | CELL4, 3, 2, 1, 0 | taps T5 to T1 | same nets, pin 1 at y 27.25 on both | PASS |
| Flex J1 to J201 | 6, 7 to 11, 12 | GND, NTC1 to 5, GND | TH1 to 5 | contacts face up at the cells and down at J201 after the U-turn; J201 is bottom contact | PASS |
| Coax | U.FL | (19.6, 11.3) | RP-SMA jack on the lid | none | PASS |

## 4. Contacts, wire and tools
| Contact | Wire and OD | Maker's range | Result |
|---|---|---|---|
| Molex 39-00-0038 tin, housings 39-01-2020/2040/2060 | 18 AWG 2.82; 22 AWG 1.57 | 18 to 24 AWG, 1.3 to 3.1 mm, 9 A (maker-rules.md) | PASS; tin on tin; latch faces up. Molex's hand tool covers only 1.70 to 2.30 mm for class 2, so the vendor needs an applicator |
| JST SXH-001T-P0.6, XHP-2 / XHP-3 | 22 AWG 1.57; 26 AWG 1.2 to 1.4 | 28 to 22 AWG, 0.9 to 1.9 mm (JST), 3 A at 22 AWG | PASS; vendor crimps |
| JST SVH-21T-P1.1, VHR-6N | 18 AWG 2.82 | 22 to 18 AWG, 1.7 to 3.0 mm (JST) | PASS at 4 A |
| Anderson 261G2-LPBK, 1327 / 1327G6 | 10 AWG 3.68 | max 4.45 mm, 45 A (maker-rules.md) | PASS; two contacts per pole; 7 on the list for 4 needed; crimper on the list. No positive latch: tie the leads |
| Panduit PN10-56R-D | 10 AWG 3.68 | 12 to 10 AWG, 3.05 to 5.72 mm (maker-rules.md) | PASS; 9 for 5 needed. Chris's crimper isn't Panduit-listed: pull a sample |
| Panduit PN10-8R-L | 10 AWG 3.68 | 12 to 10 AWG | PASS on wire size; insulation range NOT CHECKED |
| Panduit DNF10-250FIB-D | 10 AWG, plus 22 AWG on C10 | 12 to 10 AWG, 6.3 x 0.8 tab, max 6.0 mm (maker-rules.md) | PASS for C11; C10 is MINOR 8. Panduit gives no current rating (20 A here) |
| Panduit DNF18-250FIB-M | 22 AWG 1.57 | 22 to 18 AWG, max 3.6 mm (maker-rules.md) | PASS |
| Panduit PN18-56R-C, PN18-6R-C | 18 AWG 2.82; bought wires 1.6 and 2.72 | 22 to 18 AWG, entry 4.1 mm (maker-rules.md) | PASS |
| Panduit P18-8R-C (bare) | 18 AWG | 22 to 18 AWG | PASS; needs the CT-200 on the tool list |
| TE 35605 | 4 x 18 AWG = 6,496 CMA, bundle 6.8 mm | 5,180 to 13,100 CMA, 4.32 to 7.62 mm (maker-rules.md) | PASS |
| Panduit FSD82-12-C ferrule | 10 AWG 3.68 | 10 AWG, max 6.1 mm, 12 mm pin (maker-rules.md) | PASS; fit in the charger's block unproven, no MEAN WELL figure: test on arrival |

## 5. Lengths
Ends = distance from the route's ends to the sheet's datum (Mini-Fit 17.6 mm, M8 ring 15 mm; others my reading of the parts, within about 3 mm). Slack = cut - route - ends. The project's own minimum is 10 mm.

| Lead | Route mm | Ends mm | Cut mm | Slack mm | Result |
|---|---|---|---|---|---|
| C02 B+ | 112.5 | 32.6 | 162 | 16.9 | PASS |
| C02 LOAD+ | stale | 32.6 | 120 | unknown | FAIL (MAJOR 1) |
| C02 GND | 286.7 | 32.6 | 340 | 20.7 | PASS |
| C03 | 92.7 | 22 | 140 | 25.3 | PASS |
| C04 to the splice | 80 | 27.1 | 130 | 22.9 | PASS |
| C05 pins 1 / 3 / 5 | 85.1 / 108.7 / 107.0 | 39.7 / 39.7 / 29.6 | 140 / 170 / 150 | 15 / 22 / 13 | PASS; the pin 3 and 5 swap moves these by about 4 |
| C06 (void) | 123.1 | 29.1 | 170 | 17.8 | old length would still fit |
| C07 | 92.9 | 22.6 | 300 | 184 | PASS, extra is for lifting the lid |
| C08 | 103.2 | 35.2 | 160 | 21.6 | PASS |
| C09 (void) | 83.8 | 9.8 | 110 | 16.4 | old length would still fit |
| C10 | 81.0 | 47 | 140 | 12 | PASS; on hold by harness |
| C15 L, N | 117.0 | 30 | 320 | 173 | PASS, lid loop |
| C16 (void) | 82 to 90 | 17 | 270 | 13 after the 150 loop (longest wire) | old length would still fit |
| C17 chassis / outlet / inlet | 120 / 67.3 / 28.5 | 29 / 20 / 20 | 310 / 120 / 80 | 161 / 33 / 32 | PASS |
| C17 front / rear -y / rear +y | 84.4 / 66.0 / 68.8 | 25.2 / 22 / 22 | 110 / 120 / 120 | 0.4 / 32 / 29 | front: MINOR 5 |
| C11 to C14 | in flux | | | | NOT CHECKED, as briefed |

**Bends** (my reading of the stored centre lines): 10 AWG 13.3 mm = 3.0 x OD. Earth leads 10.0 mm or more = 3.5 x OD. Coax 8.0 mm against the README's 7.5. B+ 5.6 mm = 2.0 x the real 2.82 mm OD and C02 GND 5.2 mm = 1.8 x: below the project's 3 x OD, because the CAD draws these leads 1.96 mm thick. They are flexible 18 AWG leads, so shape them wider by hand.

## 6. Mounting, room and signals
| Item | My number | Requirement | Result |
|---|---|---|---|
| BMS holes | (-100, -16.5), (105, 7), (-100, 40), (105, 40), 3.2 mm | the same four posts in `tower17.py:1030` | PASS |
| LED board holes | y +/-46.69, z 102.25 and 164.5 | standoffs in the STL | PASS |
| Flex taps | 0.52 and 0.35 mm off the busbar taps | accepted by Chris | PASS |
| J202 to J208 centres | match the CAD within 0.1 mm | same | PASS (pins inside J203, J206: MINOR 1) |
| Tallest part to the lid | Mini-Fit top 336.7, lid 337.7: 1.0 mm; R911 5.3; fuses 6.1 | no contact | PASS |
| Board underside to the inverter cover | 321.3 - 0.7 - 313.3 = 7.3 mm | 7 mm | PASS only if every tail is cut to 0.7 mm |
| J203 to J205 plugs | 1.2 mm between housings | finger room | PASS, tight |
| Plug room | -y side open to y -82; +y side 23 mm past the plugs | plug travel about 10 mm | PASS |
| USB | edge y 45, wall about y 85, top of wall z 324.4 | plug and cable | PASS with the lid off, about 40 mm |
| U.FL | ESP32 end at (19.6, 11.3), open above | press from above | PASS before the lid |
| Cell tap order | T1 pack- to T5 pack+ | J201 pins 5 to 1 | PASS |
| Thermistors | TH1 to TH5, each to GND | NTC1 to NTC5 | PASS |
| Button | pulls the wake input to GND | BQ76952 TS2 wake | PASS |
| Coil flyback | GV14 has its own suppressor, no external diode; relay clamp is in the board's FETs | Sensata, TE | PASS |
| Inverter remote | latching contact, open = inverter on | MEAN WELL | PASS; the state on arrival is unknown until firmware sets it |
| Shunt sense sign | none | bringup.md step 19 measures it | NOT CHECKED, a bench step |
| C16 earth | FG to the outlet G lug and the lid stud | Chris's reading, about 6 Mohm to DC | PASS |
| Firmware | a bring-up console build is specified in `lanes/firmware/fw/spec` | must flash and write OTP | NOT CHECKED: its status file says the current build has never run on hardware |
| Button data sheet (PV1F240SS) | none | lug layout | NOT CHECKED: maker's PDF didn't load; maker-rules.md reads 2.80 x 0.50 lugs |
| Terminal block (DT-66-B11W-02) | none | wire range | NOT CHECKED: MEAN WELL names only the block, 300 V 40 A |

**Board files:** LED rechecked on the ordered file, `lanes/pcb/led/revc/led.kicad_pcb`: J1 pins and position and the four holes equal rev B, so every LED row stands. Flex is `flex.kicad_pcb`; NextPCB's 7.35 mm ring pads are not in it and don't affect these checks (screw head 5.7 mm). BMS is `bms.kicad_pcb` rev C1; pcb infers that this is the file ordered. **Carts:** only the DigiKey line list was checked, not MB-30, MB-31 or MB-32.

`docs/reviews/` was searched after the findings were written, by keyword only. None of the three MAJORs is settled there.

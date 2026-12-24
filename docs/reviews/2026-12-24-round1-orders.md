# Order completeness review, v17 option D (24 Dec 2026)

## 1. Verdict
**FAIL: paying the five open carts would not give Chris a buildable pack.** The charger, contactor, both fuse blocks, relay, SB175 housing and other main parts are in no cart, and I found no record that they were bought. The cables are not ordered. The carts themselves are nearly right: two lines are short (inverter screws and spacers), and three McMaster parts are missing.

"No purchase record" means I searched the repo, the MB, PCB, OP, PACK and FW issues, and `~/private-info/battery/`. I did not search Chris's mail or ask him. If he bought a part privately, that line closes.

## 2. Findings

### BLOCKER 1. Main purchased parts have no order, cart or issue. PLAUSIBLE (absence of a record)
| Part | `docs/bom.md` line | Needed |
|---|---|---|
| MEAN WELL NPB-360-12TB charger | P2 | 1 |
| Gigavac GV141BAX contactor | P6 | 1 |
| Blue Sea 5191 fuse block | P7 | 1 |
| Blue Sea 2151 dual fuse block | P8 | 1 |
| TE V23134-B1052-C642 relay | P10 | 1 |
| Anderson SB175 housing 940 (the DigiKey cart has only its two 180BBS contacts) | P11 | 1 |
| Qualtek 738W-X2/35 outlet (the home-build list says "main parts list"; no cart has it) | P13 | 1 |
| Wall cord, NEMA 5-15P to C13 (no part number chosen) | P15 | 1 |
| Antenna PRO-EX-348, cable CSI-RGFB-300-UFFR, Keystone 7687 washers | P16 | 1, 1, 2 |
| M6 316 rod: 4 pieces of 326.3 mm = 1,305 mm, so a 2 m length | P19 | 1 |
| Black film strip for the rear plate (not chosen) | P23 | 1 |

- **Fix:** Chris confirms which he has. Then one "remaining parts" issue. The 940 housing, outlet, antenna set and contactor were all listed at DigiKey, so they can join the MB-28 cart, which is being rebuilt now.
- Without the rod the cells can't be clamped (README step 0c).

### BLOCKER 2. No cable is ordered. CONFIRMED
- **Vendor set (PCB-30):** C02, C04 to C09, C16. Quotes only. C06, C09 and C16 lengths are void.
- **Home-build list:** 20 lines, about CAD 240 of parts and CAD 180 of tools, on hold, in no cart. C13 and C14 lengths are void. It also holds the mains inlet (0 in stock on 18 Dec), the C13 plug and every earth ring.
- **Fix:** finish the CAD run, set the five lengths, then release both. The home-build connectors, rings and housings don't depend on length, so they could go in the MB-28 rebuild now; only the wire footage waits.

### MAJOR 1. Inverter screws: 5 M3 × 8 needed, 2 in the cart. CONFIRMED
- **Evidence:** `screws_inv.stl` has 4 screws, 10.0 mm overall with a 2.0 mm head, so M3 × 8 (`cad/tower17.py:1139`). H201 takes 1 more. MB-32 has Bolt Depot #7219 × 2.
- `docs/hardware-bom.md` D10 still lists these four as M3 × 5. An M3 × 5 fails: 1.6 mm board plus 3.0 mm spacer leaves 0.4 mm in the G10.
- **Fix:** #7219 from 2 to 8. M3 × 5 (#18787) then needs 8, not 12; the cart's 18 can drop to 11.

### MAJOR 2. 3 mm nylon spacers: 8 needed, 5 in the cart. CONFIRMED
- **Evidence:** `spacers_inv.stl` 4 (OD 6.0 × 3.0) and `panel_spacers.stl` 4 (3.0 long). MB-28 has Bivar 9908-3MM × 5, bought for the LED board only.
- **Fix:** 9908-3MM from 5 to 10. It is 4.75 mm OD against 6.0 modelled; the inverter seat on that smaller face is ⚠️ not checked.

### MAJOR 3. Three McMaster parts are missing from MB-30. CONFIRMED
- 95495K24 side bumpers (4 needed), 95495K65 charger bumpers (2), 8507K43 edge trim (4 × 12 mm). README steps 0, 2 and 4. `docs/bom.md` P20 to P22 say "not ordered".
- **Fix:** add 1 pack, 1 pack and 10 ft before paying: about USD 25.37. A second McMaster order would cost about USD 22.64 in shipping again.

### MAJOR 4. The M3 × 4 earth screws (S14) are in no cart. CONFIRMED
- 4 needed at README steps 0 and 0b, the first assembly steps. `hardware-bom.md` lists RobotShop, "not built". No issue asks Chris to buy them.
- **Fix:** find an ISO 7380 M3 × 4 A2 at a vendor already in use, or open the RobotShop order.

### MAJOR 5. Tools the steps require are in no cart or issue to buy. CONFIRMED (Chris may own some)
| Tool | Used for |
|---|---|
| Torque driver 0.1 to 0.6 N·m (Wiha 36850), holder, 2.0 mm bit | earth screws 0.4 N·m, H201 0.5 N·m |
| Torque driver 0.8 to 5.0 N·m (Wiha 28418, CAD 255.63) | rods, cell nuts 4 N·m, earth studs 1.6 N·m |
| Torque wrench covering 4 to 10 N·m, with 10, 13, 16 and 17 mm sockets or equivalents | 7.5, 8 and 8.47 N·m joints |
| 7 mm deep socket and adaptor (Wera) | earth stud nuts |
| M3 tap, spare M3 tap, wrench | 3 busbar holes and 4 deck-2 holes |
| 500 V insulation tester; ≥ 10 A source for the bond test | mains tests, steps 16 and 17 |
| Powerpole, 6 mm² ferrule and bare-ring crimpers | C10, C12, C13, C14, C17 (on the held list) |
- **Fix:** one tool issue, after asking Chris what he has. The MB-52 thread lists four of these, but it is not an order.

### MAJOR 6. Consumables with no order. CONFIRMED
- Loctite 243 (C2), Ox-Gard (C7), 5-minute epoxy (C8), isopropyl and Scotch-Brite (C9), cutting fluid.
- **Loctite 222** (README step 17e, antenna nut) is on no list at all.
- **Fix:** one local and Amazon.ca list. Consider deleting the Loctite 222 by using the 243 already needed; ⚠️ check the jack maker's rule first.

### Already being fixed by main-battery
- The 5 flex temperature sensors (Murata NCU18XH103F6SRB) were missing from MB-28; found in MB-28 #16. `lanes/pcb/flex/hand/README.md` says buy 10. Don't pay the vf79c82w link.

### MAJOR 7. More things needed at the bench that no cart holds. CONFIRMED (Chris may own some)
Added after pcb's and harness's reports; I checked each against the files.
- **Boards:** I compared both hand-fit files (`bms-loose.csv`, `led-hand-fit.csv`) and the unfitted relay K1101 with MB-28. Every part is in the cart; I found no further board part missing beyond those pcb reported.
- **SB175 mating plug:** a second 940 housing, wire contacts and cable. README line 143 has Chris wire it, but no list has it. The pack can be built without it, but can't deliver DC to a load. ⚠️ Chris may have a cable.
- **Bring-up tests** (`bms/design/bringup.md`): current-limited supply, multimeter, oscilloscope, USB-C data cable, 4 x 1 k, 5 x 10 k, 12 ohm 20 W and 91 ohm resistors, a 4.7 mF capacitor (step 14), 2.2 M resistors (step 20) and a 1 A LED load (step 18).
- **Inverter heat test** (README step 17b): 400 W resistive load and a thermocouple.
- **Hand-soldering:** iron, solder, flux, flush cutters, 0.7 mm tail gauge, hot air (K1101 is hot air only), RTV for R_BLEED.
- **Fix:** one bench list for Chris to tick off. Only what he lacks gets bought.

### MINOR
1. **Fan bought twice:** 1 in MB-28, and the C09 vendor "buys it" (`cables/bom.csv`). Delete one: CAD 14.76. CONFIRMED.
2. **#4793 × 2 in MB-32** matches no live BOM row; probably left from D13, dropped 19 Dec. Remove. PLAUSIBLE.
3. **SB175 lock nuts:** a search summary of Anderson's datasheet says 180BBS includes lock nuts. If so, #2554 × 4 is spare. Keep it. PLAUSIBLE.
4. **No spare parking screws:** M4 × 40, need 4, cart 4. They are reusable build tools. CONFIRMED.
5. **#6620 (M4 × 6):** need 15, cart 16; the BOM says buy 17. One spare is thin. CONFIRMED.
6. **Stale text:** README step 0 names Wiha 26463 and 27526, but `hardware-bom.md` T3 says 28418 and that 26463 is wrong. F1 to F3 rows still show "buy 1". CONFIRMED.
7. **MB-31 has 17 old lines** that Chris must delete by hand. Paying without that adds USD 1,464.15 (my sum of the table in #28). CONFIRMED from the issue text.

## 3. Final order table
| Vendor | Issue | Item | Needed | Ordered or in cart | Status |
|---|---|---|---|---|---|
| Docan | MB-5 | EVE LF105 cells, with nuts | 8 cells, 16 nuts | 8 cells, 16 nuts on invoice | In hand (measured by Chris) |
| TRC | MB-6 | NTS-400P-112 inverter | 1 | 1 | In hand (tested by Chris) |
| Owned | none | Tesla shunt and its harness (C01) | 1 | 1 | In hand |
| PCBWay | PCB-22 | BMS board, assembled | 1 | 5 | Paid; ships about 8 Jan |
| NextPCB | PCB-22 | LED board, assembled | 1 | 5 | Paid; estimate 28 Dec |
| NextPCB | PCB-22 | Flex, bare | 1 | 5 (from an earlier cart note) | Paid; estimate 28 Dec |
| Fisheries | MB-29 | Fuses 250, 50, 30 A | 1 each | 1 each | Ordered 4 Dec; no delivery record seen |
| DigiKey | MB-28 | 24 lines, CAD 287.57 | see findings | 9908-3MM short by 3; sensors missing | **Don't pay; cart being rebuilt** |
| McMaster | MB-30 | 8 lines, USD 69.69 | 11 lines | 8 | **Add 3 lines, then pay** |
| Bolt Depot | MB-32 | 34 lines, about USD 85.80 | see findings | #7219 short by 3 | **Change #7219 to 8, then pay** |
| SendCutSend | MB-31 | 22 lines, USD 1,875.01 | 22 | 22 | Count complete; pay only after the cut-part review, with old lines removed |
| Cable vendor | PCB-30 | C02, C04 to C09, C16 | 1 set | 0 | Quotes only; 3 lengths void |
| DigiKey | MB-44 | Home-build cable parts, 20 lines | 1 set | 0 | On hold |
| Various | none | BLOCKER 1 parts | 11 rows | 0 | **No source found** |
| RobotShop | none | M3 × 4 screws | 4 | 0 | **No cart** |
| Tools, consumables, bench items | none | MAJOR 5, 6 and 7 | see above | 0 | **No cart** |

### Harness agent's five points, verified
| Point | My check | Result |
|---|---|---|
| (a) 738W-X2/35 outlet in no cart | On `docs/bom.md` P13; absent from all five carts | CONFIRMED (BLOCKER 1) |
| (b) Fan bought twice | MB-28 has 1; `cables/bom.csv` line 5 says "VENDOR buys it" for C09 | CONFIRMED (MINOR 1) |
| (c) 20 home-build lines in no cart | None of the 20 is in MB-28; no record that Chris has any | CONFIRMED (BLOCKER 2) |
| (d) Powerpole, 6 mm² ferrule and bare-ring crimpers | Priced on the home-build list, about CAD 180, in no cart; no ownership record found | CONFIRMED (MAJOR 5) |
| (e) Iron and solder, heat gun, 10 AWG stripper, labels | On neither buy list; the home-build list says labels are excluded. The iron and solder may be owned: Chris says he has hand-soldered a board | CONFIRMED for the lists; ownership not known |

## 4. What I checked
Counts are solids in `cad/out_tower17/stl/`, plus build-stand parts from the README.

| Item | Needed (my count) | In cart | Result |
|---|---|---|---|
| M4 × 6 | 7 front + 7 rear + 1 = 15 | 16 | PASS |
| M4 × 12 steel | 4 deck 1 + 1 relay = 5 | 7 | PASS |
| M4 × 20 | 4 | 6 | PASS |
| M4 × 40 | 4 | 4 | PASS, no spare |
| M4 washers | 14 plates + 8 posts + 4 stand = 26 | 31 | PASS |
| M4 thin nuts, end plates | 8 | 15 | PASS |
| M4 × 12 nylon | 5 bay + 4 deck 2 = 9 | 11 | PASS |
| M4 × 10 nylon | 5 bay + 3 deck 2 = 8 | 11 | PASS |
| M3 × 8 nylon | 4 + 3 = 7 | 10 | PASS |
| **M3 × 8 steel** | 4 inverter + 1 H201 = 5 | 2 | **FAIL** |
| M3 × 5 | 5 flex + 2 charger + 1 earth = 8 | 18 | PASS, 10 over |
| **M3 × 4** | 4 | 0 | **FAIL** |
| M3 × 6 and M3 washer, lid | 6 and 6 | 8 and 8 | PASS |
| M3 × 10, × 12, × 16 | 2, 4, 2 | 4, 6, 4 | PASS |
| M6 rod nuts | 8 | 10 | PASS |
| M6 split washers, cells | 16 | 20 | PASS |
| Power bolts: M8 × 20, M10 × 20, M8 × 25, M6 × 20, M10 × 25 | 1 each | 2 each | PASS |
| Nuts M8, M10, M10 thin, M6 | 2, 1, 1, 1 | 4, 2, 2, 3 | PASS |
| Disc springs M3, M4, M6, M8 | 5, 3, 3, 2 | 100, 25, 25, 10 | PASS |
| Shims 4 × 8 × 0.5 | 12, up to 24 | 50 | PASS |
| Fan screws | 4 | 25 | PASS |
| Standoffs: 24 steel, 25 nylon, 50, 45, LED 10 mm | 4, 5, 4, 4, 4 | 5, 6, 5, 5, 5 | PASS |
| **3 mm spacers** | 4 + 4 = 8 | 5 | **FAIL** |
| Build-stand spacers, Keystone 435 | 4 | 6 | PASS |
| Cable ties | 19 modelled + 1 antenna coil, plus bundles | 50 | PASS |
| Solder sleeves | 2 | 10 | PASS |
| Hand-fit board parts | quantities match `hand-fit-digikey.md` | 12 lines | PASS against that list; board files NOT CHECKED |
| SendCutSend quantities | 23 DXFs less bus_C (a turned bus_A) = 22 | 22 | PASS on count; cart itself not opened |
| Home-build ring and wire quantities | M8 rings 5, M4 insulated ring 1, 261G2 contacts 4 | 9, 3, 7 on the held list | PASS on count |

**Part numbers on public pages**
- **Found by web search:** Bivar 9908-3MM (3 mm nylon, #4, 0.125 in bore, 0.187 in OD); Anderson 940 (gray SB175 housing); Anderson 180BBS (SB175 busbar contact, ¼-20).
- **NOT CONFIRMED:** RAF M2159-4007-S-28. The search found the M2159 series as 24 mm, but not this full number. main-battery read it in the live DigiKey cart.
- **NOT CHECKED:** all 34 Bolt Depot numbers (the site returned a bot check; I did not work around it), the McMaster numbers, and the other DigiKey numbers. I relied on the repo's descriptions for thread, length and drive.

**Also not checked:** live cart contents, current stock and prices, whether Chris owns any listed tool, and fit of the parts (other reviewers).

**Earlier reviews:** after listing my findings I searched the 16 Dec final review for order topics. It covers the fan and SB175 contacts, now in the cart. It settles none of the findings above.

# Final parts-to-orders check, 24 Dec 2026

## 1. Verdict
**0 BLOCKER, 1 MAJOR, 6 MINOR.**
- **Pack parts:** every part is in a posted order, already bought, in hand, or named as coming with the factory cables. I found no short quantity, no wrong size and no double purchase.
- **The claim "when all posted orders arrive, nothing is missing" is not true yet.** The factory cables are in no order (MB-52 says so), and the remaining tools depend on Chris's answer to MB-56.
- **MB-31 (SendCutSend) is on hold** since 03:47 (#40), waiting for the review of the finished model. Its newest post says the 21 old lines are gone and the cart shows 22 lines, USD 1,875.74.

**Independence:** I built the mapping from the BOMs, cable sheets, README and model. Late in the work I also opened the first part of `rev2/orders2.md` (the earlier order review). My findings on tools and cables had already been made from the lists and posts.

## 2. Findings

### MAJOR 1. The factory cables are not ordered, so the posted orders alone cannot finish the build
- Not ordered: C02, C04, C05, C06, C07 (with the lid button), C08, C09 (with the fan), C16. MB-52 #17 says this openly; prices are due by 29 Dec in PCB-30.
- What waits on them:
  - Board bring-up needs C02, C04 and C05 on the bench (README 0a). The board is estimated to ship about 8 Jan.
  - C10, which Chris builds, cannot be finished without C05: both wires share one push-on on relay pin 30 (`make_sheets.py`, C10).
- The pay posts I read (MB-28, 30, 54, 55) do not mention this.
- **Smallest fix:** put "factory cables still to order, PCB-30" in the morning pay list, and say that C10 waits for C05. No change to any cart.

### MINOR
1. **The pay posts don't lead to the tools question.** MB-56 went up at 03:50, during this check. It covers every tool I found in no order: bench supply, insulation tester, hot-air station, flux, Powerpole crimper, PH1 and PH2 bits, hex keys, heat gun, stripper, multimeter, flush cutter, paint marker and oscilloscope.
   - MB-28 #19 and MB-54 #1 say "the tools issue" without a link. MB-55 #1 doesn't mention it at all, and says its own items are what the build stops without.
   - The bench supply and flux pen are DigiKey items, and the cutoff in MB-28 is 11:00 Vancouver on 24 December.
   - Fix: one line with the MB-56 link on MB-28, MB-54 and MB-55, saying "answer this before you pay if you want these in the same order".
2. **MB-55, Ox-Gard:** the post calls it "paste for the aluminium cell joints". `hardware-bom.md` C7 and `torque.md` (Z-strap foot note) use it on the bare-copper Z-strap foot, and the README's cell steps do not call for it. Fix the wording to "paste for the bare copper strap joint", so it doesn't go on the cell terminals.
3. **README 9b says "the same Wiha driver".** The Wihas were replaced by the Multicomp MP014810, which is what MB-54 buys. Fix the word.
4. **`docs/bom.md` P19 still names the Zoro rod.** MB-54 buys the Forces Inc. rod. Fix the row so nobody buys twice.
5. **Fallback nylon M3 × 6 screw (README 9) is in no order.** Needed only if the M3 × 8 bottoms in the 45 mm post. An M3 × 8 can be trimmed; nothing to buy.
6. **`buy/digikey/cart_readback.txt` (09:13 UTC) is out of date.** It shows 298-15163-ND instead of 298-15509-ND, 1 relay K1101 instead of 2, and 2 ft of 18 AWG black and white instead of 3. The posted 58 lines and CAD 865.33 match the final list, so Chris's check in MB-28 step 2 would catch the old cart. Save a newer readback if one exists.

## 3. Demand against supply (need / bought)

### Bolt Depot, MB-32
All 33 entries of the paste list were compared.

| Item | Need / bought | Item | Need / bought |
|---|---|---|---|
| J1, J2, J3, J4 bolts | 1 / 2 each | M4 × 12 steel (deck 1, relay) | 5 / 7 |
| J6 M8 nut | 2 / 4 | M4 × 6 (14 plate, 1 busbar) | 15 / 20 |
| J7, J8 M10 nuts | 1 / 2 each | M4 × 20 | 4 / 6 |
| J9 M6 nut | 1 / 3 | M4 × 40 parking | 4 / 4 |
| M8 washer | 2 / 4 | M4 thin nut A2 | 8 / 15 |
| M6 washer (16 cell, 1 strap) | 17 / 23 | M4 washer (22 pack, 4 parking) | 26 / 31 |
| M6 split washer | 16 / 20 | M4 × 12 nylon | 9 / 11 |
| M6 nyloc | 8 / 10 | M4 × 10 nylon | 8 / 11 |
| 1/4" washer and nyloc | 2 / 4 each | M3 × 5 (5 tap, 2 charger, 1 earth) | 8 / 11 |
| M3 × 8 | 5 / 8 | M3 × 16 | 2 / 4 |
| M3 × 6 lid | 6 / 8 | M3 nyloc | 2 / 5 |
| M3 × 12 | 4 / 6 | M3 × 10, split washer, nut | 2 / 4 each |
| M3 washer | 8 / 12 | Anti-seize | 1 / 1 |

The M4 × 40 parking screws have no spare; they are reusable and don't stay in the pack.

**Model cross-check:** part counts in `cad/out_tower17/stl` agree with these needs for the deck, bay, plate, lid, relay, tap, charger, inverter, LED-panel, inlet, hold-down and cell-terminal screws.

### McMaster, MB-30
| Item | Need / bought |
|---|---|
| M10 × 25, 16 mm head | 1 / 2 |
| M6, M8, M4, M3 spring washers | 3, 2, 3, 5 / one pack each |
| M4 thin nut, steel | 2 / pack |
| M3 × 4 earth screw | 4 / 100 |
| Fan screw M5 × 10 | 4 / pack |
| Side and charger bumpers | 4 and 2 / 50 and 144 |
| 0.5 mm shim | 12, up to 24 / 50 |
| 0.2 mm shim | 0 to 4 / 50 |
| Edge trim, round file, 7 mm deep socket, 7/16" socket | 1 / 1 each |

### DigiKey, MB-28
- **Main parts:** contactor, SB175 housing and 2 contacts, outlet, wall cord, antenna and pigtail are covered. Nylon washers 2 / 4.
- **Standoffs and spacers:** M4 24 mm 4 / 5, M4 22 mm fallback 4 / 4, M4 25 mm 5 / 6, M4 50 mm 4 / 5, M3 45 mm 4 / 5, M3 10 mm 4 / 5, 3 mm spacer 8 / 10, parking spacer 4 / 6. Nylon M3 × 8 7 / 10.
- **Board parts:** the hand-fit lists for the BMS and LED boards are all covered, including both glass fuses and the clips. Thermistors 5 for the pack and 5 for the bench flex / 15.
- **Home-built cables,** lengths from `make_sheets.py`:

| Item | Need | Bought |
|---|---|---|
| Ring PN18-6R-C (M3) | 7 | 11 |
| Ring PN18-8R-C (M4) | 2 | 4 |
| Ring TE 35605 (M4) | 1 | 4 |
| Ring PN10-56R-D (M8) | 5 | 9 |
| Ring PN10-8R-L (M4) | 1 | 3 |
| Push-on DNF10-250FIB (6.3 mm) | 2 | 8 |
| Powerpole housings, red and black | 2 and 2 | 3 and 3 |
| Powerpole contacts | 4 | 7 |
| 10 AWG red | 1,140 mm | 7 ft (2,134 mm) |
| 10 AWG black | 740 mm | 5 ft (1,524 mm) |
| 18 AWG black | 350 mm | 3 ft (914 mm) |
| 18 AWG white | 350 mm | 3 ft (914 mm) |
| 18 AWG green/yellow | 1,395 mm | 6 ft (1,829 mm) |
| 22 AWG green/yellow | 140 mm | 3 ft (914 mm) |

Ring studs match their joints: M8 on the fuse block and node B, M4 on the earth studs and busbar screw, M3 on the wall nuts. The spare wire and terminals leave room for the test crimps the sheets ask for.

### Other orders
- **MB-54:** charger, charger relay, blocks 5191 and 2151, inlet and both torque drivers, 1 each. Rods: 4 × 324.5 mm need two 1 m rods; the box has 10.
- **MB-55:** the sockets cover 7, 8, 10, 13, 16 and 17 mm, with adaptors for the 1/4" wrench and the torque drivers. The wrench range (2.3 to 22.6 N·m) covers 4 to 8.47 N·m.
- **MB-31:** the 22 cart lines and total in the post match the 22 BOM rows. Mylar spacers 9 / 13.
- **Fuses, MB-29:** 250, 50 and 30 A, matching the README.
- **Recorded as in hand:** cells with nuts, inverter, Tesla shunt, shunt harness C01, Kapton, insulated-terminal crimper.

### Totals re-added
| Order | Result |
|---|---|
| SendCutSend | 22 rows = USD 1,875.74; 3,706.28 less the 21 old lines (1,830.54) = 1,875.74 |
| DigiKey | 58 lines = CAD 865.33 before tax |
| McMaster | 112.22 + 22.43 = USD 134.65 |
| MB-54 | CAD 472.70 plus USD 112.49 |
| MB-55 | 200.91 + 18.98 + 17.36 = CAD 237.25 |

## 4. Not checked
- **Live carts, prices, stock and shipping:** no browser, by instruction. I compared posts and lists, not the carts.
- **Bolt Depot's USD 41.79:** not re-added; I did not have every line price.
- **The cutting files themselves:** quantities and prices only. The review of the final model that MB-31 waits for is separate.
- **Whether the MB-29 fuses have arrived.**
- **What Chris owns:** soldering iron, vise, hacksaw, 8 mm wrenches, calipers and similar are assumed, not recorded.
- **Sizes inside the Princess Auto sets:** the 5.5 mm socket (M3 nuts) and the adaptor sizes are not listed in our files. Look at the box in the store.
- **Fit of real parts:** cell stud positions, SB175 contact direction and the outlet latch need the parts in hand.

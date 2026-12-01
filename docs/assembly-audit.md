# Assembly audit: flex-like problems (Chris, 2026-11-30)

> "Do another pass for flex PCB harness like issues, with the goal of having a more elegant design and simplifying assembly."

Class of problem: something **fed blind, held by tape, dangling, plugged where you can't see, or done inside the box when it could be done on the bench.** Steps are those of `cad/assembly_v17.py`.

## 1. Found, ranked by how much assembly it removes
| # | Problem (today) | Fix | Removes | Status |
|---|---|---|---|---|
| 1 | Flex fed through two closed slots while decks come down | Tail outside the rear deck edges (docs/flex-and-connectors.md) | 2 slots, 2 blind threadings | **Built; passes assembly, 0 overlaps on the flex** |
| 2 | BMS board, its 4 screws and J7 done inside the box over the inverter's plugs; inverter plugs unreachable afterwards | **Deck 2 = one bench module**: inverter + 4 plugs + fan lead + BMS on its posts + J7, dropped in once, 4 screws from above (third post moved to (95.9, −26), outside the board) | step 10 (board lowering), 4 in-box screws, CN301/J7 in-box plug | **Built; assembly sweep passes with all screws reachable** |
| 3 | Three bolts in the bay plate held by tape; the Z-strap's foot bolt can fall out when its nut comes off | Epoxy bead round each head in its pocket on the bench | tape, lost bolts | README, no CAD change |
| 4 | Three inline fuse holders hang on wires (B+, LOAD+, AC sense) | B+ tied to a post; AC sense: 100 kΩ at the source instead of fuse + holder (pending H5); LOAD+ tied through the contactor ear hole | 1–2 holders, 4 crimps | B+ done; H5 waits on your answer; LOAD+ tied through the contactor ear hole |
| 5 | Four 3 mm loose LED spacers fall when the LED board goes in | Bonded to the LED board on the bench | 4 loose parts | **Done** (step 3 text) |
| 6 | Deck-1 leads P1a/P2, deck-2 leads P3/P4, shunt wires: "parked to the sides" while decks come down | Tape ends to the deck edge before lowering (no part); terminate the PP45/TB ends on the bench only | blind handling | Step text |
| 7 | Lid tethered by 5 leads (2 mains, 2 PE, button), 150 mm loops nobody holds | Keep on the lid; tie point in deck 2 at (104.2, 68.5/75.4), leads loop 150 mm and are tied there so they never hang on the terminals | loop stowage | **Holes built**; tie not modelled |
| 8 | GV14 leads: 220 mm of slack with no home | Not cut (purchased parts are never modified); the 225 mm slack folds along the −y wall beside the contactor and is tied twice | loose bundle | Text only, not modelled ⚠️ |
| 9 | IMD chassis wire: two ring lugs, 94 mm, across the rear | Use the inverter's chassis lug (FG) next to the board if bonded separately (pass 3 cut 8) | ≈ 65 mm, 1 ring | Needs bond proof |
| 10 | GND lead 294 mm along the shelf because J3 is at +x | J3 has to keep GND with B+ (pcb) | – | Accepted |
| 11 | J3/J4 3.2 mm apart | Can't move (precharge resistor) | – | Silk label |

## 2. Bench modules after this pass
1. **Cell module** + flex + busbars + straps (bolts taped, nuts later).
2. **Deck 1**: charger, relay, bay standoffs, posts, charger leads.
3. **Power bay**: upside-down, hex bolts bonded, GV14 and SB175 nuts under the plate.
4. **Deck 2**: inverter, its plugs, fan lead, BMS board.
5. **Front**: LED board, spacers, diffuser, front plate.

In-box after the four lifts: 7 + 5 + 4 screws, the power nuts, the lugs and seven plugs at the board edge plus the flex lever, coax and LED/shunt plugs.

## 3. Still inelegant (not solved here)
- Bends: P2 and P4 improved to 2.3–2.4 × OD by rotating the lugs (were 1.2 and 0.6); P3 and A2 still tight (P3 fix in the current run). 12 of 26 under 3 × wire OD.
- Three-deck stack and four post types.
- The B+ lead makes a 120 mm loop.

## 4. Losing options
- **BMS posts double as deck-2 posts** (saves 8 fasteners): BMS holes sit over the charger and inverter, so the posts would need deck 1 to carry them in the middle of the charger. Rejected.
- **Raising deck 2 by 1.7 mm** to stack a standard 25 mm standoff under the bay plate and a 25 mm one above (one through-post): raises the lid 1.7 mm. Not worth it alone.
- **Fan on deck 2 instead of the rear wall:** needs a bracket. Kept on the rear plate.

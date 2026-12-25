Verdict: RELEASABLE (0 BLOCKER, 0 MAJOR open, 1 MINOR open, accepted as it is). MAJOR 1 is closed by the lowered key, `v17i_g10_key.dxf`; see "Recheck of the lowered key" at the end. Order `bus_A` (× 2), `bus_B`, `bus_mod_in`, `g10_bay`, `g10_key` (v17i, never v17h), `lid`, `strap_main`. `bus_C.dxf` is not ordered: position C is a `bus_A` turned over. Everything between here and the recheck is the first pass, before the fix.

# Eight changed SendCutSend cut files, independent mechanical review

Scope: `versions/v17-option-d/scs_dxf/` bus_A, bus_B, bus_C, bus_mod_in, g10_bay, g10_key (new), lid, strap_main, working tree of 24 Dec 2026, against HEAD's old shapes, the STLs exported 24 Dec 23:26 UTC and the mating parts there. The upload copies in `out/scs_upload_1224h/` (v17h_*, seven files) have the same geometry as these files, entity by entity. The other 16 DXFs are entity-identical to HEAD and were left out. All dimensions in mm unless marked. Axes: +x front, +y converter side, z up.

**Count: 50 judged, 48 PASS, 2 FAIL (1 MAJOR, 1 MINOR). Three more MINOR are in the documents and the unused file. What was not checked is listed at the end.**

## The one finding that makes a part wrong

### MAJOR 1. `g10_key`: its high top can hold the main fuse up, G10 in the 175 A clamp
- **Where:** key outline (y, z), high step y 10.5 to 37.5, top z 264.30. The fuse's housing (x 109.1 to 136.9, y 20.9 to 43.9) reaches 1.3 over the key (x 135.6 to 138.775) for 16.6 along y.
- **Measured:** the fuse's lower contact face sits on the 5191's block at z 263.98 (252.975 + 11.0). The key's top is **0.32 above that face**. It clears the fuse only because the housing is set back from the contact.
- **The model's set-back is too big.** `cad/concepts/contactor/lib.py` assumes 1.0, which gives the 0.68 gap in the STLs. Blue Sea's dimension drawing for 5175 to 5190 (link under Sources) shows about **0.7**: 5 px of a 112 px, 16.3 tall fuse, so 0.73 ± 0.15 ⚠️ (scaled from the picture, not a printed dimension; the picture is to scale, its width agrees within 2 %). **Real nominal gap: about 0.4.**
- **Tolerance against that 0.4:** key height ± 0.23 (waterjet ± .009 in), pack + bar thickness ± 0.20 (± .008 in), bar level with the bay's copper ± 0.2 (build plan 10.6), flange tilt ± 1° (SendCutSend's bend tolerance) over about 30 from the level check to the fuse, ± 0.5. Root sum of squares ± 0.6, all added ± 1.1. The gap goes to **−0.2 and −0.7**: the parts touch.
- **Failure:** the M8 strap nut clamps the fuse onto the G10 edge as well as onto its contact. The fuse tilts, contact pressure is lost, and the joint runs hot at 175 A. It also breaks the rule that G10 is never in a current-carrying stack. Nobody can see it: the contact is under the housing.
- **Smallest fix, two numbers in `cad/bay17.py`:** `KEY_Z = (236.9, 255.0, 262.8)` (tab end and high top both 1.5 lower). The part stays 51.5 × 25.9, above SendCutSend's 25.4 × 50.8 least G10 size. The gap becomes about 1.9 nominal, 0.8 with every tolerance against it. The housing still stops the key from leaving its slot (it can rise 1.9; the plate is 3.175 thick). The key still covers 7.3 of the block's height. There is no part under the tab down to z 226. **`g10_bay` doesn't change.** Re-export, swap this one file in the cart, re-run `worst_gaps17.py`.
- **Check that should have caught it:** `clearance_v17.py` measures the nominal model only, and the worst-case gap review covers bare metal, not G10. Add: key top at least 1.0 below the fuse housing with the set-back at 0.6. It must fail on today's 264.3 (0.28) and pass on 262.8 (1.78). Set `lib.py`'s 1.0 to 0.7.
- **At assembly (README step 15):** before tightening the strap nut, a 0.5 feeler goes between key and fuse housing.

## Per part

| Part | Check | Measured | Limit | Result |
|---|---|---|---|---|
| **All eight** | closed contours, no overlaps, duplicates or zero-length entities; units; layers | none open, none doubled; mm; CUT and BEND only | SendCutSend: no open contours | PASS |
| **All eight** | flat (or folded flat) against the STL | outline ≤ 0.008 flat parts, 0.006 lid; strap: holes 0.000 | same part | PASS |
| **bus_A** (× 2), Cu .125 | what changed | 0.25 wider on each long side: 134.8 × 25.5 | | PASS |
| | stud holes: 1 round Ø6.6, 3 slots 6.6 × 9.6 on the M6 studs | centred on the studs, slots along x | M6 + 0.6 | PASS |
| | tap hole for M3 × 0.5 | Ø2.60 at (−72.16, 26.0) | Ø2.60 (.102 in) | PASS |
| | least size for tapping | 25.5 × 134.8 | 25.4 × 38.1 (1 × 1.5 in) | PASS, by 0.1 |
| | tap centre to edge / copper left | 5.25 / 3.95 | ≥ 2.27 / ≥ 0.97 | PASS |
| | size for deburring | 25.5 × 134.8 | 25.4 × 76.2 (1 × 3 in) | PASS |
| | neighbours after widening: end plate, rear deck-1 standoff | 7.3 / 8.0 | no contact | PASS |
| **bus_B**, Cu .125 | same change, holes, tap Ø2.60 at (1.4, −26.0), size, edge | as bus_A | as bus_A | PASS |
| | nearest pack + bar | 11.6 | no contact | PASS |
| **bus_C** (bus_A turned over) | outline and cut corner against bus_C.dxf | 0.0 mm² difference | same | PASS |
| | tap hole | exactly (74.96, 26.0) | flex hole | PASS |
| | stud holes on cells 5 to 8 | all four M6 studs pass; round hole on cell 8 | ≥ stud Ø6 | PASS (file differs: MINOR 1) |
| **bus_mod_in**, Cu .125 | A1 hole on the contactor's M8 | Ø8.6 at (134.74, −37.96) | M8 + 0.6 | PASS |
| | foot hole on the M6 bolt | Ø6.6, 0.00 off the bolt at (146.5, −9.0) | M6 + 0.6 | PASS |
| | smallest copper web | 3.20 (foot hole to edge x 140), 3.74 | ≥ 0.97 (.038 in) | PASS |
| | fits only one way up | the ear hits the contactor's barrier if flipped; 1.6 clear when right | | PASS |
| | neighbours: key, M10 head, 5191 foot | 1.2 / 6.1 / 7.0 | worst case in the gap review | PASS |
| **strap_main**, Cu .125 | folded 90° up at y 3.275, 90° down at 28.551, R 1.27, K 0.34 | both holes 0.000 off, box equal; folded the other way 15 to 27 off | STL | PASS |
| | flanges / between bends | 20.1 and 35.7 / 25.28 | ≥ 9.35 / 12.9 to 95.3 | PASS |
| | hole edge to bend line: foot, top | 9.08 / 22.8 | ≥ 8.0 (half die) | PASS |
| | webs | 3.30, 4.10 | ≥ 0.97 | PASS |
| | holes: M6 foot Ø6.4, fuse stud Ø8.6 | on their studs | | PASS |
| | bend relief | bends run edge to edge, pad corner 18.7 from the bend | relief not needed | PASS |
| | clear of contactor / 5191 foot / pack + bar | 4.0 / 7.0 / 8.0 | touching none | PASS |
| **g10_bay**, G10 .125 | foot pocket for the M6 hex head (10 across flats) | 10.5, on the bolt at (146.5, −9.0); can't turn | head held | PASS |
| | key slot 3.875 × 9.7 for a 3.175 × 9.0 tab | 0.70 total play; 0.17 left with thickest key, narrowest slot | ≥ .020 in (0.51) | PASS |
| | front strip against the M10 head / pack + flange | 1.10 / 1.50 | clear | PASS, see Notes |
| | smallest hole-to-edge web | 1.67 | ≥ 0.97 | PASS |
| | smallest bridge between two cuts | 1.67, slot corner to notch corner | ≥ 3.175 (.125 in) | **FAIL, MINOR 2** |
| | neighbours: body half A, LED board | 6.4 / 10.4 | clear | PASS |
| **g10_key**, G10 .125 | part size | 51.5 × 25.9 | ≥ 50.8 × 25.4 | PASS, by 0.5 |
| | stands on the plate, passes the M10 nut's socket (Ø23.5) | 0.85 beside it, low top 0.5 below the socket | clear | PASS |
| | keeps clear of the block, in-bar, strap | 2.6 / 1.2 / 1.2 | clear | PASS |
| | **under the main fuse's housing** | **about 0.4, tolerance ± 0.6 to ± 1.1** | **> 0 always** | **FAIL, MAJOR 1** |
| | reason why no existing part does its job (gate 0) | written in `bay17.py` | present | PASS |
| **lid**, 5052 .063 | only change: FH-M4 hole moved | Ø4.039 at x 123, y 39 | Ø .159 in +.003 | PASS |
| | stud to nearest edge / bend line | 12.10 / 29.65 (old place 7.49) | ≥ 7.19 (.283 in) | PASS |
| | six 30° bends down | all 14 holes 0.000 off; bent up 10.65 off | STL | PASS |
| | features to bend lines | 6.25, 7.95, 8.77 | ≥ 6.0 (half die) | PASS |
| | which face | file is seen from outside; stud installed DOWN, head flush outside, thread inside | cart setting | PASS |
| | stud, rings, nut against the outlet, inlet, strap nut | 7.7 / 13.5 / about 35 below | clear | PASS |

## The new joint

| Check | Measured | Result |
|---|---|---|
| Foot bolt M6 × 20: thread past the nut | 4.9 (tip z 269.8, nut top 264.95) | PASS |
| Bolt head bears on copper, no G10 in the clamp | 44 mm² on the in-bar; pocket is a clearance hole | PASS |
| Strap foot on the in-bar | 239 mm², 0.73 A/mm² at 175 A | PASS |
| M10 flange bolt under the pack + bar | clamps copper and the 5191's foot only | PASS |
| Order in the README: key, block (step 8), strap (step 15) | each goes straight down, sweeps CLEAR in `assembly-check.txt` | PASS |
| Sockets: M10 nut, foot nut, strap nut | Ø23.5, Ø15, Ø18 clear | PASS |
| Key can't leave once the fuse is in | the housing covers it | PASS |

## Current at 175 A

| Bar | Narrowest copper, new | A/mm² | Old | A/mm² |
|---|---|---|---|---|
| bus_mod_in | 15.5 × 3.175 = 49.2 mm² | 3.56 | 18.7 wide, 59.4 mm² | 2.95 |
| strap_main | 15.0 × 3.175 = 47.6 mm² | 3.67 | same | 3.67 |
| bus_A, bus_B at the tap hole | 22.9 × 3.175 = 72.7 mm² | 2.41 | 71.1 mm² | 2.46 |
| bus_A, bus_B at a stud slot (if it carried everything) | 18.9 × 3.175 = 60.0 mm² | 2.92 | 58.4 mm² | 3.00 |

`bus_mod_in` loses 17 % of its copper but stays wider than the strap in series with it, so the strap is still the limit. No temperature is claimed here: the README's stepped run (80, 120, 150, 175 A) settles it.

## MINOR

1. **`bus_C.dxf` is not the bar that gets fitted.** Its round hole is on cell 5 (x 19.702) and a slot on cell 8 (129.514); a turned `bus_A` has them the other way round (39.6 mm² difference). The turned bar works: README step 1 and the build plan already put the round hole on the last cell. Failure: someone orders from this file, or trusts a check run on the wrong hole. Turned flat by 180° instead of over, the tap lands 15 off (the cut corner shows it). Fix: move C's round hole in `tower17.py busbars()`, or stop writing the file. Check to add: mirror `bus_A.dxf` and compare with `bus_C.dxf`; it fails today.
2. **`g10_bay`: 1.67 of G10 between the key slot's corner (135.25, 11.15) and the notch corner (135.0, 9.5)**, under SendCutSend's .125 in bridge. The page doesn't say whether a corner point counts as a bridge or as hole to edge (.038 in, which passes). The cart accepted the file with no warning (per `bom_v17.py`), and the old plate had 1.75. If it chips, the slot opens at one corner and the key still stands. Order as it is. If the plate is ever redrawn: `KEY_TAB = (13.1, 20.5)` gives 3.26.
3. **`versions/v17-option-d/bom.md` is older than `cad/bom_v17.py`.** It still says bus_A and bus_B can't be tapped by SendCutSend (rows 21, 22, line 36), `g10_key` "NOT QUOTED YET" at $0.00, and names the old uploads v17d_lid, v17f_g10_bay, v17f_bus_A. Failure: bars ordered untapped, or old files ordered. Fix: regenerate it.
4. **README line 202 says bus_B goes "tap hole toward −y".** The tap is at y −26.0 in a bar from −46.25 to −20.75, so it faces the pack's middle, **+y**. Fitted as written it misses the flex by 15. Step 1 has it right. Fix: "toward the pack's middle".

## Notes
- The bay plate passes 1.1 in front of the pack + bar's M10 head and 1.5 from its flange, and the bar can slide ± 3 on its studs. Build plan 10.6 step 16 and 10.9 cover it with a line to within 1 mm; without that line the plate can foul the bar.
- The M6 conical washer (Ø14) reaches 0.5 past the strap's edge at x 140, and the A1 washer (Ø18) 0.3 to 0.7 past the in-bar. Same as the old shapes.
- `bus_mod_in` (1.16 × 2.20 in) is under SendCutSend's 1 × 3 in for deburring. It isn't ordered deburred: don't add it, break the edges by hand.
- `strap_main`'s STL has sharp corners where the real part has 1.27 bend radii. No gap depends on it.
- `docs/build-plan/09-subassemblies.md` line 28 still says the bars are 25 wide: 25.5.

## Sources (read live, 24 Dec 2026 Vancouver time)
- SendCutSend copper .125: https://sendcutsend.com/materials/copper/ (cut ± .005, bridge .037, hole to edge .038, flange .368 before the bend, half die 8.0 mm, R .050, K .34, deburring 1 × 3 in).
- Tapping: https://sendcutsend.com/guidelines/tapping/ (least part 1 × 1.5 in; M3 × 0.5 hole .102 in). The copper page allows .949 × 1.5 in; the stricter one is used.
- G10 .125: https://sendcutsend.com/materials/g10-fr4/ (± .009, thickness ± .012, least part 1 × 2 in, bridge .125, hole to edge .038, tab and slot .020).
- 5052 .063: https://sendcutsend.com/materials/5052-aluminum/ (half die 6.0 mm, R .035, K .42).
- FH-M4-12: https://sendcutsend.com/guidelines/hardware/catalog/ (hole .159 in, .283 in to an edge or bend); bending: https://sendcutsend.com/guidelines/bending/ (± 1°, ± .015 in per bend).
- Blue Sea 5189 (250 A), dimension drawing for 5175 to 5190: https://d2pyqm2yd3fw2i.cloudfront.net/files/resources/dimensioned_drawing/5175-5190_Dimensions.jpg (27.8 × 23.0 × 16.3); 5191 block: https://d2pyqm2yd3fw2i.cloudfront.net/files/resources/dimensioned_drawing/5191.jpg (11.0 body height).

## Not verified
- The fuse housing's set-back as a printed number ⚠️: only scaled from the drawing. A real fuse and a caliper settle it.
- The cart itself (not opened): materials, bend directions, tap and stud settings, and the "no DFM warning" notes are taken from `bom_v17.py`.
- Which SendCutSend rule applies to the 1.67 corner in `g10_bay`: ask them, or rely on the accepted upload.
- Temperature of the narrower in-bar: the stepped current run.
- Sweeps and sockets: read from `assembly-check.txt`, not run again. The proposed key was not modelled, only calculated.
- Worst-case gaps between bare metal, the C02 ring barrel and the lid's earth leads: covered elsewhere, left out as briefed.


# What was done about it (main-battery, 24 Dec 2026, 17:30 Vancouver)
- **MAJOR 1:** `KEY_Z = (236.9, 255.0, 262.8)`; the fuse housing's set-back in `lib.py` is now 0.7. New check in `clearance_v17.py`: key at least 1.2 mm under the housing, with the old key as a control that must fail. The cart holds the new key (v17i_g10_key) since 17:25; full check running.
- **MINOR 1:** the model's bus_C now has its round hole on the last cell, and `clearance_v17.py` compares it with a bus_A turned over. Still not ordered: a second bus_A goes there.
- **MINOR 2:** ordered as is.
- **MINOR 3:** `bom.md` regenerated at the live cart prices.
- **MINOR 4 and the 25 mm note:** README and build plan corrected.

## Recheck of the lowered key (25 Dec 2026, 00:3x UTC, same reviewer)

**MAJOR 1 is closed.** Measured from `out/scs_upload_1224h/v17i_g10_key.dxf` and the STLs exported 00:24 UTC, in mm. The cart itself was not opened.

| Check | Measured | Limit | Result |
|---|---|---|---|
| File against the STL; closed contour, units | 0.0 mm² difference; clean, mm | same part | PASS |
| Size | 51.5 × 25.9 | ≥ 50.8 × 25.4 (SendCutSend, G10) | PASS, by 0.5 |
| Key top (262.80) to the fuse housing (264.68) | 1.88 nominal; **0.75** with every tolerance (1.13) against it; 0.6 if the set-back is also 0.15 smaller ⚠️ | > 0 | PASS |
| Key top to the fuse's lower contact face (263.98) | 1.18 **below** it (was 0.32 above); 0.05 below at worst | below | PASS |
| Can the tab leave its slot? | the housing stops the key after 1.88 (3.0 at worst); the tab must rise 12.9 | rise < 12.9 | PASS |
| What lies under the longer tab | deck 1, top z 221.63, **15.3** below the tab end; nothing else within 5 sideways above it | clear | PASS |
| Still stops the 5191 turning | the block's side meets the key at 3.75°, the same angle as with the old top; the faces share 7.8 of height (255.0 to 262.8) | stops the turn | PASS |
| Between the live foot and the in-bar and Z-strap | the low step does this (y −14 to 10.5, top z 255.0) and is unchanged; the in-bar ends at y 6.0 | unchanged | PASS |
| Live strap of the block to Z-strap / in-bar | 7.0 / 7.0 straight; 6.4 / 6.4 with the block turned against the key | the gap review's floor 2 | PASS |
| Slot | `g10_bay` unchanged, 3.875 × 9.7, tab width unchanged | 0.70 play | PASS |
| bus_A turned over against the new bus_C | STL: outline within 0.004, all four stud holes and the tap the same; `bus_C.dxf` (00:27 UTC): 0.0 mm² difference (was 39.6) | same | PASS |

12 judged with the next line, 12 PASS. The other six files, rewritten at 00:27 UTC, still match their v17h uploads (0.0 mm²).

- The worst-case gap review uses the key's x position and its two ends in y, not its height, so its numbers with the key still hold.
- The low step's top is 0.5 below the top of the 5191's foot (255.48). As before, the key is a stop and a partial barrier; the air gaps, not the key, keep the metals apart.
- **Note, not new with this change:** the housing covers the key by only 1.3 in x. A block turned about 3° the other way (counter-clockwise from above) uncovers it, and the Z-strap 17.5 above would not hold the 12.9 tab in. Set the block square (about 2.6 from the key along its whole length) before the last torque.

**MINOR findings now:** 1 (bus_C), 3 (`bom.md`) and 4 (README line 202) are fixed, and the build plan says 25.5 wide. 2 (1.67 corner in `g10_bay`) stays open and is accepted as it is.

**Not verified:** the housing's set-back as a printed number ⚠️ (the 0.5 feeler between key and housing before tightening still settles it); the cart's contents; sweeps with the new key (the full check was still running).

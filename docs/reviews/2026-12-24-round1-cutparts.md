Verdict: NOT RELEASABLE (1 BLOCKER, 0 MAJOR open)

Scope: the 22 SendCutSend (SCS) lines, USD 1,875.01, from the DXFs in `versions/v17-option-d/scs_dxf/` (working tree of 24 Dec 2026; geometry identical to HEAD 673f8502). SCS rules read 24 Dec 2026 from its public pages and per-material data. One part is wrong: body_half_A. The other 21 lines passed.

# Findings

## BLOCKER 1. body_half_A: both floor tabs are 11.25 mm too short, so their M4 holes miss the plates. CONFIRMED
- **Where:** `body_half_A.dxf`, tapped holes at (211.74, 23.75) and (−202.00, 23.75). Cause: `cad/flats17.py:129`.
- **What:** each plate has 7 screws. The bottom-centre one goes into a tab bent up from the floor of body half A. Folded up, the DXF puts that tab's hole 11.25 mm below the plate's hole.

| Height of the bottom-centre screw hole | z (mm) |
|---|---|
| body_half_A.dxf, folded up (front and rear) | 28.75 |
| body_half_A.stl (front and rear) | 40.00 |
| plate_front.dxf and plate_rear.dxf | 40.00 |
| screws_front.stl and screws_rear.stl | 40.00 |

- **Arithmetic (front):** hole to bend line 211.74 − 173.00 = 38.74 mm. Minus half the bend allowance (1.226), plus the setback R + T (2.489), gives 40.00 mm from the floor's outer face. That face is at z −11.25, so the hole is at z 28.75.
- **Tab tip:** z 32.75. The lower edge of the plate's Ø5.5 hole is at z 37.25. The tab doesn't reach the hole, so the screw has nothing to go into.
- **Cause:** line 129 passes `z` (height from the pack's zero) where the flange length from the floor's outer face is needed. The side tabs correctly subtract `t.ZS`; the floor tab doesn't.
- **Effect:** 2 of the 14 plate screws have no thread. The part can't be returned.
- **Fix (one line):** `tabs.append((sc - 5.0, sc + 5.0, z - t.ZS + t.TAB_H / 2, z - t.ZS, sc))`. The holes then land at x 222.99 and −213.25, the tips at 226.99 and −217.25, and the hole folds to z 40.00. The flat grows from 421.74 to 444.24 mm wide, inside the 762 mm coating limit. Bend lines don't move.
- **Then:** replace the file in the cart, set its bends, 8 taps, 4 clinch nuts and colour again, and re-total. MB-31 says the cart files equal these DXFs, so the cart holds the wrong part now.
- **Why no check saw it:** interference and assembly checks use the 3D model, which is right. Only the flat is wrong. Add a check that folds each DXF and compares every hole centre with the model. It must fail on today's file.

## MINOR 1. G10 strips narrower than SCS's listed minimum bridge. PLAUSIBLE
- SCS lists a minimum bridge of 3.175 mm for .125 G10 and 6.35 mm for .250 G10. Its hole-to-edge minimums are 0.97 mm and 1.905 mm. The pages I read don't say which one governs a strip between a cut-out and the edge.
- **g10_floor:** four strips between the foot slots and the hold-down slots or fork, 2.30 and 2.55 mm wide, 10.5 to 17.5 mm long.
- **g10_bay:** 1.75 mm at the hex pocket (143, −10); 2.30 mm at the Ø11.4 hole.
- **deck2:** 1.70 mm at two Ø3.4 holes; 1.90 mm at two Ø3.8 holes.
- **deck1:** 1.92 mm at the cut-out (−129.3, −60); 1.93 mm at two Ø4.3 holes. That is 0.02 mm above the hole-to-edge minimum.
- All pass hole-to-edge. The risk is a rejected file or a chipped strip, not a misfit.
- **Fix:** none needed if the live cart shows no warning on these four lines. Look when body_half_A is replaced.

## MINOR 2. Chasing the 14 powder-coated M4 tab taps isn't in the build steps. CONFIRMED
- SCS: "Tapped holes are not plugged before coating; expect to chase threads after". `docs/torque.md:40` says to do it; `versions/v17-option-d/README.md` doesn't mention it.
- **Fix:** add one line to step 00: chase the 8 + 6 M4 tab threads.

## MINOR 3. README step 00 says SCS can't tap the series bars; its material data says it can. PLAUSIBLE
- The bars are 25.0 mm wide. SCS's .125 copper data gives a minimum tapping part of 24.1 × 38.1 mm. Its general tapping page says 1 in (25.4 mm).
- **Fix (optional, deletes a hand job):** try the M3 tap option on bus_A and bus_B in the cart. If it is refused, step 00 stands and is correct.

## MINOR 4. README step 0 calls the front-plate stud stainless. CONFIRMED
- SCS's catalogue lists FH-M4-12 as zinc-plated carbon steel. The part is fine; correct the text and its anti-galling reason.

# Everything checked, one row per line
Common to all 23 DXFs, PASS: units mm; one closed outline; no open, crossing or duplicate loops; every hole inside the outline; only CUT and BEND layers. "Match" is the largest gap between the DXF outline (folded where bent) and the STL.

| Line | Qty | My numbers | Requirement (SCS unless noted) | Result |
|---|---|---|---|---|
| body_half_A | 1 | 421.74 × 434.42 mm; 12 bends, DOWN correct; tap edge to bend 6.22 mm; clinch-nut edge to bend 7.82 mm; web 2.29 mm; **floor-tab holes at z 28.75 mm** | half die 6.0 mm; bridge 0.61 mm; plate holes at z 40.00 mm | **FAIL** (BLOCKER 1) |
| body_half_B | 1 | 362.11 × 386.42 mm; 10 bends, UP correct; same edge distances; side-tab holes y 77.81, z 40.00 / 187.85 / 310.35 mm | same; plate holes 77.81, 40.00 / 187.84 / 310.34 mm | PASS |
| lid | 1 | 340.24 × 237.74 mm; 6 × 30° DOWN correct; match 0.012 mm; nearest cut-out to bend 6.25 mm; stud centre to cut-out 7.49 mm | 6.0 mm; PEM 7.19 mm | PASS |
| plate_front | 1 | 190 × 420.55 mm; web 2.63 mm; match 0.04 mm; stud head outside | bridge 1.22 mm; coat max 762 × 914 mm | PASS |
| plate_rear | 1 | web 1.68 mm; match 0.04 mm; clinch-nut heads inside | bridge 1.22 mm | PASS |
| module_endplate | 2 | 158 × 199.33 mm; web 3.75 mm; 4 M3 taps drawn Ø2.5 (SCS table 2.60, it resizes); match 0.002 mm | bridge 3.175 mm; tap M2.5 or larger | PASS |
| g10_floor | 1 | 323.29 × 131.8 mm; strips 2.30 mm; foot slots leave 0.35 mm or more per side; match 0.004 mm | hole to edge 0.97 mm; bridge 3.175 mm | PASS, see MINOR 1 |
| chg_bracket | 2 | 14 × 38.97 mm; flanges 20.7 / 18.2 mm; holes to bend 8.04 / 10.54 mm | bend part 9.5 × 38.1 mm; flange 6.48 mm; half die 6.0 mm | PASS |
| deck1 | 1 | 312 × 158 mm; hole to edge 1.92 mm; match 0.002 mm | 1.905 mm; bridge 6.35 mm | PASS, see MINOR 1 |
| deck2 | 1 | 269.5 × 113 mm; smallest hole 2.5 mm; hole to edge 1.70 mm; match 0.003 mm | hole 1.78 mm; edge 0.97 mm; bridge 3.175 mm | PASS, see MINOR 1 |
| g10_bay | 1 | 302 × 86 mm; hole to edge 1.75 mm; match 0.013 mm | 0.97 mm; bridge 3.175 mm | PASS, see MINOR 1 |
| mylar_cap | 1 | 290.89 × 130.4 mm; web 4.43 mm; match 0.011 mm | 0.51 mm | PASS |
| mylar_spacer | 13 | 130.3 × 195.5 mm; the model uses 9, so 4 spare | max 1194 × 584 mm | PASS |
| bus_A | 2 | 134.81 × 25.00 mm; web 3.70 mm; tap hole Ø2.6 mm, no bends | bridge 0.94 mm | PASS |
| bus_B | 1 | same outline; tap centred, 0.36 mm from bus_A's | same | PASS |
| bus_pack_pos | 1 | 60.09 × 105.73 mm; bends 53.75 mm apart, up then down; hole edges to bend 9.88 / 10.55 mm; relief 6.35 mm deep; match 0.010 mm | joggle 12.9–95.3 mm; half die 8.0 mm; relief 4.95 mm | PASS |
| bus_pack_neg | 1 | 118.12 × 50 mm; same bends; hole edges to bend 10.83 / 13.41 mm; relief 6.45 mm deep; match within 0.10 mm | same | PASS |
| bus_mod_pos | 1 | 151 × 37.5 mm; web 3.14 mm; match 0.007 mm | bridge 0.94 mm | PASS |
| bus_mod_neg | 1 | 53.6 × 34 mm; web 2.24 mm; M4 tap drawn Ø3.3 (SCS table 3.41, it resizes) | tapping part 24.1 × 38.1 mm | PASS |
| bus_mod_in | 1 | 26 × 52 mm; web 3.74 mm; no deburr ordered (too small for it) | bridge 0.94 mm | PASS |
| strap_main | 1 | 37.5 × 81.05 mm; bends 25.27 mm apart, up then down; hole edges to bend 10.08 mm or more; match 0.007 mm | 12.9 mm; 8.0 mm | PASS |
| diffuser_f | 1 | 163.6 × 264.88 mm; four Ø3.4 mm holes; match 0.002 mm | hole 1.19 mm; edge 0.89 mm | PASS |

Lines: 22 judged, 21 PASS, 1 FAIL.

# Checks across parts
| Item | My number | Result |
|---|---|---|
| Order total | the 22 lines in `cad/bom_v17.py` add up to USD 1,875.01 | PASS |
| Bend allowance | 2.452 mm (5052, K 0.42, R 0.89 mm); 3.691 mm (copper, K 0.34, R 1.27 mm); both equal SCS's values | PASS |
| bus_C is a bus_A turned over | end for end, the tap lands at x 74.96 mm, same as bus_C; same edge; no bends; the slots take the round hole's change of end | PASS |
| Plates to body side tabs (12 screws) | within 0.01 mm | PASS |
| Plates to body floor tabs (2 screws) | 11.25 mm apart | **FAIL** |
| Lid to body clinch nuts (6) | x equal, z 307.53 against 307.54 mm | PASS |
| Floor slots, body to g10_floor | y ±46.00 mm on both | PASS |
| Deck 1 to deck 2 and to the bay plate | all shared standoff holes equal | PASS |
| Diffuser to end-plate taps | (±46.69, 102.25 / 164.5) mm on both | PASS |
| Bay plate to module bars; strap to bus_mod_in | centres equal | PASS |
| Coat thickness, 0.05–0.13 mm per side | clears the Ø5.5 plate holes and the 0.8 mm lid gap | PASS |
| Earth contact through coat | uses PEM threads, which SCS caps before coating | PASS |
| Hand work in the build steps | series-bar taps (step 00) and deck-2 pilots (step 9) are written; tab chasing isn't | FAIL (MINOR 2) |

# Not verified
- The live cart: options, warnings and uploaded files. I had no access. MB-31 is my only source that they match the DXFs.
- The SB175 D-hole against a real connector; the source itself marks it unconfirmed.
- Real bend angle and thickness spread on the first parts.
- The price of the corrected body_half_A.
- Whether SCS applies "bridge" or "hole to edge" to the G10 strips.

# Design review, pass 5: mechanics, iteration 4 (2026-11-30, main-battery-mech-review)

Note: the lead was editing tower17.py, clearance_v17.py and assembly_v17.py in the tree as I finished; I reviewed the state before those edits (not re-checked).

Basis: git 2253c5f (CAD ea7457e, outputs cfd88eb 19:48 UTC), the DXFs, `harness17_paths.json` (19:39), `harness17_ties.json` (20:10), ten Blender PNGs (19:52–20:29). Read-only; no CAD build, FE or Blender.
Labels: **[dxf]** measured by me, **[code]** read by me, **[ds]** I read the maker's sheet, **[calc]**, **[img]** seen in the render, **est.**, **not checked**.
My scripts: `/tmp/chris-review/p5_{dxf,bend,dist}.py`.

## 1. Verdict
**Not orderable yet: 1 blocker, 5 majors, 12 minors.** Iteration 4 fixed the carriage bolts properly. It did not fix the SB175: Anderson publishes the hole, it is a **Ø9.53 D**, and the bars have a round Ø8.3. Pass 3's "Ø8.1 scaled" was wrong, and the model and the hole table copied it. Same failure pattern as passes 2 and 3: the check passes because the number was never read off the part.

## 2. Findings

### BLOCKER
**B1. The SB175 contact does not enter the bars (M2 again).**
- Anderson SB175 sheet p. 59 ("Bus Bar Layout", PDF dated 2012, thierry-lequeu.fr/data/SB175-connector.pdf) [ds]: hole **ØL 9.53 (.375) with a flat, M 3.43**, pitch J 26.8. The PP180 sheet (RS 6c08ab81…pdf), same contact 180BBS, gives L 9.53, **M 8.20** [ds]. 8.20 = 9.53/2 + 3.43 [calc], so both agree: a D-hole, flat 3.43 from centre.
- The knurl on Farnell 2892209 p. 78 is eccentric, which is the D [ds, measured at 900 dpi: 137 px, one side 4.9 mm and the other 3.3 mm from the stud axis at 16.6 px/mm]. Averaging it to "Ø8.1–8.2" is the trap.
- DXF: `bus_mod_neg`, `bus_mod_pos` and `g10_bay` = circle Ø8.30 [dxf]. A 9.5 D-knurl doesn't go in, and a round hole has no anti-rotation.
- `fasteners17.py` holds "SB175 neck 8.1 scaled", so it passes.
- Consequences to carry through:
  - `bus_mod_neg`: hole to bar end x −39 falls from 2.25 to **1.6 mm** (rule 2.0) unless the bar grows ≥ 0.4 mm [calc]; + to − bar gap 12.5 → ≈ 12.
  - Mating face to bar: **88.9 for the SB175** (E 88.9, F 10.2). The model uses 89.8, which is the **PP180** row ("89.8 ref"). SB175 face is 2.6 mm above the lid, not 3.5 [calc].
  - Panel thickness J = 5.0–19.0; ours is 6.35 ✓ [ds, calc].
  - Seat ring if the body is round Ø12.7: ≈ 60 mm² → 2.9 A/mm² at 175 A [calc; body shape not checked].
- ⚠️ 2012 sheet on a third-party host. The 2018 sheet only says "see busbar contact drawing on website". Get that drawing, or buy one 180BBS, before cutting.

### MAJOR
**M1. Three joint bolts, including the service disconnect's, are held up only by Kapton.** [code][calc]
- Below the bay plate there is 25 mm to deck 1. With the nut off, the bolt drops ≈ 21–24 mm and its tip ends at z 241 (foot M6), 248 (node B M8), 245 (2151 M10). The pocket spans z 246.6–249.8, so M6 and M10 fall clear out and M8 stays only in the G10 pocket by its tip.
- The M6 foot nut comes off **every time the Z-strap is pulled**. If the tape has aged, the disconnect can't be refitted without lifting deck 2 and the bay.
- The flange bolts (node A, 5191) drop through the deck-1 window onto the pack strap/cell-top area with the cells live.
- Fix, 0 parts: a bead of epoxy round each hex head in its pocket. Better: press-in studs for the foot and the two flange joints (price and SCS insertion not checked).

**M2. About 1 m of slack wire isn't in the model.** [code][calc]
- GV14 leads are 380 mm, "not cut", modelled 159: **220 mm** has no home. Lid loops: A1, A2, PE ×2, button = **5 × 150 mm**, two of them 6.6 mm mains cables. Order lengths add 50 mm to each other run (1.2 m more).
- All of it lives above deck 2 / in the front corner, where mains already passes 6.3 mm from the strap against a rule of 6.0. "Mains ≥ 6 mm" is true only of a route without its loop. Nothing holds the loop once the lid is closed.
- Fix: model the loops folded with the lid shut, give the mains loop a tie point; have the vendor cut the GV14 leads to length or pick a stowage.

**M3. 16 of 26 runs still bend under 3 × OD** [calc, 4 mm chord; 17 at 2 mm]. Pass 3 said 17.

| Run | min R / OD | Run | min R / OD |
|---|---|---|---|
| A2 outlet | **0.9** | P4 | 1.8 |
| LED | **1.0** | B+ b | 1.9 |
| P2 | **1.25** | Button | 2.3 |
| P1b | **1.3** | LOAD+ a | 2.4 |
| B+ a | **1.45** | H1 | 2.45 |
| A1 inlet | 1.6 | GND | 2.8 |
| P3, P1a | 1.7 | PE out | 2.9 |
| LOAD+ b | 1.7 | | |

- Fair reading: LED, button, H1, A1, A2 are loose-conductor bundles, where 3 × *bundle* OD is too strict (A2's 5.8 mm is ≈ 2 × a 2.8 mm UL1015 core). The rest are single conductors: **all five 10 AWG leads, B+ a/b, LOAD+ a/b, GND.** P2's 7.2 mm radius is the worst real one.
- B+ a is 1.45 now; pass 3's bright spot (6.1) is gone.

**M4. Nine runs longer than 75 mm have no tie at all (of 26).** [calc from ties json] Coax 169, P2 167, P4 136, P1a 124, B+ b 122, chassis 93, PE in 84, PE out 79, LOAD+ b 77. P1b has a 162 mm gap; Chris's rule is 50. P2, P4, P1a are the heaviest cables in the box and sit at the rear, where the render looks worst.

**M5. Two of three fuse holders are still loose or only tied to wire.** [code][img]
- **LOAD+**: no tie in `harness17_ties.json`. 0.95 mm from the contactor can [calc], standing beside the MRBF it serves. It is the unfused side up to 42 mm in. Not fixed.
- **AC sense**: tied to two 22 AWG relay wires (Ø1.7). The 40 mm holder hangs on the thing it should support, over the relay; the tie is at the holder's edge. Cosmetic. And this tie is **newer (20:10) than `clearance.txt` and `assembly-check.txt` (19:48)**, commit says "unchecked".
- **B+**: the post tie works. One strap at mid-height lets it pivot (est.); two would not. Heat is nothing (5 A fuse, < 0.5 A average, est.). But: the fused lead leaves the bottom and turns at 1.9 × OD **4.1 mm from the 5191 bolt tip** (unfused pack +) and passes **1.35 mm over the contactor can** on a 122 mm untied loop [calc]. Wear-through there bypasses the 5 A fuse. Fix: exit upward / turn the holder over, or cut the holder (cut 1).

### MINOR
| # | Finding | Label |
|---|---|---|
| m1 | 5191 fuse service check moves `fuseholder_bplus` out of the way though it is tied to the post; `tie_` and `w_` are in `NOSWEEP` **and** `ALLOW` of the assembly script. Pass-3 m13 not fixed. The holder is outside the fuse prism (x ≤ 119.6, y ≤ 6 vs y 21–44), so the answer is probably still "clear"; the check doesn't prove it | code |
| m2 | G10 is waterjet ±.009″ (0.23 mm) at SCS. Hex pockets have 0.30 total on the flats (13.3 vs 13.0; 16.3 vs 16; 10.3 vs 10). Use +0.5. Corners fine | ds (SCS page), dxf |
| m3 | BOM has no fastener lines: M10 must be bought as **ISO 4017 (AF 16)**. DIN 933 M10 is AF 17 and won't enter 16.3; US M10 can be 15 (Machinery's Handbook, web summary) and would spin less securely | web, dxf |
| m4 | `FLG` head heights 8.1 / 9.2 vs one DIN 6921 table (Aspen): **9.4 / 11.4 max**; dc 17.9 / 21.8 and s 13 / 15 ✓. 19 mm is free below, so no clash | ds (reseller), calc |
| m5 | 5191 flange bolt: Ø21.8 on a 20 mm wide strap overhangs 0.9 each side; deck window leaves 1.1 (window 32.5 × 24). Seat on two sides only, OK but tight | dxf, calc |
| m6 | Claim "thread torque ≈ a third of head reaction" needs serration µ ≈ 0.3 on copper: [calc] 0.35 at µ 0.3, **0.87 at µ 0.12**. Bolt holds in both cases. State it so; holding with pliers to start is fine | calc |
| m7 | Blue Sea tab hole: `contactor-mounting.md` says **Ø9.525 ✓**, model cuts **10.3** (Eaton CF, `v16-decisions.md` l. 80). An M10 (major ≈ 9.8–10) passes only the second. Blue Sea: "mounts on 3/8″ studs" so 9.525 is probably the stud, est. Blue Sea's max torque 75 in-lb = 8.5 N·m (web) vs 12 N·m Eaton fuse page; no torque table in the repo for any joint | doc, web |
| m8 | + to − 10.9 is at the Ø15.9 washers. 26.8 − 15.88 = 10.92 ✓. Washer bore .281 on a ¼ stud floats 0.4 each: **10.1 worst case** [calc]; OK against 10, zero margin. Use a smaller-OD washer | calc |
| m9 | GV14 nut reach 1.4 mm (unchanged), M3 × 22 fan screw, A4 rod + all-metal nut: unchanged from pass 3 | code |
| m10 | Shell M4 taps are in 1.6 mm 5052 = 2.3 threads; rail taps 2.29 mm = 3.3 threads; fan taps 2.0 of 3.175 used. Low but lightly loaded | calc |
| m11 | `fasteners17.py` checks diameters only: not positions, not slots, not polygons, and any size listed for a part passes anywhere on it. Good idea, narrower than its docstring | code |
| m12 | Lid gap: 0.7 → highest tie now ≈ 1.8 below [calc, tie head est.] after the 1.3 cap. `clearance.txt` still prints 0.7. Coax 169 mm untied, 4.8 × OD bend ✓; the pigtail is ≥ 250, so ≈ 80 mm more loose coax (harnesses.md orders 180) | calc, code |

## 3. Pass-3 mechanical findings
| # | Status | Evidence |
|---|---|---|
| M1 carriage bolts | **Fixed.** No carriage bolts. DXF pockets AF 13.30 / 16.30 / 10.30 hexes, across-corners 15.4 / 18.8 / 11.8; round holes 8.6, 10.5, 6.6 = ISO 273 8.4–9.0, 10.5–11, 6.4–6.6 (M8/M10 normal checked on amesweb; rest from memory). Head dims match ISO 4017 (M10 AF 16 confirmed, wermac; heights from memory). Retention: M1 above | dxf, web |
| M2 SB175 | **Not fixed (B1).** The stud 25.4 and neck 4.57 are right, the hole is wrong | ds, dxf |
| M3 holders | **Partly.** B+ yes, AC-sense nominally, LOAD+ no | M5 |
| M4 bends | **Not fixed** 17 → 16 of 26 | M3 |
| M5 lid 0.7 | **Fixed in the tie file (≈ 1.8), not in the report** | m12 |
| M6 G10 in clamp | **Partly.** Pockets remove G10 at node B, 2151, foot (verified in DXF: copper hole smaller than pocket). GV14 and SB175 still clamp it; now documented with re-torque + mV test. 37 MPa reproduced: 6.25 kN / 169 mm² [calc] | dxf, calc |
| m1 GV14 ears 0.05 mm | Not changed (part ±0.5 per Sensata p. 3) | ds |
| m2 barrier base | **Fixed**: 7.5 mm past the seat in `contactor()` | code |
| m3 nut reach 1.4 | Not changed | code |
| m4 checks read own dict | **Not fixed**: `clearance_v17` still compares to `bay.GV14`. Partial answer is `fasteners17`, which repeats the error for SB175 | code |
| m5 T2 pad overhang | Not changed: ≈ 0.8 | not re-measured |
| m6 M3 × 22 | Not fixed | code |
| m7 galling | Not fixed (no note found) | grep, not exhaustive |
| m8 LOAD+ float | Electrical, not checked here | – |
| m9 GND/J202 path | Electrical, not checked here | – |
| m13 `tie_` skipped | **Not fixed** | code |

GV14 datasheet p. 3 re-read by me: 59.9, 55.7, 72.5, 80.5, 68.3, Ø5.8, 12.7, 26.7, M8 × 1.25, 10 N·m max all match the dict ✓ [ds]. Node A / 5191 heads vs G10: bay plate starts 4 mm from the node-A flange and the plate has no material at the 5191; deck windows clear (1.1 mm at 5191) ✓ [dxf, calc].

## 4. Renders
Basis caveat: open, harness, top predate the 20:10 label/tie commit. Chris has already been sent drafts.

**Beautiful (show these):** corner (captive nut, rail bend in its slot: best picture), module (the cassette explains itself), hero silhouette and facets, red/black, fuse/strap copper stack.
**Looks wrong:**
1. **"WE WILL WIN" isn't legible.** I could not read it without being told. Row 1 is "UE", row 2 looks like "III", row 3 like "INN". Letters are missing holes about 5 rows high inside a lit/dark checkerboard that is as strong as the letters; mid-left screw eats the first W. Turn the background uniform (all lit or all dark) round the letters, or light the letters, and render it square-on. This is the portfolio shot.
2. **Feet trims look like fangs.** [img, code] The band is cut by a flat plane at z +12 instead of square to the plate edge, so the ends flare into points standing off the corner radius (R 26.7). `feet()` fix: cut ends normal to the edge, or use a plain sole.
3. **"v17b_08_feet" has no feet in it.** It shows shell tabs and key slots; rubber trims and both end plates are hidden.
4. **Exploded and module are missing both pack straps** (`bus_pack_pos/neg`), so terminal and sense screws float over bare poles. First question in an interview.
5. Labels float: "B+ 5 A" on the contactor's lid and "LOAD+ 2 A" on the inverter edge in `open`/`top`, not on the holders.
6. Harness: rear corner is a knot (P1b, P2, P3, P4, P1a in free air); GV14 pair is a loose S over the contactor; B+ is a lone hoop; chassis wire is a 90 mm arch ending in mid-air. White cylinder floating by the LED board; bare LED board and fan hang in space.
7. Section: light pipe pokes out above the plate end; contactor, SB175 and node joints aren't in the cut. All connectors are blank boxes; the BMS is a featureless slab beside a detailed harness.

## 5. Next cuts (parts first, then grams)
| # | Cut | Saves | Risk |
|---|---|---|---|
| 1 | **Fuses on the BMS board** for B+, LOAD+, AC sense; one ring lead each straight to J3/J6, ≤ 178 mm as W3 requires (B+ ring to J3 ≈ 100, LOAD+ ≈ 110, AC ≈ 128 est.) | 3 ATM holders ($28), 6 crimps, 3 ties, ≈ 200 mm wire, ≈ 60 g est.; M5, the B+ loop and LOAD+ clash vanish | pcb rev; ABYC 7 in figure is from memory; unfused run must be sleeved |
| 2 | GV14 leads cut by the vendor | 220 mm | none (T2 allows vendor) |
| 3 | Merge the two PE leads into one ring with a jumper at the inlet | 1 lead, 1 crimp, ≈ 80 mm | check the mains rule |
| 4 | Feet: four stick-on soles or none, not formed trim | 4 → 0 formed parts, and the ugliest detail | Chris |
| 5 | Tray floor windows (pass-1 option) | ≈ 130 g | not checked |
| 6 | Shelf + tie holes: route P3/P1b on the bay plate edge instead | 6 holes, tab of deck 2, ≈ 15 g est. | routing |
| 7 | End plates: 678 g each [calc], FE already over yield at 30 kN, so **no** mass cut | – | keep |

## 6. Embarrassing at a Tesla interview
1. A 175 A connector that doesn't fit its busbar for the second iteration running, with the maker's hole published.
2. A service disconnect whose bolt is taped up.
3. "Bend radius rule 3 × OD" broken by every power cable, and ties at 50 mm on fewer than half.
4. Outputs stamped PASS that are older than the model they certify; a table that checks scaled guesses.
5. 1 m of unmodelled slack inside a box whose lid gap is argued to 0.1 mm.
6. The illegible motto on the cover picture.

**Would impress:** hex-pocket joints (no G10 in clamp at three of five), the cassette, the fastener table as an idea, the contactor modelled from the drawing.

## 7. Claims still false
| Where | Claim | Reality |
|---|---|---|
| README Checks | + to − 12.5 | 10.9 (`clearance.txt`) |
| README Checks | "iteration 3" | iteration 4 outputs |
| README SB175 | face 3.5 mm above the lid | 2.6 (88.9, not 89.8) |
| README what-changed | rear plate 7.95 mm behind the footprint | 9.75 (XR −165.75); code comment says −163.95 too |
| README packing table | box 336.9 | 338.7 |
| README deviations | deck-2 posts (−150, −15), (104.5, −20) | (−150, −17), (104.6, −18.4) |
| README step 15 | B+ ring under the **foot** nut | strap-top nut |
| README images | current | 12:51–13:12, before iterations 3 and 4 |
| budget.md header | "current SCS [SCS price]"; table [SCS price] | [SCS price]; table lists deleted fan spacer, floor, frame, cheeks, bridge |
| budget.md | fasteners, 3 holders | 2 holders priced; no bolt lines |
| harnesses.md §3 | J3 x −73, J210, J9, NTC, B+ ring under the foot, coax 187 / ≥ 250 | J3 at +x, J9/J210 gone, strap-top, 169 |
| harnesses.md §3b | coil 108, B+ holder starts 100 mm, P2 148, LED 177, coax order **180**, J9 row | 159, 59, 167, 196, ≥ 250 pigtail |
| harnesses.md §7 | 20 ties | 23 entries in the json |
| structure.md §4 | M6 "option (a) … not done" beside "Done (D36)" | done |
| contactor-mounting | Blue Sea hole Ø9.525 ✓ | contradicts model 10.3 |

**Not checked:** body shape of 180BBS, current Anderson website drawing, Blue Sea's own drawing (site 403), SCS minimum bridge for G10, loose-wire drops or vibration, NPB-360 / NTS-400P hole depth, any new CAD build, electrical findings.

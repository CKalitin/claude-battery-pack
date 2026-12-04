# Enclosure material and finish (written 2026-11-27)

Closes the CLAUDE.md documentation gap "enclosure material and Roadster-red powder coat: no rationale or SendCutSend finish options recorded". The choices themselves date from v5–v16 (5052 shell, 6061 plates, gloss red from v12). This page records why they hold and what else SendCutSend offers.

## 1. Requirements
| # | Requirement | Source |
|---|---|---|
| E1 | SendCutSend or catalog only; SCS order < $2,000 | owner-req §2 |
| E2 | Shell bent from sheet (L-halves, 30° facets, lip, lid) | v13 |
| E3 | Carries the 1 g handle load and the pack's ≈ 25 kg ⚠️ | structure.md, v16-structure.txt |
| E4 | Chassis is protective earth (inlet PE, outlet ground), so it must conduct and bond | review M7 |
| E5 | Walls help shed heat (U ≈ 4 W/m²K through the wall, cooling model) | cooling.md |
| E6 | Looks good: gloss colour, crisp hole grids | owner |

## 2. Material
| Option | Bends (E2) | Mass of the option D shell, ≈ 0.36 m² of sheet | Notes | Verdict |
|---|---|---|---|---|
| **5052-H32 aluminium .063 (shell)** | ✓ the standard bendable aluminium at SCS; tight radii | 0.36 m² × 1.6 mm × 2.68 g/cm³ ≈ **1.5 kg** | Conducts and bonds; corrosion-resistant | **✓ shell and lid** |
| **6061-T6 aluminium (flat plates: .125 front/rear, .313 module end plates)** | ✗ T6 cracks on tight bends, but these parts are flat | — | Stiffer and stronger (yield ≈ 276 vs 193 MPa ⚠️ handbook values) where the plates carry the rods and the handle load | **✓ plates** (D31: .187 → .125 saved ≈ $128) |
| Mild steel (.060) | ✓ | ≈ **4.3 kg** (7.85 g/cm³) | Heavier for no structural need; rusts at every chip in the coat | ✗ +2.8 kg |
| 304 stainless | ✓ | ≈ 4.4 kg | No coat needed, but the look is not red | ✗ mass, look |
| 7075-T6 | ✗ poor bending | — | — | ✗ |

**SCS powder coat (sendcutsend.com/services/powder-coating, read 2026-11-27):**
- Applies to all 7 SCS powder-coat materials (5052, 6061, 7075, 4130, mild steel, 304, 316), .048–.750″ thick.
- Max part 30 × 36″ (762 × 914 mm) ✓ for the option D shell.
- Min hole Ø .063″ ✓ (grid holes Ø4.8).
- +3–5 days.

## 3. Finish
SCS offers **15 colours:**

| Black | Grey | White | Colours |
|---|---|---|---|
| Gloss, Matte, Textured, Wrinkle | Gloss, Metallic, Textured | Gloss, Matte | Gloss Blue, Bronze, Gloss Green, Safety Orange, **Gloss Red**, Gloss Yellow |

- **Gloss Red is the colour used since v12.** "Roadster red" is the design name; SCS calls it **Gloss Red**, and there is no custom-colour option.
- The other parts stay as they are: copper bare, G10 natural, the white acrylic diffuser.
- ⚠️ **Not checked:** SCS's exact RAL or Pantone for Gloss Red, and whether masking is offered for grounding pads. The PE bond lands under an existing front-plate screw, which scrapes through the coat; a star washer would be a better guarantee.

## 4. Open items
- ⚠️ Re-quote the shell from the tower17 flats (docs/budget.md scaled it).
- ⚠️ PE bond through the powder coat: star washer, or a masked pad if SCS offers masking.

## Earthing of powder-coated parts (overnight audit 2026-12-03, F4) ⚠️ open
- SCS offers no masking. The body halves and the lid are joined only through coated faces and coated threads, so they are not reliably bonded to PE. The lid carries the IEC inlet and the NEMA outlet.
- Plan: one bond point per coated part (lid, half A, half B): an internal-tooth washer under a screw on a bare spot, or an SCS flush stud (capped during coating) with a ring and a green/yellow jumper to the PE lug. Bench bond test after assembly (low resistance at high current ⚠️ exact clause and limit to be read from the applicable standard).
- To model with the lid parts (next batch).

## Plates finish (Chris, 2026-12-03, MB-22: "Black on both plates, go ahead"; "Rear plate must be as beautiful as the front!")
- Front and rear plates: 5052 .125 (MB-22 decost), SendCutSend **Matte Black** powder coat, identical (Chris MB-22 "Decision: A"). Shell (body halves, lid) stays Gloss Red.
- PE bonding through the coated plates: the plate screws bite through the coat with star washers at the PE and IMD lugs; bench bond test (as for the lid).

## Protective earth through powder coat: bonded design (2026-12-04, supersedes the two sections above)
**Rule:** mech-design hard rule 15 / LESSONS 50: every coated metal part is earthed through bare metal; no star or tooth washer is relied on to bite through coat. SCS offers no masking service.

**What SCS does (hardware catalog popups, sendcutsend.com/guidelines/hardware/catalog/, read 2026-12-04 headless):**
| SKU | Thread | Hole H (+.003/−0) | K edge = N bend | M same SKU | Above sheet | Sheet (aluminium) |
|---|---|---|---|---|---|---|
| FH-M3-10 (flush stud) | M3, .393″ | .121″ (3.07) | .250″ (6.35) | .312″ | head flush, "may sit raised .015″" | .040–.250″ |
| FH-M4-12 (flush stud) | M4, .472″ | .159″ (4.04) | .283″ (7.19) | .364″ | as above | .040–.250″ |
| S-M3-0 (clinch nut) | M3 | .168″ (4.27) | .250″ (6.35) | .336″ | .059″ (1.5) | .040–.500″ |
| S-M4-0 (not used) | M4 | .212″ | .272″ | .379″ | .079″ (2.0) | .040–.500″ |
| F-M4-1 flush nut (not used) | M4 | .290″ | .283″ | .428″ | 0 | .063–.090″ |
| F-M4-2 flush nut | M4 | .290″ (7.37) | .283″ (7.19) | .428″ | 0 (flush both faces) | .090–.500″ |
- SCS guidelines: "Hardware is installed before powder coating, hardware will be capped/plugged before coating". ⚠️ No hardware price is published ("as low as $0.40 per hole", SCS blog 2025-09-03); price in the live cart. ⚠️ Not uploaded to the live cart yet.

**Design (cad/tower17.py BOND_PLATE / BOND_BODY / bond_studs / bond_clinch / bond_nuts; harness17 BOND_R):**
| Part (coat) | Hardware | Where (mm) | On it | Stack |
|---|---|---|---|---|
| Front plate (Matte Black) | FH-M4-12 stud | y 75, z 324 | PE ring (single lead from the PE splice) + body-B jumper; DIN 6797 J M4 + DIN 985 M4 nyloc | 8.8 projection vs 7.1 + 2 threads ✓ |
| Rear plate (Matte Black) | F-M4-2 flush nut × 2 | y −49 and +49, z 324 | −y: IMD chassis ring (H2b) + body-A jumper, DIN 6797 J M4, ISO 7380 M4 × 5; +y: body-B jumper, M4 × 4 | tips 0.3 / 0.5 inside the outer face, 2.9 / 2.7 mm engagement |
| Body half B (Gloss Red) | S-M3-0 clinch nut × 2 | x 132 and −124, z 304 (wall, under the lid skirt) | M3 ring, DIN 6797 J M3, ISO 7380 M3 × 4 into the nut | ends 4.35 mm in from the wall (y 81.05) |
| Body half A (Gloss Red) | S-M3-0 clinch nut | x −120, z 304 | as body B | as body B |
| Lid (Gloss Red) | FH-M3-10 stud (unchanged) | (167.5, 60) | lid lead from the PE splice (150 mm loop) | — |

**Why the walls take clinch nuts, not studs (found by the assembly sweep, run 1 of 2026-12-04):** every part lowered into the shell (module end plates, deck 1, deck 2, bay plate, charger) reaches |y| 79.0, and the wall's inner face is at 85.4. An FH-M4-10 stud reaches 77.0, inside that envelope, so it blocked five parts on the way in. A clinch nut head (1.5) + ring (0.8) + washer (0.4) + button head (1.65) ends at 81.05, 2.0 mm outside it. The screw tip stops 0.3 mm inside the outer face (M3 × 4: 4.0 = 0.4 + 0.8 + 1.5 + 1.3 into the 1.6 sheet; 2.8 mm thread engagement), so nothing pokes into the 0.8 mm lid-skirt gap. Same SKU as the lid-screw clinch nuts already in the walls. The wall x positions avoid the module's side pads (|x| 146.9–156.9, which rub the wall on the way down) and keep M .336″ from the lid nuts (x 144.87, −135.13); each has a straight 6 × 45 mm hex-driver path at its step.
**Why the rear plate takes flush nuts, not studs (run 2):** nothing may stand off the rear plate while the module goes in: the G10 floor reaches x −161.9 (3.85 mm from the plate) for |y| ≤ 65.9, and the rods / rod nuts take |y| 66–78 (studs at |y| 75 and then 49 both blocked a part). A flush nut has nothing proud; the screw and rings go on at step 9b. |y| 49 keeps the rings off the fan (|y| ≤ 40) and the flex tail (+y 57.9–67.1).
**The front stud** is pressed in the front plate, which goes on at step 4 (slides along −x), so it is never in the path of anything lowered.

**Path from the PE splice to every panel (each joint bare metal):** splice → PE ring → front stud (front plate). Front stud → jumper w_pe_bf → body B front clinch-nut screw (body B). Body B rear screw → jumper w_pe_lb → rear +y flush-nut screw (rear plate) → plate → rear −y screw → jumper w_pe_la → body A rear screw (body A). Splice → lid lead → lid stud (lid). The rear plate links the two halves; no jumper crosses the pack. The jumpers run in the 79–85.4 band along the walls (outside every lowered part), under the lid nuts, then behind the flex tail along the rear plate face.
- The IMD chassis reference (BMS H201, H2b) lands on the rear −y screw: bare metal, bonded through the chain above.
- The 14 plate screws are all plain fixings; none carries earth.
- Wall bond: current goes ring → tooth washer → screw head → screw thread → capped (bare) nut thread → clinch knurl → aluminium. Studs: ring → ring → tooth washer → nyloc → stud thread → knurl.
- Losing options: a tooth washer under a plate screw (bites through coat: rule 15); a scraped spot (hand work, uncontrolled); FH-M4 studs in the walls (inside the lowered parts' envelope: blocked 5 parts in the sweep); FH-M4 studs in the rear plate (G10 floor and rods sweep past); S-M4-0 nuts in the walls (head 2.0, stack ends at 79.9: 0.9 mm from the envelope); F-M4-1 flush nuts (1.6 mm of thread, and M4 × 3 isn't a stock screw); rear studs at |y| 75 (rod column); a jumper across the pack top from A to B (flex tail lay-down arc, relay plug path); one wire per part back to the splice (8 ends in one splice, two leads > 300 mm).
- **Bench bond test before mains:** 4-wire low-ohm meter from the C14 inlet's PE pin to each of front plate, rear plate, body A, body B, lid (on a stud thread or a scraped test spot), pass ≤ 0.1 Ω ⚠️ in-house limit, to be checked against the standard the pack is built to. Repeat after any service that removes a ring.
- ⚠️ M3 ring (TE, #4/#6 stud, 18 AWG) and ISO 7380 M3 × 4 stock not read; the coat on the clinch-nut head face is irrelevant to the path but not stated by SCS.

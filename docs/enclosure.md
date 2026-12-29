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
- ⚠️ **Not checked:** SCS's exact RAL or Pantone for Gloss Red, and whether masking is offered for grounding pads. ~~The PE bond lands under an existing front-plate screw, which scrapes through the coat; a star washer would be a better guarantee.~~ Superseded by D58 (bonded design, below): every bond is on bare PEM thread.

## 4. Open items
- ⚠️ Re-quote the shell from the tower17 flats (docs/budget.md scaled it).
- ~~PE bond through the powder coat: star washer, or a masked pad if SCS offers masking.~~ Closed by D58 (bonded design below).

## Earthing of powder-coated parts (overnight audit 2026-12-03, F4) ⚠️ open
- SCS offers no masking. The body halves and the lid are joined only through coated faces and coated threads, so they are not reliably bonded to PE. The lid carries the IEC inlet and the NEMA outlet.
- Plan: one bond point per coated part (lid, half A, half B): an internal-tooth washer under a screw on a bare spot, or an SCS flush stud (capped during coating) with a ring and a green/yellow jumper to the PE lug. Bench bond test after assembly (low resistance at high current ⚠️ exact clause and limit to be read from the applicable standard).
- To model with the lid parts (next batch).

## Plates finish (Chris, 2026-12-03, MB-22: "Black on both plates, go ahead"; "Rear plate must be as beautiful as the front!")
- Front and rear plates: 5052 .125 (MB-22 decost), SendCutSend **Matte Black** powder coat, identical (Chris MB-22 "Decision: A"). Shell (body halves, lid) stays Gloss Red.
- ~~PE bonding through the coated plates: the plate screws bite through the coat with star washers at the PE and IMD lugs.~~ Superseded by D58: plates are bonded through PEM hardware on bare thread (bonded design below); bench bond test.

## Protective earth through powder coat: bonded design (2026-12-04, supersedes the two sections above)
**Rule:** mech-design hard rule 15 / LESSONS 50: every coated metal part is earthed through bare metal; no star or tooth washer is relied on to bite through coat. SCS offers no masking service.

**What SCS does (hardware catalog popups, sendcutsend.com/guidelines/hardware/catalog/, read 2026-12-04 headless):**
| SKU | Thread | Hole H (+.003/−0) | K edge = N bend | M same SKU | Above sheet | Sheet (aluminium) |
|---|---|---|---|---|---|---|
| ~~FH-M3-10~~ (flush stud, the lid's until MB-47) | M3, .393″ | .121″ (3.07) | .250″ (6.35) | .312″ | head flush, "may sit raised .015″" | .040–.250″ |
| FH-M4-12 (flush stud) | M4, .472″ | .159″ (4.04) | .283″ (7.19) | .364″ | as above | .040–.250″ |
| S-M3-0 (clinch nut) | M3 | .168″ (4.27) | .250″ (6.35) | .336″ | .059″ (1.5) | .040–.500″ |
| S-M4-0 (not used) | M4 | .212″ | .272″ | .379″ | .079″ (2.0) | .040–.500″ |
| F-M4-1 flush nut (not used) | M4 | .290″ | .283″ | .428″ | 0 | .063–.090″ |
| F-M4-2 flush nut (not used since review-pebond M2) | M4 | .290″ (7.37) | .283″ (7.19) | .428″ | 0 on the press face only: PEM A max 2.3 mm, so flush both faces only in a 2.32 sheet | .090–.500″ |
- SCS guidelines: "Hardware is installed before powder coating, hardware will be capped/plugged before coating". ⚠️ No hardware price is published ("as low as $0.40 per hole", SCS blog 2025-09-03); price in the live cart. ⚠️ Not uploaded to the live cart yet.

**Design (cad/tower17.py BOND_PLATE / BOND_BODY / bond_studs / bond_clinch / bond_nuts; harness17 BOND_R):**
| Part (coat) | Hardware | Where (mm) | On it | Stack |
|---|---|---|---|---|
| Front plate (Matte Black) | FH-M4-12 stud | y 75, z 324 | chassis-lead ring F1 (Panduit PN18-8R-C, tongue −y) + body-B jumper ring F2 (tongue 46° toward −y, sleeve beside F1's); DIN 6796 M4 conical spring washer (McMaster 91477A141, h 1.3) + ISO 4035 M4 thin nut, zinc-plated steel class 04 (McMaster 90695A035, 2.2) (review-pebond5 M1; history: a DIN 985 nyloc, a plain nut + tooth washer, an all-metal lock nut) | worst case (PEM L − 0.4, SCS .015″ raise, coat, sheet tol, max tongues, washer and nut at h max) 2.60 mm past the nut ≥ 1.4 ✓ (tower17.stud_past; 2.38 with the old 1.07 splice tongue) |
| Rear plate (Matte Black) | S-M3-0 clinch nut × 2, **install face inside** (head 1.5 on the inner face) | y −49 and +49, z 324 | −y: IMD chassis ring (H2b) + body-A jumper, DIN 6796 M3 spring washer, ISO 7380 M3 × 5; +y: body-B jumper, M3 × 4 | whole 2.27 mm nut thread engaged; tips 1.7 / 1.9 inside the outer face; nothing on the rear exterior |
| Body half B (Gloss Red) | S-M3-0 clinch nut × 2 | x 132 and −124, z 304 (wall, under the lid skirt) | M3 ring, DIN 6796 M3 spring washer, ISO 7380 M3 × 4 into the nut, install face inside | ends 4.35 mm in from the wall (y 81.05) |
| Body half A (Gloss Red) | S-M3-0 clinch nut | x −120, z 304 | as body B | as body B |
| Lid (Gloss Red) | FH-M4-12 stud | (123, 39): 12.1 to the outlet cut-out, 20 to the inlet's (K = N 7.19), more than 25 to every lid edge and bend | **four rings, one per earth lead** (all Panduit PN18-8R-C, `lid_pe_ring_*`), from the lid: outlet 238°, inlet 69°, charger 291°, chassis lead to the front stud 121° (from +x toward +y); DIN 6796 M4 conical spring washer (concave to the rings) + ISO 4035 M4 thin nut, 1.6 N·m, the front stud's stack | worst case 2.48 mm past the nut ≥ 1.4 ✓ (fasteners17.stud_thread) |

**Why the walls take clinch nuts, not studs (found by the assembly sweep, run 1 of 2026-12-04):** every part lowered into the shell (module end plates, deck 1, deck 2, bay plate, charger) reaches |y| 79.0, and the wall's inner face is at 85.4. An FH-M4-10 stud reaches 77.0, inside that envelope, so it blocked five parts on the way in. A clinch nut head (1.5) + ring (0.8) + washer (0.4) + button head (1.65) ends at 81.05, 2.0 mm outside it. The screw tip stops 0.3 mm inside the outer face (M3 × 4: 4.0 = 0.4 + 0.8 + 1.5 + 1.3 into the 1.6 sheet; the whole 2.27 mm nut thread engaged, PEM T 1.5 + A 0.77; the last 0.5 mm runs in the clear hole), so nothing pokes into the 0.8 mm lid-skirt gap. Same SKU as the lid-screw clinch nuts already in the walls. The wall x positions avoid the module's side pads (|x| 146.9–156.9, which rub the wall on the way down) and keep M .336″ from the lid nuts (x 144.87, −135.13); each has a straight 6 × 45 mm hex-driver path at its step.
**Why the rear plate takes head-inward clinch nuts, not studs (run 2; nut type changed by review-pebond M2, 2026-12-04):** nothing tall may stand off the rear plate while the module goes in: the G10 floor reaches x −161.9 (3.85 mm from the plate) for |y| ≤ 65.9, and the rods / rod nuts take |y| 66–78 (studs at |y| 75 and then 49 both blocked a part). An S-M3-0 head stands 1.5 mm proud, leaving 2.35 mm to the G10 floor path (swept in the full run); the screw and rings go on at 0b on the loose rear plate, which then goes on after the module (step 1b; review-pebond2 M1; was 10b, where no torque tool reached). |y| 49 keeps the rings off the fan (|y| ≤ 40) and the flex tail (+y 57.9–67.1).
- **Why not the F-M4-2 flush nut first chosen (review-pebond M2):** PEM's F-M4-2 is 2.3 mm long (A max), flush on both faces only in a 2.32 mm sheet. In the 3.175 plate it leaves a Ø7.37 × 0.875 mm counterbore on one face. Pressed from outside (SCS's load direction) the screw engaged only 1.8–2.0 mm and the ring bridged the counterbore on a 0.5 mm coated land; pressed from inside the screw loads it in pushout and the pit shows on the rear exterior. The model had filled the whole plate thickness and the check read the plate constant, so it passed 2.9 mm. The head-inward S-M3-0 clamps on its own head (internal clamp), uses the same SKU and screw family as the walls, and leaves the rear face untouched. SCS offers no S-M3-1/-2 (catalog 2026-12-04: S-M3-0 only).
- **Install face (SCS: "set the install face in the app"):** every S-M3-0 (walls, rear plate, lid-screw nuts) **inside**; FH-M4-12 front and lid studs **outside** (head flush on the outer face). Also printed in bom.md for the cart.
- **Thread engagement exception (review-pebond MINOR 4):** the in-house rule is ≥ 1 d in steel (3 mm for M3). An S-M3-0 has 2.27 mm of thread (4.5 pitches), and SCS offers no longer M3 clinch nut. Accepted: PEM rates the joint by its own figures (5052-H34: pushout 280 N, torque-out 0.9 N·m), and a bond joint carries only its own clamp (≈ 670 N at 0.4 N·m). `fasteners17.py` checks every bond screw engages the whole PEM thread (positive control: the old F-M4-2 joint is rejected).
- **Torques (review-pebond M1; docs/torque.md, checked by `fasteners17.py` against PEM ratings):** S-M3-0 bonds **0.4 N·m** (torque-out 0.9; the head-side stack puts all the torque on the knurl, so a hand-tight key can spin the nut: torque driver only); FH-M4-12 + DIN 6796 M4 + ISO 4035 M4 thin nut **1.6 N·m** (review-pebond5 M1; history: a nyloc, a plain nut, an all-metal lock nut) (rec 2.1, torque-out 2.9); the lid stud is an FH-M4-12 with the same stack and torque since MB-47 (it was an FH-M3-10 with a nyloc at 0.9 N·m total). **Tools and steps (review-pebond2 M1):** the five S-M3-0 bonds are torqued on the bench at step 0 / 0b, wall nuts on the loose body halves and rear nuts on the loose rear plate, with the torque driver (Multicomp MP014810 0.1–1.2 N·m: it fits nowhere in the filled pack); the front-stud nut on the loose front plate on the bench (step 0) with the larger driver (Multicomp MP014811 1–6 N·m) + 7 mm deep socket: in place, the body-B wall is 10.4 mm from the stud axis and no torque tool head fits (a CDI 501MRMH click wrench is swept as the positive control and is blocked). The rear stacks are torqued on the loose rear plate, which goes on after the module (step 1b): fitted first, they stand 5.2 mm proud where the G10 floor passes 2.35 mm from the plate, and a floor notch fails the 1.6 mm web rule (0.23 mm). Both tool envelopes are swept in assembly_v17. **No 24 h re-torque: repeat the bond test at 24 h** (the coat under each ring stack creeps, MINOR 5; creep shows as resistance).
- **Coat in the clamp (review-pebond MINOR 5):** the ring stacks sit on coated faces (plate face under the front stud's first ring; the nut head faces may also carry coat ⚠️ SCS caps only the thread). The current path is the bare thread, which needs preload; µm of coat creep takes most of it. Accepted with the 24 h repeat bond test (review-pebond2 M1 replaced the 24 h re-torque, which no tool could reach). The metal-only clamp the review suggested (DIN 439 thin nut under the rings on the front stud) needs an FH-M4-15, which SCS does not offer (catalog 2026-12-04: FH-M4-6/8/10/12).
**The front stud** is pressed in the front plate, which goes on at step 4 (slides along −x), so it is never in the path of anything lowered.

**Path from the lid's earth stud to every panel (each joint bare metal):** inlet PE, outlet G and A1's PE, one ring each → lid stud (lid). Lid stud → chassis lead w_a3_pe_ch (tied along A1, the only lid-to-body earth lead) → ring F1 → front stud (front plate). Front stud → jumper w_pe_bf → body B front clinch-nut screw (body B). Body B rear screw → jumper w_pe_lb → rear +y clinch-nut screw (rear plate) → plate → rear −y screw → jumper w_pe_la → body A rear screw (body A). The rear plate links the two halves; no jumper crosses the pack. The jumpers run in the 79–85.4 band along the walls (outside every lowered part), under the lid nuts, then behind the flex tail along the rear plate face.
- The IMD chassis reference (BMS H201, H2b) lands on the rear −y screw: bare metal, bonded through the chain above.
- The 14 plate screws are all plain fixings; none carries earth.
- Wall bond: current goes ring → spring washer → screw head → screw thread → capped (bare) nut thread → clinch knurl → aluminium. Studs: front ring → ring → DIN 6796 M4 spring washer → ISO 4035 thin nut (review-pebond5 M1); lid: the same stack as the front stud; → stud thread → knurl.
- Losing options: a tooth washer under a plate screw (bites through coat: rule 15); a scraped spot (hand work, uncontrolled); FH-M4 studs in the walls (inside the lowered parts' envelope: blocked 5 parts in the sweep); FH-M4 studs in the rear plate (G10 floor and rods sweep past); S-M4-0 nuts in the walls (head 2.0, stack ends at 79.9: 0.9 mm from the envelope); F-M4-1 flush nuts (1.6 mm of thread, and M4 × 3 isn't a stock screw); F-M4-2 flush nuts in the rear plate (2.3 mm long in a 3.175 plate, review-pebond M2); rear studs at |y| 75 (rod column); a jumper across the pack top from A to B (flex tail lay-down arc, relay plug path); one wire per part back to the splice (8 ends in one splice, two leads > 300 mm).
- **Four rings on the lid stud (24 Dec):** the losing option is one ring crimped on all four leads (rejected: TE 35605): three of the leads come from different places, so that crimp could only be made at the end, over the live pack. With one PN18-8R-C per lead every cable arrives finished. The old stud place (167.5, 60) had room for one sleeve only (outlet at x ≤ 159.8, front plate at x 175.5), so the stud moved to (123, 39). Searched: every place at least 8 mm from a cut-out, sleeves at least 50° apart, then a dressed route for each lead. Others tried: (124, 41), (122, 37) and (120, 41) (as good, routes up to 13 mm longer); (115, 50), on the outlet's centre line and so the best looking from above (rejected: the chassis lead finds no route there with the sleeves 60° apart); (127, 25) and (120, 30), between the two cut-outs (rejected: only three of the four leads can be routed).
- **Splice on the lid (MB-47, 19 Dec, D-row in v16-decisions.md):** the losing option is the old splice on the front-plate stud, which sent three earth leads (inlet, outlet, lid bond) across the lid gap, each with a 150 mm service loop. Chris: "it'll be a horrible, horrible assembly nightmare for me to take the lid on and off with all of these ground wires floating around." Now one chassis lead crosses, tied to A1.
- **Bench bond test before mains (review-pebond MINOR 7):** bench supply at **5 A DC for 60 s** (was 10 A; Chris's supply gives 5 A, 29 Dec 2026, limit unchanged; read at 5 s and 60 s, tug the lead), current in at the front PE stud before the lid is wired (step 16) and at the C14 inlet's PE pin after (step 17), out at each test point; read V across the same two points; pass V/I ≤ 0.1 Ω ⚠️ in-house limit (IEC 62368-1 §5.6.6-style test at ≈ 200 % of the protective rating; clause not read). Test points are bare threads of a **different** PEM part in each panel, so the bond part's own knurl joint is in the path: body A and body B at a lid-screw clinch-nut thread (lid off; probe with an M3 screw run into it); rear plate proven by the body-A reading (it is in series); front plate and lid: only their own bond stud is bare, so their knurl joint is accepted unmeasured ⚠️. Never scrape coat for a test spot.
- **Service breaks the chain (review-pebond MINOR 6):** the bond is a series path PE → front stud → body B → rear plate → body A. Removing the front-stud nut (front-plate service) disconnects body B, the rear plate and body A (only the lid stays earthed); removing the rear plate disconnects body A and the IMD chassis reference. Lid removal keeps every bond. **Rule (README):** service only with mains unplugged and the Z-strap out; front plate: re-torque its stud nut with the plate slid 40 mm out on its leads; a wall or rear-plate bond: full teardown to step 0 (review-pebond3 MINOR 6, accepted in D58); then repeat the bond test. Landing the incoming PE on a body PEM (so both plates become spurs) was the other fix; not taken now because it re-routes the lid's earth leads ⚠️ open.
- **Conductor size ⚠️ NOT CHECKED (review note 12):** 18 AWG jumpers and the PE leads are not yet sized against the upstream protective device (15/20 A branch circuit, inverter AC output) or a named standard.
- ⚠️ M3 ring (TE, #4/#6 stud, 18 AWG) drawing not read. Screw sources: hardware-bom S14 (M3 × 4), S16 (M3 × 5).

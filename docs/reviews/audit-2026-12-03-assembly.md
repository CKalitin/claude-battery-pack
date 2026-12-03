# Audit: fasteners, standoffs, thread engagement, tool access, assembly sequence (v17-audit-base, 41f2d10)

Reviewer: independent (did not write the design). Date 2026-12-03. Source read: `cad/tower17.py`, `cad/bay17.py`, `cad/concepts/contactor/lib.py`, `cad/assembly_v17.py`, `cad/fasteners17.py`, `cad/ties17.py` (header), README v17, assembly-check.txt, docs/bom.md, docs/torque.md, docs/structure.md, full_run.log. Numbers below come from the model's own constants (tower17/bay17 imported, no build). No CAD was built and the STEP was not loaded (2.9 GB free, CAD rule).

## Verdict
**Not ready to order the fastener set, and one SCS part (module end plates) has a pocket that the specified nut doesn't fit.** There is 1 BLOCKER, 13 MAJOR and 12 MINOR findings. Most fixes are BOM or length changes. The BOM has no fastener lengths. Several modelled lengths are non-stock. Four joints don't engage their nut or thread properly. The checker never checks tool access for about 70 fasteners, and it treats wires and the flex as invisible obstacles in every part sweep.

## BLOCKER
**B1. The end-plate captive-nut pockets don't fit the specified nut** (`tower17.py` `NUT_W, NUT_H = 7.0, 2.9`, `tslot()`; 12 pockets: 8 hold-down and 4 deck-1 standoff).
- The model calls the nut an "ISO 10511 thin nyloc, 2.9 high" and cuts a 3.1 mm window for it.
- **2.9 mm is DIN 985's minimum metal height (m), not the nut's height.** A real M4 DIN 985 / ISO 10511 nut is **5.0 mm** tall:
  - [McMaster DIN 985 table](https://www.mcmaster.com/products/din-985-nuts/): M4, 7 mm wide, 5 mm high;
  - [Würth DIN 985 M4](https://eshop.wuerth.de/Hexagon-nut-low-profile-with-clamping-piece-non-metal-insert-DIN-985-A2-stainless-steel-plain-NUT-HEX-SLOK-DIN985-A2-WS7-M4/03914.sku/en/US/EUR): 5 mm;
  - [Zoro M4 nylon insert](https://www.zoro.com/zoro-select-nylon-insert-lock-nut-m4-070-18-8-stainless-steel-not-graded-plain-5-mm-ht-50-pk-m517300400001/i/G5355856/): 5 mm.
  - The [RS](https://uk.rs-online.com/web/p/products/524304) listing shows 2.90 mm, but that is the m value.
- A plain DIN 934 M4 nut (3.2 mm) doesn't fit the 3.1 mm window either.
- `docs/structure.md` §3 depends on these nuts ("captive M4 thin nylocs").
- **Fix options:**
  - **(a) No re-cut:** DIN 439 M4 thin hex nut (2.2 mm, AF 7) plus medium threadlocker. It fits the 3.1 mm window as quoted. The deck-1 standoff's 8 mm male end passes the nut by 3.2 mm. Hold-down screw M4×20: its tip ends 0.8 mm below the end of the slot.
  - **(b) Re-cut each window to 5.3 mm for the real nyloc:**
    - The standoff window then runs EP_TOP −2.5 to −7.8.
    - An 8 mm male end then reaches only 0.5 mm past the nyloc's metal, so the nylon insert is barely engaged (FAIL). It needs a longer male end, or the pocket moved deeper.
    - The end plates' quote must be redone.
  - I recommend (a).

## MAJOR
**M1. The BOM has no fastener lengths, grades or standards** (bom.md §3: "not yet a purchasing list with lengths and grades").
- Many modelled lengths aren't stock sizes (table below): 18.3, 14.35, 11.0, 9.2, 5.3, 11.8, 21.1, 18.2 and 17.2 mm.
- Fix: write the purchase list from the "Buy" column of the joint table.

**M2. The front and rear plate screws thread into 1.6 mm tapped 5052 tabs** (`TAB_TAP 3.3`, `T = 1.6`).
- That is 2.3 threads, 0.4×d, against the ≥ 1×d rule.
- Estimated strip load: π·3.3·1.6·0.6 ≈ 10 mm² × τ ≈ 138 MPa ≈ **1.4 kN**. Preload at torque.md's 1.2 N·m is 1.2/(0.2·0.004) ≈ **1.5 kN**, so the tabs strip at the stated torque. ⚠️ calc.
- The tapped PE and IMD screws carry the safety earth through these threads, and the powder coat in the tap is not masked.
- bom.md says "PEM nuts in the body"; the model and fasteners17 say taps. They conflict.
- Fix, either:
  - SCS clinch nuts (PEM CLS-M4-1) in the tabs. ⚠️ First check PEM's minimum edge distance against the 4.0 mm (TAB_H 8) tab half-height; it may need TAB_H 10, which conflicts with the pass-11 bend fix.
  - Or keep the taps, set 0.5 N·m maximum with threadlocker, and bond PE through a nut-backed screw only.

**M3. Screw heads sit 0.5 mm above the charger.**
- The 4 inverter base screws include 2 over the charger, at (−80.3, −15.6) and (−80.3, 73.1). The BMS-post bottom screws at (−100, −16.5) and (−100, 40) are also over it.
- Head underside z 271.13 vs charger top z 270.63.
- The charger's height tolerance is not budgeted. MEAN WELL drawings are typically ±1 mm ⚠️ from memory.
- The deck sags 0.61 mm at 5 g (structure.md), so the heads hammer the charger case.
- The "1.5 mm washer" that sets this gap (51.5 = 50 + 1.5) is in neither the model nor the BOM. DIN 125 M4 is 0.8 mm thick, so 2× gives 1.6.
- Fix: countersunk screws in deck 2 (ISO 10642 M3 head 1.86 mm fits the 3.175 mm deck), or posts 3 mm longer. Either way, re-run the interference and clearance checks.

**M4. The 24 h copper re-torque in torque.md can't be done in the built pack.**
- Terminal nuts: under deck 1; its Ø8 holes don't pass a 10 mm socket (≈ 14–15 mm OD).
- GV14 M8 nuts and SB175 ¼-20 nuts: under the bay plate, 25 mm above deck 1.
- 2151 M10 thin nut: the checker itself drops the SB175 and the fuses from that socket check ("bench: fitted before them"). In the assembled pack the nut is boxed in.
- The GV14 and SB175 joints also have G10 in the clamp, which creeps.
- Fix:
  - Make the sequence torque, wait 24 h, re-torque **on the bench**: module before deck 1, bay before flipping.
  - Add conical spring washers (DIN 6796) under the GV14 and SB175 nuts.
  - Restrict the in-pack re-torque to the joints that can be reached: node A, node B, foot, Blue Sea studs, 5191 M10.

**M5. The Docan terminal-nut torque (1.5 N·m) has no valid basis.**
- The row's reasoning ("thread strip at 4.0 mm in soft aluminium") is for the M4 pole screws that D56 replaced.
- 1.5 N·m on M6 gives ≈ 1.25 kN clamp on a 175 A joint. That's low; typical stud-terminal values are several N·m ⚠️ not verified.
- No locking feature is specified.
- Fix: get Docan's or EVE's value before assembly. Add a serrated-flange nut or Nord-Lock washer and a paint mark.

**M6. Tolerance closure on the power-bay joints is not checked** (every check is nominal).
- Z-strap: a rigid bent copper part bridging two independently placed parts:
  - the 5191 stud on the module's pack+ flange: Ø8.6 hole on a 5/16 stud, 0.33 mm radial;
  - the foot bolt on the bay: Ø6.4 hole on M6, 0.2 mm radial.
- Two bend heights (SCS bend tolerance) stack in z between the MRBF top and the in-bar.
- Bay drop (step 5): the shunt's node-A hole (Ø8.6 on M8, 0.3 radial) must land on the module's flange bolt while 5 bay-plate holes (Ø4.4 on M4, 0.2 radial) land on standoffs that hang from deck 1.
- Fix:
  - Slot the strap foot hole along the strap.
  - Allow shims at the foot.
  - Open the bay-plate standoff holes to Ø5.5 and use washers.
  - Run a ± tolerance stack (bend ±0.5 mm, hole position ±0.25 mm, waterjet G10 ±0.23 mm).

**M7. The relay screw has no female thread.**
- `screws_relay` is an M4 from under deck 1 through a 0.8 mm "bracket", into a Ø8 recess in the relay body.
- No nut is in the model or the BOM ("Relay: M4 bracket screw ×1").
- The bracket is modelled as a full plate under the relay, but the real V23134 bracket is a side tab ⚠️ README says the geometry is unread.
- Fix: read TE's drawing, put the screw through the tab, and add an M4 nyloc on top (bench, step 2).

**M8. The LED standoff to end-plate joint has no fastener.**
- `panel_mount()`: an F-F M3 × 10 hex standoff on a tapped Ø2.5 hole in the front end plate. Nothing joins them: no set screw, no male end.
- The BOM has "4 standoffs" but no set screw.
- Fix: M3 × 10 M-F standoffs. The male end goes into the 7.95 mm plate tap; check the male length is ≤ 7.95 mm so it doesn't hit the cell spacer.

**M9. The lid panel screws in the BOM are too short.**
- BOM: "panel M3 × 4". The model's stack is connector flange 2 + lid 1.6 + clinch nut 2.0 = **6.1 mm**, so an M3×4 reaches 0 to 0.4 mm into the nut.
- Fix: M3×8, once the panels are chosen (flange thickness ⚠️).

**M10. The module rods are short in the BOM, and the nuts barely engage.**
- Model rod length is STACK_L + 14 = 325.8 mm; ×4 = **1,303 mm**. BOM P19 buys **1 m**. Buy 2 m (Zoro listing, 20.30 USD).
- Each tail passes its nut by **1.0 mm = 1 pitch** at both ends: the front nyloc is 6.0 mm, the rear ISO 7042 is 6.0 mm. That's below 1.5 pitches, and a hand-cut rod is ±1 mm.
- The rear has 2.85 mm to the rear plate and the front 3 mm to the LED board.
- Fix: cut to 327.5 mm (+0.85 each end) with a stated cut tolerance of ±0.5 mm, and recheck those two gaps.
- The comment `L = STACK_L + 12.5` disagrees with the modelled 14.

**M11. The charger foot screws leave the nyloc's insert unengaged.**
- M3 up through deck 1 (6.35) and the bracket foot (1.6), into a 4.0 mm nyloc.
- The modelled shank (11.95) ends **0.05 mm** past the nut, so the insert is not engaged.
- Fix: M3×14 or ×16. Check head and tip room: the tip is outside the charger footprint (y −28), so it's likely fine.

**M12. The assembly checker hides wires, ties and the flex from every part sweep** (`assembly_v17.py` ALLOW).
- `ALLOW = [("w_", ""), ("tie_", ""), ("flex_ccs", ""), …]`. In `hits()` the test is `(mn.startswith(a) and pn.startswith(b)) or (mn.startswith(b) and pn.startswith(a))`.
- Because `b == ""`, the second clause is true for **any** moving part against a placed wire, tie or the flex. They are never obstacles.
- Concrete cases never checked:
  - deck 1 lowered "beside the flex tail" (step 2);
  - the deck-2 module lowered past P1a and P2 (step 8);
  - the bay lowered past those leads (step 5);
  - the lid's 150 mm loops.
- The service sweeps use ALLOW[1:] or (), so wires there are counted only partly: in the fuse lift-outs the ("tie_","") and ("flex_ccs","") pairs still hide ties and the flex (wires are counted); in the Z-strap check, ALLOW = (), everything is.
- Fix: make the pairs one-directional (only the moving part is exempt), and re-run.

**M13. The GV14 stud length decides whether its nut engages, and it was scaled off a drawing.**
- The stack is copper 3.175 + G10 3.175 + flanged nut 8.0 = 14.35 mm, against a 15.7 mm stud "scaled off the drawing".
- That leaves 1.35 mm = 1.08 pitches (M8×1.25), below 1.5. If the real stud is ≥ 1.4 mm shorter, the nut isn't fully engaged.
- The contactor also hangs only from its two power studs (its flange ears are unused). Gigavac's guidance on loading the terminals is not checked here ⚠️.
- Fix: get the stud length from Sensata's drawing. If it's short, use a thinner nut: a DIN 6923 M8 flange nut is 8 mm, a DIN 934 is 6.5 mm with a washer.

## MINOR
1. **Deck-1 standoffs:**
   - The BOM says F-F 25.5; the model is **M-F** (8 mm male into the end-plate nut), and its docstring still says "15 mm … through the rail" (the rails were deleted in D53).
   - 25.5 is not stock: 25 M-F + DIN 988 4×8×0.5 shim.
   - Deck-1 screws: the modelled length is 14.35. **M4×12** (5.65 mm engagement). M4×16 bottoms out in the 9 mm bore.
2. README step 2 says "7 screws", but the model and checker have 4 deck-1 screws (MID_SO is empty).
3. The bottom screws into the bay-plate standoffs and the deck-2 posts are modelled at 14.35 mm. Use M4×12 nylon.
   - Deck-2 bottom screw material: the BOM says "M4" (metal), the docstring says nylon. Pick one.
4. BMS posts:
   - Bottom screws are modelled at 9.2 mm: M3×8.
   - Top M3×10 nylon goes 8.4 mm into a 45 mm post whose thread depth is unknown, so it may bottom out. Check the post's datasheet.
5. torque.md fixes:
   - The PE lug is on the **front** plate, not the rear.
   - The tap screw is "M3×6" in torque.md but M3×5 in the BOM and model.
   - The rods row says "one nut type", but the model uses a nyloc at the front and all-metal at the rear.
   - Missing rows: hold-down M4 (snug: the rear slot must float, and a torqued screw clamps the rear end plate), deck-1 metal standoffs and screws, charger foot M3, relay M4, LED M3.
6. Checker tool models are optimistic:
   - Terminal nuts: modelled as a Ø12 bar; a real 10 mm socket is ≈ 14–15 mm OD, and a **deep socket** is needed because the stud stands 11.6 mm above the nut.
   - Horizontal "nut drivers" are bare 50–60 mm shafts with no handle. At the IMD nut (y −77.8) a Ø25 handle crosses the side wall at y −85.4. At the PE nut it meets the inverter top (z 310.3). In practice, hold the nut with a 7 mm spanner and turn the screw from outside; write that in the README.
   - Sockets have no ratchet head.
7. **Fasteners with no tool or insertion check at all** (the README claims "every driver / socket path clear"):
   - screws_hold, screws_chg (foot and side), screws_relay, screws_inv, screws_bms_bot, screws_bms, screws_d2_bot, screws_bay_bot;
   - plate screws, lid screws, panel screws, panelmount, tap screws;
   - rod nuts, tnuts, the GV14 and SB175 nuts.
   - NOSWEEP also means no fastener is ever swept along its insertion path.
   - Most of these are bench work, but the README claim is wider than the check.
8. **Hold-down screws (step 1):**
   - They are driven from **underneath** with the module (≈ 16 kg of cells) inside.
   - The rear plate's leg gives 18 mm; a 2.5 mm L-key short arm (≈ 18 mm) doesn't fit vertically.
   - The README must say to set the body on blocks of 30 mm or more for this step.
   - Modelled length 18.3: buy M4×20 with fix B1(a).
9. Flange bolts (node A M8, 5191 M10), held with pliers on the thread while the nut starts: buy them 20 mm long (table) so there's thread to grip. ⚠️ Not verified: an open 13 mm spanner may reach the node-A head from the −y side under the bay.
10. The 2151 and 5191 each hang on one M10. Torquing a stud nut (7.5 N·m at 26–34 mm from the M10) can turn the block. Add "hold the block body" to steps 6, 8 and 12.
11. Fan:
    - The fan screws (thread-forming, "M5×10") go about 7 mm into the frame; the frame-ear depth of the 80×15 fan isn't read ⚠️.
    - The fan has to be pressed against the rear plate from above while the screws go in from outside. That's possible: the fan top is at z 310 with the lid off. Write it in step 10.
12. Mini-Fit J3 and J4 are 3 mm apart: no finger room on the latches is modelled. Not checked.

## Per-joint table (from the model)
Engagement = thread past the nut's far face (pitches), or depth into the tapped part. Stock = whether the modelled length is a standard catalog length. Buy = my recommended purchase.

| # | Joint (model part) | Fastener (model) | Stack [mm] | Modelled L → engagement | Stock? | Buy | Tool / step | Result |
|---|---|---|---|---|---|---|---|---|
| 1 | Cell terminal (screws_term) | Docan M6 welded stud 20 ⚠️ + nut 5.2 | bar 3.175 + nut 5.2 | stud 11.6 past nut; tip 1.25 below deck 1 (Ø8 hole) | supplied | + lock washer | deep 10 mm socket, step 1 bench | ⚠️ torque (M5), re-torque (M4) |
| 2 | Flex tap (screws_tap) | M3×5 into Cu tap | stiffener 0.2 + flex 0.3 | 3.175 into Cu = 1.06 d; tip 1.3 below the bar, 3.7 above the cell can | ✓ | M3×5 | driver, step 1 (flex not in tool check) | PASS (torque.md says ×6: fix) |
| 3 | Module rods (rods, rodnuts) | M6 A4 rod 325.8, nyloc front / ISO 7042 rear | 311.8 | 1.0 past each nut (1 P) | cut | 2 m rod, cut 327.5 | spanners, bench | FAIL (M10) |
| 4 | Module hold-down (screws_hold) | M4 button, captive "2.9 nyloc" | shell 1.6 + floor 3.175 + plate 7 | 18.3; nut doesn't fit | ✗ | M4×20 + DIN 439 | from below, no check | FAIL (B1, m8) |
| 5 | Deck-1 standoffs (so_deck1) | M4 M-F 25.5, male 8 into captive nut | plate ligament 2.5 | male past nut 2.4 (if 2.9 nut) | ✗ | 25 M-F + 0.5 shim + DIN 439 | bench, step 1 | FAIL (B1, m1) |
| 6 | Deck-1 screws (screws_deck1) | M4 | deck 6.35 | 14.35 → 8 in a 9 mm bore | ✗ | M4×12 | key, checked | ⚠️ |
| 7 | Deck 1 → bay standoffs (bay_standoffs) | nylon M4 F-F 25 | — | — | ✓ | 25 | — | PASS |
| 8 | Bay standoff bottom (screws_bay_bot) | nylon M4 | deck 6.35 | 14.35 → 8 | ✗ | M4×12 | bench, step 2 | ⚠️ |
| 9 | Bay standoff top (screws_bay_top) | nylon M4×10 | bay 3.175 | 6.8 into nylon | ✓ | M4×10 | key, checked | PASS (hole tolerance M6) |
| 10 | Deck-2 posts (posts_d2) | nylon M4 F-F 51.5 ("50 + 1.5 washer") | — | — | ✗ (washer missing) | 50 + 2× DIN 125 | — | FAIL (M3) |
| 11 | Deck-2 bottom (screws_d2_bot) | M4 (nylon?) | deck 6.35 | 14.35 → 8 | ✗ | M4×12 | bench | ⚠️ |
| 12 | Deck-2 top (screws_d2_top) | nylon M4×10 | 3.175 | 6.8 | ✓ | M4×10 | driver, checked; shaft ≥ 35 mm past the GV14 | PASS |
| 13 | Inverter base (screws_inv) | M3? ⚠️ ×5 | deck 3.175 | 1.8 into the case | ✓ | per MEAN WELL max penetration | bench | FAIL (M3 head gap) |
| 14 | BMS posts bottom (screws_bms_bot) | M3 | 3.175 | 9.2 → 6 | ✗ | M3×8 | bench | FAIL (M3 head gap) |
| 15 | BMS top (screws_bms) | nylon M3×10; H201 metal + ring | board 1.6 (+0.8) | 8.4 into the post | ✓ | check post depth | bench | ⚠️ |
| 16 | Charger foot (screws_chg) | M3 + 4.0 nyloc | deck 6.35 + foot 1.6 | 11.95 → 0.05 past | ✗ | M3×14/16 | bench, no check | FAIL (M11) |
| 17 | Charger side (screws_chg) | M3 into the case | bracket 1.6 | 4.6 → 3 in the case | M3×5 ✓ | M3×5 (MEAN WELL L 5) | horizontal, bench | PASS ⚠️ penetration |
| 18 | Relay (screws_relay) | M4 | deck 6.35 + bracket 0.8 | no nut | — | M4×12 + nyloc | bench | FAIL (M7) |
| 19 | Fan (screws_fan) | thread-forming "M5×10" | plate 3.175 | 7 into the frame | ⚠️ part | per fan maker | outside, checked (no handle) | ⚠️ |
| 20 | Front/rear plates (screws_front/rear) | M4 button into a tapped tab | plate 3.175 + tab 1.6 | 1.6 mm tapped tab = 0.4 d | ✗ (5.3) | M4×6 + clinch nut | outside | FAIL (M2) |
| 21 | PE / IMD stacks | M4 + star + ring + DIN 934 nut | 3.175 + 1.6 + 1 + 0.8 + 3.2 | 2.0 past the nut | ✗ (11.8) | M4×12 | spanner inside + driver outside | ⚠️ (m6) |
| 22 | Lid to body (screws_lid) | M3 into a body CLS nut | lid 1.6 + gap 0.2 + body 1.6 | 5.4 | ✓ M3×6 | M3×6 | outside | PASS |
| 23 | Lid panels (screws_panel) | M3 into a lid CLS nut | flange 2 + lid 1.6 + nut 2 | BOM ×4 → 0.4 | BOM wrong | M3×8 | outside | FAIL (M9) |
| 24 | LED board (screws_panelmount) | M3 into a 10 mm F-F standoff | diffuser 3 + spacer 3 + board 1.6 | 11 → 3.4 | ✗ | M3×10 (2.4 = 0.8 d) or ×12 | front, open | ⚠️ |
| 25 | LED standoff → end plate | none | — | — | — | M-F M3×10 | step 1 | FAIL (M8) |
| 26 | Node A (bolt_nodeA) | DIN 6921 M8, washer, DIN 934 | flange 3.175 + shunt 3.175 + ring 0.8 + washer 1.6 + nut 6.5 | 18.25 → 3.0 past | ✗ | M8×20 (4.75 past) | socket 18, checked | PASS ⚠️ head held by serrations |
| 27 | Node B (bolt_nodeB) | ISO 4017 M8 in a hex pocket | Cu 3.175 + shunt 3.175 + 2 lugs 3.6 + washer + nut | 21.05 → 3.0 past | ✗ | M8×25 (6.0); ×20 gives 1.95 (1.56 P) | socket 18, checked | PASS |
| 28 | Strap foot (bolt_foot) | ISO 4017 M6 in a pocket | in-bar 3.175 + strap 3.175 + washer + nut 5.2 | 15.15 → 2.0 past | M6×16 ✓ | M6×16 | socket 15, checked | ⚠️ tolerance (M6) |
| 29 | 5191 mount (bolt_5191) | DIN 6921 M10, DIN 934 nut | flange 3.175 + tab 2.5 + nut 8 | 18.2 → 4.5 past | ✗ | M10×20 | socket 23.5, checked | PASS |
| 30 | 2151 mount (bolt_2151) | ISO 4017 M10 (AF 16), DIN 439 thin nut | Cu 3.175 + tab 2.5 + nut 5 | 17.2 → 6.5 past | ✗ | M10×16 or ×20 ⚠️ AF 16 availability | bench only | ⚠️ (M4 re-torque) |
| 31 | GV14 studs (nut_ct) | M8 stud 15.7 ⚠️ + flange nut 8 | Cu + G10 6.35 | 1.35 past (1.08 P) | — | per Sensata | bench, upside down | FAIL-risk (M13) |
| 32 | SB175 studs (hw_sb_nut) | ¼-20 stud 25.4 + SAE washer + lock nut | knurl in Cu + G10 + 1.6 + 6 | 11.45 past | ✓ | lock nut size in the BOM | deep socket, bench | ⚠️ torque unknown |
| 33 | Strap top / 2151 studs | Blue Sea stud nuts, supplied | MRBF + strap/lug + ring + washer + nut | 5.1 / 7.3 / 6.5 past | supplied | — | socket 18, checked | PASS |

## Not verified (no CAD run, or no source read)
- Real dimensions: Docan stud length and alloy, Sensata GV14 stud length, Tesla shunt thickness and hole, Blue Sea stud length and pitch, NPB-360 and NTS-400P base screw penetration, 80×15 fan ear depth, TE relay bracket.
- PEM CLS-M4 edge distance in the 8 mm tabs. Whether SCS taps copper (bus taps) and .063 5052 (M4 tabs). Thread masking under powder coat.
- Whether a spanner can reach the node-A flange-bolt head in situ. Charger and inverter height tolerances.
- Swept clearance of deck 1, deck 2 and the bay against the wires and flex (M12): needs a checker re-run.
- Whether hanging the contactor from its power studs is allowed by Gigavac.

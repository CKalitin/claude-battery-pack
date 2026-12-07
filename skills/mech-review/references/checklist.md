# Mechanical review checklist

Judge each line PASS / FAIL / NOT CHECKED for the parts in scope. Numbers in brackets are LESSONS.md rows; re-read that file for the full story. In-house thresholds are labelled. Project numbers marked "main-battery" are that project's values (`skills/mech-design/references/tooling-main-battery.md`); use the project's own for other work. Report starts with the one-line overall verdict (RELEASABLE / NOT RELEASABLE with open counts).

## Fab: sheet metal, copper, G10, coat
- [ ] Every made part has a DXF flat with CUT and BEND layers, regenerated from the tagged model (compare flat size and hole count with the STEP).
- [ ] Every bend line runs edge to edge or ends in a relief; relief width ≥ t and depth past the bend line ≥ t + R + 0.02 in (SCS rule) [1, 3]. Measure on the DXF.
- [ ] Every hole **and slot/inner cut-out**: distance from the bend centre-line to the feature's nearest edge ≥ ½ die width, for **every** bend line on the part, including features beside a bend line's extension past a relief or bend end (e.g. 5052 .063: 6.0 mm; 1/8 in Cu: 8.0 mm in-house) [4].
- [ ] Min flange, max flat, max bend length, U-channel base ≥ 2 × flange, joggle limits, per the fab's live pages for that material and thickness.
- [ ] Hole Ø ≥ fab minimum (and ≥ t); webs hole-to-hole and hole-to-edge ≥ fab minimum; no break-outs.
- [ ] Taps, countersinks and PEM hardware: sizes the fab offers for that material/thickness; PEM to edge/bend distances.
- [ ] Coat: snap-in cut-outs and clearance holes sized for the coated opening (0.05–0.13 mm per side = 0.10–0.26 mm on a width or diameter; snap-in cut at nominal + 0.3; clearance hole drawn at the needed fit + 0.26) [5]; panel latch ranges vs coated thickness [6]; finish and colour on the cart match the renders and the owner's choice (both plates identical) [25].
- [ ] Copper: current density at every neck (A/mm²) at continuous and burst current; sense taps and stud holes outside bend deformation zones.
- [ ] G10: thickness in stock at the fab today; no bends.
- [ ] Earth through coat: every PE bond on bare metal (masked area or capped PEM installed before coat, on the cart); no star/tooth washer relied on through coat [50].
- [ ] Bent parts quoted from DXF flats, not STEP; at least one accepted by the fab's live tool.

## Bought parts
- [ ] **Per-part maker-rules table complete** (Chris 2026-12-06): every bought part in the BOMs has a Register entry and cited rows in `docs/maker-rules.md` (maker's words, doc revision + page, our value, PASS/FAIL/OPEN); re-read at least three rows against the maker's PDF yourself; `makers17.py` PASS with its 3 controls rejected; list every OPEN row, and FAIL the item at release while any is OPEN.
- [ ] Each modelled part matches the maker's drawing (page/rev cited) on every dimension something depends on; asserts come from a second source [7].
- [ ] No bought part is modified (holes, cuts, bends) [35]; a fastener in every current-carrying factory hole.
- [ ] Mating envelopes, cable exits, latch ranges, live terminal zones modelled; flag-receptacle exits clear of neighbouring tabs [12].
- [ ] Visible parts look like the real part in renders [28].

## Clearance, earth and envelope
- [ ] Measure yourself (mesh-to-mesh): + to − ≥ 10 mm; pack copper to chassis ≥ 7 mm; mains-live to LV ≥ 6 mm and to chassis per rule [9, 14].
- [ ] **Every conductive part is in a clearance set.** List parts in no set. Connector bodies with live terminals are live; LED board, antenna, button, relay, contactor housing are LV [9].
- [ ] Touches below the interference threshold (< 0.1 mm³) found by distance, not volume.
- [ ] Envelope: everything above the cells inside the footprint; exceptions are owner decisions [20]; no envelope growth for a part [23].
- [ ] Bare chassis metal near cells has a stated insulation path and failure mode [33].
- [ ] Accessible metal parts are bonded to PE or double-insulated; the path traced lug → every metal panel, each joint bare metal; a bench bond test written in the assembly README [50].

## Fits and tolerances
- [ ] Every mating pair has a stated fit and a worst-case clearance from the tolerance stack (cut ±0.13 ⚠️, sheet, coat on each face, G10 ±10 %, the bought part's drawing tolerance, hole position); nothing works only at nominal [48].
- [ ] Hole patterns that meet a bought part's pitch (e.g. a flange at 40 ± 0.2) pass the screw at the worst case, coated [5].

## Fasteners and joints
- [ ] Every hole matches a fastener-table row typed from the standard, with coat allowance.
- [ ] Per joint: stack, stock length, engagement (≥ 1 d steel, 1.5–2 d aluminium), protrusion, torque with source, locking method within the maker's torque limit [13].
- [ ] One stack per joint across model, README, BOM and harness docs.
- [ ] Bolted copper: contact area, washers/disc springs, nothing compressible in the clamp path.

## Structure and thermal
- [ ] Every load case is taken from the governing rule, cited by clause; the scope is bounded, not a scenario [46].
- [ ] Each case has a hand calc or FE with cited inputs (material, thickness, friction coefficient, boundary conditions), recomputed or sanity-checked by you; margin ≥ 1, or ⚠️ with a named bench test [46].
- [ ] Friction counts only with a calc at the governing load, and a test where the rule requires one [19, 46].
- [ ] Each heat source vs the maker's derating at the cooling actually provided (not the maker's forced-air condition unless met).
- [ ] Open load/heat items are listed and block release unless the owner accepted them in an issue.

## Assembly and service
- [ ] Follow the README order step by step: every rigid part's insertion path is clear **with wires, ties and flex as obstacles** [10].
- [ ] Every ALLOW and DEFLECT entry: the pair, the reason, a physically possible move, and a prefix that matches only the part meant [10].
- [ ] Every terminated end (moulded plug, lug, crimped receptacle) passes every hole and cut-out on its route in fitting order [11].
- [ ] Every fastener has a straight tool path (real socket/driver size) at the step it is tightened.
- [ ] Service actions (fuse lift-out, strap removal, lid off) pass with only the named parts moved.
- [ ] Who does each step: harnesses vendor-built, board parts hand-soldered allowed, no harness work for the owner [18]; total ≈ one night.
- [ ] Each sub-assembly constrained in six DOF by a named part [19].

## Wiring and plugs
- [ ] Every lead is a routed solid; length from its route + service loop; harness drawings and BOM agree.
- [ ] Bend R ≥ 3 × OD (in-house) or listed; ties every 50 mm, heads up [15].
- [ ] Unfused runs within the project's limit (main-battery W3: ≤ 178 mm) or fused on a board; nothing inline on a wire [17].
- [ ] Every plug: seen from above, pull room, finger room, latch side [16].

## Checks and run log
- [ ] Summary verdict CLEAN on a log from the tagged commit; all stages present [8].
- [ ] Each check used has a positive control on record, or you ran one on existing outputs.
- [ ] Each check compares with an independent source, not the model's constants [7].
- [ ] Name every fault class in scope that no check covers.

## Cost and BOM
- [ ] Made-part cart priced live (dated) from the flats; scaled estimates marked ⚠️.
- [ ] Cap met (shipping and tax to the owner's country included) or the overrun is in an issue with numbers.
- [ ] Each decost item: does it compromise look or function? If yes, it's rejected [25]. Each part changed for cost was re-run through fab checks and the full run, and reviewed.
- [ ] Lead time of every bought and made part vs the need-by date; no part without a definitive date unless named as a risk [49].
- [ ] Hardware BOM complete: every fastener with length, every consumable, qty + spares, supplier that ships to the owner.

## Look and elegance (owner taste, `docs/chris-taste.md` rubric)
- [ ] Function test per part: one function, or why not merged/deleted [30, 31].
- [ ] Metal, fasteners, unique parts per function; a method with fewer? [30]
- [ ] Overfit test: is it there because of an earlier version? [34]
- [ ] Little-mistake hunt in a fast render: asymmetry, misalignment, near-touches, dead volume, centring [22, 24].
- [ ] Busbars on top [21]; full rear grid, fan facing holes [23]; boards black, flex orange [26]; facet look kept [27]; rear as beautiful as the front [25].

## Docs consistency
- [ ] README order, decision table, BOM, harness docs, cart and model describe the same design (one fastener stack, one PE topology, one part number).
- [ ] If the owner caught an error since the last pass: an audit of all open work, not only that class, is on record [47].
- [ ] Every unconfirmed value ⚠️ with its source.

## Decision readiness (if options go to the owner)
- [ ] Every option has passed Fab and an independent review: no unmanufacturable option in a trade [2].
- [ ] Each option: cost, time, risk, what it changes, what is lost; a render inline; a recommendation.

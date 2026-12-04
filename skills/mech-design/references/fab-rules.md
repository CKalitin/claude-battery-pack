# Phase 4: Part design for the fab process

Every made part comes from the fab's catalogue (SendCutSend) or a catalog vendor; nothing needs an email to a vendor. Bent parts are quoted from **DXF flats with bend lines**, never from unioned-box STEPs. Rules below were read from SendCutSend's pages (dates in brackets; re-read before an order and record the date). ⚠️ marks values not re-read.

## Sheet metal (SCS 5052 .063, also 6061, steel)
- **Bend relief:** every bend line runs edge to edge, or ends in a relief. Relief width ≥ t (owner-caught MB-17); relief depth past the bend line ≥ t + R + 0.02 in (SCS relief rule). A partial-width bend beside flat material with no relief tears or bulges.
- **Feature to bend:** every hole, slot and inner cut-out edge ≥ ½ die width from the bend line (5052 .063: die .472 in → 6.0 mm; 1/8 in copper: die .630 in → 8.0 mm, in-house rule ⚠️ SCS lists N/A). Measure every hole and slot against every bend line it overlaps, not only the one you were thinking of.
- **Min flange** after bend, max flat size, max bend length, U-channel base ≥ 2 × flange (sendcutsend.com/guidelines/bending, materials/processing-min-max, read 2026-11-24/25).
- **Min hole and web:** hole Ø ≥ t (and the fab's minimum), web hole-to-hole and hole-to-edge ≥ the fab's minimum; check webs and break-outs on the DXF, not the solid.
- **K-factor / bend deduction** from the fab's table for that material and thickness (5052 .063 K .42, Ri .035 in; copper .125 K .34, Ri .050 in, BA 3.69 mm).
- **Taps, countersinks, PEM hardware:** only sizes the fab offers for that material and thickness; PEM hole to edge and to bend per the fab's PEM page; PEMs before coat, coat masks.
- **Powder coat:** adds ≈ .002–.005 in per side. Every cut-out for a snap-in part and every fastener clearance hole is sized for the **coated** opening (nominal + 0.3 mm for a +0.2/−0 maker window; Ø3.5 for M3 is too small once coated). Panel latch ranges are checked against coated thickness (sheet tolerance + 2 × coat). Coat colour is a look decision (all plates matching).
- **Powder-coat max size** and colour from the fab's list.

## Copper busbars (SCS C110 .125 / .187 / .250)
- Bend radius, min flange (.471 in for .125), joggle limits, die width from the fab's specs (COP-125).
- Current density at every neck (A/mm²), stated with the continuous and burst current.
- Same relief and feature-to-bend rules as sheet; sense taps and stud holes outside the bend's deformation zone.

## G10 / FR4 sheet
- Stock thicknesses at the fab (check stock live: SCS ran out of .063/.125 G10 in Nov 2026). No bends. Min hole, web and edge distances per the fab.

## Upload early
- Upload one representative part to the fab's live quote tool as soon as it is drawn: the tool finds problems your checks don't.

## Exit checks
- [ ] Flat (DXF, layers CUT + BEND) for every made part, regenerated from the model by script.
- [ ] Bend check PASS on every flat (ends/reliefs + features), with its positive control (the unrelieved part fails).
- [ ] Coat allowance applied to every cut-out and clearance hole; latch ranges checked coated.
- [ ] Webs/break-outs/min features PASS on the DXF.
- [ ] At least one part accepted by the fab's live tool; any warnings resolved.

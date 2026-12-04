# Phase 4: Part design for the fab process

Every made part comes from the fab's catalogue (SendCutSend) or a catalog vendor; nothing needs an email to a vendor. Bent parts are quoted from **DXF flats with bend lines**, never from unioned-box STEPs. Rules below were read from SendCutSend's pages (dates in brackets; re-read before an order and record the date). ⚠️ marks values not re-read.

## Sheet metal (SCS 5052 .063, also 6061, steel)
- **Bend relief:** every bend line runs edge to edge, or ends in a relief. Relief width ≥ t and relief depth past the bend line ≥ t + R + 0.02 in (both SCS's relief rule). The owner caught a missing relief (MB-17); the dimensions are the fab's. A partial-width bend beside flat material with no relief tears or bulges.
- **Feature to bend:** the distance from the bend centre-line to the nearest edge of every hole, slot and inner cut-out is ≥ ½ die width (e.g. 5052 .063: die .472 in → 6.0 mm; 1/8 in copper: die .630 in → 8.0 mm, in-house rule ⚠️ SCS lists N/A). Measure every feature against every bend line on the part, including features beside the line's extension past a relief or a bend end, not only the bend you were thinking of.
- **Min flange** after bend, max flat size, max bend length, U-channel base ≥ 2 × flange (sendcutsend.com/guidelines/bending, materials/processing-min-max, read 2026-11-24/25).
- **Min hole and web:** hole Ø ≥ t (and the fab's minimum), web hole-to-hole and hole-to-edge ≥ the fab's minimum; check webs and break-outs on the DXF, not the solid.
- **K-factor / bend deduction** from the fab's table for that material and thickness (5052 .063 K .42, Ri .035 in; copper .125 K .34, Ri .050 in, BA 3.69 mm).
- **Taps, countersinks, PEM hardware:** only sizes the fab offers for that material and thickness; PEM hole to edge and to bend per the fab's PEM page; PEMs before coat, coat masks.
- **Powder coat:** adds .002–.005 in (0.05–0.13 mm) **per side**, so an opening closes 0.10–0.26 mm on its width or diameter. Every cut-out for a snap-in part and every fastener clearance hole is sized for the **coated** opening:
  - snap-in cut-out: nominal + 0.3 mm for a +0.2/−0 maker window (coated: nominal +0.04…+0.20);
  - clearance hole: drawn Ø = the fit you need (ISO 273 medium, or what the tolerance stack needs) + 0.26 mm. Example: Ø3.5 for M3 finishes Ø3.24–3.40, below ISO 273 medium (3.4) and tight against a ±0.2 flange pitch; Ø4.0 finishes Ø3.74–3.90 and holds.
  - Panel latch ranges are checked against coated thickness (sheet tolerance + 2 × coat). Coat colour is a look decision (all plates matching).
- **Earth through coat:** coat is an insulator. Every protective-earth bond lands on bare metal: a masked area, or PEM hardware the fab installs before coat and caps (SCS does), for each bond. Trace the path from the PE lug to every metal panel and part an operator can touch; each joint in it is bare metal to bare metal. Never rely on a star or tooth washer to bite through coat. Plan a bench bond test (lug to each panel, low-ohm meter, pass ≤ 0.1 Ω ⚠️ in-house, re-check against the standard you design to).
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
- [ ] Earth path traced lug → every accessible metal part, each bond on masked or capped bare metal, on the cart (masking/caps ordered).
- [ ] Webs/break-outs/min features PASS on the DXF.
- [ ] At least one part accepted by the fab's live tool; any warnings resolved.

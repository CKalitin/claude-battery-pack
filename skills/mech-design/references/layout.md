# Phase 3: Layout and clearance budget

**Entry:** phases 1–2.

## Work
1. **Type the clearance rules with sources** before measuring: e.g. pack + to − ≥ 10 mm, pack copper to chassis ≥ 7 mm, mains-live to LV ≥ 6 mm, mains to chassis, insulated wire to sharp edge. Separate by distance, not plastic ("plastic can tear").
2. **Classify every part into the rule sets** (+ copper, − copper, chassis, mains-live, LV, insulated). A new part that is in no set is a check not run: fail the run on unclassified conductive parts. Connector bodies that contain live terminals belong to the live set. The LED board, antenna, buttons, relays and contactor housings are LV.
3. **Budget the stack-ups** (heights, gaps) with tolerances of sheet thickness, powder coat (≈ 0.05–0.13 mm per side, so 0.10–0.26 mm on a gap between two coated faces), G10 (±10 %), and the owner's look rules.
4. **State the fit of every mating pair** (a part in a cut-out, a module in the shell, a tab in a slot, a stud in a hole): the clearance it needs (locating, sliding, free) and the tolerance stack that delivers it: laser cut ±0.13 mm ⚠️ (re-read the fab's page), sheet thickness, coat on each coated face, the bought part's drawing tolerance, hole position. Nothing relies on nominal. A fit that is tight at the worst case is a defect (owner, 2026-12-01 chat, paraphrased: he asked whether the module's hold relied on a tight fit and called that bad; LESSONS 48).
5. **No dead space.** Every volume has a function or the envelope shrinks. Symmetry and alignment are part of the look: centre what reads as centred (the owner asked for the fan centred on the back plate).
6. **Busbars on top**, shortest conductor length, fewest joints.
7. **Fast render** each layout move and look at it: the owner judges looks from renders.

## Exit checks
- [ ] Clearance rules typed with sources; each part in exactly one set (or listed as insulated/neutral with a reason).
- [ ] Clearance check CLEAN, and its positive control fails on a planted part placed 1 mm off.
- [ ] Envelope CLEAN; exceptions listed with the owner decision.
- [ ] Fit table: each mating pair → fit wanted → worst-case clearance from the stack (min and max) → PASS.
- [ ] Fast render looked at; asymmetry, near-touches and dead volume noted and fixed.
